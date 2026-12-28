#!/bin/bash
# lembar kontak still: bash sheet.sh NAMA S01 S02 ... -> previews/NAMA.png (baris = shot)
cd "$(dirname "$0")/.."; n=$1; shift; r=(); for s in "$@"; do ffmpeg -v error -y -i qa/still/${s}_0.png -i qa/still/${s}_1.png -i qa/still/${s}_2.png -filter_complex "hstack=3" qa/still/row_$s.png && r+=(-i qa/still/row_$s.png); done
k=$((${#r[@]}/2)); if [ $k -gt 1 ]; then ffmpeg -v error -y "${r[@]}" -filter_complex "hstack=$k" previews/$n.png; else cp qa/still/row_$1.png previews/$n.png; fi
