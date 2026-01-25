<#
UltraJarvis Status Checker
Checks the operational status of all system components.
#>

$ErrorActionPreference = "SilentlyContinue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "--- UltraJarvis System Status (IRON MAN MODE ON) ---" -ForegroundColor Cyan

# 1. Check Network Ports
Write-Host "[ Network Ports ]"
$backendPort = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -First 1
$uiPort = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | Select-Object -First 1

if ($backendPort -and $backendPort.State -eq 'Listen') { 
    Write-Host "  Backend (8000): ACTIVE (Listening)" -ForegroundColor Green 
} elseif ($backendPort) {
    Write-Host "  Backend (8000): ACTIVE ($($backendPort.State))" -ForegroundColor Green
} else { 
    Write-Host "  Backend (8000): OFFLINE" -ForegroundColor Red 
}

if ($uiPort -and $uiPort.State -eq 'Listen') { 
    Write-Host "  UI Server (5173): ACTIVE (Listening)" -ForegroundColor Green 
} elseif ($uiPort) {
    Write-Host "  UI Server (5173): ACTIVE ($($uiPort.State))" -ForegroundColor Green
} else { 
    Write-Host "  UI Server (5173): OFFLINE" -ForegroundColor Red 
}

# 2. Check API Health
Write-Host "`n[ API Health ]"
try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
    if ($health.ok) {
        Write-Host "  Status: OK" -ForegroundColor Green
        Write-Host "  Wake State: $($health.services.wake_state)"
        Write-Host "  LLM Loaded: $($health.services.llm)"
    } else {
        Write-Host "  Status: DEGRADED" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  Status: UNREACHABLE" -ForegroundColor Red
}

# 3. Check Processes
Write-Host "`n[ Running Processes ]"
$procs = Get-Process -Name python, electron, node -ErrorAction SilentlyContinue | Sort-Object Name

if ($procs) {
    foreach ($p in $procs) {
        $mem = [math]::round($p.WorkingSet / 1MB, 1)
        Write-Host ("  {0,-10} (ID: {1,6}) - {2,8} MB" -f $p.Name, $p.Id, $mem)
    }
} else {
    Write-Host "  No system processes found." -ForegroundColor Red
}

Write-Host "`n--- Status Check Complete ---"
