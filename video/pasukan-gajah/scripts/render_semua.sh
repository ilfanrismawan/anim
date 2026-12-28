#!/bin/bash
# render penuh klip baru storyboard v3 satu per satu (bisa dilanjutkan), lalu encode tiap klip jadi satu MP4. Versi v1: render_semua_v1.sh
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R="D:/Anim/video/pasukan-gajah"; cd /d/Anim/video/pasukan-gajah; mkdir -p renders/final
# nama klip = "shot frame_awal frame_akhir". S02B = S02 tanpa kabut di dinding, bagian yang dipakai saja; S02.mp4 lama tidak ditimpa
declare -A K=([A]="A 1 240" [B1]="B1 1 156" [B2]="B2 1 120" [B3]="B3 1 144" [C]="C 1 180" [D1]="D1 1 108" [D2]="D2 1 174" [S02B]="S02 121 300")
SEMUA="A S02B B1 B2 B3 C D1 D2"
jumlah(){ ls renders/frames/$1/${2}_*.png 2>/dev/null | wc -l; }
tot=0; jadi=0; for s in $SEMUA; do read h a z <<< "${K[$s]}"; tot=$((tot+z-a+1)); jadi=$((jadi+$(jumlah $s $h))); done; echo "Sudah jadi $jadi dari $tot frame"
for s in ${@:-$SEMUA}; do
  [ -n "${K[$s]}" ] || { echo "Klip $s tidak dikenal. Pilihan: $SEMUA"; continue; }
  read h a z <<< "${K[$s]}"; N=$((z-a+1))
  for coba in 1 2 3; do
    [ -f renders/PAUSE ] && { echo "DIJEDA di $s"; exit 0; }
    [ $(jumlah $s $h) -ge $N ] && break
    echo "Merender $s ($(jumlah $s $h) dari $N frame). Persiapan bisa sampai 2 menit."
    "$B" -b --factory-startup --python-exit-code 1 -P scripts/shots.py -- --shot $h --start $a --end $z --samples 12 --out "$R/renders/frames/$s" 2>&1 | grep -E --line-buffered 'SIAP|0 set|Error'
  done
  [ -f renders/PAUSE ] && { echo "DIJEDA di $s"; exit 0; }
  n=$(jumlah $s $h); [ $n -eq $N ] || { echo "KURANG $s $n dari $N"; continue; }
  [ -f renders/final/$s.mp4 ] && [ -z "$(find renders/frames/$s -name "${h}_*.png" -newer renders/final/$s.mp4 -print -quit)" ] && { echo "SELESAI $s $n frame (sudah jadi)"; continue; }
  ffmpeg -v error -y -framerate 60 -start_number $a -i renders/frames/$s/${h}_%04d.png -vf "noise=alls=4:allf=t" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart renders/final/_tmp_$s.mp4 && mv -f renders/final/_tmp_$s.mp4 renders/final/$s.mp4 && echo "SELESAI $s $n frame"
done
