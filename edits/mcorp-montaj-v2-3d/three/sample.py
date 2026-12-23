"""Samples the Melaka model into LiDAR points for three.js.
python sample.py city|hq|ship  ->  data/NAME.pts (x,y,z,brightness; grouped in shuffled chunks), NAME.json (chunks), NAME.tri (surfaces)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, melaka as M
from melaka import *
rng = np.random.default_rng(1); H = os.path.dirname(os.path.abspath(__file__))
def export(name, dens, edge, skip=lambda o: False, cut=None, cell=80):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []; T = []; cache = {}
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'FONT') or o.name.startswith(('sea', 'back', 'hills')) or skip(o): continue
        k = o.data.name
        if k not in cache:
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); v = np.array([x.co for x in me.vertices]).reshape(-1, 3); t = np.array([x.vertices for x in me.loop_triangles]).reshape(-1, 3); e = np.array([x.vertices for x in me.edges]).reshape(-1, 2); cache[k] = v, t, e; o.evaluated_get(dg).to_mesh_clear()
        v, t, e = cache[k]
        if not len(t): continue
        mw = np.array(o.matrix_world); w = v@mw[:3, :3].T+mw[:3, 3]; a, b, c = w[t[:, 0]], w[t[:, 1]], w[t[:, 2]]; ar = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2
        soft = k.startswith(('tree', 'palm')); gnd = k.startswith(('ground', 'site', 'plaza')); d = dens*(.3 if gnd else .6 if soft else 1)
        n = rng.poisson(min(ar.sum()*d, 260000)); i = rng.choice(len(t), n, p=ar/ar.sum()); r1, r2 = np.sqrt(rng.random(n))[:, None], rng.random(n)[:, None]
        q = a[i]*(1-r1)+b[i]*r1*(1-r2)+c[i]*r1*r2; P.append(np.c_[q, rng.uniform(.12, .42, n)*(.6 if gnd else 1)])
        if not soft:
            T.append(np.stack([a, b, c], 1).reshape(-1, 3))
            if not gnd and not k.startswith(('beca', 'lamp')) and not (k[0] == 'p' and k[1].isdigit()):
                x, y = w[e[:, 0]], w[e[:, 1]]; L = np.linalg.norm(y-x, axis=1); m = int(min(L.sum()*edge*min(1, L.mean()/1.2)**1.3*(.12 if o.type == 'FONT' else 1), 90000)); j = rng.choice(len(e), m, p=L/L.sum()); u = rng.random(m)[:, None]; P.append(np.c_[x[j]*(1-u)+y[j]*u, rng.uniform(.7, 1.1, m)])
    P = np.concatenate(P); T = np.concatenate(T); f = lambda q: np.c_[q[:, 0], q[:, 2], -q[:, 1], q[:, 3:]]; P, T = f(P), f(T)
    if cut is not None: P = P[P[:, 2] < cut]; T = T.reshape(-1, 3, 3).copy(); T = T[T[:, :, 2].min(1) < cut]; T[:, :, 2] = np.minimum(T[:, :, 2], cut); T = T.reshape(-1, 3)
    P = P[rng.permutation(len(P))]; key = np.floor(P[:, 0]/cell).astype(int)*10000+np.floor(P[:, 2]/cell).astype(int); o = np.argsort(key, kind='stable'); P, key = P[o], key[o]
    st = np.r_[0, np.flatnonzero(np.diff(key))+1, len(P)]; ch = [[int(a), int(b-a), *[round(float(x), 1) for x in (P[a:b, :3].min(0)+P[a:b, :3].max(0))/2]] for a, b in zip(st, st[1:])]
    json.dump(ch, open(f'{H}/data/{name}.json', 'w')); P.astype('<f4').tofile(f'{H}/data/{name}.pts'); T.astype('<f4').tofile(f'{H}/data/{name}.tri'); print(name, len(P), 'points', len(T)//3, 'tris', len(ch), 'chunks', T.min(0), T.max(0))
M.reset(); atmosphere(); palette()
if sys.argv[1] == 'city': city(420); export('city', 5, 8, lambda o: o.name.startswith('tower') and abs(o.location.x) < 150 and o.location.y < 820)      # clear the site at the river's end for the HQ
elif sys.argv[1] == 'hq': hq(60); export('hq', 30, 75, cut=75)
else: put(m_ship()); export('ship', 60, 70)
