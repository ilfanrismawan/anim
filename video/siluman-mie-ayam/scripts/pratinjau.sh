#!/bin/sh
# sh scripts/pratinjau.sh <langkah> S01 ...   gambar kecil tiap <langkah> frame lalu klip + VO; dua Blender sekaligus
cd "$(dirname "$0")/.."; st=$1; shift; mkdir -p qa/video
for s in "$@"; do rm -f qa/video/${s}_*.png; done
echo "$@" | tr ' ' '\n' | BATAS=600 xargs -P 2 -I{} sh -c "sh scripts/run.sh shots video {} $st 1 9999 && sh scripts/klip.sh $st {}"
