#!/bin/bash
# bangun paralel, 3 proses sekaligus: scripts/jalan.sh [nama ...]
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p qa/log
satu(){ s=build_props.py; case $1 in rumah|hutan) s=build_sets.py;; esac
 "$B" -b --factory-startup --python-exit-code 1 -P scripts/$s -- $1 > qa/log/$1.log 2>&1 && echo "OK $1 $(grep -o "SAVED.*" qa/log/$1.log | tail -c 90)" || { echo "GAGAL $1"; grep -A12 Traceback qa/log/$1.log | tail -8; }; }
export -f satu; export B
printf '%s\n' ${@:-galian loak makam lemari bayi napas kopi makan tiket rumah hutan} | xargs -P 3 -I{} bash -c 'satu {}'
