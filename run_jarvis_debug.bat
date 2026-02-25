@echo off
REM JARVIS Debug Mode - Visible Console for Troubleshooting
echo ============================================
echo    JARVIS AI Assistant - Debug Mode
echo ============================================
echo.
echo Running in VISIBLE mode to see errors...
echo.
pause

cd /d "%~dp0"
echo Current directory: %CD%
echo.

REM Activate virtual environment
echo Activating virtual environment...
if exist "..\.venv\Scripts\activate.bat" (
    call ..\.venv\Scripts\activate.bat
    echo Virtual environment activated.
) else (
    echo WARNING: Virtual environment not found!
    echo Using system Python...
)
echo.

REM Check Python and packages
echo Checking Python installation...
python --version
echo.

echo Checking critical packages...
python -c "import speech_recognition; print('✓ speech_recognition installed')"
python -c "import pyaudio; print('✓ pyaudio installed')"
python -c "import vosk; print('✓ vosk installed')"
python -c "import pyttsx3; print('✓ pyttsx3 installed')" 2>nul || echo "⚠ pyttsx3 not installed (optional)"
echo.

REM Test microphone access
echo Testing microphone access...
python -c "import pyaudio; pa = pyaudio.PyAudio(); print('✓ Microphone accessible'); print('Available devices:', pa.get_device_count()); pa.terminate()"
echo.

echo ============================================
echo Starting JARVIS in DEBUG mode...
echo ============================================
echo.
echo Instructions:
echo 1. Listen for "Hello sir, I'm jarvis"
echo 2. Say "Hey Jarvis" to activate
echo 3. Watch console for errors
echo 4. Press Ctrl+C to stop
echo.
pause

REM Run JARVIS
python main.py

echo.
echo ============================================
echo JARVIS stopped.
echo ============================================
pause
