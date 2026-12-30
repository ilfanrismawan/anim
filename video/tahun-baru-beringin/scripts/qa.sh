#!/bin/sh
# sh scripts/qa.sh S01 S02 ...  : bangun scene + 5 gambar per shot
cd "$(dirname "$0")/.."; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -t 2 --factory-startup -P scripts/shots.py -- qa "$@" </dev/null > qa/shot/log_$1.txt 2>&1; grep -E "^SHOT|Error|line [0-9]+, in S" qa/shot/log_$1.txt | grep -v "Shadow buffer" | cut -c1-250
