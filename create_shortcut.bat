@echo off
REM Create Desktop Shortcut for JARVIS AI Assistant

set SCRIPT_DIR=%~dp0
set SHORTCUT_NAME=JARVIS AI Assistant.lnk
set TARGET=%SCRIPT_DIR%run_jarvis.bat

echo Creating desktop shortcut for JARVIS...

powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Desktop = $WshShell.SpecialFolders('Desktop'); $Shortcut = $WshShell.CreateShortcut($Desktop + '\%SHORTCUT_NAME%'); $Shortcut.TargetPath = '%TARGET%'; $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; $Shortcut.Description = 'Launch JARVIS AI Assistant'; $Shortcut.Save()"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✓ Desktop shortcut created successfully!
    echo.
    echo To add a keyboard shortcut:
    echo 1. Right-click the desktop shortcut
    echo 2. Select Properties
    echo 3. Click in 'Shortcut key' field
    echo 4. Press your desired key combo ^(e.g., Ctrl+Alt+J^)
    echo 5. Click Apply
    echo.
    echo Now you can activate JARVIS by:
    echo - Double-clicking the desktop shortcut
    echo - Using the keyboard shortcut ^(after setting it up^)
    echo - Running run_jarvis.bat
) else (
    echo.
    echo ✗ Failed to create shortcut.
)

echo.
pause

