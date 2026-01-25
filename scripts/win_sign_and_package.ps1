param(
  [string]$exePath = "$(Get-Location)\packages\ui\dist\win-unpacked\UltraJarvis.exe",
  [string]$timestamp = "http://timestamp.digicert.com",
  [string]$certSubject = "CN=Your Company"
)

# This script requires signtool.exe to be in the PATH (usually from Windows SDK)
# and a valid certificate to be present in the Windows Certificate Store.

if (-not (Test-Path $exePath)) { 
    Write-Error "Executable not found: $exePath. Please run 'pnpm run build' first."
    exit 1 
}

Write-Host "--- Jarvis Windows Binary Signer ---"
Write-Host "Signing $exePath with certificate subject '$certSubject'..."

# Attempt to sign
& signtool sign /n $certSubject /t $timestamp $exePath

if ($LASTEXITCODE -ne 0) {
    Write-Error "Signing failed. Ensure the certificate is installed and signtool is in your PATH."
    exit 1
}

Write-Host "SUCCESS: Binary signed."
Write-Host "You can now proceed to package the installer using electron-builder."

# Example trigger for final NSIS build
# cd packages/ui; pnpm exec electron-builder --win nsis --prepackaged dist/win-unpacked
