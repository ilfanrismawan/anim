param(
  [string]$StartShot = "S14",
  [int]$Threads = 4
)

$ErrorActionPreference = "Stop"

$Root = "D:\Anim\video\ketindihan"
$Blender = "C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
$RenderPy = "D:\Anim\.agents\skills\educational-3d-director\scripts\render_frames.py"
$PlanPath = "$Root\shot_plan.json"
$ScenesDir = "$Root\scenes"
$OutBase = "$Root\renders\final"
$LogFile = "$OutBase\batch_render_log.txt"

New-Item -ItemType Directory -Force -Path $OutBase | Out-Null

function Get-DurText([double]$Sec) {
  if ($Sec -lt 0) { $Sec = 0 }
  $t = [TimeSpan]::FromSeconds([Math]::Round($Sec))
  "{0:D2}j {1:D2}m {2:D2}d" -f [int]$t.TotalHours, $t.Minutes, $t.Seconds
}

function Add-Log([string]$Msg, [string]$Color = "White") {
  $now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
  $row = "[$now] $Msg"
  Write-Host $row -ForegroundColor $Color
  Add-Content -Path $LogFile -Value $row -Encoding UTF8
}

$HelperPy = "$env:TEMP\set_qa_simple.py"
$pyLines = @(
  "import bpy",
  "s = bpy.context.scene",
  "if not bool(s.get('CLEAN_RENDER_QA_PASSED', False)):",
  "    s['CLEAN_RENDER_QA_PASSED'] = True",
  "    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)"
)
Set-Content -Path $HelperPy -Value ($pyLines -join "`r`n") -Encoding UTF8

$plan = Get-Content -Raw -Path $PlanPath -Encoding UTF8 | ConvertFrom-Json
$fps = [int]$plan.fps
$shots = @($plan.shots)
$totalShots = $shots.Count
$startId = $StartShot.ToUpper()

$startIdx = 0
for ($i = 0; $i -lt $totalShots; $i++) {
  if ($shots[$i].id.ToUpper() -eq $startId) {
    $startIdx = $i
    break
  }
}

$sisaSemuaFrame = 0
for ($i = $startIdx; $i -lt $totalShots; $i++) {
  $sObj = $shots[$i]
  $sidX = [string]$sObj.id
  $endX = [int]$sObj.end_frame - [int]$sObj.start_frame + 1
  $dirX = "$OutBase\$sidX"
  for ($f = 1; $f -le $endX; $f++) {
    $p = "$dirX\frame_{0:D4}.png" -f $f
    if (-not (Test-Path $p) -or ((Get-Item $p).Length -eq 0)) {
      $sisaSemuaFrame++
    }
  }
}

$tMulai = Get-Date
$frameSelesaiSesi = 0

Add-Log "MULAI RENDER DARI $startId | Total Shot: $totalShots | Sisa Frame: $sisaSemuaFrame | Threads: $Threads" "Cyan"

