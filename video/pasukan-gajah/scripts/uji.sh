#!/bin/bash
# uji.sh SHOT frame,frame [scale] [samples] -> qa/SHOT.png
cd /d/Anim/video/pasukan-gajah; rm -f qa/tmp_$1/*.png
timeout 1500 "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P scripts/shots.py -- --shot $1 --frames $2 --scale ${3:-35} --samples ${4:-8} --out "D:/Anim/video/pasukan-gajah/qa/tmp_$1" 2>&1 | grep -E 'SIAP|LUBANG|FRAME|Error|File "D|error' 
cd qa/tmp_$1 && n=$(ls $1_*.png | wc -l) && { [ $n -gt 1 ] && ffmpeg -v error -y $(for f in $1_*.png; do echo "-i $f"; done) -filter_complex hstack=inputs=$n ../$1.png || cp $1_*.png ../$1.png; }
