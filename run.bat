@echo off
echo ============================================
echo  Capstone Copilot - Starting...
echo ============================================

REM Check .env exists
if not exist ".env" (
    echo ERROR: .env file not found.
    echo Copy .env.example to .env and fill in your keys.
    pause
    exit /b 1
)

REM Start backend
echo [1/2] Starting backend (FastAPI)...
start "Copilot Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\activate && python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

REM Brief pause to let backend start
timeout /t 3 /nobreak >nul

REM Start frontend
echo [2/2] Starting frontend (Vite)...
start "Copilot Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ============================================
echo  Backend:  http://127.0.0.1:8000
echo  Frontend: http://localhost:5173
echo  API docs: http://127.0.0.1:8000/docs
echo ============================================
echo.
echo Both servers are running in separate windows.
echo Close those windows to stop the copilot.
pause
