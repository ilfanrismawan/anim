#!/bin/bash
# render penuh 900 frame (2 proses, bisa dilanjutkan kalau terputus) -> encode -> gabung audio -> periksa
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R=../../tools/vast_render/render_shot.py; O="$(cygpath -m "$PWD/renders/png")"; mkdir -p renders/png
i=0; for x in 1-900 1-900; do i=$((i+1)); "$B" -b scenes/mukbang.blend --python-exit-code 1 --python $R -- "$O" --samples 16 --frames $x > qa/render_$i.txt 2>&1 & done; wait
c=$(find renders/png -name 'f*.png' -size +0 | wc -l); [ "$c" = 900 ] || { echo "GAGAL: $c/900 frame"; exit 1; }
ffmpeg -nostdin -v error -y -framerate 60 -start_number 1 -i renders/png/f%04d.png -c:v libx264 -preset slow -pix_fmt yuv420p -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 60 renders/MUKBANG_tanpa_audio.mp4 &&
ffmpeg -nostdin -v error -y -i renders/MUKBANG_tanpa_audio.mp4 -i audio/mix.wav -c:v copy -c:a aac -b:a 256k -ar 48000 -t 15 -movflags +faststart renders/story_abel_mukbang_powerbank.mp4 &&
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of compact renders/story_abel_mukbang_powerbank.mp4
