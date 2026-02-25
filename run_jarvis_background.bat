@echo off
REM JARVIS AI Assistant - Background Runner (Minimized)
REM This script runs JARVIS minimized in the background

cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found. Please install Python first.
    exit /b 1
)

REM Use VBScript for proper minimized window (runs silently in background)
if exist "run_jarvis_minimized.vbs" (
    start "" "run_jarvis_minimized.vbs"
) else (
    REM Fallback: Activate virtual environment if it exists
    if exist "..\.venv\Scripts\activate.bat" (
        call ..\.venv\Scripts\activate.bat
    )
    
    REM Run minimized using PowerShell
    powershell -WindowStyle Hidden -Command "python main.py"
)

exit /b 0

