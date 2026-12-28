# Coba agen dengan model lokal (Ollama). Pemakaian:
#   .\coba_agen.ps1 -Prompt "a ceramic coffee mug with a handle" -Name mug
# Opsi: -Iters 3  -NoCritic (lewati critic VLM)  -NoArt (lewati art director / rancangan desain)
param(
    [Parameter(Mandatory = $true)][string]$Prompt,
    [Parameter(Mandatory = $true)][string]$Name,
    [int]$Iters = 3,
    [string]$Coder = "am3d-coder-8k",
    [string]$Critic = "am3d-critic-8k",
    [switch]$NoCritic,
    [switch]$NoArt
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# 1) pastikan server Ollama hidup (model disimpan di D:\ollama-models)
try { Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/version" -TimeoutSec 3 | Out-Null }
catch {
    Write-Host "Server Ollama belum jalan. Menyalakan di jendela baru..."
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$env:OLLAMA_MODELS='D:\ollama-models'; ollama serve"
    Start-Sleep -Seconds 6
}

# 2) jalankan agen
$agentArgs = @("agent/agent.py", "--prompt", $Prompt, "--name", $Name, "--iters", $Iters,
               "--coder-url", "http://127.0.0.1:11434/v1", "--coder-model", $Coder, "--res", "384", "--samples", "16")
if (-not $NoArt) { $agentArgs += @("--art-director") }
if (-not $NoCritic) { $agentArgs += @("--critic-url", "http://127.0.0.1:11434/v1", "--critic-model", $Critic) }
python @agentArgs

# 3) buka hasil terbaik
$sheet = Join-Path $PSScriptRoot "runs\$Name\best\review_sheet.png"
if (Test-Path $sheet) { Start-Process $sheet }
Write-Host "Aset: runs\$Name\best\asset.blend   Kode: runs\$Name\best\asset.py"
