#!/usr/bin/env bash
# Runs ON the Vast.ai instance: renders every shot in scenes/, one MP4 per shot, N Blender processes in parallel.
# Usage: bash scripts/vast_render_all.sh [parallel=3] [samples=32] [SHOT ...]
# Resumable: shots with a finished MP4 are skipped, frames already rendered are skipped.
set -u
cd "$(dirname "$0")/.." || exit 1
PAR="${1:-3}"; SAMPLES="${2:-32}"; shift $(( $# > 2 ? 2 : $# ))
FR="${FRAMEDIR:-/tmp/frames}"; OUT=renders/final; mkdir -p "$OUT" "$FR" renders/logs
BLENDER="${BLENDER:-blender}"
export FR OUT SAMPLES BLENDER PYTHON="${PYTHON:-python3}"

one() {
  S=$1; MP4="$OUT/$S.mp4"
  [ -s "$MP4" ] && { echo "$S skip"; return 0; }
  read -r F0 N < <("${PYTHON:-python3}" -c "
import json;r=[s for s in json.load(open('postproduction/capcut_handoff/shot_timing.json',encoding='utf-8'))['shots'] if s['shot']=='$S'][0]
print(r['start_frame'],r['end_frame']-r['start_frame']+1)" | tr -d '\r')
  for try in 1 2 3; do
    "$BLENDER" -b "scenes/shot_$S.blend" --python-exit-code 1 --python scripts/vast_worker.py -- "$S" "$FR" "$SAMPLES" > "renders/logs/$S.log" 2>&1 && break
    echo "$S try $try failed"; sleep 3
  done
  GOT=$(ls "$FR/$S"/${S}_*.png 2>/dev/null | wc -l)
  [ "$GOT" -eq "$N" ] || { echo "$S FAILED ($GOT/$N frames), see renders/logs/$S.log"; return 1; }
  ffmpeg -y -v error -framerate 60 -start_number "$F0" -i "$FR/$S/${S}_%04d.png" -c:v libx264 -preset slow -crf 14 \
    -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 60 "$OUT/tmp_$S.mp4" \
    && mv "$OUT/tmp_$S.mp4" "$MP4" && rm -rf "${FR:?}/$S" && echo "$S ok ($N frames)"
}
export -f one
if [ $# -gt 0 ]; then LIST="$*"; else
  # longest shots first, so the parallel workers finish together
  LIST=$("${PYTHON:-python3}" -c "
import json;s=json.load(open('postproduction/capcut_handoff/shot_timing.json',encoding='utf-8'))['shots']
print(' '.join(x['shot'] for x in sorted(s,key=lambda x:x['start_frame']-x['end_frame'])))" | tr -d '\r'); fi
printf '%s\n' $LIST | xargs -P "$PAR" -I{} bash -c 'one {}'
echo "=== $(ls "$OUT"/S*.mp4 2>/dev/null | wc -l) shot MP4s in $OUT ==="
