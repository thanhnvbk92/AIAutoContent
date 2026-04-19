# Script to run AI Auto Content Backend
$env:PYTHONPATH = "."
Write-Host "--- AI AUTO CONTENT BACKEND IS STARTING ---" -ForegroundColor Cyan
Write-Host "URL: http://localhost:8000" -ForegroundColor Green
python src/web/main.py
