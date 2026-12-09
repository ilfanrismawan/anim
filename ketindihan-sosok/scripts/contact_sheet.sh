#!/bin/sh
# Build previews/shots/contact_<group>.png: one row (5 frames) per shot. Usage: sh scripts/contact_sheet.sh name S01 S02 ...
cd "$(dirname "$0")/.." || exit 1
name=$1; shift
rows=""; n=0
for s in "$@"; do
  ffmpeg -v error -y -i previews/shots/${s}_0.png -i previews/shots/${s}_1.png -i previews/shots/${s}_2.png \
    -i previews/shots/${s}_3.png -i previews/shots/${s}_4.png -filter_complex hstack=inputs=5 previews/shots/row_${s}.png
  rows="$rows -i previews/shots/row_${s}.png"; n=$((n+1))
done
if [ "$n" -gt 1 ]; then ffmpeg -v error -y $rows -filter_complex vstack=inputs=$n previews/shots/contact_${name}.png
else cp previews/shots/row_$1.png previews/shots/contact_${name}.png; fi
rm -f previews/shots/row_*.png
echo previews/shots/contact_${name}.png
