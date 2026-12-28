#!/bin/sh
# PREVIEW ONLY: per-shot 20 fps MP4s + one review MP4 with the VO (for timing review; final shots are never joined).
cd "$(dirname "$0")/.." || exit 1
ids=$(python -c "import json;print(' '.join(f\"{s['id']}:{(s['end_frame']-s['start_frame']+1)/60:.4f}\" for s in json.load(open('shot_plan.json',encoding='utf-8'))['shots']))")
: > previews/motion/list.txt
for sd in $ids; do
  s=${sd%%:*}; d=${sd#*:}   # trim to the exact shot length so the review stays in sync with the VO
  ffmpeg -v error -y -framerate 20 -i previews/motion/$s/m%04d.png -t $d -c:v libx264 -pix_fmt yuv420p -crf 23 previews/motion/$s.mp4
  echo "file '$s.mp4'" >> previews/motion/list.txt
done
ffmpeg -v error -y -f concat -safe 0 -i previews/motion/list.txt -i vo_ketindihan.mp3 -map 0:v -map 1:a \
  -c:v libx264 -pix_fmt yuv420p -crf 23 -c:a aac -shortest previews/motion/REVIEW_motion_with_vo.mp4
echo previews/motion/REVIEW_motion_with_vo.mp4
