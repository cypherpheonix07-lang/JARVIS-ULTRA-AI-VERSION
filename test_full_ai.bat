@echo off
REM Test Full AI Functionality
echo ============================================
echo    JARVIS AI - Full Mode Test
echo ============================================
echo.
echo Testing OpenAI API connection...
echo.

call venv\Scripts\activate

echo Running API test...
echo.

python -c "import openai; from config import apikey; openai.api_key = apikey; print('Testing OpenAI connection...'); response = openai.ChatCompletion.create(model='gpt-3.5-turbo', messages=[{'role': 'user', 'content': 'Say hello in 5 words'}], max_tokens=20); print('API Response:', response.choices[0].message.content); print('\n✓ Full AI mode is working!')"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo    TEST SUCCESSFUL!
    echo ============================================
    echo.
    echo ✓ API key is valid
    echo ✓ OpenAI connection working
    echo ✓ Full AI mode enabled
    echo.
    echo You can now launch JARVIS with full AI capabilities!
    echo Run: run_jarvis.bat
) else (
    echo.
    echo ============================================
    echo    TEST FAILED
    echo ============================================
    echo.
    echo ✗ There was an issue with the API key or connection
    echo.
    echo Please check:
    echo - API key is correct in config.py
    echo - You have internet connection
    echo - Your OpenAI account has credits
)

echo.
pause
