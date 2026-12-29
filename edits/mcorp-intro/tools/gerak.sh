#!/bin/bash
# gerak.sh KELUAR : render semua syot berturutan (boleh sambung semula; bingkai siap dilangkau)
cd "$(dirname "$0")/.."; for x in "A 0-262" "D 0-354" "C 0-150" "B 0-66" "E3 0-210" "E1 0-124" "E2 0-134"; do set -- $x "$1"; for c in 1 2 3; do python3 blender/gerak.py $1 "$3" $2 67 14 2>&1 | grep -E '^(A|B|C|D|E[123]) [0-9]|Error:' ; done; done; echo SIAP
