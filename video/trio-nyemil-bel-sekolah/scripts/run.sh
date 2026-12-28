#!/bin/sh
# sh scripts/run.sh <nama skrip tanpa .py> [argumen...]
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd "$(dirname "$0")/.."; s=$1; shift
timeout ${BATAS:-110} "$B" -b -t ${UTAS:-3} --factory-startup --python-exit-code 1 -P scripts/$s.py -- "$@" </dev/null > qa/${s}_$1$2.log 2>&1; echo "$s $* exit $?"
grep -E "Error|SAVED|line |QA " qa/${s}_$1$2.log | cut -c1-300 | tail -12
