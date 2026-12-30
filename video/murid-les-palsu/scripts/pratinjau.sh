#!/bin/bash
# bash scripts/pratinjau.sh [-s] S01 S02 ... : susun scene lalu render klip penuh 360x640 20 fps -> qa/pratinjau/Sxx.mp4 (satu MP4 per shot, tidak digabung)
# -s = scene sudah ada, lanjutkan gambar yang belum jadi. Dua proses, prioritas rendah.
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" SUSUN=1; [ "$1" = -s ] && { SUSUN=0; shift; }; mkdir -p qa/tmp qa/pratinjau scenes
satu() { l=qa/tmp/log_p_$1.txt; : > $l; d=qa/pratinjau/frame/$1
 if [ $SUSUN = 1 ]; then rm -f $d/f_*.jpg; nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- $1 tanpa >> $l 2>&1 || { echo "GAGAL SUSUN $1"; grep -E "Error|line [0-9]+, in S" $l; return; }; fi
 nice -n 10 "$B" -b -t 2 --factory-startup --python-exit-code 1 -P scripts/pratinjau.py -- $1 >> $l 2>&1 || { echo "GAGAL $1"; grep -E "Error" $l; return; }
 for f in $(ls $d/f_*.jpg | sort); do echo "file '$(cygpath -m "$PWD/$f")'"; echo "duration 0.05"; done > qa/tmp/daftar_$1.txt
 ffmpeg -y -loglevel error -f concat -safe 0 -i qa/tmp/daftar_$1.txt -r 20 -c:v libx264 -crf 20 -pix_fmt yuv420p qa/pratinjau/$1.mp4; grep -E "@@" $l | grep -v SCENE | tail -4; }
export -f satu; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'satu {}'
