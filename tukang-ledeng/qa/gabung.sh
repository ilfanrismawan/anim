B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export B
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'nice -n 10 "$B" -b -t 1 --factory-startup -P scripts/qa_gabung.py -- {} > qa/log_gab_{}.txt 2>&1; grep -E "Error|line [0-9]+, in|sisa" qa/log_gab_{}.txt | tail -4'
