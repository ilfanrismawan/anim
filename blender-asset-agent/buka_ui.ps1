# Buka UI chat (gaya WhatsApp) untuk agen aset 3D:  .\buka_ui.ps1
param([int]$Port = 8765)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# server Ollama (model di D:\ollama-models)
try { Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/version" -TimeoutSec 3 | Out-Null }
catch {
    Write-Host "Menyalakan server Ollama di jendela baru..."
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$env:OLLAMA_MODELS='D:\ollama-models'; ollama serve"
    Start-Sleep -Seconds 5
}

Start-Process "http://127.0.0.1:$Port"
python ui/server.py --port $Port
