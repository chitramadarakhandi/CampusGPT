"""Build results/report.md from results/evaluation.xlsx. Run again after hand-correcting scores."""
import pandas as pd
from openpyxl import load_workbook

FILE = "results/evaluation.xlsx"
RUNS = ["before_chunk1200", "after_chunk600"]
frames = {r: pd.read_excel(FILE, sheet_name=r, dtype={"gold_pages": str, "retrieved_pages": str}) for r in RUNS}
summary = load_workbook(FILE)["summary"]
memory = [summary.cell(5, c).value for c in (2, 3)]


def pages(value):
    return {p.strip() for p in str(value).split(",") if p.strip().isdigit()}


def diagnose(row):
    if row.type == "unanswerable":
        return ("Model answered although the document has no answer",
                "Require a supporting quote from the passage before answering; raise the similarity threshold")
    if not pages(row.gold_pages) & pages(row.retrieved_pages):
        return ("Retrieval: the expected page was not retrieved",
                "Add keyword (BM25) search next to embeddings; extract tables row by row")
    if row.made_up:
        return ("Model: right page retrieved, wrong answer", "Try a rerank step or a stronger small model")
    return ("Model refused although the page was retrieved", "Soften the refusal instruction and retest")


lines = ["# Evaluation report", "", "| Metric | Chunk 1200 (before) | Chunk 600 (after) |", "|---|---|---|"]
lines.append("| Accuracy | " + " | ".join(f"{frames[r].score.mean():.0%}" for r in RUNS) + " |")
lines.append("| Average response time (s) | " + " | ".join(f"{frames[r].seconds.mean():.1f}" for r in RUNS) + " |")
lines.append("| Made-up answer rate (of 25) | " + " | ".join(f"{frames[r].made_up.mean():.0%}" for r in RUNS) + " |")
lines.append("| Peak memory (MB, approx.) | " + " | ".join(str(m) for m in memory) + " |")

best = max(RUNS, key=lambda r: (frames[r].score.sum(), -frames[r].made_up.sum()))
failed = frames[best][frames[best].score == 0].copy()
failed["rank"] = failed.made_up * 2 + (failed.type == "unanswerable")  # made-up answers are worst
lines += ["", f"## Worst failures (run: {best})", ""]
if failed.empty:
    lines.append("No failures were scored. Check the answers by hand; keyword scoring can be too lenient.")
for n, row in enumerate(failed.sort_values("rank", ascending=False).head(3).itertuples(), 1):
    cause, fix = diagnose(row)
    lines += [f"### {n}. Q{row.id}: {row.question}", f"- Said: {' '.join(str(row.answer).split())}",
              f"- Expected: {row.expected} (page {row.gold_pages if isinstance(row.gold_pages, str) else "none"})", f"- Likely cause: {cause}",
              f"- Fix next: {fix}", ""]
open("results/report.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("Wrote results/report.md")
