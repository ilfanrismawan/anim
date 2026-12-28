#!/bin/bash
# bash qa/bangun.sh "<slug> [bagian]" ... ; maksimal 2 proses, 1 thread, prioritas rendah
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { n=$(echo "$1" | tr ' :' '__'); nice -n 10 "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/build.py -- $1 > "qa/tmp/log_$n.txt" 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in" "qa/tmp/log_$n.txt" | tail -9; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -d '\n' -I{} bash -c 'satu "{}"'
