#!/bin/sh
# Render + encode low-res motion tests for moving shots (one MP4 per shot; never concatenated).
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
cd "$(dirname "$0")/.."
SRCDIR=${SRCDIR:-scenes/shots}; OUTDIR=${OUTDIR:-renders/motion_tests}
for s in "$@"; do
  d=$OUTDIR/$s; rm -rf "$d"; mkdir -p "$d"
  "$B" -b $SRCDIR/$s.blend --python scripts/motion_test.py -- "$d" 25 8 2 2>&1 | grep -E "MOTION_DONE|rror"
  ffmpeg -hide_banner -loglevel error -y -framerate 15 -i "$d/m%04d.png" -c:v libx264 -crf 20 -pix_fmt yuv420p "$OUTDIR/${s}_motiontest.mp4" && echo "ENCODED $s"
done
echo ALL_MOTION_TESTS_DONE
