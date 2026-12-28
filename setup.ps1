<#
.SYNOPSIS
    Plug & Play setup script for D:\Anim on a new Windows PC/laptop.
.DESCRIPTION
    Checks required tools (Git, Blender 5.2+, FFmpeg, Python), installs Python CLI tools
    (vastai, faster-whisper), creates .env from .env.example if missing, and verifies
    Vast.ai API key & SSH key readiness.
#>

$ErrorActionPreference = "Continue"

Write-Host "=== Anim Repo - Plug & Play Setup ===" -ForegroundColor Cyan

function Test-Tool($name, $cmd) {
    $found = Get-Command $cmd -ErrorAction SilentlyContinue
    if ($found) {
        Write-Host "[OK] $name found: $($found.Source)" -ForegroundColor Green
        return $true
    } else {
        Write-Host "[MISSING] $name ($cmd) not found in PATH." -ForegroundColor Yellow
        return $false
    }
}

# 1. Check core binaries
$hasGit     = Test-Tool "Git" "git"
$hasBlender = Test-Tool "Blender" "blender"
$hasFfmpeg  = Test-Tool "FFmpeg" "ffmpeg"
$hasPython  = Test-Tool "Python" "python"

if ($hasBlender) {
    $blenderVer = (& blender --version 2>$null | Select-Object -First 1)
    Write-Host "     Version: $blenderVer" -ForegroundColor DarkGray
}

# 2. Install Python packages needed for Vast.ai & subtitle timing
if ($hasPython) {
    Write-Host "`nChecking Python packages (vastai, faster-whisper, google-genai, python-dotenv)..." -ForegroundColor Cyan
    $packages = @("vastai", "faster-whisper", "google-genai", "python-dotenv")
    foreach ($pkg in $packages) {
        $installed = & python -m pip show $pkg 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] Python package '$pkg' already installed." -ForegroundColor Green
        } else {
            Write-Host "[INSTALLING] $pkg ..." -ForegroundColor Yellow
            & python -m pip install --upgrade $pkg
        }
    }
} else {
    Write-Host "`n[SKIP] Python not found. Install Python 3.10+ first, then re-run setup.ps1." -ForegroundColor Red
}

# 3. Create .env from .env.example if missing
$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$envPath = Join-Path $rootDir ".env"
$envExamplePath = Join-Path $rootDir ".env.example"

if (-not (Test-Path $envPath)) {
    if (Test-Path $envExamplePath) {
        Copy-Item $envExamplePath $envPath
        Write-Host "`n[CREATED] .env from .env.example. Fill in GEMINI_API_KEY inside .env." -ForegroundColor Yellow
    }
} else {
    Write-Host "`n[OK] .env already exists." -ForegroundColor Green
}

# 4. Check Vast.ai API key & SSH key
Write-Host "`nChecking Vast.ai readiness..." -ForegroundColor Cyan
$vastKey = [Environment]::GetEnvironmentVariable("VAST_API_KEY", "User")
if (-not $vastKey) {
    $vastKey = $env:VAST_API_KEY
}

if ($vastKey) {
    Write-Host "[OK] VAST_API_KEY environment variable is set." -ForegroundColor Green
} else {
    Write-Host "[ACTION NEEDED] VAST_API_KEY is not set." -ForegroundColor Yellow
    Write-Host "  Run: setx VAST_API_KEY `"YOUR_VAST_API_KEY`"" -ForegroundColor DarkGray
}

$sshDir = Join-Path $env:USERPROFILE ".ssh"
$pubKeys = Get-ChildItem -Path $sshDir -Filter "*.pub" -ErrorAction SilentlyContinue
if ($pubKeys) {
    Write-Host "[OK] SSH public key found in $sshDir ($($pubKeys.Name -join ', '))." -ForegroundColor Green
} else {
    Write-Host "[ACTION NEEDED] No SSH key found in $sshDir." -ForegroundColor Yellow
    Write-Host "  Copy your backed-up .ssh folder here, or run: ssh-keygen -t ed25519" -ForegroundColor DarkGray
}

# 5. Library aset: pasang sambungan path lama ke Assets/ dan media (audio, gambar) kalau bungkusannya ada
if ($hasPython) {
    Write-Host "`nMenyiapkan library aset (Assets/)..." -ForegroundColor Cyan
    $lib = Join-Path $rootDir "tools\library\library.py"
    $zip = @((Join-Path $rootDir "media_library.zip"), (Join-Path $rootDir "hasil\exports\media_library.zip")) | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($zip) {
        & python $lib buka $zip
    } else {
        & python $lib pasang
        Write-Host "[INFO] media_library.zip tidak ditemukan. Audio dan sebagian gambar tidak ada di GitHub:" -ForegroundColor Yellow
        Write-Host "  salin media_library.zip dari PC lama ke folder ini, lalu jalankan setup.ps1 lagi." -ForegroundColor DarkGray
    }
}

Write-Host "`n=== Setup Check Complete ===" -ForegroundColor Cyan
Write-Host "If all [OK], Claude/AI agents can read AGENTS.md / CLAUDE.md and run Vast.ai renders directly."
