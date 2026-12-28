# bash qa/lihat.sh <file tanpa .blend> [kamera/koleksi,...] ... : render pratinjau, 3 proses
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export B
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'IFS=: read f k <<< "{}"; nice -n 10 "$B" -b -t 1 --factory-startup -P scripts/render_qa.py -- assets/$f.blend 0/1 $k > qa/log_lihat_$f.txt 2>&1; grep -E "Error|line [0-9]+, in" qa/log_lihat_$f.txt | tail -3'
