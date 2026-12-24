#!/bin/bash
# peta.sh KELUAR PCT SPP ADEGAN... : render dua serentak
o=$1 p=$2 s=$3; shift 3; cd "$(dirname "$0")/.."; mkdir -p "$o"; printf '%s\n' "$@" | xargs -P2 -I{} sh -c "python3 blender/peta.py {} $o/{}.jpg $p $s 2>&1 | grep -vE 'Deprec|use_nodes|CUEW|^\$' | tail -3"
