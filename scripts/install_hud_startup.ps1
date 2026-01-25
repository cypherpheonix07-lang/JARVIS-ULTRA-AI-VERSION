<#
Creates a shortcut in the user's Startup folder pointing to packages\ui\start_hud.bat
Run: powershell -ExecutionPolicy Bypass -File .\scripts\install_hud_startup.ps1
#>

$projectRoot = (Get-Location).Path
$batch = Join-Path $projectRoot "packages\ui\start_hud.bat"

# Create the start_hud.bat if it doesn't exist
$batchContent = "@echo off`ncd /d `"" + $projectRoot + "\packages\ui`"`necho Starting HUD...`npnpm run dev || npm run dev`n"
Set-Content -Path $batch -Value $batchContent -Encoding ASCII

$WshShell = New-Object -ComObject WScript.Shell
$startup = [Environment]::GetFolderPath("Startup")
$linkPath = Join-Path $startup "UltraJarvis HUD.lnk"

$shortcut = $WshShell.CreateShortcut($linkPath)
$shortcut.TargetPath = "cmd.exe"
$shortcut.Arguments = "/c `"$batch`""
$shortcut.WorkingDirectory = Split-Path $batch
$shortcut.WindowStyle = 7 # Minimized
$shortcut.IconLocation = "shell32.dll,243" # Glass icon
$shortcut.Save()

Write-Host "Shortcut created: $linkPath"
