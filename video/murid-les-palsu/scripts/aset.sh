#!/bin/bash
# bash scripts/aset.sh bangun chr prop veh set:nama ... | bash scripts/aset.sh lihat "<file tanpa .blend> [bagian/jumlah] [koleksi,...]" ... ; 2 proses, prioritas rendah
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" A="$(cd ../../Assets/murid-les-palsu/assets && pwd -W)" M="$1"; shift
export L=qa/tmp; mkdir -p $L
satu() { set -- $1; n=$(echo "$M$1$2" | tr ':/' '__'); if [ $M = bangun ]; then nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/aset.py -- $*; else nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/lihat_aset.py -- "$A/$1.blend" ${2:-0/1} $3; fi > $L/log_$n.txt 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in" $L/log_$n.txt | tail -${N:-6}; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -d '\n' -I{} bash -c 'satu "{}"'
