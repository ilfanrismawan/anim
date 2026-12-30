#!/bin/bash
# bash scripts/gabung.sh "uji1 uji2" "uji3" ... ; 2 proses
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { l="qa/tmp/log_g_$(echo $1 | tr ' ' _ | cut -c1-40).txt"; nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/qa_gabung.py -- $1 > $l 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in" $l | tail -8; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -d '\n' -I{} bash -c 'satu "{}"'
