#!/bin/bash
# bash scripts/shots.sh [S01 ...]   3 Blender paralel; lembar cek qa/lembar_shot_*.png
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; a=("$@"); [ $# = 0 ] && a=($(seq -f 'S%02g' 1 43)); n=3
for j in 0 1 2; do x=(); for i in "${!a[@]}"; do (( i%n == j )) && x+=("${a[i]}"); done; [ ${#x[@]} -gt 0 ] && "$B" -b --factory-startup -t 4 -P scripts/shots.py -- "${x[@]}" 2>&1 | grep -aE --line-buffered "^SHOT|^GAGAL|IK |SyntaxError|Error:" & done; wait
python scripts/lembar.py "${a[@]}"
