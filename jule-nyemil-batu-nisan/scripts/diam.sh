#!/bin/sh
# sh scripts/diam.sh S01 S02 ...   Opsi lewat OPT="--skala 100 --sampel 32"; JALUR=2 untuk dua Blender berdampingan (batas aman PC ini, default 1).
# Tiap 3 shot memakai proses Blender baru supaya memori tidak menumpuk.
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd "$(dirname "$0")/.."; J=${JALUR:-1}
jalur() { k=$1; shift; : > qa/diam_$k.log; while [ $# -gt 0 ]; do a="$1 $2 $3"; shift; [ $# -gt 0 ] && shift; [ $# -gt 0 ] && shift
  "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/shots_diam.py -- ${OPT:---skala 50 --sampel 12} $a </dev/null >> qa/diam_$k.log 2>&1; done; grep -hE "^(JADI|GAGAL)" qa/diam_$k.log; }
if [ "$J" = 1 ]; then jalur a "$@"; else a=""; b=""; i=0; for s in "$@"; do if [ $((i % 2)) = 0 ]; then a="$a $s"; else b="$b $s"; fi; i=$((i+1)); done; jalur a $a & jalur b $b & wait; fi
