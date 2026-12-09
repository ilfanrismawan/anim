#!/usr/bin/env bash
# Composition stills (IN / 60% / OUT) for each shot file, one Blender process per shot.
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
cd "$(dirname "$0")"
OUT=../previews/phase7/stills; mkdir -p "$OUT" ../reports/contact
for s in "$@"; do
  "$B" -b "../scenes/shots/$s.blend" --python render_contact.py -- "$OUT" 35 32 > "../reports/contact/$s.log" 2>&1
  echo "$s $(grep -c WROTE ../reports/contact/$s.log) stills $(grep -hE 'Traceback|EXCEPTION' ../reports/contact/$s.log | head -1)"
done
