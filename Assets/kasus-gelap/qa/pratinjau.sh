#!/bin/bash
# bash qa/pratinjau.sh <file.blend> ... -> qa/tmp/*.png (2 proses, prioritas rendah)
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/render_qa.py -- "$1" 0/1 > "qa/tmp/qa_$(basename $1).txt" 2>&1 || { echo "GAGAL $1"; grep -E "Error|line [0-9]+, in" "qa/tmp/qa_$(basename $1).txt" | tail -4; }; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'satu "{}"'
