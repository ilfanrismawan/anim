#!/bin/sh
# sh scripts/klip.sh <langkah> S01 ...  qa/video/*.png + potongan vo.mp3 -> qa/pratinjau/<shot>_pratinjau.mp4
cd "$(dirname "$0")/.."; st=$1; shift; mkdir -p qa/pratinjau
for s in "$@"; do
  set -- $(python -c "import json;p=[x for x in json.load(open('shot_plan.json',encoding='utf8'))['shots'] if x['id']=='$s'][0];print((p['start_frame']-1)/60,(p['end_frame']-p['start_frame']+1)/60)" | tr -d '\r')
  python -c "
import glob
f=sorted(glob.glob('qa/video/${s}_*.png'))
open('qa/video/$s.txt','w').write(''.join(f\"file '{x.replace(chr(92),'/').split('/')[-1]}'\nduration {$st/60}\n\" for x in f)+f\"file '{f[-1].replace(chr(92),'/').split('/')[-1]}'\n\")"
  ffmpeg -v error -y -f concat -safe 0 -i qa/video/$s.txt -ss $1 -t $2 -i vo.mp3 -map 0:v -map 1:a -t $2 -r 60 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k qa/pratinjau/${s}_pratinjau.mp4
  echo "$s $(ffprobe -v error -show_entries format=duration -of csv=p=0 qa/pratinjau/${s}_pratinjau.mp4) target $2"
done
