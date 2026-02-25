@echo off
REM Enable Full AI Mode - Interactive Setup
echo ============================================
echo    JARVIS AI - Enable Full AI Mode
echo ============================================
echo.
echo Current Mode: DEMO (Limited Responses)
echo Target Mode:  FULL AI (GPT-3.5 Turbo)
echo.
echo This script will help you configure your OpenAI API key.
echo.
echo ============================================
echo    STEP 1: Get Your API Key
echo ============================================
echo.
echo If you don't have an API key yet:
echo 1. Visit: https://platform.openai.com/api-keys
echo 2. Sign up or log in
echo 3. Click "Create new secret key"
echo 4. Copy the key (starts with sk-)
echo.
echo Opening OpenAI API keys page in your browser...
timeout /t 2 >nul
start https://platform.openai.com/api-keys
echo.
echo ============================================
echo    STEP 2: Enter Your API Key
echo ============================================
echo.
echo Paste your OpenAI API key below.
echo (It should start with 'sk-')
echo.
set /p API_KEY="Enter your API key: "

REM Validate input
if "%API_KEY%"=="" (
    echo.
    echo ✗ No API key entered. Setup cancelled.
    pause
    exit /b
)

echo.
echo Validating...

REM Check if key starts with sk-
echo %API_KEY% | findstr /B "sk-" >nul
if errorlevel 1 (
    echo.
    echo ✗ Invalid API key format. Key should start with 'sk-'
    echo   Please try again.
    pause
    exit /b
)

echo ✓ Key format looks correct
echo.
echo ============================================
echo    STEP 3: Configuring JARVIS
echo ============================================
echo.

REM Backup existing config
if exist config.py (
    copy /Y config.py config.py.backup >nul
    echo ✓ Backed up existing config to config.py.backup
)

REM Write new config
(
echo import os
echo apikey = "%API_KEY%"
) > config.py

echo ✓ Updated config.py with your API key
echo.
echo ============================================
echo    SETUP COMPLETE!
echo ============================================
echo.
echo ✓ Full AI Mode is now enabled!
echo ✓ JARVIS will now use GPT-3.5 Turbo for intelligent responses
echo.
echo Next Steps:
echo 1. Close any running JARVIS instances
echo 2. Run: run_jarvis.bat
echo 3. Say "Hey Jarvis"
echo 4. Ask an AI question like:
echo    "Explain quantum computing"
echo    "Tell me a joke"
echo    "Help me plan my day"
echo.
echo ============================================
echo.

set /p LAUNCH="Launch JARVIS now? (Y/N): "
if /i "%LAUNCH%"=="Y" (
    echo.
    echo Launching JARVIS with Full AI Mode...
    echo.
    call run_jarvis.bat
) else (
    echo.
    echo You can launch JARVIS anytime by running: run_jarvis.bat
    echo.
    pause
)
