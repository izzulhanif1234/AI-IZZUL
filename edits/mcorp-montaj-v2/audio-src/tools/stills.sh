#!/bin/bash
# usage: stills.sh outdir frame1 frame2 ...
cd /home/user/mcorp-montaj
out=$1; shift; mkdir -p $out
for fr in "$@"; do npx remotion still Montaj $out/f$fr.jpg --frame=$fr --scale=0.5 --log=error >/dev/null 2>&1 || echo "fail $fr"; done
