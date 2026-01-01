@echo off
REM BetOnMe - Quick Start Script for Windows

echo.
echo ========================================
echo   BetOnMe - Premier League Predictions
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade requirements
echo Installing dependencies...
pip install flask flask-cors --quiet
if errorlevel 1 (
    echo ERROR: Failed to install Flask
    echo Trying to continue anyway...
)
echo [OK] Dependencies installed

REM Start the server
echo.
echo ========================================
echo   Starting BetOnMe Server
echo ========================================
echo.
echo [RUN] Server starting on http://localhost:5000
echo.
echo [INFO] Press Ctrl+C to stop the server
echo.

python app_simple.py
