#!/bin/sh
# sh scripts/run.sh build <nama>...   |   sh scripts/run.sh qa <file.blend> [view...]     (satu Blender per panggilan)
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; M=$1; shift; cd "$(dirname "$0")/.."
if [ "$M" = build ]; then for s in "$@"; do timeout 100 "$B" -b --factory-startup --python-exit-code 1 -P scripts/$s.py </dev/null > qa/$s.log 2>&1; echo "$s exit $?"; grep -E "Error|SAVED|LUMUT|line " qa/$s.log | cut -c1-300 | tail -6; done
else f=$1; shift; L=qa/r_$(basename $f .blend)_$1.log; timeout 110 "$B" -b -t 2 "$f" --python-exit-code 1 -P scripts/render_qa.py -- "$@" </dev/null > $L 2>&1; echo "$f $* exit $?"; grep -E "Error|line " $L | tail -4; fi
