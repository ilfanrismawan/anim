#!/bin/sh
# sh scripts/video.sh <langkah> S01 S02 ...  render pratinjau gerak dari scenes/shot_Sxx.blend ke qa/video/
cd "$(dirname "$0")/.."; st=$1; shift
for s in "$@"; do BATAS=1500 sh scripts/run.sh shots_anim video $s $st 1 999 | tail -1; done
