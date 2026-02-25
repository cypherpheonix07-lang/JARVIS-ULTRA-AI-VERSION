# Quick Enable Full AI - PowerShell Script
# Run this to quickly set your API key

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   JARVIS AI - Enable Full AI Mode" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Current Mode: " -NoNewline
Write-Host "DEMO" -ForegroundColor Yellow -NoNewline
Write-Host " (Limited Responses)"
Write-Host "Target Mode:  " -NoNewline
Write-Host "FULL AI" -ForegroundColor Green -NoNewline
Write-Host " (GPT-3.5 Turbo)"
Write-Host ""

# Ask if user has API key
$hasKey = Read-Host "Do you have an OpenAI API key? (Y/N)"

if ($hasKey -ne 'Y' -and $hasKey -ne 'y') {
    Write-Host ""
    Write-Host "Opening OpenAI API keys page..." -ForegroundColor Cyan
    Start-Process "https://platform.openai.com/api-keys"
    Write-Host ""
    Write-Host "Steps to get your API key:" -ForegroundColor Cyan
    Write-Host "1. Sign up or log in"
    Write-Host "2. Click 'Create new secret key'"
    Write-Host "3. Copy the key (starts with sk-)"
    Write-Host ""
    Write-Host "Run this script again after you have your key!"
    pause
    exit
}

# Get API key from user
Write-Host ""
Write-Host "Enter your OpenAI API key (starts with sk-):" -ForegroundColor Cyan
$apiKey = Read-Host -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($apiKey)
$apiKeyText = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

# Validate
if ($apiKeyText -eq "" -or -not $apiKeyText.StartsWith("sk-")) {
    Write-Host ""
    Write-Host "✗ Invalid API key format. Key should start with 'sk-'" -ForegroundColor Red
    pause
    exit
}

Write-Host ""
Write-Host "✓ Key format looks correct" -ForegroundColor Green
Write-Host ""

# Backup existing config
$configPath = "config.py"
if (Test-Path $configPath) {
    Copy-Item $configPath "$configPath.backup" -Force
    Write-Host "✓ Backed up existing config" -ForegroundColor Green
}

# Write new config
@"
import os
apikey = "$apiKeyText"
"@ | Set-Content -Path $configPath

Write-Host "✓ Updated config.py with your API key" -ForegroundColor Green
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "   SETUP COMPLETE!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Full AI Mode is now enabled!" -ForegroundColor Green
Write-Host ""
Write-Host "Next: Launch JARVIS with .\run_jarvis.bat" -ForegroundColor Cyan
Write-Host ""

$launch = Read-Host "Launch JARVIS now? (Y/N)"
if ($launch -eq 'Y' -or $launch -eq 'y') {
    Write-Host ""
    Write-Host "Launching JARVIS..." -ForegroundColor Cyan
    & ".\run_jarvis.bat"
}
