"""Run the 25 questions twice (one change: chunk size 1200 -> 600) and save scores to Excel."""
import argparse
import re

import pandas as pd
import psutil
from openpyxl import load_workbook

from rag import CampusGPT

RUNS = {"before_chunk1200": 1200, "after_chunk600": 600}


def memory_mb():
    """RAM of this Python process plus every Ollama process."""
    total = psutil.Process().memory_info().rss
    for p in psutil.process_iter(["name", "memory_info"]):
        name = (p.info["name"] or "").lower()
        if ("ollama" in name or "llama-server" in name) and p.info["memory_info"]:
            total += p.info["memory_info"].rss
    return total / 1024 ** 2


def matches(answer, keywords):
    text = re.sub(r"\[?\bpp?\.\s*\d+\]?", " ", answer.lower())  # page tags must not count as the answer
    return all(any(re.search(rf"(?<![\w.]){re.escape(alt.strip())}s?(?!\w|\.\d)", text)
                   for alt in group.split("|")) for group in keywords.split(";"))


def run(pdf, size, questions):
    bot = CampusGPT(pdf, chunk_size=size)
    bot.ask("What is this document about?")  # warm-up so model loading is not timed
    rows, peak = [], 0
    for q in questions.itertuples():
        r = bot.ask(q.question)
        peak = max(peak, memory_mb())
        unanswerable = q.type == "unanswerable"
        correct = r["refused"] if unanswerable else (not r["refused"] and matches(r["answer"], q.keywords))
        rows.append({"id": q.id, "type": q.type, "question": q.question, "expected": q.expected,
                     "gold_pages": q.gold_pages, "answer": r["answer"],
                     "cited_pages": ", ".join(map(str, r["cited"])),
                     "seconds": round(r["seconds"], 2), "score": int(correct),
                     "made_up": int(not r["refused"] and not correct), "my_note": "",
                     "retrieved_pages": ", ".join(str(h["page"]) for h in r["passages"])})
        print(f"[{size}] Q{q.id}: {'PASS' if correct else 'FAIL'} ({r['seconds']:.1f}s)")
    return pd.DataFrame(rows), peak


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default="data/syllabus.pdf")
    args = parser.parse_args()
    questions = pd.read_csv("data/questions.csv", dtype=str).fillna("")

    out, peaks = "results/evaluation.xlsx", {}
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        for name, size in RUNS.items():
            frame, peaks[name] = run(args.pdf, size, questions)
            frame.to_excel(writer, sheet_name=name, index=False)

    # Summary uses formulas, so hand-correcting 'score' or 'made_up' updates the totals
    book = load_workbook(out)
    summary = book.create_sheet("summary", 0)
    summary.append(["Metric", *RUNS])
    cols = {n: n for n in RUNS}
    for label, formula in [("Accuracy", "=SUM('{s}'!I2:I26)/25"),
                           ("Average response time (s)", "=AVERAGE('{s}'!H2:H26)"),
                           ("Made-up answer rate", "=SUM('{s}'!J2:J26)/25")]:
        summary.append([label, *[formula.format(s=s) for s in cols]])
    summary.append(["Peak memory (MB, approx.)", *[round(peaks[n]) for n in RUNS]])
    for row in (2, 4):
        for col in (2, 3):
            summary.cell(row, col).number_format = "0%"
    summary.column_dimensions["A"].width = 30
    summary.column_dimensions["B"].width = summary.column_dimensions["C"].width = 22
    for sheet in book.worksheets[1:]:
        for letter, width in zip("CDEF", (45, 28, 12, 70)):
            sheet.column_dimensions[letter].width = width
    book.save(out)
    print(f"Saved {out}. Now check every answer by hand.")
