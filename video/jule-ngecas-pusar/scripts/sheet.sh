#!/bin/sh
# Contact sheet QA tanpa PIL: sh scripts/sheet.sh qa/<folder> qa/<keluaran>.png [kolom]
D=$1; O=$2; C=${3:-6}
T=$(mktemp -d); i=0
for f in "$D"/*.png; do cp "$f" "$T/$(printf %03d $i).png"; i=$((i+1)); done
R=$(( (i + C - 1) / C ))
ffmpeg -y -loglevel error -i "$T/%03d.png" -vf "scale=360:640,tile=${C}x${R}" -frames:v 1 "$O"
rm -rf "$T"
