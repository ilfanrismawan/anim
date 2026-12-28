#!/bin/bash
# still 2 proses paralel lalu lembar kontak: bash sheet.sh NAMA "b1,b2,.." "b3,.." [persen] [sample]
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; n=$1; p=${4:-22}; s=${5:-6}
"$B" -b --factory-startup -P still.py -- $p $s "$2" > ../qa/st1.txt 2>&1 & "$B" -b --factory-startup -P still.py -- $p $s "$3" > ../qa/st2.txt 2>&1 & wait
grep -hE "STILL|Error" ../qa/st[12].txt; python - "$n" "$2,$3" <<'P'
import subprocess,sys
f=[f"../qa/still_{float(x):05.2f}.png" for x in sorted(set(sys.argv[2].split(',')),key=float)]
c=6; f+=[f[-1]]*(-len(f)%c); r=len(f)//c
subprocess.run(["ffmpeg","-v","error","-y",*sum((["-i",x] for x in f),[]),"-filter_complex","".join(f"[{i}:v]" for i in range(len(f)))+f"xstack=inputs={len(f)}:layout="+"|".join(f"{'+'.join(['w0']*(i%c)) or 0}_{'+'.join(['h0']*(i//c)) or 0}" for i in range(len(f))),"-frames:v","1",f"../qa/{sys.argv[1]}.png"],check=True)
P
