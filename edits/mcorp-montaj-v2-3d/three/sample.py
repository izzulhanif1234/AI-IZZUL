"""Samples the Melaka model into LiDAR points: data/NAME.pts (x,y,z,brightness) and an occluder mesh data/NAME.tri."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, melaka as M
from melaka import *
rng = np.random.default_rng(1); H = os.path.dirname(os.path.abspath(__file__))
def export(name, dens, edge):
    dg = bpy.context.evaluated_depsgraph_get(); P = []; T = []; cache = {}
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'FONT') or o.name.startswith(('sea', 'back', 'hills')): continue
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
    P = np.concatenate(P); T = np.concatenate(T); f = lambda q: np.c_[q[:, 0], q[:, 2], -q[:, 1], q[:, 3:]]
    f(P).astype('<f4').tofile(f'{H}/data/{name}.pts'); f(T).astype('<f4').tofile(f'{H}/data/{name}.tri'); print(name, len(P), 'points', len(T)//3, 'tris')
if sys.argv[1] == 'city':
    M.reset(); atmosphere(); palette(); city(420); export('city', 5, 8)
else:
    M.reset(); atmosphere(); palette(); hq(60); export('hq', 42, 75)
