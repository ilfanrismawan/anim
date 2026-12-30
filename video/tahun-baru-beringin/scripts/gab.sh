#!/bin/sh
# sh scripts/gab.sh G1 G2 ...   (uji gabungan)
cd "$(dirname "$0")/.."; mkdir -p qa/gabungan; timeout 115 "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/qa_gabungan.py -- "$@" </dev/null > qa/gab_$1.log 2>&1; echo "$* exit $?"; grep -E "Error|line " qa/gab_$1.log | tail -4
