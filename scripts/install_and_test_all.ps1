<#
One-click installer + live test for UltraJarvis
Run from project root:
powershell -ExecutionPolicy Bypass -File .\scripts\install_and_test_all.ps1
#>

Write-Host "=== ULTRA JARVIS ONE-CLICK INSTALL ===" -ForegroundColor Cyan

$projectRoot = (Get-Location).Path

# Step 1: Install task scheduler
Write-Host "[1/3] Installing Jarvis auto-start task..."
powershell -ExecutionPolicy Bypass -File .\scripts\install_task_scheduler.ps1

# Step 2: Install HUD startup shortcut
Write-Host "[2/3] Installing HUD startup shortcut..."
powershell -ExecutionPolicy Bypass -File .\scripts\install_hud_startup.ps1

# Step 3: Verify Environment
Write-Host "[3/3] Verifying environment..."
if (Test-Path ".venv") {
    Write-Host "Venv found."
} else {
    Write-Host "Venv not found. Running bootstrap..." -ForegroundColor Yellow
    bash scripts/bootstrap.sh
}

# Step 4: Start Jarvis immediately for testing
Write-Host "`nLaunching Jarvis core in new window..." -ForegroundColor Gray
Start-Process powershell "-NoExit -Command cd `"$projectRoot`"; . .venv\Scripts\Activate.ps1; `$env:PYTHONPATH=`"`$PWD\packages\core\src`"; python `"packages/core/main.py`""

# Step 5: Start Backend Server
Write-Host "Launching Backend Server..." -ForegroundColor Gray
Start-Process powershell "-NoExit -Command cd `"$projectRoot`"; . .venv\Scripts\Activate.ps1; `$env:PYTHONPATH=`"`$PWD\packages\core\src`"; uvicorn jarvis_core.server:app --port 8000"

# Step 6: Start HUD
Write-Host "Launching Cinematic HUD..." -ForegroundColor Gray
Start-Process "packages\ui\start_hud.bat"

Write-Host "`n=== INSTALL COMPLETE ===" -ForegroundColor Green
Write-Host "1. Wait for windows to initialize."
Write-Host "2. Clap once 👏"
Write-Host "3. Wait for 'Yes?' prompt."
Write-Host "4. Say 'Daddy's home' 🗣️"
Write-Host "5. Say 'Open VS Code' 🖥️"
Write-Host "`nLogs can be found in data/logs/"
