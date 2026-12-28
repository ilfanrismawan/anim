#!/bin/sh
# sh scripts/gerak.sh S01 S02 ...   satu Blender saja, proses baru tiap 3 shot. OPT="--cek 5 --skala 22"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd "$(dirname "$0")/.."; L=qa/gerak_$1.log; : > $L
while [ $# -gt 0 ]; do a="$1 $2 $3"; shift; [ $# -gt 0 ] && shift; [ $# -gt 0 ] && shift
"$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/shots_anim.py -- $OPT $a </dev/null >> $L 2>&1; done; grep -hE "^(JADI|GAGAL)" $L
