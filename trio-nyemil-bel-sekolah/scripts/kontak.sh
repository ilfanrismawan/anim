#!/bin/sh
# sh scripts/kontak.sh <keluaran> <kolom> <gambar...>  lembar kontak 9:16 (qa/<keluaran>.png)
cd "$(dirname "$0")/.."; k=$1; c=$2; shift 2; n=$#; a=""; for f in "$@"; do a="$a -i $f"; done
L=$(python -c "print('|'.join(f'{i%$c*270}_{i//$c*480}' for i in range($n)))")
F=$(python -c "print(''.join(f'[{i}]scale=270:480[v{i}];' for i in range($n))+''.join(f'[v{i}]' for i in range($n)))")
ffmpeg -v error -y $a -filter_complex "${F}xstack=inputs=$n:layout=$L:fill=black" -frames:v 1 qa/$k.png
