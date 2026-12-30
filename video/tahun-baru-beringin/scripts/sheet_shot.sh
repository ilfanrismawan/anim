#!/bin/sh
# sh scripts/sheet_shot.sh keluaran.png S01 S02 ...  : satu baris per shot, 5 gambar
cd "$(dirname "$0")/.."; o=$1; shift; i=""; n=0; f=""
for s in "$@"; do i="$i -i qa/shot/${s}_%d.png"; f="$f[$n:v]scale=230:-1,tile=5x1[v$n];"; n=$((n+1)); done
l=""; k=0; while [ $k -lt $n ]; do l="$l[v$k]"; k=$((k+1)); done
[ $n -gt 1 ] && f="$f${l}vstack=inputs=$n[o]" || f="$f[v0]null[o]"
ffmpeg -v error -y $i -filter_complex "$f" -map "[o]" -frames:v 1 "$o"
