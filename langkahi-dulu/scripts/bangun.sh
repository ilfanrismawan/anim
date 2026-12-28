#!/bin/bash
# Bangun ulang aset: bash scripts/bangun.sh set:teras prop:motor ... (3 Blender sekaligus)
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
printf '%s\n' "$@" | xargs -P3 -I{} bash -c 'j={}; t=${j%%:*}; n=${j##*:}; f=build_sets.py; [ $t = prop ] && f=build_props.py; [ $t = chr ] && f=build_characters.py; "$B" -b --factory-startup -t 4 --python-exit-code 1 -P scripts/$f -- $n > qa/log/$n.log 2>&1 && echo "OK $n" || { echo "GAGAL $n"; grep -A12 Traceback qa/log/$n.log | tail -8; }'
