# Start backend (if any), then start main.py and UI (dev or packaged)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$root = (Get-Location).Path
Write-Host "Project Root: $root"

# Activate venv
$venv = Join-Path $root '.venv\Scripts\Activate.ps1'
if (Test-Path $venv) { 
    Write-Host "Activating venv..."
    . $venv 
} else { 
    Write-Warning '.venv not found; ensure python env is active' 
}

# Ensure PYTHONPATH
$env:PYTHONPATH = Join-Path $root 'packages\core\src'

# Start backend (uvicorn) in a separate window
Write-Host "Starting backend (uvicorn) in a new window..."
Start-Process -FilePath "$root\.venv\Scripts\python.exe" -ArgumentList "-m uvicorn jarvis_core.server:app --host 127.0.0.1 --port 8000" -WorkingDirectory (Join-Path $root 'packages\core\src') -WindowStyle Minimized

Start-Sleep -Seconds 2

# Start main.py in a separate window
Write-Host "Starting Jarvis core (main.py) in a new window..."
Start-Process -FilePath "$root\.venv\Scripts\python.exe" -ArgumentList "packages\core\main.py" -WindowStyle Normal

# Start UI dev if no packaged exe
$exe = Get-ChildItem -Path (Join-Path $root 'packages\ui\dist') -Filter *.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($exe) { 
    Write-Host "Launching packaged UI: $($exe.FullName)"
    Start-Process -FilePath $exe.FullName 
} else { 
    Write-Host "Launching dev UI (vite + electron) in a new window..."
    $uiPath = Join-Path $root "packages\ui"
    Start-Process -FilePath "cmd" -ArgumentList "/c pnpm run dev" -WorkingDirectory $uiPath
}

Write-Host "`nCinematic systems online. Use check_status.ps1 for health."
