# bash qa/gabung.sh uji1 uji2 ... : uji gabungan paralel (maks 3 proses)
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { nice -n 10 "$B" -b -t 1 --factory-startup --python-exit-code 1 -P scripts/qa_gabung.py -- $1 > qa/log_gab_$1.txt 2>&1 || { echo "GAGAL $1"; grep Error qa/log_gab_$1.txt; }; }
export -f satu; export B; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'satu {}'
