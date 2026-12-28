#!/bin/sh
# sh scripts/cekb.sh S06 S07 ...   menyusun + gambar uji, dua proses sekaligus
cd "$(dirname "$0")/.."; export UTAS=2 BATAS=${BATAS:-280}
printf '%s\n' "$@" | xargs -P 2 -I{} sh scripts/run.sh shots_lanjut cek {}
