#!/bin/bash
# Lembar cek: bash scripts/cek.sh teras ambang ...
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
printf '%s\n' "$@" | xargs -P3 -I{} bash -c '"$B" -b --factory-startup -t 4 --python-exit-code 1 -P scripts/cek_aset.py -- {} > qa/log/cek_{}.log 2>&1 && echo "OK {}" || { echo "GAGAL {}"; grep -A14 Traceback qa/log/cek_{}.log | tail -7; }'
python - <<'P'
from PIL import Image
from pathlib import Path
Q=Path('qa'); L=[Q/f'aset_{n}.png' for n in 'ambang1 ambang2 teras1 teras2 kamar1 kamar2 kamar3 makam1 makam2 dapur1 dapur2 dapur3 restoran1 restoran2 kejar gang'.split()]; L=[p for p in L if p.exists()]
for k in range(0,len(L),5):
    S=Image.new('RGB',(400*5,711))
    for i,p in enumerate(L[k:k+5]): S.paste(Image.open(p).convert('RGB').resize((400,711)),(i*400,0))
    S.save(Q/f'lembar_aset_{k//5+1}.png')
P
