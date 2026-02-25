@echo off
REM Add JARVIS to Windows Startup

set SCRIPT_DIR=%~dp0
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_NAME=JARVIS AI Assistant.lnk
set TARGET=%SCRIPT_DIR%run_jarvis.bat

echo Adding JARVIS to Windows Startup...
echo.
echo This will make JARVIS start automatically when you log in to Windows.
echo.
set /p CONFIRM="Continue? (Y/N): "

if /i "%CONFIRM%" NEQ "Y" (
    echo.
    echo Cancelled.
    pause
    exit /b
)

powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%STARTUP_FOLDER%\%SHORTCUT_NAME%'); $Shortcut.TargetPath = '%TARGET%'; $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; $Shortcut.Description = 'JARVIS AI Assistant - Auto Start'; $Shortcut.WindowStyle = 7; $Shortcut.Save()"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✓ JARVIS added to startup successfully!
    echo   JARVIS will now start automatically when you log in.
    echo.
    echo To remove from startup:
    echo   Delete the shortcut from: %STARTUP_FOLDER%
) else (
    echo.
    echo ✗ Failed to add to startup.
)

echo.
pause
