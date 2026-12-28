#!/bin/bash
# render 5 frame per segmen lalu susun satu baris per segmen -> previews/<nama>.png
# pakai: bash scripts/sheet_scenes.sh nama S04 S05 ...
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
NAME=$1; shift
rows=()
for s in "$@"; do
  "$B" -b scenes/$s.blend --python-exit-code 1 -P scripts/render_contact.py 2>&1 | grep -E "Error|Traceback"
  ffmpeg -y -loglevel error -i previews/contact/${s}_%d.png -vf tile=5x1 previews/contact/_row_$s.png
  rows+=(-i previews/contact/_row_$s.png)
done
if [ $# -gt 1 ]; then ffmpeg -y -loglevel error "${rows[@]}" -filter_complex vstack=$# previews/$NAME.png; else cp previews/contact/_row_$1.png previews/$NAME.png; fi
