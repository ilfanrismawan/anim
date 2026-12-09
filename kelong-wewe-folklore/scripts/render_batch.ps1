# Batch final render (owner request 2026-11-28 "lanjut render batch"): each shot is still rendered and encoded
# SEPARATELY (one PNG sequence + one MP4 per shot, never concatenated). Resumable: re-run to continue.
# Per shot: Blender Eevee 1080x1920 60 fps -> qa_frames.py -> ffmpeg MP4 -> ffprobe -> clips/ -> gate clip-ready.
param([string[]]$Shots = @("S02","S03","S04","S05","S06","S07","S08","S09","S10","S11","S12","S13","S14","S15","S16","S17","S18","S19","S20"))
$B = "C:\Users\user\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
$S = "C:\Users\user\.claude\skills\educational-3d-director\scripts"
$log = "renders/final/batch_log.txt"
New-Item -ItemType Directory -Force renders/final, postproduction/capcut_handoff/clips | Out-Null
$plan = Get-Content postproduction/shot_plan_60fps.json -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($sid in $Shots) {
    $shot = $plan.shots | Where-Object { $_.id -eq $sid }
    $n = $shot.end_frame - $shot.start_frame + 1
    $mp4 = "renders/final/$sid.mp4"
    if (Test-Path $mp4) { Add-Content $log "$(Get-Date -Format s) $sid SKIP (mp4 exists)"; continue }
    Add-Content $log "$(Get-Date -Format s) $sid START $n frames"
    & $B -b "scenes/shot_$sid.blend" -P scripts/render_final.py 2>&1 | Select-String -Pattern "Error|Traceback|FINAL_DONE" | ForEach-Object { Add-Content $log "  $_" }
    $qa = python scripts/qa_frames.py $sid $n
    Add-Content $log "  $qa"
    if ($qa -notlike "QA_OK*") { Add-Content $log "$(Get-Date -Format s) $sid STOP: QA failed"; continue }
    ffmpeg -y -loglevel error -framerate 60 -start_number 1 -i "renders/final/$sid/f%04d.png" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r 60 $mp4
    $probe = ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 $mp4
    Add-Content $log "  ffprobe $probe"
    Copy-Item $mp4 "postproduction/capcut_handoff/clips/$sid.mp4" -Force
    python $S\capcut_shot_gate.py --plan postproduction/shot_plan_60fps.json --status-file postproduction/capcut_handoff/shot_gate_status.json --shot $sid --action clip-ready --clip "postproduction/capcut_handoff/clips/$sid.mp4" 2>&1 | Out-Null
    Add-Content $log "$(Get-Date -Format s) $sid DONE"
}
Add-Content $log "$(Get-Date -Format s) BATCH FINISHED"
"BATCH FINISHED"
