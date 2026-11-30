@echo off
echo Starting PromptIQ Backend on port 8000...
cd backend
python -m uvicorn app.main:app --port 8000 --host 127.0.0.1 --reload
pause
