"""Maket putih Menara MITC / Perbadanan Melaka, dimodelkan mengikut 9 foto dron (skala lebih kurang dalam meter). Asalan: penjuru depan kiri menara, depan = -y."""
import bpy

def _kotak():
    V, F = [], []
    def k(x0, x1, y0, y1, z0, z1):
        n = len(V); V.extend([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        F.extend([tuple(n + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))])
    return V, F, k

def bahan(jauh0=70, jauh1=270, kabus=.72, langit=(.90, .925, .96)):
    m = bpy.data.materials.new('maket'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.66, .69, .74, 1); p.inputs['Roughness'].default_value = .75; p.inputs['Specular IOR Level'].default_value = .2
    c = t.nodes.new('ShaderNodeCameraData'); r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = jauh0; r.inputs[2].default_value = jauh1; r.inputs[3].default_value = .0; r.inputs[4].default_value = kabus
    e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*langit, 1); x = t.nodes.new('ShaderNodeMixShader')
    t.links.new(c.outputs['View Distance'], r.inputs[0]); t.links.new(r.outputs[0], x.inputs[0]); t.links.new(p.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], t.nodes['Material Output'].inputs[0]); return m

def bina():
    V, F, k = _kotak(); W, D, P0, FL = 24., 34., 11., 4.2; T = P0 + 9 * FL
    k(2.2, W, 2.2, D, 0, T + .2)                                     # teras
    tk = lambda a, b: [(u, u + 1.1, .35) for u in [.9 + 2.1 * i for i in range(16)] if a <= u <= b]
    for n in range(9):
        b0 = P0 + n * FL; hi = n >= 7; z0, z1 = b0 + (.8 if hi else 1.2), b0 + (3.5 if hi else 3.1)
        # depan: tiga jalur, balkoni di tengah setinggi hampir satu tingkat
        for a, b, w in ((0, 8.4, [(.9, 2.0), (3.0, 4.1), (5.1, 6.2)]), (16.6, W, [(18.2, 19.3), (20.2, 21.3), (22.1, 23.2)])):
            k(a, b, 0, 2.2, b0, z0); k(a, b, 0, 2.2, z1, b0 + FL); u = a
            for s, e in w: k(u, s, 0, 2.2, z0, z1); k(s, e, .4, 2.2, z0, z1); k((s + e) / 2 - .06, (s + e) / 2 + .06, .2, .4, z0, z1); u = e
            k(u, b, 0, 2.2, z0, z1)
        k(8.4, 16.6, 0, 2.2, b0 + FL - .75, b0 + FL)
        for a in (12.0,): k(a, a + .9, 0, 2.2, b0, b0 + FL)
        k(8.4, 9.0, 0, 2.2, b0, b0 + FL); k(16.1, 16.6, 0, 2.2, b0, b0 + FL)
        for a, b in ((9.0, 12.0), (12.9, 16.1)): k(a, b, .1, .2, b0 + .95, b0 + 1.05); k(a + .5, b - .5, 2.05, 2.2, b0 + .3, b0 + 2.9)
        # sisi kiri: 16 tingkap; empat tingkat bawah ada tiga petak dalam
        for a, b in (((0, 13.4), (23.6, D)) if n < 4 else ((0, D),)):
            k(0, 2.2, a, b, b0, z0); k(0, 2.2, a, b, z1, b0 + FL); u = a
            for s, e, _ in tk(a, b - 1.2): k(0, 2.2, u, s, z0, z1); k(.4, 2.2, s, e, z0, z1); k(.2, .4, (s + e) / 2 - .06, (s + e) / 2 + .06, z0, z1); u = e
            k(0, 2.2, u, b, z0, z1)
        if n < 4:
            k(0, 2.2, 13.4, 23.6, b0 + FL - .7, b0 + FL)
            for u in (16.4, 20.0): k(0, 2.2, u, u + .8, b0, b0 + FL)
    k(0, W, 0, .5, T, T + 1.3); k(0, .5, 0, D, T, T + 1.3); k(W - .5, W, 0, D, T, T + 1.3); k(0, W, D - .5, D, T, T + 1.3)
    # podium dengan pilaster
    k(-.35, W + .35, -.35, 0, P0 - .9, P0); k(-.35, 0, -.35, D, P0 - .9, P0); k(0, W, .5, 2.2, 3.4, P0); k(.4, 2.2, .5, D, 0, P0)
    for i in range(9): u = i * (W - .9) / 8; k(u, u + .9, -.35, .5, 0, P0 - .9); i < 8 and [k(u + 1.35, u + 2.45, .38, .52, a, b) for a, b in ((7.0, 8.9), (3.9, 5.3))]
    for i in range(16): k(.2, .4, .9 + 2.1 * i, 2.0 + 2.1 * i, 7.3, 8.8)
    # rangka bumbung bentuk L
    R = T + 3.6
    for x in (-1.6, 3.4): k(x, x + .5, -1.6, D - 6, R, R + .9)
    for y in (-1.6, 2.6): k(-1.6, 17, y, y + .5, R, R + .9)
    for i in range(9): k(-1.6, 3.9, 1.6 + i * 3.1, 2.0 + i * 3.1, R + .1, R + .7)
    for i in range(4): k(4.5 + i * 3.8, 4.9 + i * 3.8, -1.6, 3.1, R + .1, R + .7)
    for x, y in ((.6, .6), (.6, 12), (.6, 24), (12, .6)): k(x, x + .7, y, y + .7, T, R)
    k(9, 17, 4, 10, T, T + 3.2)
    # anjung depan
    cx, cy, cw, cd = -9., -24., 25., 20.
    k(cx, cx + cw, cy, cy + cd, 5.6, 7.2); k(cx - .7, cx + cw + .7, cy - .7, cy + cd + .7, 7.2, 8.2)
    for a in ((cx, cx + cw, cy, cy + .6), (cx, cx + cw, cy + cd - .6, cy + cd), (cx, cx + .6, cy, cy + cd), (cx + cw - .6, cx + cw, cy, cy + cd)): k(*a, 8.2, 10.4)
    for x in (cx, cx + cw - 2.2):
        for y in (cy, cy + cd - 2.2): k(x, x + 2.2, y, y + 2.2, 0, 5.6)
    k(cx + 6, cx + cw - 2, cy + cd, 0, 5.4, 6.4)
    # dewan kiri dan blok rendah kanan
    k(-70, -17, -10, 30, 0, 17.5); k(-71, -16.3, -10.8, 31, 17.5, 18.3); k(-45, -44.4, -10.5, -10, 0, 17.5); k(-28, -17.6, -10.4, -10, 0, 17.5); k(-17, 0, 16, 32, 0, 8.5)
    k(W, W + 34, 8, 34, 0, 5.2); k(W, W + 35, 7, 35, 5.2, 5.9); k(W, W + 26, -1, 2, 4.2, 4.8)
    for i in range(7): k(W + 3 + i * 3.6, W + 3.6 + i * 3.6, -.8, -.2, 0, 4.2)
    me = bpy.data.meshes.new('maket'); me.from_pydata(V, [], F); me.materials.append(bahan()); o = bpy.data.objects.new('maket', me); bpy.context.scene.collection.objects.link(o)
    return o
