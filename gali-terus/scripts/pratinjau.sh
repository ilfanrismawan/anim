#!/bin/bash
# scripts/pratinjau.sh [S01 ...]   dua proses; bisa dilanjutkan kalau berhenti di tengah
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; a=("$@"); [ $# = 0 ] && a=($(seq -f 'S%02g' 1 42)); x=(); y=()
for i in "${!a[@]}"; do (( i%2 )) && y+=("${a[i]}") || x+=("${a[i]}"); done
j(){ "$B" -b --factory-startup --python-exit-code 1 -P scripts/pratinjau.py -- "$@" 2>&1 | grep -E --line-buffered "^PRA|Error"; }
j "${x[@]}" & [ ${#y[@]} -gt 0 ] && j "${y[@]}" & wait; echo SELESAI
