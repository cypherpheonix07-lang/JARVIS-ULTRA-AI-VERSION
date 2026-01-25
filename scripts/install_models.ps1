# UltraJarvis Model Installer for Windows
$ErrorActionPreference = "Stop"

$root = (Get-Location).Path
$modelsDir = Join-Path $root "models"
$asrDir = Join-Path $modelsDir "asr"
$llmDir = Join-Path $modelsDir "llm"

# Create directories
New-Item -ItemType Directory -Path $asrDir -Force | Out-Null
New-Item -ItemType Directory -Path $llmDir -Force | Out-Null

$models = @(
    @{
        Name = "Whisper Base (ASR)"
        Url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin"
        Path = Join-Path $asrDir "whisper-base.bin"
    },
    @{
        Name = "Llama-2-7B-Chat (LLM)"
        Url = "https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGML/resolve/main/llama-2-7b-chat.ggmlv3.q4_0.bin"
        Path = Join-Path $llmDir "ggml-model-q4.bin"
    }
)

Write-Host "--- UltraJarvis Model Installer (Windows) ---" -ForegroundColor Cyan

foreach ($model in $models) {
    if (Test-Path $model.Path) {
        Write-Host "Model '$($model.Name)' already exists at $($model.Path). Skipping." -ForegroundColor Gray
        continue
    }

    Write-Host "`nTarget: $($model.Name)"
    Write-Host "URL: $($model.Url)"
    
    $choice = Read-Host "Download this model? (y/n)"
    if ($choice -ne "y") {
        Write-Host "Skipped." -ForegroundColor Yellow
        continue
    }

    Write-Host "Downloading... (This may take several minutes)" -ForegroundColor Cyan
    Invoke-WebRequest -Uri $model.Url -OutFile $model.Path -UserAgent "Mozilla/5.0"
    Write-Host "Installed: $($model.Path)" -ForegroundColor Green
}

Write-Host "`nAll selected models processed. Systems ready for initiation." -ForegroundColor Green
