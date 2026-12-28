$ErrorActionPreference = "Stop"

# Auto-detect blender.exe
$blender = Get-ChildItem "C:\Program Files\Blender Foundation\Blender*\blender.exe" |
    Sort-Object FullName -Descending |
    Select-Object -First 1 -ExpandProperty FullName

if (-not $blender) {
    throw "blender.exe tidak ditemukan di C:\Program Files\Blender Foundation\"
}

$scriptPath = "D:\Anim\video\hypnic-jerk\scripts\build_characters_library.py"
Write-Host "Running Blender: $blender" -ForegroundColor Cyan
& $blender --background --python $scriptPath

$qaImg = "D:\Anim\video\hypnic-jerk\qa\character_lineup.png"
if (Test-Path $qaImg) {
    Write-Host "SUKSES! QA Lineup siap dicek: $qaImg" -ForegroundColor Green
} else {
    throw "Render QA gagal dibuat di $qaImg"
}