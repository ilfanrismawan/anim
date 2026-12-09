#!/bin/sh
# Contact frames for every shot scene (Eevee preview, 25 %). Usage: sh scripts/render_all_contacts.sh previews/contact_v1
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
OUT=${1:-previews/contact_v1}
for f in scenes/shot_S*.blend; do
  s=$(date +%s); "$B" -b "$f" -P scripts/render_contact_frames.py -- "$OUT" 25 2>&1 | grep -E "Error|Traceback|WROTE" | tail -3; echo "$f $(( $(date +%s)-s ))s"
done
python scripts/make_contact_sheet.py "$OUT" 4
