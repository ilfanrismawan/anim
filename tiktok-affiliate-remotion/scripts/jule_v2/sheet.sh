#!/bin/bash
# sheet.sh <keluaran.jpg> <kolom> t1 t2 ...   -> lembar kontak
o=$1; c=$2; shift 2; IFS=,; echo "{\"cols\":$c,\"times\":[$*]}" > out/_sheet.json
npx remotion still src/index.ts JuleSheet "$o" --props=out/_sheet.json --image-format=jpeg --jpeg-quality=88 --log=error
