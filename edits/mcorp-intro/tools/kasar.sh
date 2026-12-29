#!/bin/bash
# kasar.sh FOLDER SYOT... : bingkai kasar (langkah 2) -> klip 30 fps dalam public/
f=$1; shift; cd "$(dirname "$0")/../public" || exit 1
for x in "$@"; do t=0.3; [ $x = E3 ] && t=2; ffmpeg -v error -y -framerate 15 -pattern_type glob -i "$f/${x}_*.jpg" -vf "scale=1920:1080:flags=lanczos,fps=30,tpad=stop_mode=clone:stop_duration=$t,setsar=1" -c:v libx264 -preset ultrafast -crf 16 -g 15 -pix_fmt yuv420p $x.mp4; done
