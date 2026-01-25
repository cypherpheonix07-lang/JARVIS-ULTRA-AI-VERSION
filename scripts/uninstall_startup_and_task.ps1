<#
Removes the UltraJarvis scheduled task and the HUD startup shortcut.
Run: powershell -ExecutionPolicy Bypass -File .\scripts\uninstall_startup_and_task.ps1
#>

# 1. Remove scheduled task
$taskName = "UltraJarvisMain"
schtasks /Delete /TN $taskName /F 2>$null
if ($LASTEXITCODE -eq 0) { Write-Host "Scheduled task '$taskName' removed." }

# 2. Remove startup shortcut
$startup = [Environment]::GetFolderPath("Startup")
$linkPath = Join-Path $startup "UltraJarvis HUD.lnk"
if (Test-Path $linkPath) {
    Remove-Item $linkPath -Force
    Write-Host "Startup shortcut removed."
}

# 3. Clean up batch files
$projectRoot = (Get-Location).Path
$batch1 = Join-Path $projectRoot "scripts\run_jarvis_at_logon.bat"
$batch2 = Join-Path $projectRoot "packages\ui\start_hud.bat"
Remove-Item $batch1 -ErrorAction SilentlyContinue
Remove-Item $batch2 -ErrorAction SilentlyContinue

Write-Host "Uninstall complete."
