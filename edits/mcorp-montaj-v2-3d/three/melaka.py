"""Procedural miniature Melaka for the MCORP montage intro/ending (Blender bpy, Cycles)."""
import bpy, math, random, addon_utils
from mathutils import Vector, Matrix
addon_utils.enable('cycles')
R = random.Random(7)
pi = math.pi

def rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in c)

# ---------- shared atmosphere: distance haze + blue "3D scan" sweep ----------
def atmosphere(fog='#f0c08a', dist=900, strength=1.0, scan=None):
    g = bpy.data.node_groups.new('ATMO', 'ShaderNodeTree')
    g.interface.new_socket('In', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Out', in_out='OUTPUT', socket_type='NodeSocketShader')
    n, l = g.nodes, g.links
    i, o = n.new('NodeGroupInput'), n.new('NodeGroupOutput')
    def M(op, a, b=None, clamp=False):
        m = n.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[k].default_value = v
            else: l.new(v, m.inputs[k])
        return m.outputs[0]
    cam = n.new('ShaderNodeCameraData')
    f = M('SUBTRACT', 1, M('EXPONENT', M('DIVIDE', cam.outputs['View Distance'], -dist)))
    lp = n.new('ShaderNodeLightPath')
    f = M('MULTIPLY', f, lp.outputs['Is Camera Ray'])
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rgb(fog), 1); e.inputs[1].default_value = strength
    mx = n.new('ShaderNodeMixShader'); l.new(f, mx.inputs[0]); l.new(i.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if scan:   # (origin, direction, softness): side past the plane is hologram
        org, d, soft = scan
        geo = n.new('ShaderNodeNewGeometry')
        dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
        l.new(geo.outputs['Position'], dot.inputs[0]); dot.inputs[1].default_value = d
        s = M('SUBTRACT', dot.outputs['Value'], Vector(org).dot(Vector(d)))
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .06
        l.new(geo.outputs['Position'], nz.inputs['Vector'])
        s = M('ADD', s, M('MULTIPLY', M('SUBTRACT', nz.outputs[0], .5), 14))
        fac = M('DIVIDE', s, soft, True)
        edge = M('EXPONENT', M('MULTIPLY', M('ABSOLUTE', M('DIVIDE', s, .9)), -1))
        w = n.new('ShaderNodeWireframe'); w.use_pixel_size = True; w.inputs[0].default_value = 1.1
        v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.2
        l.new(geo.outputs['Position'], v.inputs['Vector'])
        dots = M('LESS_THAN', v.outputs['Distance'], .17)
        sp = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sp.inputs[0]); grid = None
        for ax in sp.outputs:
            ln = M('GREATER_THAN', M('FRACT', M('ADD', M('MULTIPLY', ax, .8), .37)), .955); grid = ln if grid is None else M('MAXIMUM', grid, ln)
        fr = n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .3
        near = M('EXPONENT', M('DIVIDE', cam.outputs['View Distance'], -420))
        val = M('ADD', M('MULTIPLY', w.outputs[0], .75), M('MULTIPLY', dots, 1.1))
        val = M('ADD', val, M('MULTIPLY', fr.outputs['Facing'], .3)); val = M('ADD', val, M('MULTIPLY', grid, .28))
        val = M('ADD', M('MULTIPLY', M('ADD', val, .02), near), M('MULTIPLY', edge, 0))
        he = n.new('ShaderNodeEmission'); he.inputs[0].default_value = (.035, .27, 1, 1); l.new(val, he.inputs[1])
        ms = n.new('ShaderNodeMixShader'); l.new(fac, ms.inputs[0]); l.new(out, ms.inputs[1]); l.new(he.outputs[0], ms.inputs[2])
        ee = n.new('ShaderNodeEmission'); ee.inputs[0].default_value = (.25, .7, 1, 1); l.new(M('MULTIPLY', edge, 1.7), ee.inputs[1])
        ad = n.new('ShaderNodeAddShader'); l.new(ms.outputs[0], ad.inputs[0]); l.new(ee.outputs[0], ad.inputs[1])
        out = ad.outputs[0]
    l.new(out, o.inputs[0])

