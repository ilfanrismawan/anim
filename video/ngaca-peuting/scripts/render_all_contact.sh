#!/usr/bin/env bash
# Contact-sheet gate for every shot scene: clears qa/tmp first, renders 5 frames per shot, then builds the sheets.
set -u
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
OUT="D:/Anim/video/ngaca-peuting/qa/tmp"
mkdir -p qa/tmp
if [ $# -eq 0 ]; then rm -f qa/tmp/*.png; fi            # full run: start clean; subset: keep the other shots
ids="${*:-$(ls scenes/shot_*.blend | sed 's#scenes/shot_##; s#\.blend##')}"
for id in $ids; do rm -f "qa/tmp/${id}_"*.png; done
for id in $ids; do
  "$B" -b "scenes/shot_${id}.blend" --python scripts/render_contact_frames.py -- "$OUT" 2>&1 | grep -E "Error|WROTE" | tail -1
done
python -I scripts/make_contact_sheet.py
