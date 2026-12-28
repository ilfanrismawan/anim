#!/bin/bash
# scripts/shots.sh S01 S02 ... [--gerak|--diam|--tanpa-render]   susun scene, 2 proses
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; a=(); o=()
for x in "$@"; do [[ $x == --* ]] && o+=("$x") || a+=("$x"); done
j(){ l=qa/log/shots_$1.log; shift; "$B" -b --factory-startup --python-exit-code 1 -P scripts/shots.py -- "$@" "${o[@]}" > $l 2>&1; grep -E "^SHOT|Error:|line [0-9]+, in (S|A|bake)|  IK" $l; }
n=$(( (${#a[@]}+1)/2 )); j 1 "${a[@]:0:n}" & [ ${#a[@]} -gt 1 ] && j 2 "${a[@]:n}" & wait