MATS = {}
def mat(name, col, rough=.75, metal=0, emit=0, var=.12, scale=.6, bump=.15, tiles=None, coat=0, alpha=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']; c = rgb(col)
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    geo = n.new('ShaderNodeNewGeometry'); nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
    r.color_ramp.elements[0].color = (*[x*(1-2.2*var) for x in c], 1)
    r.color_ramp.elements[1].color = (*[min(1, x*(1+var)) for x in c], 1)
    l.new(nz.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs['Base Color'])
    h = nz.outputs[0]
    if tiles:
        w = n.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = tiles; w.inputs['Distortion'].default_value = .4
        w.bands_direction = 'Y'; l.new(tc.outputs['Object'], w.inputs['Vector']); h = w.outputs[1]; bump = .7
    if bump:
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .12
        l.new(h, b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
    if emit:
        p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emit
    wrap(m); MATS[name] = m; return m

def wrap(m):
    g = bpy.data.node_groups.get('ATMO')
    if not g: return
    n, l = m.node_tree.nodes, m.node_tree.links
    o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket
    x = n.new('ShaderNodeGroup'); x.node_tree = g; l.new(src, x.inputs[0]); l.new(x.outputs[0], o.inputs[0])

NIGHT = False
def palette(night=False):
    global NIGHT; NIGHT = night
    mat('red', '#a8301f', .8); mat('reddk', '#6e1c14', .7); mat('white', '#efe6d6', .7, var=.06); mat('stone', '#8b7355', .95, var=.3, scale=.5, bump=.6)
    mat('stonedk', '#4e4031', .95, var=.3); mat('roof', '#8c4a2c', .85, tiles=1.6); mat('roofdk', '#5c3524', .85, tiles=1.6)
    mat('gold', '#e0a63a', .28, .9, var=.05, bump=.03); mat('blue', '#2f6fa5', .35, var=.1); mat('dark', '#1d1613', .6)
    mat('wood', '#6b3d20', .6, var=.25, scale=.9); mat('wooddk', '#3b2012', .55, var=.25); mat('thatch', '#4d3a28', .95, tiles=2.5)
    mat('pave', '#b98d6c', .9, var=.15, scale=.3); mat('road', '#77675a', .9); mat('grass', '#6c7f35', .95, var=.3, scale=.08)
    mat('sand', '#d6b27a', .95); mat('leaf1', '#4d6b2a', .8, var=.3, scale=1.5); mat('leaf2', '#7a8a30', .8, var=.3, scale=1.5)
    mat('leaf3', '#c98a2e', .8, var=.3, scale=1.5); mat('leaf4', '#c8436a', .8, var=.3, scale=1.5); mat('leaf5', '#2f5630', .8, var=.3, scale=1.5)
    mat('trunk', '#5a4030', .9); mat('sail', '#eadcbc', .85, var=.08); mat('glass', '#ffc56b', .3, emit=9 if night else .5)
    mat('lamp', '#ffb14d', .3, emit=40 if night else 6); mat('teal', '#3f8f8a', .6); mat('conc', '#d9cfc0', .7, var=.06)
    for i, c in enumerate(['#e3b04b', '#d98c5f', '#7fa89a', '#efe0c2', '#c65b4a', '#8fb0c4', '#d9a6a0', '#b7a45e', '#f0d9a8', '#5f8a78']): mat(f'w{i}', c, .85)
    for i, c in enumerate(['#d2343f', '#ffd23f', '#ff7fb0', '#3fa7d6', '#ffffff', '#7bd389']): mat(f'f{i}', c, .5, bump=0)

# ---------- mesh builder ----------
class B:
    def __init__(s): s.v, s.f, s.m, s.names = [], [], [], []
    def mi(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def add(s, vs, fs, m):
        k = len(s.v); s.v += [tuple(v) for v in vs]; i = s.mi(m)
        for f in fs: s.f.append([k+x for x in f]); s.m.append(i)
    def box(s, x, y, z, w, d, h, m, taper=0):       # centred x,y ; base z
        a, b, t = w/2, d/2, 1-taper
        vs = [(x+i*a*q, y+j*b*q, z+e) for e, q in ((0, 1), (h, t)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def poly(s, pts, y0, y1, m):                     # xz outline extruded along y (ccw from front)
        n = len(pts); vs = [(p[0], y0, p[1]) for p in pts]+[(p[0], y1, p[1]) for p in pts]
        s.add(vs, [list(range(n)), list(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)], m)
    def polyx(s, pts, x0, x1, m):                    # yz outline extruded along x
        n = len(pts); vs = [(x0, *p) for p in pts]+[(x1, *p) for p in pts]
        s.add(vs, [list(range(n-1, -1, -1)), list(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], m)
    def lathe(s, x, y, prof, m, n=24, rot=0):        # prof: (radius,z)
        vs = [(x+r*math.cos(2*pi*i/n+rot), y+r*math.sin(2*pi*i/n+rot), z) for r, z in prof for i in range(n)]
        s.add(vs, [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]+[list(range(n))[::-1], [(len(prof)-1)*n+i for i in range(n)]], m)
    def rod(s, a, b, r, m, n=8):
        a, b = Vector(a), Vector(b); q = (b-a).to_track_quat('Z', 'Y'); L = (b-a).length
        vs = [a+q @ Vector((r*math.cos(2*pi*i/n), r*math.sin(2*pi*i/n), e)) for e in (0, L) for i in range(n)]
        s.add(vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[list(range(n))[::-1], list(range(n, 2*n))], m)
    def arch(s, x, z, w, h, y0, y1, m, k=10):        # solid round-headed panel
        r = w/2; p = [(x-r, z), (x+r, z)]+[(x+r*math.cos(t*pi/k), z+h-r+r*math.sin(t*pi/k)) for t in range(k+1)]
        s.poly(p, y0, y1, m)
    def gable(s, x, y, z, w, d, h, m, over=.6):      # ridge along x
        a, b = w/2+over, d/2+over
        s.polyx([(y-b, z), (y-b, z+.25), (y, z+h+.25), (y+b, z+.25), (y+b, z), (y, z+h-.1)], x-a, x+a, m)
        s.polyx([(y-d/2, z), (y+d/2, z), (y, z+h-.1)], x-w/2, x+w/2, 'white')
    def hip(s, x, y, z, w, d, h, m, over=.8):
        a, b = w/2+over, d/2+over; r = max(0, a-b)
        s.add([(x-a, y-b, z), (x+a, y-b, z), (x+a, y+b, z), (x-a, y+b, z), (x-r, y, z+h), (x+r+.01, y, z+h)],
              [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], m)
    def ball(s, x, y, z, r, m, n=10):
        s.lathe(x, y, [(max(.001, r*math.sin(pi*i/(n//2+1))), z-r*math.cos(pi*i/(n//2+1))) for i in range(n//2+2)], m, n)
    def mesh(s, name, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for n in s.names: me.materials.append(MATS[n])
        me.polygons.foreach_set('material_index', s.m)
        if smooth: me.polygons.foreach_set('use_smooth', [True]*len(s.f))
        me.validate(); me.update(); return me

COLL = None
def put(me, x=0, y=0, z=0, rot=0, s=1):
    o = bpy.data.objects.new(me.name, me); o.location = (x, y, z); o.rotation_euler = (0, 0, rot)
    o.scale = s if isinstance(s, tuple) else (s, s, s)
    (COLL or bpy.context.scene.collection).objects.link(o); return o
def text(body, x, y, z, size, m, rot=(pi/2, 0, 0), ext=.04, font=None):
    c = bpy.data.curves.new(body, 'FONT'); c.body = body; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    c.materials.append(MATS[m]); o = bpy.data.objects.new(body, c); o.location = (x, y, z); o.rotation_euler = rot
    (COLL or bpy.context.scene.collection).objects.link(o); return o

# ---------- landmarks (front faces -y) ----------
def m_church():
    b = B(); b.box(0, 14, 0, 15, 28, 10, 'red'); b.box(0, 14, 0, 15.6, 28.6, .8, 'stone')
    b.v; b2 = [(-(7.5+.8), 10), (7.5+.8, 10), (0, 15.5)]
    b.poly(b2, 1, 28.6, 'roof')
    g = [(-7.8, 0), (7.8, 0), (7.8, 10)]
    g += [(7.8-2.6*math.sin(t*pi/12), 10+2.6*(1-math.cos(t*pi/12))) for t in range(1, 7)]
    g += [(5.2-2.2*math.sin(t*pi/12), 12.6+2.4*(1-math.cos(t*pi/12))) for t in range(1, 7)]
    g += [(2.6, 15), (2.6, 16)]; g += [(-x, z) for x, z in g[:1:-1]]
    b.poly(g, -.5, .7, 'red')
    ed = [p for p in g[2:]]
    for p, q in zip(ed, ed[1:]): b.rod((p[0], -.2, p[1]), (q[0], -.2, q[1]), .22, 'white', 6)
    b.box(0, .1, 16, 4.4, 1.6, .4, 'white')                       # belfry
    for x in (-1.5, 1.5): b.box(x, .1, 16.4, .8, 1.2, 2.6, 'red')
    b.poly([(-2.2, 19), (2.2, 19), (0, 20.8)], -.7, .9, 'red'); b.ball(0, .1, 17.9, .55, 'gold')
    b.box(0, .1, 20.7, .22, .22, 2, 'white'); b.box(0, .1, 21.7, 1.2, .22, .22, 'white')
    for x in (-5.4, 5.4):
        b.arch(x, 2, 2.5, 5.4, -.62, -.4, 'white'); b.arch(x, 2.25, 1.9, 4.85, -.72, -.4, 'dark')
        for k in range(1, 5): b.box(x, -.74, 2.2+k, 1.9, .06, .1, 'white')
    b.box(0, -2, 0, 6.4, 3.4, 6.2, 'red'); b.poly([(-3.6, 6.2), (3.6, 6.2), (0, 8.4)], -4, 0, 'red')
    b.rod((-3.6, -4, 6.25), (0, -4, 8.45), .18, 'white', 6); b.rod((3.6, -4, 6.25), (0, -4, 8.45), .18, 'white', 6)
    b.arch(0, 0, 3.8, 5.3, -3.85, -3.6, 'white'); b.arch(0, 0, 3.1, 4.9, -3.95, -3.6, 'wooddk')
    for s in (-1, 1):
        b.box(s*2.95, -3.75, 0, .6, .3, 6.2, 'white')
        for y in range(5, 28, 5): b.box(s*7.55, y, 2.5, .2, 1.8, 5, 'white'); b.box(s*7.62, y, 2.8, .2, 1.3, 4.4, 'dark')
    b.box(0, -.75, 9.3, .3, .3, 2.6, 'white'); b.box(0, -.75, 10.7, 1.5, .3, .3, 'white')
    return b.mesh('church')
def church(x, y, z=0, rot=0):
    o = put(m_church(), x, y, z, rot)
    for t, h, s in (('CHRIST CHURCH', 13.6, .8), ('MELAKA', 12.5, .75)):
        q = text(t, 0, -.56, h, s, 'white'); q.parent = o
    return o
def m_stadthuys(L=46):
    b = B(); b.box(0, 7, 0, L, 14, 12, 'red'); b.box(0, 7, 0, L+.6, 14.6, 1, 'stone'); b.hip(0, 7, 12, L, 14, 6.5, 'roof')
    b.box(0, 7, 5.9, L+.3, 14.3, .35, 'white'); b.box(0, 7, 11.6, L+.6, 14.6, .5, 'white')
    n = int(L/4)
    for i in range(n):
        x = -L/2+L*(i+.5)/n
        for z in (2, 7.4):
            b.box(x, -.05, z, 1.9, .2, 3, 'white'); b.box(x, -.12, z+.15, 1.55, .2, 2.7, 'reddk'); b.box(x, -.24, z+.15, .1, .06, 2.7, 'white'); b.box(x, -.24, z+1.5, 1.55, .06, .1, 'white')
    b.arch(0, .6, 3, 4.6, -.4, 0, 'white'); b.arch(0, .6, 2.4, 4.2, -.5, 0, 'wooddk')
    for k in range(5): b.box(0, -1-k*.45, 0, 6+k*.6, .5, 1-k*.2, 'stone')
    return b.mesh('stadthuys')
def m_clock():
    b = B(); b.box(0, 0, 0, 5.4, 5.4, .8, 'stone'); b.box(0, 0, .8, 4.4, 4.4, 5, 'red'); b.box(0, 0, 5.8, 5, 5, .4, 'white')
    b.box(0, 0, 6.2, 3.9, 3.9, 3.6, 'red'); b.box(0, 0, 9.8, 4.5, 4.5, .35, 'white'); b.box(0, 0, 10.1, 3.5, 3.5, 3, 'red')
    b.box(0, 0, 13.1, 4.3, 4.3, .35, 'white'); b.hip(0, 0, 13.4, 3.6, 3.6, 2.4, 'roof', .5); b.rod((0, 0, 15.6), (0, 0, 17), .09, 'gold')
    m2 = B()
    for k in range(4):
        q = Matrix.Rotation(k*pi/2, 4, 'Z'); t = B()
        t.arch(0, .8, 2, 3.9, -2.3, -2.15, 'white'); t.arch(0, .8, 1.5, 3.5, -2.4, -2.15, 'reddk')
        t.arch(0, 6.8, 1.4, 2.4, -2.05, -1.9, 'white'); t.arch(0, 6.9, 1, 2.1, -2.12, -1.9, 'dark')
        t.poly([(1.15*math.cos(a*pi/12), 11.6+1.15*math.sin(a*pi/12)) for a in range(24)], -1.85, -1.7, 'white')
        t.box(0, -1.9, 11.6, .1, .05, .85, 'dark'); t.box(.3, -1.9, 11.55, .6, .05, .1, 'dark')
        b.add([q @ Vector(v) for v in t.v], [], 'red'); base = len(b.v)-len(t.v)
        for f, mi in zip(t.f, t.m): b.f.append([base+i for i in f]); b.m.append(b.mi(t.names[mi]))
    return b.mesh('clock')
def m_famosa():
    b = B(); W, H, D, r, sp = 13, 10.5, 9, 2.3, 2.6
    k = 16; arc = [(r*math.cos(pi*t/k), sp+r*math.sin(pi*t/k)) for t in range(k+1)]
    for s in (1, -1):
        half = [(r, 0), (W/2, 0), (W/2, H-1.2), (W/2-1.4, H-.4), (3, H), (0, H+.3)]+[(p[0], p[1]) for p in arc[:k//2+1][::-1]]
        pts = [(s*x, z) for x, z in half]
        b.poly(pts if s > 0 else pts[::-1], -D/2, D/2, 'stone')
        for x in (3.2, 5.6): b.box(s*x, -D/2-.2, 0, .9, .6, 6.3, 'stone', .04)
        b.box(s*4.4, -D/2-.3, 6.2, 4, .8, .5, 'stonedk')
    R2 = random.Random(3)
    for t in range(11):                                             # voussoirs
        a = pi*(t+.5)/11; c = Vector((0, 0, sp)); q = Matrix.Rotation(-(a-pi/2), 4, 'Y')
        bb = B(); bb.box(0, -D/2-.06, r-.02, .64, .3, 1.15, 'stonedk', -.42); b.add([c+(q @ Vector(v)) for v in bb.v], bb.f, 'stonedk' if t % 2 else 'stone')
    b.box(0, -D/2-.25, 6.3, 3.6, .5, 2.9, 'stonedk'); b.box(0, -D/2-.42, 6.5, 3, .4, 2.4, 'stone')     # crest
    b.lathe(0, -D/2-.6, [(.01, 6.9), (.8, 7.2), (.9, 7.8), (.5, 8.4), (.01, 8.6)], 'stonedk', 12)
    for i in range(70):
        s = R2.choice((-1, 1)); b.box(s*R2.uniform(2.6, 6), -D/2-.02, R2.uniform(.2, 9), R2.uniform(.6, 1.4), .07, R2.uniform(.3, .5), R2.choice(('stone', 'stonedk', 'stone')))
    for i in range(16): b.box(R2.uniform(-6, 6), R2.uniform(-4, 4), H-1, R2.uniform(1, 2.4), R2.uniform(1, 2.4), R2.uniform(.8, 1.8), R2.choice(('stone', 'stonedk')))
    return b.mesh('famosa')
def m_masjid():
    b = B(); b.box(0, 0, 1.6, 46, 46, 1.2, 'conc')
    for i in range(-3, 4):
        for j in range(-3, 4): b.lathe(i*7, j*7, [(.55, -3), (.55, 1.7)], 'conc', 10)
    b.box(0, 0, 2.8, 30, 30, 9, 'white'); b.box(0, 0, 11.6, 32, 32, .8, 'conc')
    b.lathe(0, 0, [(11, 12.4), (11, 15.4), (11.5, 15.5), (11.5, 16)], 'white', 40)
    for i in range(20): a = 2*pi*i/20; b.box(11.05*math.cos(a), 11.05*math.sin(a), 12.9, 1.1, 1.1, 2, 'glass')
    b.lathe(0, 0, [(10.8*math.cos(t*pi/24)**.85 if t < 12 else .05, 16+10.5*math.sin(t*pi/24)) for t in range(13)], 'gold', 48)
    b.rod((0, 0, 26), (0, 0, 30), .16, 'gold'); b.ball(0, 0, 27.5, .5, 'gold')
    for k in range(4):
        q = Matrix.Rotation(k*pi/2, 4, 'Z'); t = B()
        t.arch(0, 2.8, 14, 13.5, -17, -14.8, 'white', 20); t.arch(0, 2.8, 11, 11.8, -17.2, -14.8, 'blue', 20); t.arch(0, 2.8, 5, 7, -17.4, -14.8, 'glass', 16)
        for x in (-3.6, 3.6): t.box(x, -17.35, 2.8, .3, .3, 9.6, 'white')
        for x in (-11.5, 11.5): t.arch(x, 3.4, 3.6, 6.6, -15.3, -14.8, 'conc'); t.arch(x, 3.4, 2.8, 6, -15.4, -14.8, 'glass')
        t.lathe(17, -17, [(3, 2.8), (3, 10.5), (3.4, 10.6), (3.4, 11.2)], 'white', 8); t.lathe(17, -17, [(2.9*math.cos(a*pi/16), 11.2+3.2*math.sin(a*pi/16)) for a in range(8)]+[(.03, 14.6), (.03, 16)], 'blue', 20)
        base = len(b.v); b.v += [tuple(q @ Vector(v)) for v in t.v]
        for f, mi in zip(t.f, t.m): b.f.append([base+i for i in f]); b.m.append(b.mi(t.names[mi]))
    b.lathe(-28, -10, [(2.6, -3), (2.6, 3), (2, 3.2), (1.8, 24), (3, 25), (3, 26), (1.7, 26.2), (1.6, 31), (2.4, 31.6), (2.4, 32.2)], 'white', 20)
    b.lathe(-28, -10, [(2.1*math.cos(a*pi/16), 32.2+3*math.sin(a*pi/16)) for a in range(8)]+[(.05, 35.4), (.05, 38)], 'blue', 20)
    b.lathe(-28, -10, [(1.75, 26.8), (1.75, 30)], 'glass', 12)
    b.box(0, 40, 1.6, 7, 40, .8, 'conc')
    return b.mesh('masjid')
def m_taming():
    b = B(); b.lathe(0, 0, [(9, 0), (9, 4), (10, 4.2), (10, 5)], 'white', 28); b.lathe(0, 0, [(2.4, 5), (2, 88), (2.6, 92), (1.4, 96), (2.2, 101), (1, 106), (.2, 110)], 'white', 20)
    b.lathe(0, 0, [(3, 58), (7.6, 58.6), (8, 60), (8, 62.4), (7.4, 63.4), (3, 64)], 'red', 32); b.lathe(0, 0, [(8.06, 60.3), (8.06, 62.2)], 'glass', 32)
    b.lathe(0, 0, [(2.7, 90.6), (3.1, 91.4), (2.7, 92.4)], 'gold', 20); return b.mesh('taming')
def m_ship():
    b = B(); n = 18; secs = []
    for i in range(n+1):
        t = i/n; x = -18+36*t; w = 5*(math.sin(pi*min(1, .22+t*.78))**.6 if t < .98 else .1); top = 5+4*abs(2*t-1)**2.6+(2.6 if t < .22 else 0)
        secs.append([(x, -w, top), (x, -w*1.05, 3), (x, -w*.55, .3), (x, 0, -.8), (x, w*.55, .3), (x, w*1.05, 3), (x, w, top)])
    vs = [p for s in secs for p in s]; b.add(vs, [(i*7+j, i*7+j+1, i*7+j+8, i*7+j+7) for i in range(n) for j in range(6)]+[list(range(7))], 'wood')
    b.add([p for s in secs for p in ((s[0][0], s[0][1]*.98, s[0][2]-1.2), (s[6][0], s[6][1]*.98, s[6][2]-1.2))], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], 'wooddk')
    for a, z, m in ((3, .16, 'gold'), (4.3, .12, 'white')):
        for sd in (-1, 1):
            for p, q in zip(secs, secs[1:]): b.rod((p[1][0], sd*abs(p[1][1])*1.02, a), (q[1][0], sd*abs(q[1][1])*1.02, a), z, m, 5)
    b.box(-14, 0, 9, 6, 7, 3, 'wood'); b.box(-14, 0, 12, 7, 8, .4, 'gold')
    for x, h, w in ((-11, 22, 9), (0, 29, 13), (10, 23, 10)):
        b.rod((x, 0, 3), (x, 0, h), .32, 'wooddk')
        for k, (z0, z1, q) in enumerate(((.32, .62, 1), (.66, .88, .72))):
            z0 *= h; z1 *= h; ww = w*q; g = []
            for i in range(9):
                for j in range(7): u, v = i/8, j/6; g.append((x+.5+2.1*math.sin(pi*u)*math.sin(pi*v*.8+.2), (u-.5)*ww, z0+(z1-z0)*v))
            b.add(g, [(i*7+j, (i+1)*7+j, (i+1)*7+j+1, i*7+j+1) for i in range(8) for j in range(6)], 'sail'); b.rod((x+.4, -ww/2-.5, z1), (x+.4, ww/2+.5, z1), .16, 'wooddk')
        b.box(x+1, 0, h, 2, .08, 1.1, 'red')
        for s in (-1, 1): b.rod((x, 0, h*.9), (x-2, s*4.6, 5.4), .05, 'wooddk', 4)
    b.rod((17, 0, 8), (26, 0, 13), .25, 'wooddk'); return b.mesh('ship', False)
def m_istana():
    b = B(); L = 44
    for i in range(12):
        for j in range(4): b.box(-L/2+2+i*(L-4)/11, -6+j*4, 0, .5, .5, 3, 'wooddk')
    b.box(0, 0, 3, L, 14, .5, 'wood'); b.box(0, 0, 3.5, L-1.5, 12, 4.6, 'wood')
    for i in range(20): b.box(-L/2+2+i*(L-4)/19, -6.05, 4.2, 1.1, .2, 2.4, 'glass' if NIGHT else 'wooddk')
    b.gable(0, 0, 8, L, 14, 5, 'thatch', 1.6); b.gable(0, 0, 11.6, L*.62, 8, 4, 'thatch', 1.2); b.gable(0, 0, 14.6, L*.3, 5, 3.4, 'thatch', .9)
    for s in (-13, 13): b.polyx([(-11, 8), (-3, 8), (-3, 13)], s-4, s+4, 'thatch'); b.box(s, -8, 3, 7, 5, 5, 'wood')
    b.rod((0, 0, 18), (0, 0, 20), .15, 'gold'); return b.mesh('istana')
def m_shop(v):
    r = random.Random(v); b = B(); w = 6; h = r.choice((7.4, 8, 8.6)); c = f'w{v % 10}'; sh = r.choice(('teal', 'reddk', 'wood', 'blue', 'white'))
    b.box(0, 6.8, 0, w, 11, h, c); b.box(0, 1, 3.6, w, 2.4, h-3.6, c)
    for x in (-2.75, 2.75): b.box(x, .1, 0, .5, .6, 3.7, 'white')
    b.box(0, 1.35, 0, w-.6, .1, 3.2, 'dark'); b.box(0, 1.25, .2, 1.7, .12, 2.6, sh); b.box(-1.9, 1.25, 1, 1.4, .12, 1.7, 'glass'); b.box(1.9, 1.25, 1, 1.4, .12, 1.7, 'glass')
    b.box(0, -.25, 3.5, w, .3, .35, 'white'); b.box(0, -.25, h-.4, w, .3, .4, 'white')
    b.box(0, -.35, 3.95, w*.75, .15, .7, r.choice(('reddk', 'wooddk', 'white', 'teal')))
    for x in (-1.9, 0, 1.9):
        if v % 2: b.arch(x, 4.9, 1.3, 2.1, -.32, -.1, 'white'); b.arch(x, 5, 1, 1.85, -.42, -.1, 'glass' if (NIGHT and r.random() < .6) else sh)
        else: b.box(x, -.26, 4.9, 1.35, .15, 1.9, 'white'); b.box(x, -.36, 5, 1.05, .15, 1.7, 'glass' if (NIGHT and r.random() < .6) else sh)
    b.gable(0, 6, h, w, 12.6, 3.1, r.choice(('roof', 'roof', 'roofdk')), .06)
    if v % 3 == 0: b.poly([(-3, h), (3, h), (3, h+.7), (1.6, h+1), (1.1, h+1.9), (-1.1, h+1.9), (-1.6, h+1), (-3, h+.7)], -.3, .1, c)
    return b.mesh(f'shop{v}')
def m_tree(v):
    r = random.Random(50+v); b = B(); leaf = f'leaf{1+v % 5}'; b.rod((0, 0, 0), (0, 0, 3.6), .3, 'trunk')
    for i in range(16):
        a, d = r.uniform(0, 2*pi), r.uniform(0, 2.5); q = r.uniform(.9, 1.7); b.ball(d*math.cos(a), d*math.sin(a), 4.6+r.uniform(-.6, 1.9)-d*.25, q*.86, leaf, 8)
    cl = [v for v in b.v[16:]]
    for i in range(1500):
        c = Vector(r.choice(cl)); q = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); u = q.orthogonal().normalized()*r.uniform(.12, .26); w = q.cross(u); c += Vector((r.gauss(0, .16), r.gauss(0, .16), r.gauss(0, .16)))
        b.add([c-u, c-w*.6, c+u, c+w*.6], [(0, 1, 2, 3)], leaf if r.random() < .75 else f'leaf{1+(v+2) % 5}')
    return b.mesh(f'tree{v}')
def m_palm():
    b = B(); p = [(0, 0, 0), (.3, 0, 3), (.9, 0, 6), (1.7, 0, 9)]
    for a, c in zip(p, p[1:]): b.rod(a, c, .22, 'trunk')
    for i in range(11):
        a = 2*pi*i/11; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); c = Vector(p[-1]); vs = []
        for k in range(6): t = k/5; q = c+d*4.2*t+Vector((0, 0, 1.3*math.sin(t*2.6)-1.9*t*t)); w = .55*math.sin(pi*(.12+.86*t)); vs += [q+s*w-Vector((0, 0, .25)), q, q-s*w-Vector((0, 0, .25))]
        b.add(vs, [(k*3+j, k*3+j+1, k*3+j+4, k*3+j+3) for k in range(5) for j in range(2)], 'leaf1')
    return b.mesh('palm')
def m_beca():
    b = B(); r = random.Random(4)
    def wheel(x, y, rad):
        for i in range(16): a, c = 2*pi*i/16, 2*pi*(i+1)/16; b.rod((x+rad*math.cos(a), y, rad+rad*math.sin(a)), (x+rad*math.cos(c), y, rad+rad*math.sin(c)), .045, 'dark', 5)
        for i in range(8): a = pi*i/4; b.rod((x, y, rad), (x+rad*math.cos(a), y, rad+rad*math.sin(a)), .012, 'white', 3)
    wheel(-.8, 0, .42); wheel(.8, 0, .42); wheel(.45, -1, .42)
    b.box(.35, -1, .55, 1, .85, .16, 'red'); b.box(-.1, -1, .65, .14, .85, .85, 'red'); b.rod((-.8, 0, .42), (.8, 0, .9), .03, 'gold'); b.rod((-.8, 0, .42), (-.4, 0, 1.05), .03, 'gold'); b.box(-.45, 0, 1.05, .35, .16, .08, 'dark')
    b.rod((.8, 0, .42), (.7, 0, 1.2), .03, 'gold'); b.rod((.7, -.25, 1.2), (.7, .25, 1.2), .025, 'gold')
    for x in (-.15, .85):
        for y in (-1.4, -.6): b.rod((x, y, .6), (x, y, 1.95), .025, 'gold')
    pts = [(.35+.75*math.cos(pi*t/8), 1.95+.42*math.sin(pi*t/8)) for t in range(9)]; b.poly(pts, -1.5, -.5, 'f0')
    for i in range(170):
        t = r.uniform(0, pi); y = r.choice((-1.52, -.48, r.uniform(-1.5, -.5))); b.ball(.35+.78*math.cos(t), y, 1.95+.45*math.sin(t), r.uniform(.05, .1), f'f{r.randrange(6)}', 6)
    for i in range(50): b.ball(r.uniform(-.2, .95), r.choice((-1.45, -.55)), r.uniform(.45, .75), r.uniform(.05, .09), f'f{r.randrange(6)}', 6)
    return b.mesh('beca')
def m_person(v):
    b = B(); b.lathe(0, 0, [(.17, .78), (.17, 1.05), (.23, 1.38), (.07, 1.47)], f'f{v % 6}', 14); b.ball(0, 0, 1.62, .13, 'trunk', 14); b.lathe(0, 0, [(.135, 1.62), (.14, 1.7), (.09, 1.77), (.01, 1.79)], 'dark', 12)
    for s in (-1, 1): b.rod((s*.09, 0, 0), (s*.08, 0, .82), .075, 'dark' if v % 2 else 'wooddk', 10); b.rod((s*.23, 0, 1.36), (s*.28, -.08, .85), .05, 'trunk', 8)
    return b.mesh(f'p{v}', True)
def m_boat():
    b = B(); vs = []
    for i in range(11): t = i/10; x = -5+10*t; w = 1.35*math.sin(pi*min(1, .25+.75*t))**.6 if i < 10 else .05; z = .9+.5*abs(2*t-1)**2; vs += [(x, -w, z), (x, -w*.7, 0), (x, w*.7, 0), (x, w, z)]
    b.add(vs, [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4) for i in range(10) for j in range(3)]+[(0, 1, 2, 3)]+[(i*4, i*4+4, i*4+7, i*4+3) for i in range(10)], 'white')
    for s in (-1, 1):
        for x in (-3.4, -1, 1.4, 3): b.rod((x, s*1.1, .9), (x, s*1.1, 2.7), .05, 'gold', 5)
        b.box(0, s*1.33, .62, 7.4, .08, .22, 'red')
    b.box(-.2, 0, 2.7, 7.6, 2.8, .14, 'red'); b.box(-.2, 0, 2.6, 7.7, 2.9, .1, 'gold')
    for x in (-2.6, -1.2, .2, 1.6): b.box(x, 0, .95, .5, 1.9, .4, 'wood'); b.lathe(x, .5, [(.2, 1.2), (.22, 1.75), (.12, 1.95), (.02, 2.1)], f'f{int(x*3) % 6}', 8)
    return b.mesh('boat')
def m_lamp():
    b = B(); b.rod((0, 0, 0), (0, 0, 3.4), .07, 'dark'); b.ball(0, 0, 3.6, .26, 'lamp', 8); return b.mesh('lamp')

def img_mat(name, path, emit=1.0, alpha=False):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Roughness'].default_value = .25
    if emit < .7: l.new(t.outputs[0], p.inputs['Base Color'])
    l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    if alpha:      # keep the cut-out crisp and in true colour, also inside the scan
        o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); l.new(t.outputs[1], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(p.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    else: wrap(m)
    MATS[name] = m; return m
def card(m, w, h, loc, rot=(pi/2, 0, 0), crop=(0, 1, 0, 1)):
    me = bpy.data.meshes.new('card'); me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); u = me.uv_layers.new()
    for i, q in enumerate([(crop[0], crop[2]), (crop[1], crop[2]), (crop[1], crop[3]), (crop[0], crop[3])]): u.data[i].uv = q
    o = bpy.data.objects.new('card', me); o.location = loc; o.rotation_euler = rot; (COLL or bpy.context.scene.collection).objects.link(o); return o
def m_car(v):
    b = B(); c = ['white', 'dark', 'f0', 'conc', 'blue', 'white'][v % 6]; b.polyx([(-.0, 0), (0, 0)], 0, 0, c) if False else None
    pr = [(-2.1, .35), (2.1, .35), (2.15, .8), (1.3, .95), (.7, 1.42), (-1.1, 1.45), (-1.8, .98), (-2.15, .9)]; b.poly(pr, -.85, .85, c); b.poly([(1.15, .97), (.66, 1.36), (-1.05, 1.38), (-1.6, 1)], -.87, .87, 'dark')
    for x in (-1.35, 1.35):
        for y in (-.8, .8): b.rod((x, y-.1, .34), (x, y+.1, .34), .34, 'dark', 12)
    return b.mesh(f'car{v}')
def m_hq():
    b = B()
    # porch (porte-cochere)
    for x in (-13, 13):
        for y in (1.2, 18.8): b.box(x, y, 0, 1.5, 1.5, 5.2, 'hqw')
    for x, y, w, d in ((0, .4, 30, .8), (0, 19.6, 30, .8), (-14.6, 10, .8, 20), (14.6, 10, .8, 20)): b.box(x, y, 4.6, w, d, 1.5, 'hqw'); b.box(x*1.012, y+(-.18 if y < 5 else .18 if y > 15 else 0), 6.1, w+.5, d+.5, 1.5, 'hqw')
    b.box(0, 10, 5.2, 28, 18.6, .3, 'hqg'); b.add([(-14.2, .8, 6.5), (14.2, .8, 6.5), (14.2, 19.2, 6.5), (-14.2, 19.2, 6.5), (0, 10, 9.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'hqroof')
    for x in range(-12, 13, 3): b.rod((x, .85, 6.55), (x*.1, 9.4, 9.5), .05, 'hqw', 4)
    for p in ((-14.2, .8), (14.2, .8), (14.2, 19.2), (-14.2, 19.2)): b.rod((*p, 6.5), (0, 10, 9.65), .1, 'white', 5)
    # office block: ribbed grey podium, blue-grey clad floors above
    X, Y, W, D = 27, 40, 46, 24; b.box(X, Y, 0, W, D, 15, 'hqg'); b.box(X, Y, 15, W+.8, D+.8, 13, 'hqb'); b.box(X, Y, 28, W+1.4, D+1.4, 1.1, 'hqw'); b.box(X-6, Y+2, 29, 14, 10, 4, 'hqg')
    n = 11
    for i in range(n+1): b.box(X-W/2+W*i/n, Y-D/2-.25, 0, .55, .6, 14.6, 'hqw')
    for i in range(n):
        x = X-W/2+W*(i+.5)/n
        for z in (1.8, 6.2, 10.8): b.box(x, Y-D/2-.04, z, 1.9, .12, 2.1, 'hqwin' if (i*7+int(z)) % 3 else 'dark'); b.box(x, Y-D/2-.1, z+1, 1.9, .06, .1, 'white')
        for z in (16.6, 20.6, 24.4):
            if i % 4 != 3:
                for q in (-1.05, 0, 1.05): b.box(x+q, Y-D/2-.44, z, .85, .12, 2.2, 'hqwin' if (i+int(z)) % 4 else 'dark')
    for z in (15, 19.2, 23.2, 27): b.box(X, Y-D/2-.42, z, W+.9, .1, .12, 'white')
    for i in range(6):
        y = Y-D/2+D*(i+.5)/6
        for z in (1.8, 6.2, 10.8, 16.6, 20.6, 24.4): b.box(X-W/2-(.04 if z < 15 else .44), y, z, .12, 2.4, 2.1, 'hqwin' if (i+int(z)) % 3 else 'dark')
    # white hall on the left, link roof between
    b.box(-38, 36, 0, 40, 44, 19, 'hqw'); b.gable(-38, 36, 19, 40, 44, 4, 'hqroof', .5); b.box(-7, 44, 0, 23, 30, 9, 'hqg'); b.gable(-7, 44, 9, 23, 30, 2.4, 'hqroof', .4)
    for i in range(6): b.box(-54+i*6.4, 13.95, 3, 1.5, .15, 12, 'hqstrip'); b.box(-54+i*6.4, 13.88, 11.5, 1.1, .12, 2.6, 'dark'); b.box(-54+i*6.4, 13.88, 4, 1.1, .12, 2.6, 'dark')
    # covered walkway to the right
    b.box(38, 16, 3.6, 46, 4.2, .5, 'hqg')
    for i in range(9): b.box(16.5+i*5.4, 14.6, 0, .4, .4, 3.6, 'hqw'); b.box(16.5+i*5.4, 17.4, 0, .4, .4, 3.6, 'hqw')
    return b.mesh('hq')
def hq_mats():
    mat('hqw', '#e6e4e0', .7, var=.07, scale=.25); mat('hqg', '#a9adb4', .75, var=.08, scale=.3); mat('hqb', '#8397ab', .4, var=.05); mat('hqroof', '#9fb0ba', .4, .2, var=.08, tiles=1.2); mat('hqstrip', '#5c7da6', .6)
    mat('hqwin', '#6fc3d6' if not NIGHT else '#ffcf85', .12, emit=0 if not NIGHT else 5, bump=0); mat('asph', '#7d7a78', .92, var=.12, scale=.2); mat('kerb', '#1c1a1a', .8); mat('bush', '#e8c62e', .8, var=.2, scale=3); mat('red2', '#e01b28', .5); mat('navy', '#24327f', .5); mat('cont0', '#c8372d', .6); mat('cont1', '#2a5caa', .6); mat('cont2', '#e39a2d', .6); mat('cont3', '#2f8a6a', .6); mat('gantry', '#e7b52c', .5); mat('solar', '#152a55', .15, .3, bump=0)
def hq(trees=70, logo=None, letter='navy', glow=.35):
    r = random.Random(5); hq_mats(); put(m_hq())
    q = B(); q.box(0, 60, -.3, 700, 700, .3, 'grass'); q.box(0, -10, -.02, 150, 22, .05, 'asph'); q.box(0, 9, -.02, 34, 30, .06, 'asph'); q.box(20, -58, -.02, 230, 62, .05, 'asph'); q.box(-32, -6, -.02, 16, 60, .055, 'asph')
    q.box(0, -4.2, .03, 34, 5, .22, 'grass'); q.box(4, -23.5, .03, 100, 4.4, .2, 'grass')
    for i in range(68): q.box(-16.7+i*.5, -6.8, .03, .5, .25, .28, 'kerb' if i % 2 else 'white')
    for i in range(200): q.box(-46+i*.5, -21.2, .03, .5, .25, .28, 'kerb' if i % 2 else 'white')
    for i in range(24): q.box(-60+i*5.4, -13.5, .035, 2.4, .16, .01, 'white')
    for k in range(3):
        for i in range(30): q.box(-54+i*2.9, -36-k*17, .035, .12, 5, .01, 'white')
    for x in (-10.5, -7, -3.5, 0, 3.5, 7, 10.5):
        q.lathe(x, -4.4, [(.35, .25), (.55, 1)], 'conc', 12)
        for i in range(26): a, e = r.uniform(0, 6.3), r.uniform(0, .75); q.ball(x+e*math.cos(a), -4.4+e*math.sin(a), 1.4+r.uniform(-.1, .5), r.uniform(.18, .34), 'bush', 6)
    for i, (x, c) in enumerate(((13.5, 'navy'), (16, 'white'), (18.5, 'red2'))):
        q.rod((x, -23.4, 0), (x, -23.4, 9.5), .08, 'white', 6); g = [(x+3.2*u/8, -23.4+.25*math.sin(u*.9+i), 9.3-1.8*v-.12*math.sin(u*.6)) for u in range(9) for v in (0, 1)]; q.add(g, [(2*u, 2*u+1, 2*u+3, 2*u+2) for u in range(8)], c)
    put(q.mesh('site')); palm = m_palm(); cars = [m_car(i) for i in range(6)]
    for x, y in ((-16.5, -3), (17, -3), (20, 9), (24, 11), (-20, 6)): put(palm, x, y, 0, r.uniform(0, 6), .8)
    for k in range(3):
        for i in range(29):
            if r.random() < .86: put(r.choice(cars), -52.5+i*2.9, -36-k*17, .04, pi/2+r.uniform(-.03, .03))
    for x, y in ((-6, 9), (3, 12), (30, -11), (-28, -15)): put(r.choice(cars), x, y, .05, r.choice((0, pi)))
    tr = [m_tree(i) for i in (0, 1, 4, 5, 9)]; n = 0
    while n < trees:
        x, y = r.uniform(-150, 170), r.uniform(-26, 190)
        if -62 < x < 58 and y > -19 and y < 68 or (-19 < y < -2 and -75 < x < 75) or -26 < y < -20 and -6 < x < 26: continue
        put(r.choice(tr), x, y, 0, r.uniform(0, 6), r.uniform(1.1, 2.1)); n += 1
    for i in range(26):
        x, y = r.uniform(-260, 300), r.uniform(150, 420); b = B(); h = r.uniform(8, 34); b.box(0, 0, 0, r.uniform(14, 34), 16, h, r.choice(('hqw', 'hqg', 'w3', 'conc')))
        for z in range(2, int(h)-1, 4): b.box(0, -8.05, z, 12, .1, 1.7, 'hqwin')
        put(b.mesh('bg'), x, y)
    text('PERBADANAN MELAKA', 0, -.36, 6.85, 1.15, letter, ext=.08, font='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
    if logo: card(img_mat('logo', logo, glow, True), 7.4, 7.4*431/1080 if '1080' in logo else 5, (0, -.2, 10.2))
def m_port():
    b = B(); r = random.Random(9); b.box(0, 0, 0, 120, 70, .3, 'asph')
    for gx in range(6):
        for gy in range(4):
            for z in range(r.choice((1, 2, 3, 3))): b.box(-40+gx*13.4, -8+gy*3.1, .3+z*2.7, 12.2, 2.45, 2.6, f'cont{r.randrange(4)}')
    for x in (-22, 16):
        for sx in (-5, 5):
            for y in (-13, 7): b.box(x+sx, y, .3, .9, .9, 17, 'gantry')
            b.box(x+sx, -3, 16.6, 1.1, 26, 1.2, 'gantry')
        for y in (-13, 7): b.box(x, y, 15.4, 11, .8, 1, 'gantry')
        b.box(x, -5, 15.6, 9, 3, 2, 'hqw'); b.box(x, -5, 10.2, 12.2, 2.45, 2.6, 'cont1')
        for s in (-4, 4): b.rod((x+s, -5, 12.8), (x+s, -5, 15.8), .07, 'dark', 4)
    for y in (-20.7, -19.3): b.box(0, y, .3, 300, .16, .2, 'dark')
    for i in range(200): b.box(-149+i*1.5, -20, .28, .4, 2.6, .1, 'wooddk')
    b.box(-6, -20, .8, 13, 2.8, 3.2, 'navy'); b.box(-6, -20, 1.8, 13.1, 2.9, .5, 'red2'); b.box(.2, -20, 2.6, .8, 2.3, 1.1, 'glass')
    for i in range(8): x = -20-i*13.6; b.box(x, -20, .8, 12.8, 2.5, .5, 'dark'); b.box(x, -20, 1.3, 12.2, 2.45, 2.6, f'cont{(i*3+1) % 4}')
    return b.mesh('port')
def m_hitech():
    b = B(); r = random.Random(2)
    for cx, cy, w, d, h in ((0, 0, 58, 26, 13), (-52, 34, 44, 30, 10), (6, 42, 50, 28, 10), (62, 30, 40, 40, 11)):
        b.box(cx, cy, 0, w, d, h, 'hqw'); b.box(cx, cy, h, w+1, d+1, .8, 'navy'); b.box(cx, cy-d/2-.05, 1, w*.92, .3, h*.62, 'hqwin'); b.box(cx, cy-d/2-.3, h*.78, w+.6, .5, .5, 'red2')
        for i in range(int(w/2.6)): b.box(cx-w*.46+i*w*.92/int(w/2.6), cy-d/2-.25, 1, .14, .2, h*.62, 'white')
        for i in range(int(w/6)):
            for j in range(int(d/6)): b.box(cx-w/2+3+i*6, cy-d/2+3+j*6, h+1, 5, 4, .3, 'solar')
    b.lathe(-22, -16, [(5.5, 0), (5.5, 22), (5.9, 22.2), (5.9, 23)], 'hqwin', 36)
    for i in range(18): a = 2*pi*i/18; b.box(-22+5.6*math.cos(a), -16+5.6*math.sin(a), 0, .25, .25, 22, 'white')
    b.lathe(-22, -16, [(6.4, 23), (6.4, 24)], 'navy', 36); return b.mesh('hitech')
# ---------- city ----------
RW = 11
def riv(y): return 34*math.sin(y/95)*min(1, max(0, y/60))
SQ = Vector((72, 118))     # Dataran Merah
AF = Vector((150, 62))     # A Famosa
MS = Vector((-190, -120))  # Masjid Selat
def water(size=4000, col='#1d5a60', rough=.08, bump=.35, scale=.35):
    m = bpy.data.materials.new('water'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb(col), 1); p.inputs['Roughness'].default_value = rough; p.inputs['IOR'].default_value = 1.33
    t = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 5
    l.new(t.outputs['Object'], z.inputs['Vector']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .5
    l.new(z.outputs[0], b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal']); wrap(m); MATS['water'] = m
    b = B(); b.add([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], 'water'); return put(b.mesh('sea'), z=-1.6)
def hill(x, y): return 16*math.exp(-((x-182)**2+(y-112)**2)/900)
PAPER = False
def ground():
    b = B(); step = 8; ys = [i*step for i in range(0, 76)]
    for side in (-1, 1):
        xs = [0, 1, 3, 6, 10, 16, 24, 32, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 240, 270, 310, 360, 430, 520]
        vs = []
        for y in ys:
            for x in xs: X = riv(y)+side*(RW+x); vs.append((X, y, hill(X, y)))
        k = len(xs); fs = [(j*k+i, j*k+i+1, (j+1)*k+i+1, (j+1)*k+i) for j in range(len(ys)-1) for i in range(k-1)]
        if side < 0: fs = [f[::-1] for f in fs]
        b.add(vs, fs, 'grass')
        wl = [(riv(y)+side*RW, y, z) for y in ys for z in (-3, 0)]; b.add(wl, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(ys)-1)], 'stone')
        pv = [(riv(y)+side*(RW+x), y, .06+hill(riv(y)+side*(RW+x), y)) for y in ys for x in (-.3, 5.2)]
        b.add(pv, [(2*i, 2*i+1, 2*i+3, 2*i+2)[::side] for i in range(len(ys)-1)], 'pave')
        b.add([(side*RW, 0, -3), (side*(RW+520), 0, -3), (side*(RW+520), 0, 0), (side*RW, 0, 0)], [(0, 1, 2, 3)], 'stone')
    o = put(b.mesh('ground')); return o
def city(trees=900, far=True, projects=False):
    r = random.Random(11); ground(); shops = [m_shop(i) for i in range(20)]; tr = [m_tree(i) for i in range(10)]; palm = m_palm(); lamp = m_lamp(); occ = []
    def free(x, y, d): return all((x-a)**2+(y-c)**2 > (d+e)**2 for a, c, e in occ)
    # landmarks
    church(SQ.x+14, SQ.y+22); put(m_stadthuys(), SQ.x+40, SQ.y+2, 0, -pi/2); put(m_clock(), SQ.x-6, SQ.y+12); occ.extend([(SQ.x+14, SQ.y+34, 20), (SQ.x+46, SQ.y+2, 27), (SQ.x+8, SQ.y+2, 24)])
    q = B(); q.box(SQ.x+10, SQ.y, .02, 58, 46, .1, 'pave'); q.lathe(SQ.x+8, SQ.y-2, [(4.4, .1), (4.4, .9), (4, .9), (4, .6)], 'white', 24); q.lathe(SQ.x+8, SQ.y-2, [(1, .5), (.7, 1.5), (2, 1.8), (.4, 1.9), (.4, 3), (1.1, 3.2), (.2, 3.3), (.1, 4.2)], 'white', 20); put(q.mesh('plaza'))
    put(m_famosa(), AF.x, AF.y, hill(*AF)-.2, 0, 1); occ.append((AF.x, AF.y, 13)); occ.append((AF.x, AF.y-22, 12))
    put(m_istana(), 215, 60, hill(215, 60), 0); occ.append((215, 60, 26)); put(m_taming(), 112, 26); occ.append((112, 26, 13)); put(m_ship(), 62, 22, 1.4, .35); occ.append((62, 22, 20))
    put(m_masjid(), MS.x, MS.y, 0, .25)
    q = B(); q.lathe(182, 118, [(7, 14), (7, 21), (6.4, 21)], 'white', 4, pi/4); q.box(182, 126, 13, 10, 20, 8, 'white'); put(q.mesh('stpaul')); occ.append((182, 118, 16))
    if projects:
        hq_mats(); put(m_hq(), -300, 190, 0, 0, 1.25); occ.extend([(-300, 215, 62), (-330, 215, 50), (-265, 235, 50)])
        put(m_port(), -330, 78, 0, 0, .95); occ.extend([(-370, 78, 38), (-330, 78, 40), (-290, 78, 38)])
        put(m_hitech(), 350, 210, 0, 0, 1.15); occ.extend([(340, 225, 62), (390, 235, 48)]); put(m_hitech(), 350, 370, 0, pi, .95); occ.extend([(350, 350, 60)])
        q = B(); q.box(-320, 400, 0, 90, 40, 13, 'hqw'); q.gable(-320, 400, 13, 90, 40, 5, 'cont3'); q.box(-320, 379, 0, 70, 1, 7, 'hqwin'); q.box(-250, 400, 0, 26, 30, 9, 'hqg')
        for i in range(16):
            x, y = 290+(i % 8)*20, 24+(i//8)*24; q.box(x, y, 0, 11, 9, 5, 'white'); q.hip(x, y, 5, 11, 9, 5, 'thatch', 1.6)
        q.box(360, 5, -.4, 120, 8, .9, 'sand'); put(q.mesh('proj')); occ.extend([(-320, 400, 52), (-250, 400, 18), (300, 36, 26), (350, 36, 30), (410, 36, 32)])
        i = B(); i.lathe(200, -105, [(52, -3), (47, -.6), (40, 1.2), (24, 7), (9, 13), (1, 14)], 'grass', 26); i.lathe(200, -105, [(55, -3), (53, -1), (46, -.3)], 'sand', 26); i.box(200, -48, -.4, 3, 28, .5, 'wood'); put(i.mesh('pulau', True))
        for k in range(110): a, d = r.uniform(0, 2*pi), 40*math.sqrt(r.random()); put(r.choice(tr) if d < 34 else palm, 200+d*math.cos(a), -105+d*math.sin(a), max(.4, 13-d*.33), a, r.uniform(.8, 1.3))
    # shophouses along both banks, facing the river
    y = 34
    while y < 560:
        for s in (-1, 1):
            if s > 0 and 80 < y < 160: continue
            sl = math.atan2(riv(y+3)-riv(y-3), 6); x = riv(y)+s*(RW+6.5); put(r.choice(shops), x, y, 0, (-pi/2 if s < 0 else pi/2)*-1-sl if False else (pi/2 if s < 0 else -pi/2)-sl, (1.0, 1, r.uniform(.92, 1.12))); occ.append((x+s*6, y, 6))
        y += 6.02
    # back streets
    for k in range(5 if projects else 9):
        x0 = 40+k*30
        for side in (-1, 1):
            if side > 0 and x0 < 230: continue
            y = 30+r.uniform(0, 30)
            while y < 520:
                x = riv(y)*.6+side*(x0+6)
                if r.random() < .93 and free(x+7, y, 2):
                    put(r.choice(shops), x, y, 0, pi/2); put(r.choice(shops), x+.1-1, y, 0, -pi/2) if False else None
                    occ.append((x-6, y, 5))
                y += 6.02 if r.random() < .9 else r.choice((14, 22, 34))
    for i in range(130):
        x, y = r.uniform(70, 330), r.uniform(170, 560)
        if free(x, y, 7): put(r.choice(shops), x, y, 0, r.choice((0, pi/2, -pi/2, pi))); occ.append((x, y, 8))
    if far:
        for i in range(70):
            x, y = r.choice((-1, 1))*r.uniform(60, 700), r.uniform(600, 900); h = r.uniform(14, 60); b = B(); b.box(0, 0, 0, r.uniform(12, 26), r.uniform(12, 20), h, r.choice(('conc', 'white', 'w3', 'w8')))
            for z in range(3, int(h)-2, 4): b.box(0, -10.2, z, 10, .5, 1.6, 'glass' if r.random() < .5 else 'dark')
            put(b.mesh('tower'), x, y)
        b = B()
        for i in range(26):
            x = -1300+i*100+r.uniform(-30, 30); h = r.uniform(40, 120); b.lathe(x, r.uniform(1050, 1300), [(260, -2), (210, h*.3), (130, h*.68), (60, h*.92), (3, h)], 'leaf5', 14)
        put(b.mesh('hills', True))
        g = B(); g.add([(-1700, 590, -.2), (1700, 590, -.2), (1700, 1700, -.2), (-1700, 1700, -.2)], [(0, 1, 2, 3)], 'grass'); put(g.mesh('back'))
    n = 0; t = 0
    while n < trees and t < trees*12:
        t += 1; x, y = r.uniform(-520, 520), r.uniform(6, 590)
        if n < trees*.45: a = r.gauss(0, 1); x, y = 182+a*32, 112+r.gauss(0, 28)
        if y < 6 or abs(x-riv(y)) < RW+6 or not free(x, y, 2.6): continue
        put(r.choice(tr), x, y, hill(x, y)-.2, r.uniform(0, 6), r.uniform(.8, 1.7)); n += 1
    for i in range(60):
        x = r.uniform(-420, 420)
        if abs(x) > 20 and free(x, 6, 3): put(palm, x, r.uniform(3, 9), 0, r.uniform(0, 6), r.uniform(.8, 1.3))
    y = 20
    while y < 420:
        for s in (-1, 1): put(lamp, riv(y)+s*(RW+.7), y)
        y += 11
    for y in (62, 178, 300):                                        # arched footbridges
        b = B(); X = riv(y); n = 12
        for i in range(n):
            f = lambda t: (X-RW-2+t*(2*RW+4), .4+3.2*math.sin(pi*t)); a, c = f(i/n), f((i+1)/n)
            b.add([(a[0], y-2, a[1]), (c[0], y-2, c[1]), (c[0], y+2, c[1]), (a[0], y+2, a[1]), (a[0], y-2, a[1]-.6), (c[0], y-2, c[1]-.6), (c[0], y+2, c[1]-.6), (a[0], y+2, a[1]-.6)], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (3, 2, 6, 7)], 'white')
            for s in (-2, 2): b.rod((a[0], y+s, a[1]+1), (c[0], y+s, c[1]+1), .08, 'red', 5); b.rod((a[0], y+s, a[1]), (a[0], y+s, a[1]+1), .05, 'white', 4)
        put(b.mesh('bridge'))
    bt = m_boat()
    for y, dx in ((52, 2), (96, -3), (150, 3.5), (230, -2)): put(bt, riv(y)+dx, y, -1.6, pi/2-math.atan2(riv(y+3)-riv(y-3), 6))
    bc = m_beca(); pp = [m_person(i) for i in range(9)]
    for i in range(6): put(bc, SQ.x-10+i*2.6, SQ.y-13+r.uniform(-.6, .6), .1, -pi/2+r.uniform(-.2, .2), 1.25)
    for i in range(46): put(r.choice(pp), SQ.x+r.uniform(-16, 30), SQ.y+r.uniform(-17, 14), .1, r.uniform(0, 6), 1.1)
    for i in range(5): put(r.choice(pp), AF.x+(3.4+i*1.1)*(1 if i % 2 else -1), AF.y-r.uniform(5.5, 9), hill(AF.x, AF.y-15), r.uniform(0, 6), 1.1)

# ---------- sky, sun, camera, render ----------
def sky(low, mid, high, cloud, amount=.55, strength=1, sun=None, glow='#ffd9a0', glowp=60, glows=3):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n['Background']
    t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Generated'], s.inputs[0])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*rgb(low), 1); e[1].position = .6; e[1].color = (*rgb(high), 1); q = e.new(.17); q.color = (*rgb(mid), 1); l.new(s.outputs[2], r.inputs[0])
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.3, 1.3, 6.5); l.new(t.outputs['Generated'], mp.inputs[0]); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1.9; z.inputs['Detail'].default_value = 9; z.inputs['Distortion'].default_value = .6; l.new(mp.outputs[0], z.inputs[0])
    c = n.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = .5; c.color_ramp.elements[1].position = .72; c.color_ramp.elements[1].color = (amount, amount, amount, 1); l.new(z.outputs[0], c.inputs[0])
    m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'; l.new(c.outputs[0], m.inputs[0]); l.new(r.outputs[0], m.inputs[6]); m.inputs[7].default_value = (*rgb(cloud), 1); out = m.outputs[2]
    if sun:
        d = n.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; l.new(t.outputs['Generated'], d.inputs[0]); d.inputs[1].default_value = Vector(sun).normalized()
        def pw(p, k):
            a = n.new('ShaderNodeMath'); a.operation = 'MAXIMUM'; l.new(d.outputs['Value'], a.inputs[0]); a.inputs[1].default_value = 0
            b = n.new('ShaderNodeMath'); b.operation = 'POWER'; l.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = p
            c = n.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; l.new(b.outputs[0], c.inputs[0]); c.inputs[1].default_value = k; return c.outputs[0]
        for p, k in ((glowp, glows*.25), (glowp*60, glows*6)):
            a = n.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.blend_type = 'ADD'; a.inputs[0].default_value = 1; v = n.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = rgb(glow); l.new(pw(p, k), v.inputs['Scale']); l.new(out, a.inputs[6]); l.new(v.outputs[0], a.inputs[7]); out = a.outputs[2]
    l.new(out, bg.inputs[0]); bg.inputs[1].default_value = strength
def sunlight(d, col, e, angle=.03):
    L = bpy.data.lights.new('sun', 'SUN'); L.color = rgb(col); L.energy = e; L.angle = angle; o = bpy.data.objects.new('sun', L); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def camera(p, t, lens=28, f=None, focus=None, roll=0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 6000; c.clip_start = .02; o = bpy.data.objects.new('c', c); o.location = p; q = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q @ Matrix.Rotation(roll, 3, 'Z').to_quaternion()).to_euler()
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(focus or t)-Vector(p)).length
    s = bpy.context.scene; s.collection.objects.link(o); s.camera = o
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); MATS.clear(); bpy.context.scene.render.engine = 'CYCLES'
def render(path, w=1920, h=1080, spp=96, exposure=0, look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; c = s.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 2; c.sample_clamp_indirect = 4; c.caustics_reflective = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
