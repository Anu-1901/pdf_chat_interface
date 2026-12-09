@echo off
setlocal

echo ============================================
echo   PDF RAG Chat - Stopping
echo ============================================
echo.

:: Find and kill uvicorn processes on port 8000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000.*LISTENING"') do (
    echo Stopping process %%a ...
    taskkill /PID %%a /F >nul 2>&1
)

:: Also kill any remaining uvicorn processes from our window
taskkill /FI "WINDOWTITLE eq PDF RAG Chat Server" /F >nul 2>&1

echo.
echo Application stopped.
echo.
pause
