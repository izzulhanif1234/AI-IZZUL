#!/bin/bash
# build.sh WORKDIR  (needs WORKDIR/fi, WORKDIR/fe frames and intro.wav, tail.wav, full.wav)
set -e; S=$1; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D/out"; X="-c:v libx264 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k"; P="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
N=497   # ending frames that match tail.wav (16.576 s)
ffmpeg -v error -y -framerate 30 -i "$S/fi/%04d.jpg" -i "$S/intro.wav" -vf "$P" -crf 22 -maxrate 22M -bufsize 30M $X -t 21.4 "$D/out/Intro_MCORP_3D.mp4" &
ffmpeg -v error -y -framerate 30 -i "$S/fe/%04d.jpg" -i "$S/tail.wav" -vf "$P" -crf 22 -maxrate 22M -bufsize 30M $X -frames:v $N -shortest "$D/out/Ending_MCORP_3D.mp4" & wait
# full montage: intro + Draf 5 up to 123.2 s (unchanged) + ending with a 0.4 s dissolve
ffmpeg -v error -y -framerate 30 -i "$S/fi/%04d.jpg" -i "$D/../mcorp-montaj-v2/out/Draf5_Montaj_MCORP_2026.mp4" -framerate 30 -i "$S/fe/%04d.jpg" -i "$S/full.wav" -filter_complex "[0:v]$P,setsar=1,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=3708,setpts=PTS-STARTPTS,$P,setsar=1,fps=30,settb=1/30[b];[2:v]trim=end_frame=$N,$P,setsar=1,setpts=PTS-STARTPTS,fps=30,settb=1/30[c];[b][c]xfade=transition=fade:duration=0.4:offset=123.2[d];[a]settb=1/30[a2];[a2][d]concat=n=2:v=1[v]" -map "[v]" -map 3:a -crf 19 $X "$D/out/Draf6_Montaj_MCORP_2026_3D_MASTER.mp4"
