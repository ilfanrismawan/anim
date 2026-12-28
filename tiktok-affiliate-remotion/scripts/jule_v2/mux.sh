#!/bin/bash
# Gabung footage + subtitle + suara -> video siap tonton
cd "$(dirname "$0")/../../out/jule_v2"
ffmpeg -v error -stats -y -i jule_footage_bersih_vo_asli_60fps.mp4 -i jule_mix_lengkap.wav -vf "ass=jule_subtitle.ass" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -r 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart jule_final_vo_asli_60fps.mp4
