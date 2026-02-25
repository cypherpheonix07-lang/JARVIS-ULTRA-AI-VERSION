@echo off
REM JARVIS Enhanced Interactive Demo Session
echo ============================================
echo    JARVIS - Enhanced Interactive Demo
echo ============================================
echo.
echo Starting enhanced demo with 50+ keywords...
echo No API key required!
echo.
pause

call venv\Scripts\activate

python enhanced_demo.py

echo.
echo ============================================
echo Demo session ended
echo ============================================
pause
