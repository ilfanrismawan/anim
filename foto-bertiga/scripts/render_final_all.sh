#!/usr/bin/env bash
# Final render of all shots S01-S25 + per-shot H.264 (CRF 12) + concat preview with the VO.
# Resumable: rerun to continue (finished shots with an .mp4 are skipped, frames already on disk are skipped).
# Usage: bash scripts/render_final_all.sh [samples]     (log: postproduction/renders/render_log.txt)
set -u
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
FF="/c/Users/user/scoop/shims/ffmpeg.exe"
SAMPLES="${1:-16}"
OUT=postproduction/renders
LOG=$OUT/render_log.txt
mkdir -p "$OUT"
export PYTHONIOENCODING=utf-8
log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG"; }
log "=== BATCH START samples=$SAMPLES ==="
FAILED=""
for i in $(seq -w 1 25); do
  S="S$i"
  if [ -f "$OUT/$S.mp4" ]; then log "$S skip (mp4 exists)"; continue; fi
  read F0 F1 < <(python -c "import json;r=[s for s in json.load(open('postproduction/vo_alignment/shot_timing.json',encoding='utf-8'))['shots'] if s['shot']=='$S'][0];print(r['start_frame'],r['end_frame'])")
  for attempt in 1 2; do
    "$B" -b "scenes/shot_$S.blend" --python scripts/render_final.py -- "$S" "$SAMPLES" > "$OUT/blender_$S.log" 2>&1
    N=$(ls "$OUT/$S"/${S}_*.png 2>/dev/null | wc -l)
    [ "$N" -eq $((F1 - F0 + 1)) ] && break
    log "$S attempt $attempt incomplete ($N/$((F1 - F0 + 1)) frames), retrying"
  done
  if [ "$N" -ne $((F1 - F0 + 1)) ]; then log "$S FAILED ($N frames)"; FAILED="$FAILED $S"; continue; fi
  "$FF" -v error -y -framerate 60 -start_number "$F0" -i "$OUT/$S/${S}_%04d.png" \
    -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -r 60 "$OUT/$S.mp4" >> "$LOG" 2>&1 \
    && log "$S encoded $OUT/$S.mp4" || { log "$S ENCODE FAILED"; FAILED="$FAILED $S"; }
done
if [ -z "$FAILED" ]; then
  : > "$OUT/concat.txt"
  for i in $(seq -w 1 25); do echo "file 'S$i.mp4'" >> "$OUT/concat.txt"; done
  "$FF" -v error -y -f concat -safe 0 -i "$OUT/concat.txt" -i "voice over foto-bertiga.mp3" \
    -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 60 -c:a aac -b:a 192k \
    "$OUT/preview_foto-bertiga_vo.mp4" >> "$LOG" 2>&1 \
    && log "PREVIEW $OUT/preview_foto-bertiga_vo.mp4 duration $("$FF" -i "$OUT/preview_foto-bertiga_vo.mp4" 2>&1 | grep Duration)" \
    || log "PREVIEW FAILED"
  log "=== BATCH DONE ==="
else
  log "=== BATCH END with failures:$FAILED (rerun the script to retry) ==="
fi
