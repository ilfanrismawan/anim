# bash qa/shot.sh S01 S02 ... : susun scene lalu render 3 gambar diam; 2 proses paralel, 1 thread masing-masing
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export B
satu(){ nice "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- $1 > qa/log_$1.txt 2>&1 && nice "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/render_pratinjau.py -- diam $1 >> qa/log_$1.txt 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in S" qa/log_$1.txt; }
export -f satu; printf "%s\n" "$@" | xargs -P 2 -I{} bash -c 'satu {}'
