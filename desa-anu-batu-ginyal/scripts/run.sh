#!/bin/bash
# bangun + still untuk daftar shot: bash run.sh S01 S02 ... (3 proses paralel; PC 4 core)
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd "$(dirname "$0")"
one(){ s=$1; if "$B" -b --factory-startup --python-exit-code 1 -P build_shots.py -- $s > ../qa/log_$s.txt 2>&1; then "$B" -b --factory-startup -P still.py -- 22 6 $s 2>&1 | grep -E "Error|Traceback"; echo "ok $s"; else echo "GAGAL $s"; grep -B9 -E "Error" ../qa/log_$s.txt | grep -v "^Info" | tail -12; fi; }
export -f one; export B; printf '%s\n' "$@" | xargs -P ${PAR:-2} -I{} bash -c 'one {}'
