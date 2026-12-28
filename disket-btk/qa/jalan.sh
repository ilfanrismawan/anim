# bash qa/jalan.sh file1 file2 ... : render QA berurutan untuk satu proses
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
for f in "$@"; do "$B" -b --factory-startup --python-exit-code 1 -P scripts/render_qa.py -- assets/$f.blend 0/1 > qa/log_$f.txt 2>&1 || echo "GAGAL $f"; done
