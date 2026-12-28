#!/bin/bash
# render QA paralel (2 proses, GPU dipakai bersama): scripts/qa.sh [adegan ...]
cd "$(dirname "$0")/.."; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p qa/log
satu(){ "$B" -b --factory-startup --python-exit-code 1 -P scripts/qa_adegan.py -- $1 > qa/log/qa_$1.log 2>&1 && echo "OK $1" || { echo "GAGAL $1"; grep -A14 Traceback qa/log/qa_$1.log | tail -6; }; }
export -f satu; printf '%s\n' ${@:-tokoh galian loak makam lemari bayi napas kopi makan hutan} | xargs -P ${PAR:-1} -I{} bash -c 'satu {}'
python - <<'P'
from PIL import Image; from pathlib import Path
for p in Path("qa").glob("*_[123].png"):
    if max(Image.open(p).convert("L").getextrema()) < 12: print("FRAME HITAM", p)
q=Path("qa"); N="galian loak makam lemari bayi napas kopi makan hutan".split()
for k in range(0,9,3):
    S=Image.new("RGB",(3*3*300+40,534),"white")
    for a,n in enumerate(N[k:k+3]):
        for i in range(3):
            p=q/f"{n}_{i+1}.png"
            if p.exists(): S.paste(Image.open(p).convert("RGB").resize((300,534)),(a*920+i*300,0))
    S.save(q/f"lembar_{k//3+1}.png")
P
