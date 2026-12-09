@echo off
setlocal

echo ============================================
echo   PDF RAG Chat - Installation
echo ============================================
echo.

:: Check Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYVER=%%i
echo Found: %PYVER%
echo.

:: Create virtual environment if not exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)
echo.

:: Activate and install dependencies
echo Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)
echo Dependencies installed.
echo.

:: Create data directories
if not exist "data" mkdir data
if not exist "data\chromadb" mkdir data\chromadb
if not exist "data\uploads" mkdir data\uploads
echo Data directories ready.
echo.

:: Copy .env if not exists
if not exist ".env" (
    if exist ".env_example" (
        copy .env_example .env >nul
        echo Created .env from .env_example.
        echo IMPORTANT: Edit .env and set your FARM_API_KEY and ADMIN_PASSWORD.
    ) else (
        echo WARNING: No .env_example found. Create .env manually.
    )
) else (
    echo .env already exists - not overwriting.
)
echo.

echo ============================================
echo   Installation complete!
echo ============================================
echo.
echo Next steps:
echo   1. Edit .env and set FARM_API_KEY and ADMIN_PASSWORD
echo   2. Run start-app.bat to start the application
echo.
pause
