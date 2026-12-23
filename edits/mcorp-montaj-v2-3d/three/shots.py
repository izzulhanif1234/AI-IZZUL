import sys, time, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import melaka as M; from melaka import *
def gold_day(sun=(-.55, -.6, .42), fog='#f0c48e', dist=1100, scan=None, night=False):
    M.reset(); atmosphere(fog, dist, .85, scan); palette(night)
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = HERE+'/../mcorp-montaj-v2/public/img/logo.png'; ST = HERE+'/stills/'
def s2():   # MCORP HQ: blue 3D scan turning into real colour
    gold_day(dist=1500, scan=((19, 0, 0), (-.95, -.12, .3), 1.2)); mat('letter', '#7fd0ff', emit=0, bump=0); lm = bpy.data.materials['letter']; ln = lm.node_tree; ep = ln.nodes['Principled BSDF']; ep.inputs['Emission Color'].default_value = (.3, .75, 1, 1); ep.inputs['Emission Strength'].default_value = 3; ln.links.new(ep.outputs[0], next(x for x in ln.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]); hq(logo=LOGO, letter='letter', glow=.95)
    sky('#0b1a33', '#0a1730', '#050a18', '#27406b', .6, 1.6); sunlight((.55, -.7, .55), '#ffd2a0', 5); camera((-11, -43, 16.5), (7, 16, 9.2), 26)
def s3():   # river run
    gold_day(dist=520); water(col='#274f49'); city(); sky('#ffd79a', '#f3a869', '#6f93ad', '#fff0d2', .8, .9, (-.35, .9, .2), glows=3); sunlight((-.6, .35, .42), '#ffc07a', 5); y = 66; camera((riv(y)+1.5, y, 4.2), (riv(140)-1, 140, 4), 22, .6, (riv(100), 100, 3), .10)
def s4():   # Dataran Merah
    gold_day(dist=900); water(); city(); sky('#ffe0ad', '#f0b578', '#5e93b5', '#fff3dc', .85, 1); sunlight((-.6, -.62, .5), '#ffd09a', 5); camera((SQ.x-9, SQ.y-21, 2.3), (SQ.x+10.5, SQ.y+14, 7.6), 21, .5, (SQ.x+6, SQ.y+8, 3))
def s5():   # through A Famosa: the arch opens onto the montage footage
    gold_day(dist=420, fog='#ffcf8f'); water(); city(); sky('#ffd18c', '#f0a35c', '#6f8fae', '#ffe9c2', .8, .9); sunlight((-.6, -.6, .5), '#ffc58a', 5); z = hill(*AF)
    card(img_mat('foot', ST+'faix_arch.jpg', 1.5), 12.5, 7.03, (AF.x+.2, AF.y+5.2, z+3.1)); key((AF.x, AF.y+3.6, z+3), (AF.x, AF.y-12, z), 900, '#a9c8ff', 3)
    camera((AF.x-1.6, AF.y-17.5, z+2.1), (AF.x+.1, AF.y, z+4.5), 24, 1.4, (AF.x, AF.y-4, z+4))
