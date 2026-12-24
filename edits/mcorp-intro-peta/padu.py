"""python padu.py KF2 PT: cantum serpihan lambang logo yang sewarna menjadi satu badan utuh (dipakai selepas animasi bercantum tamat)."""
import json, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
K, PT = sys.argv[1:3]; k = json.load(open(K+'/bentuk.json'))['logo']; G = {}
for j, w, p in k:
    if j == 'lambang': G.setdefault(w, []).append(Polygon(p[0], p[1:]).buffer(1.0, join_style=2))
o = []
for w, a in G.items():
    u = unary_union(a).buffer(-1.0, join_style=2).simplify(.35)
    for q in getattr(u, 'geoms', [u]): o.append(['lambang', w, [[list(c) for c in r.coords[:-1]] for r in (q.exterior, *q.interiors)]])
json.dump(o, open(PT+'/logo_padu.json', 'w')); print([(w, [len(r) for r in p]) for _, w, p in o])
