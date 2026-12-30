#!/bin/sh
# sh scripts/cek.sh S01 S02 ...   susun + gambar uji, dua Blender sekaligus (lebih dari itu GPU menghasilkan gambar hitam)
cd "$(dirname "$0")/.."; echo "$@" | tr ' ' '\n' | xargs -P 2 -I{} sh scripts/run.sh shots cek {}
