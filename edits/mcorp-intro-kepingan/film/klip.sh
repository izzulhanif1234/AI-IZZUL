#!/bin/bash
# klip.sh WORK filem N OUT proses   (semua bingkai, boleh disambung)
cd $(dirname $0); for i in $(seq 0 $(($5-1))); do node render.mjs $1 $2 $4 $i/$5 $3 & done; wait
