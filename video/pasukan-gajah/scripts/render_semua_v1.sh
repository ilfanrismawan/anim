#!/bin/bash
# render penuh semua klip satu per satu (bisa dilanjutkan), lalu encode tiap klip jadi satu MP4
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R="D:/Anim/video/pasukan-gajah"; cd /d/Anim/video/pasukan-gajah; mkdir -p renders/final
declare -A N=([S01]=300 [S02]=360 [S03]=300 [S04]=420 [S05]=300 [S06A]=210 [S06B]=210 [S07]=300)
for s in ${@:-S01 S02 S03 S04 S05 S06A S06B S07}; do
  for coba in 1 2 3; do
    [ -f renders/PAUSE ] && { echo "DIJEDA di $s"; exit 0; }
    [ $(ls renders/frames/$s/${s}_*.png 2>/dev/null | wc -l) -ge ${N[$s]} ] && break
    "$B" -b --factory-startup --python-exit-code 1 -P scripts/shots.py -- --shot $s --samples 12 --out "$R/renders/frames/$s" 2>&1 | grep -E --line-buffered 'SIAP|0 set|Error'
  done
  [ -f renders/PAUSE ] && { echo "DIJEDA di $s"; exit 0; }
  n=$(ls renders/frames/$s/${s}_*.png | wc -l); [ $n -eq ${N[$s]} ] || { echo "KURANG $s $n"; continue; }
  [ -f renders/final/$s.mp4 ] && [ -z "$(find renders/frames/$s -name "${s}_*.png" -newer renders/final/$s.mp4 -print -quit)" ] && { echo "SELESAI $s $n frame (sudah jadi)"; continue; }
  ffmpeg -v error -y -framerate 60 -i renders/frames/$s/${s}_%04d.png -vf "noise=alls=4:allf=t" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart renders/final/_tmp_$s.mp4 && mv -f renders/final/_tmp_$s.mp4 renders/final/$s.mp4 && echo "SELESAI $s $n frame"
done
