# CampusGPT: On-Device University Knowledge Assistant

Ask questions about a university PDF and get answers with page citations. The model runs on your laptop.
No paid API, no cloud model.

**Stack:** Streamlit, Ollama (Qwen2.5 1.5B), all-MiniLM-L6-v2 embeddings, FAISS, PyMuPDF.

## Run it (Windows, VS Code PowerShell)
Needs Python 3.10-3.12 and [Ollama](https://ollama.com/download/windows). Internet is needed for first setup.

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
```
It installs the packages, pulls the model, downloads the document
([NMAMIT B.Tech AI&DS Regulations 2022](https://nmamit.nitte.edu.in/syllabus/ndu/2022-26/B.Tech_AI&DS_Regulations_2022.pdf)),
runs the evaluation if there are no results yet, writes the report and starts the app.
If the download fails, save the PDF as `data\syllabus.pdf` and run it again.

## Evaluate again
```powershell
.\.venv\Scripts\python evaluate.py   # overwrites results, including hand corrections
.\.venv\Scripts\python report.py     # rebuilds results\report.md from the sheet
```
- One change tested: chunk size 1200 characters (before) vs 600 (after).
- Accuracy: expected keywords present, or a refusal for unanswerable questions.
- Made-up: the model answered and was scored wrong. Keyword scoring is rough, so check by hand.
- Memory: peak resident memory of the Python and Ollama processes, approximate.

## How it works
PDF pages -> overlapping chunks -> embeddings -> FAISS cosine search (top 4) -> Qwen with a strict prompt.

Hallucination controls: similarity threshold, "answer only from passages" prompt, temperature 0, and
citations restricted to pages that were actually retrieved. These reduce made-up answers, not remove them.

## Folder layout
```
run_all.ps1  app.py  rag.py  evaluate.py  report.py  make_questions.py  build_universities.py  requirements.txt
data/      questions.csv, syllabus.pdf (not committed)
results/   evaluation.xlsx, report.md, university_ranking.xlsx
docs/      pitch, week-one plan, intro script, checklist
```

## Status
Implemented: PDF Q&A, page citations, refusal, evaluation script, university scoring.
Pending: evaluation numbers (run on the target laptop), manual answer review, demo video.
Not supported: scanned PDFs (no OCR), tables that need layout understanding, follow-up questions, Kannada.
