# World Breaking News - one-time setup for Windows (PowerShell)
# Run in the project folder:  powershell -ExecutionPolicy Bypass -File .\setup.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# 1. Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Python is missing. Installing Python 3.12..." -ForegroundColor Yellow
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    Write-Host "Python is installed. Close this window, open a NEW PowerShell window, and run this script again." -ForegroundColor Cyan
    exit
}
python --version

# 2. Python packages
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium

# 3. Voice model (about 340 MB)
New-Item -ItemType Directory -Force -Path models | Out-Null
$base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
if (-not (Test-Path "models\kokoro-v1.0.onnx")) {
    Write-Host "Downloading the voice model (310 MB)..." -ForegroundColor Yellow
    curl.exe -L -o "models\kokoro-v1.0.onnx" "$base/kokoro-v1.0.onnx"
}
if (-not (Test-Path "models\voices-v1.0.bin")) {
    curl.exe -L -o "models\voices-v1.0.bin" "$base/voices-v1.0.bin"
}

# 4. ffmpeg (makes the MP3)
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "Installing ffmpeg..." -ForegroundColor Yellow
    winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
    Write-Host "ffmpeg is installed. Open a NEW PowerShell window before you use it." -ForegroundColor Cyan
}

Write-Host "Setup done!" -ForegroundColor Green
