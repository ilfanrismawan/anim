#!/bin/bash
# Render revisi di PC, SATU Blender sekaligus: bash scripts/render_lokal.sh S01 S08 ...  (tunggu GPU kosong, uji frame, render, encode, ganti renders/final)
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R=../tools/vast_render/render_shot.py
tunggu(){ local k=0; while [ $k -lt 3 ]; do if tasklist | grep -qi blender.exe; then k=0; else k=$((k+1)); fi; sleep 15; done; }
rentang(){ python -c "import json;a,b=json.load(open('scripts/timing.json',encoding='utf8'))['shots']['$1'];print(round(a*60)+1,round(b*60))" | tr -d '\r'; }
tunggu; mkdir -p renders/lokal/uji
for s in "$@"; do read a b <<< "$(rentang $s)"; for q in 1 5 9; do f=$((a+(b-a)*q/10)); "$B" -b -t 3 scenes/shot_$s.blend --python-exit-code 1 --python-expr "import bpy; bpy.ops.file.pack_all()" --python $R -- "$(cygpath -m "$PWD/renders/lokal/uji/$s")" --scale 40 --frames $f-$f > qa/uji_$s.txt 2>&1 || echo "GAGAL uji $s"; done; done
touch renders/lokal/uji/SELESAI; echo "uji selesai $(date +%T)"
for s in "$@"; do
  tunggu; read a b <<< "$(rentang $s)"; n=$((b-a+1)); O=renders/lokal/$s; mkdir -p $O; echo "mulai $s $n frame $(date +%T)"
  "$B" -b -t 3 scenes/shot_$s.blend --python-exit-code 1 --python-expr "import bpy; bpy.ops.file.pack_all()" --python $R -- "$(cygpath -m "$PWD/$O")" > qa/render_$s.txt 2>&1
  c=$(find $O -name 'f*.png' -size +0 | wc -l); [ "$c" = "$n" ] || { echo "GAGAL $s $c/$n"; continue; }
  ffmpeg -nostdin -v error -y -framerate 60 -start_number $a -i $O/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -r 60 -movflags +faststart renders/lokal/$s.mp4 || { echo "GAGAL encode $s"; continue; }
  c=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 renders/lokal/$s.mp4 | tr -d ',\r'); [ "$c" = "$n" ] || { echo "GAGAL jumlah $s $c/$n"; continue; }
  [ -e renders/lama/${s}_sebelum_revisi.mp4 ] && { echo "GAGAL $s: versi lama sudah ada"; continue; }
  mv renders/final/$s.mp4 renders/lama/${s}_sebelum_revisi.mp4 && mv renders/lokal/$s.mp4 renders/final/$s.mp4 && echo "selesai $s $(date +%T)"
done
