# bash qa/klip.sh [-s] S01 S02 ... : susun scene (lewati dengan -s) lalu render klip pratinjau; 2 proses paralel
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export B SUSUN=1; [ "$1" = -s ] && { SUSUN=0; shift; }
satu(){ L=qa/log_klip_$1.txt; : > $L
 if [ $SUSUN = 1 ]; then rm -f qa/pratinjau/$1[0-9]*.jpg; nice "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- $1 >> $L 2>&1 || { echo "GAGAL SUSUN $1"; grep -E "Error|line [0-9]+, in S" $L; return; }; fi
 nice "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/render_pratinjau.py -- klip $1 >> $L 2>&1 || echo "GAGAL $1"; grep -E "@@|Error" $L; }
export -f satu; printf "%s\n" "$@" | xargs -P 2 -I{} bash -c 'satu {}'
