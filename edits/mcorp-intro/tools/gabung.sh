#!/bin/bash
# gabung.sh FOLDER_HS FOLDER_HG : jujukan JPEG Blender -> klip dalam public/ (ekor dibekukan 16 bingkai untuk pertukaran)
cd "$(dirname "$0")/../public" || exit 1
e(){ ffmpeg -v error -y -framerate 30 -start_number "$2" -i "$1/%04d.jpg" -frames:v $(($3+16)) -vf "scale=1920:1080:flags=lanczos,tpad=stop_mode=clone:stop=16,setsar=1" -c:v libx264 -preset veryfast -crf 13 -g 15 -pix_fmt yuv420p "$4.mp4"; }
e "$1" 0 587 jalan & e "$2" 395 95 gerbang & e "$1" 1000 141 himpun & e "$1" 1200 165 tamat & wait
