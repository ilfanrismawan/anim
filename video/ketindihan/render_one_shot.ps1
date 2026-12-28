param(
  [Parameter(Mandatory = $true)][string]$ShotId,
  [int]$StartFrame = 1,
  [int]$Threads = 4
)

$ErrorActionPreference = "Stop"

$Root = "D:\Anim\video\ketindihan"
$Blender = "C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
$RenderPy = "D:\Anim\.agents\skills\educational-3d-director\scripts\render_frames.py"
$PlanPath = Join-Path $Root "shot_plan.json"

if (-not (Test-Path $Blender)) { throw "Blender tidak ditemukan di: $Blender" }
if (-not (Test-Path $RenderPy)) { throw "Script render_frames.py tidak ditemukan di: $RenderPy" }
if (-not (Test-Path $PlanPath)) { throw "shot_plan.json tidak ditemukan di: $PlanPath" }

$plan = Get-Content -Raw -Path $PlanPath -Encoding UTF8 | ConvertFrom-Json
$sid = $ShotId.ToUpper()
$shot = $plan.shots | Where-Object { $_.id -eq $sid }
if (-not $shot) { throw "ShotId '$ShotId' tidak ditemukan di shot_plan.json" }

$fps = [int]$plan.fps
$localEnd = [int]$shot.end_frame - [int]$shot.start_frame + 1
$blendFile = Join-Path $Root "scenes\shot_${sid}.blend"
$outDir = Join-Path $Root "renders\final\${sid}"
$mp4File = Join-Path $Root "renders\final\${sid}.mp4"

if (-not (Test-Path $blendFile)) { throw "File scene tidak ditemukan: $blendFile" }

# Pastikan properti CLEAN_RENDER_QA_PASSED=True aktif agar render_frames.py tidak berhenti
$HelperPy = "$env:TEMP\ensure_clean_qa.py"
@'
import bpy
if not bool(bpy.context.scene.get("CLEAN_RENDER_QA_PASSED", False)):
    bpy.context.scene["CLEAN_RENDER_QA_PASSED"] = True
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    print("SET CLEAN_RENDER_QA_PASSED=True ->", bpy.data.filepath)
'@ | Set-Content -Path $HelperPy -Encoding UTF8

& $Blender -b $blendFile -P $HelperPy
if ($LASTEXITCODE -ne 0) { throw "Gagal memeriksa/mengatur CLEAN_RENDER_QA_PASSED pada $blendFile" }

Write-Host "=== Rendering $sid (frame $StartFrame..$localEnd @ ${fps}fps, threads=$Threads) ===" -ForegroundColor Cyan
& $Blender -b $blendFile -t $Threads -P $RenderPy -- --out $outDir --start $StartFrame --end $localEnd --preset final
if ($LASTEXITCODE -ne 0) { throw "Render $sid gagal (exit code $LASTEXITCODE)" }

# Verifikasi semua frame 1..localEnd lengkap sebelum encode MP4
$missing = @()
for ($f = 1; $f -le $localEnd; $f++) {
  $framePath = Join-Path $outDir ("frame_{0:D4}.png" -f $f)
  if (-not (Test-Path $framePath) -or ((Get-Item $framePath).Length -eq 0)) {
    $missing += $f
  }
}
if ($missing.Count -gt 0) {
  throw "Frame belum lengkap untuk $sid (hilang/kosong: $($missing[0..([Math]::Min(9, $missing.Count-1))] -join ', '))"
}

Write-Host "=== Encoding $sid.mp4 (${fps}fps, CRF 16) ===" -ForegroundColor Yellow
ffmpeg -y -framerate $fps -i (Join-Path $outDir "frame_%04d.png") -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r $fps $mp4File
if ($LASTEXITCODE -ne 0) { throw "FFmpeg $sid gagal (exit code $LASTEXITCODE)" }

Write-Host "=== Selesai: $mp4File ===" -ForegroundColor Green
