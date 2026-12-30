#!/bin/bash
# bash scripts/shot.sh S01 S02 ... : susun scene dan 3 gambar diam per shot; 2 proses, prioritas rendah
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p qa/tmp qa/diam scenes
satu() { l=qa/tmp/log_$1.txt; nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- $1 > $l 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in S" $l | grep -v "@@ SCENE" | tail -8; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'satu {}'
