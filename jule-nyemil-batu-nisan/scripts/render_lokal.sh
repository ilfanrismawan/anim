#!/bin/sh
# sh scripts/render_lokal.sh S22 S27   Render penuh di PC, satu shot bergantian, bisa dilanjutkan (frame yang sudah ada dilewati).
# Hasil: renders/lokal/Sxx.mp4 (renders/final tidak disentuh). PNG di renders/lokal/Sxx/.
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd "$(dirname "$0")/.." || exit 1; mkdir -p renders/lokal
for s in "$@"; do o=renders/lokal/$s; mkdir -p "$o"
  # sisa proses yang mati: placeholder 0 byte harus dirender ulang
  find "$o" -name 'f*.png' -size 0 -delete
  "$B" -b "scenes/shot_$s.blend" -t 2 --python-exit-code 1 --python ../tools/vast_render/render_shot.py -- "$(pwd -W)/$o" > "$o.log" 2>&1 || { echo "GAGAL $s"; tail -5 "$o.log"; exit 1; }
  tr -d "\r" < "$o/.expected_frames" > "$o/.jumlah"; read -r a b n < "$o/.jumlah"; k=$(find "$o" -name 'f*.png' -size +0 | wc -l)
  [ "$k" = "$n" ] || { echo "GAGAL $s: $k dari $n frame"; exit 1; }
  ffmpeg -nostdin -v error -y -framerate 60 -start_number "$a" -i "$o/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf ${CRF:-16} -preset slow -movflags +faststart "$o.mp4" || exit 1
  echo "JADI $s $k frame"; done
