#!/bin/sh
# sh scripts/lembar.sh <grup> <kolom>  -> qa/sheet_<grup>.png
cd "$(dirname "$0")/.."; g=$1; c=$2; n=0; a=""; for f in qa/$g/*.png; do a="$a -i $f"; n=$((n+1)); done
L=$(python -c "print('|'.join(f'{i%$c*300}_{i//$c*375}' for i in range($n)))")
F=$(python -c "print(''.join(f'[{i}]scale=300:375[v{i}];' for i in range($n))+''.join(f'[v{i}]' for i in range($n)))")
ffmpeg -v error -y $a -filter_complex "${F}xstack=inputs=$n:layout=$L:fill=black" -frames:v 1 qa/sheet_$g.png
