# bash qa/bangun.sh set1 set2 ... | tokoh | prop : bangun paralel (maks 3 proses, 1 thread, prioritas rendah)
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
satu() { case $1 in tokoh) a="scripts/build_characters.py";; prop) a="scripts/build_props.py";; *) a="scripts/build_sets.py -- $1";; esac
nice -n 10 "$B" -b -t 1 --factory-startup --python-exit-code 1 -P $a > qa/log_bangun_$1.txt 2>&1 || echo "GAGAL $1"; grep -E "@@|Error|line [0-9]+, in" qa/log_bangun_$1.txt | tail -6; }
export -f satu; export B; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'satu {}'
