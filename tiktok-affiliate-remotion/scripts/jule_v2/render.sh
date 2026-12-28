#!/bin/bash
# Footage bersih (tanpa suara & subtitle), 1080x1920 60 fps
cd "$(dirname "$0")/../.."; mkdir -p out/jule_v2
npx remotion render src/index.ts JuleOneTake out/jule_v2/jule_footage_bersih_vo_asli_60fps.mp4 --codec=h264 --crf=15 --jpeg-quality=95 --pixel-format=yuv420p --color-space=bt709 --concurrency=4 --muted --log=error