PROJ = [('FAIX', 'faix_ext'), ('MELAKA INLAND PORT', 'mip_gate'), ('MELAKA HALAL HUB 2.0', 'mhh_pecah'), ('MCORP HITECH PARK', 'hitech'), ('GERMAN TECHNOLOGY PARK', 'gtp_ribbon'), ('MAYA RESORT, UMBAI', 'maya_aerial'), ('GEOPARK MELAKA', 'geo_aerial')]
def s6():   # HQ at dusk: projects unfold from the building
    gold_day(dist=1500, fog='#3c4a80', night=True); mat('beam', '#4fa8ff', emit=5, bump=0); mat('frame', '#ffffff', emit=1.6, bump=0); mat('lbl', '#ffffff', emit=2.2, bump=0); hq(logo=LOGO, glow=.9)
    sky('#f2a066', '#5a5a9a', '#0f1a4c', '#d58a7a', .6, .75); sunlight((-.5, -.6, .35), '#7f93e8', 1.6, .4); key((0, -14, 4), (0, 6, 5), 2600, '#ffd9a8', 8); key((0, 10, 5), (0, 10, 0), 900, '#ffe2b8', 12)
    cam = Vector((0, -50, 9)); b = B(); pos = [(-22.2, 13.4), (-24, 23.4), (-12, 23.4), (0, 23.4), (12, 23.4), (24, 23.4), (22.2, 13.4)]
    for i, (nm, im) in enumerate(PROJ):
        x, zc = pos[i]; y = -9.5-abs(x)*.12; w = 11.1; h = w*9/16; a = x*.008; rot = (pi/2, 0, -a); f = Vector((math.sin(a), math.cos(a), 0)); c = Vector((x, y, zc))
        card(img_mat('p'+im, ST+im+'.jpg', 1.15), w, h, c, rot); o = card(MATS['frame'], w+.28, h+.28, c+f*.12, rot)
        text(nm, *(c-Vector((0, 0, h/2+.75))-f*.05), .66, 'lbl', rot, .01, '/usr/share/fonts/opentype/inter/Inter-Bold.otf')
        p0 = Vector((0, .6, 12.4)); p3 = c+f*.4-Vector((0, 0, h/2)); q = [p0]
        for k in range(1, 21): t = k/20; m = (p0+p3)/2+Vector((0, 4, 3)); q.append(p0*(1-t)**2+m*2*t*(1-t)+p3*t*t); b.rod(q[-2], q[-1], .045, 'beam', 5)
    put(b.mesh('beams')); camera(cam, (0, 6, 13.6), 23.5)
