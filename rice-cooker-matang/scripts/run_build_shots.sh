#!/usr/bin/env bash
# One Blender process per shot (robust against state leaks); log per shot.
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
cd "$(dirname "$0")"
mkdir -p ../reports/build_shots
for s in "$@"; do
  "$B" -b --python build_shots.py -- "$s" > "../reports/build_shots/$s.log" 2>&1
  grep -hE "SAVED_SHOT|Traceback|Error|EXCEPTION" "../reports/build_shots/$s.log" | head -3
done
