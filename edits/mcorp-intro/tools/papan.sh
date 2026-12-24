#!/bin/bash
# papan.sh BAHAN BABAK OUT PERATUS SPP : satu gambar storyboard (pembantu sinema.py + papan_babak.py)
D="$(cd "$(dirname "$0")/.." && pwd)"; T="$D/blender/_papan_$2.py"
python3 - "$D" "$2" "$T" <<'PY'
import sys
D,shot,T=sys.argv[1:]; k=open(D+'/blender/sinema.py').read(); a=k.index("if shot=='jalan':") if k.index("if shot=='jalan':")<k.index('def licin') else k.index('def licin'); t=k.index("FOK=globals()")
h=k[:min(a,k.index('def licin'))].replace("M['sinema'][shot]","(0,10)"); open(T,'w').write(h+open(D+'/blender/papan_babak.py').read()+k[t:])
PY
BAHAN="$1" python3 "$T" "$2" "$3/$2" 0 "$4" "$5"; mv "$3/$2/0000.jpg" "$3/$2.jpg" && rmdir "$3/$2"; rm -f "$T"