def s7():   # project miniatures: MIP + MCORP Hitech Park
    gold_day(dist=2600); hq_mats(); put(m_port(), 0, 0); put(m_hitech(), 34, 92, 0, 0, 1.1); r = random.Random(8); q = B(); q.box(0, 200, -.3, 1400, 900, .3, 'grass'); q.box(30, 50, .02, 400, 11, .08, 'asph'); put(q.mesh('g')); text('MCORP HITECH PARK', 42, 77.5, 17.6, 4.4, 'navy', ext=.35, font='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
    tr = [m_tree(i) for i in (0, 1, 2, 4, 5, 9)]; cars = [m_car(i) for i in range(6)]; n = 0
    for i in range(16): put(r.choice(cars), -90+i*15+r.uniform(-3, 3), 47.5+5*(i % 2), .1, pi*(i % 2), 1.3)
    while n < 420:
        x, y = r.uniform(-330, 340), r.uniform(-60, 420)
        if -64 < x < 64 and -38 < y < 44 or -48 < x < 130 and 60 < y < 160 or 42 < y < 58 or -26 < y < -13 or y < -26 and abs(x) < 90: continue
        put(r.choice(tr), x, y, 0, r.uniform(0, 6), r.uniform(1.1, 2.2)); n += 1
    b = B()
    for i in range(18): b.lathe(-900+i*105, 720+r.uniform(-60, 90), [(170, -2), (130, 24), (80, 52), (30, 72), (2, 78)], 'leaf5', 14)
    put(b.mesh('hills', True)); sky('#ffdca8', '#9fc0cf', '#3f7fae', '#fff3dc', .85, 1); sunlight((-.7, -.5, .45), '#ffd3a0', 5); camera((-52, -62, 31), (16, 36, 4), 28, 2.2, (-10, -8, 6))
def s7b():
    s7(); o = bpy.context.scene.camera; bpy.data.objects.remove(o); camera((-14, 18, 15), (40, 92, 8), 26)
def s8():   # Masjid Selat, sunset
    gold_day(dist=1500, fog='#f3955a'); water(col='#20313f', rough=.06, bump=.3); city(); d = (-.62, .75, .085); sky('#ffb25a', '#ec7a55', '#3a3a70', '#ffac80', .85, 1, d, '#ffca80', 90, 5); sunlight(d, '#ff9a4d', 5)
    sunlight((.6, -.7, .4), '#c9b6d8', 1, .5); camera((MS.x+66, MS.y-78, 9), (MS.x-10, MS.y+4, 17), 25)
def paper_ground():
    m = mat('grass', '#6c7f35', .95, var=.3, scale=.08); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
    t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'], s.inputs[0]); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = .018; z.inputs['Detail'].default_value = 7; l.new(t.outputs['Object'], z.inputs['Vector'])
    def M(op, a, b, c=False):
        q = n.new('ShaderNodeMath'); q.operation = op; q.use_clamp = c
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[k].default_value = v
            else: l.new(v, q.inputs[k])
        return q.outputs[0]
    ex = M('SUBTRACT', M('ABSOLUTE', s.outputs[0], 0), 440); ey = M('SUBTRACT', s.outputs[1], 480); e = M('MAXIMUM', ex, ey); f = M('DIVIDE', M('ADD', e, M('MULTIPLY', M('SUBTRACT', z.outputs[0], .5), 210)), 14, True)
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(f, x.inputs[0]); l.new(src, x.inputs[6]); x.inputs[7].default_value = (*rgb('#d9b777'), 1); l.new(x.outputs[2], p.inputs['Base Color'])
SER = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
def scroll(night, Y=-2.9, D=7.1, S=.0185):
    M.reset(); atmosphere('#000000', 1e6, 0); palette(night); paper_ground(); W = 11.5
    mat('paper', '#d9b777', .9, var=.16, scale=1.1, bump=.2); mat('songket', '#8a1624', .55); mat('table', '#2b150b', .32, var=.4, scale=2, bump=.1, coat=.5); mat('sea', '#2b7f86', .3, var=.2, scale=2); mat('brass', '#c99437', .25, 1, bump=.02, var=.05); mat('ink', '#3a1c10', .9)
    c = bpy.data.collections.new('city'); M.COLL = c; city(620, far=False, projects=True); M.COLL = None
    e = bpy.data.objects.new('mini', None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.scale = (S, S, S*1.45); e.location = (0, Y, .1); bpy.context.scene.collection.objects.link(e)
    b = B(); b.box(0, 0, -.6, 70, 50, .5, 'table'); n = 60; sy = Y-3.25
    for x0, x1, y0, y1, m, z in ((-W, W, -D, D, 'songket', .03), (-W, W, -D+.75, D-.75, 'paper', .05)): b.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
    r = random.Random(3); g = [(x, sy+.22*math.sin(x*1.3)+.12*math.sin(x*3.7), .075) for x in [(-W+.8)+(2*W-1.6)*i/n for i in range(n+1)]]; g2 = [(p[0], Y+.04, .075) for p in g]
    b.add(g+g2, [(i, i+1, n+2+i, n+1+i) for i in range(n)], 'sea')
    for k in range(3):
        for p, q in zip(g, g[1:]): b.rod((p[0], p[1]-.1-k*.11, .055), (q[0], q[1]-.1-k*.11, .055), .012, 'ink', 4)
    for s in (-1, 1):
        k = 110; vs = []
        for i in range(k+1): a = i/k*5*pi; rr = .95-.12*a/pi; vs += [(s*(W+rr*math.sin(a)), -D, .98-rr*math.cos(a)), (s*(W+rr*math.sin(a)), D, .98-rr*math.cos(a))]
        b.add(vs, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(k)], 'songket'); b.rod((s*W, -D-1, .98), (s*W, D+1, .98), .22, 'wooddk', 20)
        for e2 in (-1, 1): b.ball(s*W, e2*(D+1.2), .98, .44, 'brass', 20); b.rod((s*W, e2*(D+.55), .98), (s*W, e2*(D+.8), .98), .4, 'brass', 20)
        for i in range(int(2*D/.8)):                                       # bunga tabur on the rolls
            for a in (.55*pi, .8*pi, 1.05*pi, 1.3*pi): rr = .97-.12*a/pi; y = -D+.5+i*.8; x, z = s*(W+rr*math.sin(a)), .98-rr*math.cos(a); t = Vector((s*math.cos(a), 0, math.sin(a)))*.13; nn = Vector((s*math.sin(a), 0, -math.cos(a)))*.012; c0 = Vector((x, y, z))+nn; b.add([c0-t, c0+Vector((0, .13, 0)), c0+t, c0-Vector((0, .13, 0))], [(0, 1, 2, 3)], 'gold')
    for j in (-1, 1):
        for i in range(int(2*W/.42)):
            x = -W+.25+i*.42; q = .15; y = j*(D-.37); b.add([(x-q, y, .045), (x, y-q*1.5, .045), (x+q, y, .045), (x, y+q*1.5, .045)], [(0, 1, 2, 3)], 'gold'); b.add([(x+.21-.04, y, .045), (x+.21, y-.06, .045), (x+.21+.04, y, .045), (x+.21, y+.06, .045)], [(0, 1, 2, 3)], 'gold')
        for off in (.08, .68): b.box(0, j*(D-off), .04, 2*W, .045, .02, 'gold')
    put(b.mesh('scroll'))
def key(p, t, e, col, size):
    L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.color = rgb(col); L.size = size; o = bpy.data.objects.new('a', L); o.location = p; o.rotation_euler = (Vector(p)-Vector(t)).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def compass(x, y, s=1):
    b = B(); b.lathe(0, 0, [(1.2, 0), (1.3, .15), (1.3, .4), (1.12, .45), (1.1, .3), (.01, .3)], 'brass', 48); b.lathe(0, 0, [(1.08, .3), (1.08, .32)], 'sail', 48)
    for i in range(8): a = i*pi/4; rr = .95 if i % 2 == 0 else .5; b.add([(.16*math.cos(a-.8), .16*math.sin(a-.8), .335), (rr*math.cos(a), rr*math.sin(a), .335), (.16*math.cos(a+.8), .16*math.sin(a+.8), .335), (0, 0, .35)], [(0, 1, 2, 3)], 'red' if i == 2 else 'ink')
    put(b.mesh('compass'), x, y, .05, .4, s)
def s1():   # songket map scroll, all of Melaka + MCORP projects on it
    scroll(False); sky('#1c120a', '#120b07', '#0c0805', '#1a0f08', 0, .7); compass(-8.9, -4.6, .85); text('MELAKA', -9.4, 1.4, .06, .62, 'ink', (0, 0, 0), .004, SER)
    key((-12, 5, 11), (0, 0, 0), 3000, '#ffc07a', 4); key((13, 9, 9), (2, 0, 0), 1100, '#ff9a5a', 5); key((0, -15, 9), (0, 0, 0), 900, '#ffdcb0', 8); camera((-4.6, -10.6, 5.9), (.7, -.4, .2), 24, 1.6, (0, -1.5, .4), .03)
def s9():   # night: map glows, logo printed on the scroll
    scroll(True, Y=-.3, D=10.4, S=.017); sky('#1a2350', '#0b1030', '#04050f', '#141c44', .3, .6); key((-10, 12, 13), (0, 2, 0), 1100, '#7f9bff', 6); key((0, -13, 9), (0, -5.6, 0), 1700, '#ffe0b8', 5)
    card(img_mat('logo', LOGO, .12, True), 4.9, 4.9*1659/2462, (0, -5.75, .075), (0, 0, 0)); text('PENCAPAIAN UTAMA 2026', 0, -8.0, .06, .5, 'ink', (0, 0, 0), .004, '/usr/share/fonts/opentype/inter/Inter-Bold.otf')
    camera((0, -16.4, 10.2), (0, -1.6, 0), 27, 2.4, (0, -4, .2))
if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5])
    for k in sys.argv[5:]:
        t = time.time(); globals()[k](); t1 = time.time(); render(f'{out}/{k}.png', w, h, spp); print('SHOT', k, 'build %.0fs render %.0fs' % (t1-t, time.time()-t1), flush=True)
