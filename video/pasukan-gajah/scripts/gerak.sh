#!/bin/bash
# gerak.sh SHOT step -> qa/gerak/SHOT.mp4 (uji gerak resolusi rendah)
cd /d/Anim/video/pasukan-gajah; mkdir -p qa/gerak/$1; rm -f qa/gerak/$1/*.png
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P scripts/shots.py -- --shot $1 --step $2 --scale 25 --samples 4 --out "D:/Anim/video/pasukan-gajah/qa/gerak/$1" 2>&1 | grep -E 'Error|File "'
(cd qa/gerak/$1; ls *.png | sed "s/.*/file '&'\nduration $(python -c "print($2/60)")/" > d.txt; ffmpeg -v error -y -f concat -i d.txt -r 30 -pix_fmt yuv420p ../$1.mp4); echo $1 $(ls qa/gerak/$1/*.png | wc -l)
