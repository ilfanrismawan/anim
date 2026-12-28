#!/usr/bin/env bash
# Sequential overnight render queue for holder-motor shots.
# Reads shot numbers (one per line, e.g. "14") from render_queue.txt; renders each shot's
# shot_NN_full_60fps_1080.blend with Eevee, encodes S{NN}_holder_motor_full_1080x1920_60fps.mp4,
# and appends the result to render_queue_done.txt. Exits after 4 h with nothing new queued.
cd "$(dirname "$0")"
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
touch render_queue.txt render_queue_done.txt
idle=0
# wait for a render that is already running (e.g. SHOT_13 started manually)
while tasklist 2>/dev/null | grep -qi "blender.exe" && [ -n "$WAIT_FIRST" ]; do sleep 30; done
while [ $idle -lt 480 ]; do
  next=""
  while read -r n; do
    [ -z "$n" ] && continue
    grep -q "^$n " render_queue_done.txt || { next=$n; break; }
  done < render_queue.txt
  if [ -z "$next" ]; then idle=$((idle+1)); sleep 30; continue; fi
  idle=0
  d="shot_$next"; blend="$d/shot_${next}_full_60fps_1080.blend"
  mkdir -p "$d/full_frames"; rm -f "$d"/full_frames/*.png
  echo "[$(date +%T)] render $next" >> render_queue.log
  "$B" -b "$blend" -a > "$d/full_render_log.txt" 2>&1
  first=$(ls "$d/full_frames" | head -1 | sed -E 's/^S[0-9]+_([0-9]+)\.png$/\1/')
  ffmpeg -y -v error -framerate 60 -start_number "$first" -i "$d/full_frames/S${next}_%04d.png" \
    -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart \
    "$d/S${next}_holder_motor_full_1080x1920_60fps.mp4"
  rc=$?
  n_frames=$(ls "$d/full_frames" | wc -l)
  echo "$next frames=$n_frames ffmpeg=$rc $(date +%T)" >> render_queue_done.txt
done
echo "[$(date +%T)] queue idle, exit" >> render_queue.log
