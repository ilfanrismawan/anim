#!/bin/sh
# Olah VO: lebih bulat, jernih, dan besar. File asli tidak diubah, timing tetap.
# Pakai: sh scripts/olah_vo.sh <nama> <dB_tubuh> <dB_dada>
N=$1; T=$2; D=$3; IN="voice over.mp3"; OUT=postproduction/capcut_handoff/vo/vo_julenisan_$N
F="aresample=48000,highpass=f=65,equalizer=f=125:t=q:w=0.9:g=$D,equalizer=f=220:t=q:w=0.9:g=$T,equalizer=f=480:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=0.9:g=2.5,highshelf=f=8500:g=2,deesser=i=0.25:m=0.4:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=12:release=140:knee=5:makeup=1"
L=$(ffmpeg -hide_banner -nostats -i "$IN" -af "$F,ebur128=framelog=quiet" -f null - 2>&1 | awk '$1=="I:"{v=$2}END{print v}')
G=$(awk "BEGIN{print -14.5-($L)}")
ffmpeg -v error -y -i "$IN" -af "$F,volume=${G}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=60:level=0:latency=1,aresample=48000" -ar 48000 -ac 1 -c:a pcm_s24le $OUT.wav
ffmpeg -v error -y -i $OUT.wav -b:a 256k $OUT.mp3
echo "$N gain $G"
