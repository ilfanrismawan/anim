#!/usr/bin/env bash
# Low-res motion tests; each shot encoded to its OWN mp4 (never concatenated).
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
cd "$(dirname "$0")"
for s in "$@"; do
  D=../renders/motion_tests/$s; mkdir -p "$D"
  "$B" -b "../scenes/shots/$s.blend" --python motion_test.py -- "$D" 25 3 16 > "$D/render.log" 2>&1
  ffmpeg -y -loglevel error -framerate 10 -i "$D/f%04d.png" -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -pix_fmt yuv420p -crf 23 "../renders/motion_tests/${s}_motion.mp4"
  echo "$s $(grep -h MOTION_DONE $D/render.log) $(ls ../renders/motion_tests/${s}_motion.mp4 2>/dev/null)"
done
