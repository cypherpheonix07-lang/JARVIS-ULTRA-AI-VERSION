@echo off
REM JARVIS Quick Test Script
echo ============================================
echo    JARVIS AI Assistant - Quick Test
echo ============================================
echo.
echo This script will test JARVIS with wake word activation
echo (Say "Hey Jarvis" to activate, then give commands)
echo.
echo Press Ctrl+C to stop at any time
echo.
pause

echo.
echo Activating virtual environment...
call ..\.venv\Scripts\activate

echo.
echo ============================================
echo Starting JARVIS with Wake Word Support...
echo ============================================
echo.
echo WAKE WORD: Say "Hey Jarvis" to activate listening
echo.
echo Available test commands (after saying "Hey Jarvis"):
echo.
echo === WEBSITE COMMANDS ===
echo - "Open YouTube"
echo - "Open Google"
echo - "Open Wikipedia"
echo - "Open Facebook"
echo - "Open Instagram"
echo - "Search Google for [topic]"
echo - "Search Wikipedia for [topic]"
echo.
echo === SYSTEM COMMANDS ===
echo - "What is the time"
echo - "Open app notepad"
echo - "Open app calculator"
echo - "System info"
echo - "Network info"
echo - "List drives"
echo.
echo === CONVERSATION COMMANDS ===
echo - "Hello"
echo - "How are you"
echo - "What can you do"
echo.
echo === LANGUAGE COMMANDS ===
echo - "Switch to Hindi"
echo - "Switch to English"
echo.
echo === CONTROL COMMANDS ===
echo - "Jarvis stop" (pause listening)
echo - "Jarvis quit" (exit completely)
echo.
echo ============================================
echo.

python main.py

echo.
echo ============================================
echo Test completed!
echo ============================================
pause
