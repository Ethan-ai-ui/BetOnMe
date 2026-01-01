@echo off
REM BetOnMe Betting Simulator - Quick Start for Windows

echo.
echo ========================================
echo   BetOnMe - Betting Simulator
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Create venv
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install flask flask-cors -q

echo.
echo ========================================
echo   Starting Betting Simulator
echo ========================================
echo.
echo.
echo WELCOME TO BETONME SIMULATOR!
echo.
echo Features:
echo   - Dummy money for each player ($10,000 starting)
echo   - Real Premier League match odds
echo   - Place bets and simulate results
echo   - Recharge when you run out
echo.
echo URL: http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo.

python app_simulator.py
