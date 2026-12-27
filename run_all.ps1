# Setup, evaluate, report, then start the app. Run from the CampusGPT folder.
$ErrorActionPreference = "Stop"
function Check { if ($LASTEXITCODE -ne 0) { throw "The step above failed. Copy the error message." } }

if (-not (Test-Path .venv)) { py -m venv .venv; Check }
.\.venv\Scripts\python -m pip install -r requirements.txt; Check
ollama pull qwen2.5:1.5b; Check
if (-not (Test-Path data\syllabus.pdf)) {
    Invoke-WebRequest -Uri "https://nmamit.nitte.edu.in/syllabus/ndu/2022-26/B.Tech_AI&DS_Regulations_2022.pdf" -OutFile data\syllabus.pdf
}
if (-not (Test-Path results\evaluation.xlsx)) {
    .\.venv\Scripts\python evaluate.py; Check
}
.\.venv\Scripts\python report.py; Check
.\.venv\Scripts\python -m streamlit run app.py
