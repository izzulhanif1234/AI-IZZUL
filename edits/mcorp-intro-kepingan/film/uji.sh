#!/bin/bash
# uji.sh WORK filem N bingkai,... keluaran.jpg [lajur]
S=$1; O=$S/kp/uj_$2; rm -rf $O; cd $(dirname $0); for i in 0 1 2; do timeout 105 node render.mjs $S $2 $O $i/3 $3 $4 & done; wait; montage $(ls $O/*.jpg) -tile ${6:-4}x -geometry 620x+3+3 $5
