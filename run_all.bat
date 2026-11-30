@echo off
echo Starting PromptIQ Backend and Frontend...
start "PromptIQ Backend (Port 8000)" cmd /k "cd backend && python -m uvicorn app.main:app --port 8000 --host 127.0.0.1 --reload"
start "PromptIQ Frontend (Port 5173)" cmd /k "cd frontend && npm run dev"
echo Both servers started!
echo Frontend: http://localhost:5173
echo Backend:  http://localhost:8000
pause
