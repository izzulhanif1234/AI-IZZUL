#!/bin/bash
# gabung.sh FOLDER : bingkai gerak.py -> klip public/ (E3 dibekukan 60 bingkai pada kulit buku)
cd "$(dirname "$0")/../public" || exit 1
for x in A B C D E1 E2 E3; do t=4; [ $x = E3 ] && t=60; ffmpeg -v error -y -framerate 30 -i "$1/${x}_%04d.jpg" -vf "scale=1920:1080:flags=lanczos,tpad=stop_mode=clone:stop=$t,setsar=1" -c:v libx264 -preset veryfast -crf 13 -g 15 -pix_fmt yuv420p $x.mp4; done
