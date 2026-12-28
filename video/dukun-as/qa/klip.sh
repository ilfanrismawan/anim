# bash qa/klip.sh S01 S02 ... : render klip pratinjau; 2 proses paralel, 1 thread masing-masing
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export B
satu(){ nice "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/render_pratinjau.py -- klip $1 > qa/log_klip_$1.txt 2>&1 || echo "GAGAL $1"; grep -E "@@|Error" qa/log_klip_$1.txt; }
export -f satu; printf "%s\n" "$@" | xargs -P 2 -I{} bash -c 'satu {}'
