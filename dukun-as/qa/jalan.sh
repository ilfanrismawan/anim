# bash qa/jalan.sh file:bagian/jumlah[:koleksi,...] ... : QA paralel (maks 3 proses, 1 thread, prioritas rendah)
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { IFS=: read f k p <<< "$1"; l=qa/log_${f}_${k/\//-}.txt; nice -n 10 "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/render_qa.py -- assets/$f.blend $k $p > $l 2>&1 || { echo "GAGAL $1"; tail -5 $l; }; }
export -f satu; export B; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'satu {}'
