#!/bin/sh
# sh scripts/deret.sh <keluaran> S06 S07 ...   8 gambar merata per shot, satu baris per shot (qa/<keluaran>.png)
cd "$(dirname "$0")/.."; k=$1; shift; F=""
for s in "$@"; do F="$F $(ls qa/video/${s}_*.png | awk '{a[NR]=$0} END{for(i=0;i<8;i++) print a[int(1+i*(NR-1)/7+.5)]}')"; done
sh scripts/kontak.sh $k 8 $F
