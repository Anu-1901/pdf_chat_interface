@echo off
setlocal

echo ============================================
echo   PDF RAG Chat - Starting
echo ============================================
echo.

:: Check virtual environment
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found.
    echo Run install-app.bat first.
    pause
    exit /b 1
)

:: Check .env
if not exist ".env" (
    echo ERROR: .env file not found.
    echo Copy .env_example to .env and configure it.
    pause
    exit /b 1
)

:: Activate environment
call .venv\Scripts\activate.bat

echo Starting FastAPI server...
echo.

:: Start uvicorn in background
start "PDF RAG Chat Server" /min cmd /c "call .venv\Scripts\activate.bat && python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload 2>&1"

:: Wait for server to be ready
echo Waiting for server to start...
set /a attempts=0
:wait_loop
if %attempts% geq 30 (
    echo ERROR: Server did not start within 30 seconds.
    echo Check the server window for errors.
    pause
    exit /b 1
)
timeout /t 1 /nobreak >nul
curl -s http://127.0.0.1:8000/health >nul 2>&1
if %errorlevel% neq 0 (
    set /a attempts+=1
    goto wait_loop
)

echo.
echo Server is running at http://127.0.0.1:8000
echo.
echo Opening browser...
start http://127.0.0.1:8000

echo.
echo ============================================
echo   Application is running!
echo ============================================
echo.
echo   User page:  http://127.0.0.1:8000
echo   Admin page: http://127.0.0.1:8000/admin.html
echo.
echo   To stop: run stop-app.bat or close the
echo   "PDF RAG Chat Server" window.
echo.
