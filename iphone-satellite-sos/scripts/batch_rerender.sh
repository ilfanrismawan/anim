#!/usr/bin/env bash
# Re-render a list of shots end to end: back up old frames, render (Eevee 60 fps), QA (fails hard), encode, CapCut gate.
# usage: scripts/batch_rerender.sh BACKUP_DIR SHOT_01 SHOT_07 ...
# A failing QA stops that shot (its old MP4 stays in place) and the batch continues with the next one.
cd "$(dirname "$0")/.."
B=$(sed 's/BLENDER=//' scripts/blender_path.txt)
W=$(pwd -W)
BK="$1"; shift
G="C:/Users/user/.claude/skills/educational-3d-director/scripts/capcut_shot_gate.py"
for SHOT in "$@"; do
  n=${SHOT#SHOT_}
  frames=$(python -c "import json;s=[x for x in json.load(open('shot_plan.json',encoding='utf-8'))['shots'] if x['id']=='$SHOT'][0];print(s['end_frame']-s['start_frame']+1)")
  echo "=== $SHOT ($frames frames) $(date +%H:%M:%S)"
  mkdir -p "$BK/$SHOT"
  [ -d "renders/frames/$SHOT" ] && mv renders/frames/$SHOT/*.png "$BK/$SHOT/" 2>/dev/null
  [ -f "renders/shots/$SHOT.mp4" ] && cp "renders/shots/$SHOT.mp4" "$BK/$SHOT/${SHOT}_before.mp4"
  "$B" -b "scenes/shot_$n.blend" --python scripts/render_shot.py -- "$W/renders/frames/$SHOT" pct=100 samples=32 pool=512 > "renders/frames/shot_${n}_render.log" 2>&1
  echo "render exit $? frames=$(ls renders/frames/$SHOT | wc -l)"
  if ! python scripts/qa_shot.py "renders/frames/$SHOT" "$frames" > "renders/frames/${SHOT}_qa.log" 2>&1; then
    echo "QA FAILED for $SHOT:"; grep -E "QA (FAIL|WARN)" "renders/frames/${SHOT}_qa.log"; continue
  fi
  grep -E "QA (WARN|RESULT)" "renders/frames/${SHOT}_qa.log"
  ffmpeg -y -loglevel error -framerate 60 -start_number 1 -i "renders/frames/$SHOT/%04d.png" -frames:v "$frames" \
    -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r 60 -movflags +faststart -an "renders/shots/$SHOT.mp4"
  ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames,duration -of csv=p=0 "renders/shots/$SHOT.mp4"
  python "$G" --plan shot_plan.json --status-file postproduction/capcut_status.json --shot "$SHOT" --action clip-ready --clip "renders/shots/$SHOT.mp4" | grep '"status"'
done
echo "=== BATCH DONE $(date +%H:%M:%S)"
