#!/bin/sh
# sh scripts/lembar.sh <grup>: gabung 8 gambar qa/<grup>/NN.png jadi 4x2
cd "$(dirname "$0")/../qa"; ffmpeg -v error -y -framerate 1 -i $1/%02d.png -vf "tile=4x2:padding=6" -frames:v 1 lembar_$1.png
