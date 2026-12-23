#!/bin/bash
# uji.sh WORK N nombor,... keluaran.jpg [lajur] [skala] [proses]
S=$1; O=$S/pt/uji; rm -rf $O; cd $(dirname $0); n=${7:-3}; for i in $(seq 0 $((n-1))); do R=${6:-.5} timeout 170 node render.mjs $S x $O $i/$n $2 $3 & done; wait; montage $(ls $O/*.jpg) -tile ${5:-2}x -geometry 960x+3+3 $4
