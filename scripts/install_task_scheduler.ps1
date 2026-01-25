<#
Install a scheduled task that runs server.py at user logon in the interactive session.
This avoids Session 0 problems and allows microphone & UI access.

Usage (from project root):
  powershell -ExecutionPolicy Bypass -File .\scripts\install_task_scheduler.ps1
#>

# find python executable (prioritize venv if present)
$projectRoot = (Get-Location).Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (Test-Path $venvPython) {
    $python = $venvPython
} else {
    $py = Get-Command python -ErrorAction SilentlyContinue
    if ($py) { $python = $py.Source } else { Write-Error "Python not found in PATH. Install or activate venv."; exit 1 }
}

# main script to run (using our consolidated server launcher)
$mainPy = Join-Path $projectRoot "packages\core\src\jarvis_core\server.py"
if (-not (Test-Path $mainPy)) {
    Write-Error "server.py not found at $mainPy."
    exit 1
}

# create a small wrapper batch in scripts to make shortcut creation easier
$wrapper = Join-Path $projectRoot "scripts\run_jarvis_at_logon.bat"
# Run uvicorn via python module
$wrapperContent = "@echo off`ncd /d `"" + $projectRoot + "\packages\core\src`"`n`"$python`" -m uvicorn jarvis_core.server:app --host 127.0.0.1 --port 8000`n"
Set-Content -Path $wrapper -Value $wrapperContent -Encoding ASCII

# create scheduled task
$taskName = "UltraJarvisMain"
schtasks /Create /SC ONLOGON /TN $taskName /TR "`"$wrapper`"" /F /RL LIMITED | Out-Null

Write-Host "Scheduled task '$taskName' created. It will run your server at user logon."
Write-Host "Wrapper batch: $wrapper"
Write-Host "If you want elevated privileges for the task (required for some IDE opens), re-run as Administrator and change /RL to HIGHEST."
