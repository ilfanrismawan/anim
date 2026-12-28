#!/bin/bash
# bash scripts/pratinjau.sh [S01 ...]   3 proses; shot yang sudah jadi dilewati -> qa/pratinjau/Sxx.mp4
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; a=("$@"); [ $# = 0 ] && a=($(seq -f 'S%02g' 1 43))
for j in 0 1 2; do x=(); for i in "${!a[@]}"; do (( i%3 == j )) && x+=("${a[i]}"); done; [ ${#x[@]} -gt 0 ] && "$B" -b --factory-startup -t 4 --python-exit-code 1 -P scripts/pratinjau.py -- "${x[@]}" 2>&1 | grep -aE --line-buffered "^PRA|Error" & done; wait; echo SELESAI
