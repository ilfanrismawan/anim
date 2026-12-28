#!/bin/sh
# sh scripts/sheet.sh qa/<folder> qa/<keluaran>.png [kolom]
C=${3:-5}; n=$(ls "$1"/*.png | wc -l); R=$(( (n + C - 1) / C )); T=$(mktemp -d); i=0
for f in "$1"/*.png; do cp "$f" "$T/$(printf %03d $i).png"; i=$((i+1)); done
ffmpeg -y -loglevel error -i "$T/%03d.png" -vf "scale=360:640,tile=${C}x${R}" -frames:v 1 "$2"; rm -rf "$T"
