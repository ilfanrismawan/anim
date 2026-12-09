#!/usr/bin/env bash
# Render ulang shot tertentu di PC lalu encode ke postproduction/renders/SXX.mp4.
# Usage: bash scripts/render_revisi.sh S16 S17 S21   (samples via SAMPLES=16)
set -u
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
SAMPLES="${SAMPLES:-16}"
OUT=postproduction/renders
export PYTHONIOENCODING=utf-8
for S in "$@"; do
  read F0 F1 < <(python -c "import json;r=[s for s in json.load(open('postproduction/vo_alignment/shot_timing.json',encoding='utf-8'))['shots'] if s['shot']=='$S'][0];print(r['start_frame'],r['end_frame'])" | tr -d '\r')
  "$B" -b "scenes/shot_$S.blend" --python scripts/render_final.py -- "$S" "$SAMPLES" > "$OUT/blender_$S.log" 2>&1
  N=$(ls "$OUT/$S"/${S}_*.png 2>/dev/null | wc -l)
  if [ "$N" -eq $((F1 - F0 + 1)) ]; then
    ffmpeg -v error -y -framerate 60 -start_number "$F0" -i "$OUT/$S/${S}_%04d.png" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -r 60 "$OUT/$S.mp4" && echo "$(date +%T) $S OK $N" >> "$OUT/status_revisi.txt"
  else echo "$(date +%T) $S FAIL $N/$((F1 - F0 + 1))" >> "$OUT/status_revisi.txt"; fi
done
echo "$(date +%T) ALLDONE" >> "$OUT/status_revisi.txt"
