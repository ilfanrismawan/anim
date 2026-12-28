#!/bin/bash
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; a=($(seq -f 'S%02g' 1 43))
for j in 0 1 2; do x=(); for i in "${!a[@]}"; do (( i%3 == j )) && x+=("${a[i]}"); done; "$B" -b --factory-startup -t 4 -P scripts/cek_scene.py -- "${x[@]}" 2>&1 | grep -aE "^CEK|Error" & done; wait