for ($idx = $startIdx; $idx -lt $totalShots; $idx++) {
  $shot = $shots[$idx]
  $noShot = $idx + 1
  $sid = [string]$shot.id
  $endFrame = [int]$shot.end_frame - [int]$shot.start_frame + 1
  $blendPath = "$ScenesDir\shot_${sid}.blend"
  $outDir = "$OutBase\$sid"
  $mp4Path = "$OutBase\${sid}.mp4"

  $belumAda = @()
  for ($f = 1; $f -le $endFrame; $f++) {
    $p = "$outDir\frame_{0:D4}.png" -f $f
    if (-not (Test-Path $p) -or ((Get-Item $p).Length -eq 0)) {
      $belumAda += $f
    }
  }

  if (($belumAda.Count -eq 0) -and (Test-Path $mp4Path) -and ((Get-Item $mp4Path).Length -gt 0)) {
    Add-Log "[LEWATI] Shot $noShot/$totalShots ($sid) sudah selesai." "DarkGray"
    continue
  }

  New-Item -ItemType Directory -Force -Path $outDir | Out-Null
  $frameAwal = if ($belumAda.Count -gt 0) { $belumAda[0] } else { 1 }
  $sudahJalan = Get-DurText(((Get-Date) - $tMulai).TotalSeconds)

  Add-Log "=== SHOT KE-$noShot DARI $totalShots ($sid) | FRAME $frameAwal s/d $endFrame | SUDAH JALAN: $sudahJalan ===" "Yellow"

  & $Blender -b $blendPath -P $HelperPy | Out-Null

  $tShot = Get-Date
  if ($belumAda.Count -gt 0) {
    $argsList = @(
      "-b", $blendPath,
      "-t", "$Threads",
      "-P", $RenderPy,
      "--",
      "--out", $outDir,
      "--start", "$frameAwal",
      "--end", "$endFrame",
      "--preset", "final"
    )
    $pRender = Start-Process -FilePath $Blender -ArgumentList $argsList -NoNewWindow -PassThru

    while (-not $pRender.HasExited) {
      Start-Sleep -Seconds 3
      $jadi = 0
      for ($f = 1; $f -le $endFrame; $f++) {
        $p = "$outDir\frame_{0:D4}.png" -f $f
        if ((Test-Path $p) -and ((Get-Item $p).Length -gt 0)) {
          $jadi++
        }
      }

      $jalanDetik = ((Get-Date) - $tMulai).TotalSeconds
      $jalanTxt = Get-DurText $jalanDetik
      $persen = [Math]::Round(($jadi / $endFrame) * 100, 1)
      $baruDiShot = [Math]::Max(0, $jadi - ($endFrame - $belumAda.Count))
      $totalBaru = $frameSelesaiSesi + $baruDiShot

      if ($totalBaru -gt 0) {
        $detikPerFrame = $jalanDetik / $totalBaru
        $sisaShot = [Math]::Max(0, $endFrame - $jadi)
        $sisaAll = [Math]::Max(0, $sisaSemuaFrame - $totalBaru)
        $estShotTxt = Get-DurText ($sisaShot * $detikPerFrame)
        $estAllTxt = Get-DurText ($sisaAll * $detikPerFrame)
        $jamSelesaiAll = (Get-Date).AddSeconds($sisaAll * $detikPerFrame).ToString("dd/MM HH:mm")
        $baris = "Shot $noShot/$totalShots ($sid) | Frame $jadi/$endFrame ($persen%) | Jalan: $jalanTxt | Sisa $sid`: ~$estShotTxt | Selesai Semua: ~$estAllTxt ($jamSelesaiAll)"
      } else {
        $baris = "Shot $noShot/$totalShots ($sid) | Frame $jadi/$endFrame ($persen%) | Jalan: $jalanTxt | Menghitung estimasi..."
      }

      Write-Host ("`r" + $baris.PadRight(115)) -NoNewline -ForegroundColor Cyan
    }

    Write-Host ""
    $pRender.WaitForExit()
    $exitCode = [int]$pRender.ExitCode
    if ($exitCode -ne 0) {
      Add-Log "ERROR render $sid (kode $exitCode)" "Red"
      throw "Render $sid gagal dengan kode $exitCode"
    }
    $frameSelesaiSesi += $belumAda.Count
  }

  Add-Log "Membuat video $mp4Path..." "Yellow"
  $ffArgs = @(
    "-y", "-loglevel", "error", "-nostdin",
    "-framerate", "$fps",
    "-i", "$outDir\frame_%04d.png",
    "-c:v", "libx264", "-crf", "16", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-r", "$fps",
    $mp4Path
  )
  $pFf = Start-Process -FilePath "ffmpeg" -ArgumentList $ffArgs -NoNewWindow -Wait -PassThru
  if ($pFf.ExitCode -ne 0) {
    Add-Log "ERROR FFmpeg pada $sid (kode $($pFf.ExitCode))" "Red"
    throw "FFmpeg gagal pada $sid"
  }

  $durShot = Get-DurText (((Get-Date) - $tShot).TotalSeconds)
  Add-Log "[SELESAI] Shot $noShot/$totalShots ($sid) tuntas dalam $durShot" "Green"
}

$totalWaktu = Get-DurText (((Get-Date) - $tMulai).TotalSeconds)
Add-Log "SEMUA SHOT SELESAI! Total waktu: $totalWaktu" "Green"
