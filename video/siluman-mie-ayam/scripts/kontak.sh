#!/bin/sh
# sh scripts/kontak.sh <keluaran> <kolom> <gambar...>   lembar kontak -> qa/<keluaran>.png
k=$1; c=$2; shift 2; n=$#; a=""; for f in "$@"; do a="$a -i $f"; done
L=$(python -c "print('|'.join(f'{i%$c*270}_{i//$c*480}' for i in range($n)))"); V=$(python -c "print(''.join(f'[{i}]scale=270:480[v{i}];' for i in range($n))+''.join(f'[v{i}]' for i in range($n)))")
ffmpeg -v error -y $a -filter_complex "${V}xstack=inputs=$n:layout=$L:fill=black" -frames:v 1 "$(dirname "$0")/../qa/$k.png"
