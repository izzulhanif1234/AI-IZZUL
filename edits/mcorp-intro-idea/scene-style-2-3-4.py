"""MCORP intro: python scene.py SHOT(A|B|D) OUT frames(e.g. 0,60 or 0-119) [pct] [spp]"""
import bpy,json,sys,os,math,random
from mathutils import Vector
W=os.path.dirname(os.path.abspath(__file__)); shot,OUT,fr=sys.argv[1:4]; pct=int(sys.argv[4]) if len(sys.argv)>4 else 100; spp=int(sys.argv[5]) if len(sys.argv)>5 else 40
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def link(o): col.objects.link(o); return o
def node(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def mat(name,rgb,metal=1,rough=.3,coat=0,emit=0,brush=0,aniso=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; I=p.inputs
    I['Base Color'].default_value=(*rgb,1); I['Metallic'].default_value=metal; I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06; I['Anisotropic'].default_value=aniso
    if emit: I['Emission Color'].default_value=(*rgb,1); I['Emission Strength'].default_value=emit
    if brush:
        L=m.node_tree.links; tc=node(m,'ShaderNodeTexCoord'); mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(90,90,2.2); mp.inputs['Rotation'].default_value=(0,.45,0)
        nz=node(m,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; nz.inputs['Detail'].default_value=6
        L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs['Vector']); r=node(m,'ShaderNodeMapRange'); r.inputs[3].default_value=rough-brush; r.inputs[4].default_value=rough+brush
        L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],I['Roughness']); b=node(m,'ShaderNodeBump'); b.inputs['Strength'].default_value=.05; b.inputs['Distance'].default_value=.02; L.new(nz.outputs[0],b.inputs['Height']); L.new(b.outputs[0],I['Normal'])
    return m
SIL=mat('silver',(.78,.79,.81),1,.27,brush=.12,aniso=.5); DRK=mat('steel',(.24,.245,.26),1,.33,brush=.1,aniso=.5)
NAV=mat('navy',(.006,.014,.15),.5,.3,coat=.45,brush=.06); RED=mat('red',(.6,.002,.006),.1,.35,coat=.4); GLOW=mat('glow',(1,.004,.006),0,.3,emit=.95); BLK=mat('blk',(.02,.022,.03),.8,.4)
px=lambda X,Y:((X-1067)/200,(1445-Y)/200)
def shape(name,polys,m,depth,y=0,bev=.02):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=depth/2; c.bevel_depth=bev; c.bevel_resolution=2; c.offset=-bev
    for P in polys:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for q,(X,Y) in zip(s.points,P): x,z=px(X,Y); q.co=(x,z,0,1)
    o=link(bpy.data.objects.new(name,c)); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); c.materials.append(m); return o
def blades(d=.55,bev=.02):
    return [shape('b1',[[(1170,107),(1208,302),(478,1312)]],SIL,d,0,bev),shape('b2',[[(1170,107),(1567,981),(1208,302)]],DRK,d,0,bev),
            shape('b3',[[(1208,302),(1567,981),(1201,572),(478,1312)]],NAV,d,-.05,bev),shape('b4',[[(1201,572),(1567,981),(1140,637)]],SIL,d*.8,.06,bev)]
def box(name,sz,loc,m,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.scale=sz; o.location=loc; o.rotation_euler=(0,0,rot); o.data.materials.append(m); return o
def area(loc,tgt,sz,e,rgb=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.shape='DISK'; l.energy=e; l.color=rgb; l.size=sz
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def world(h,st,rz=0,tint=None):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; e=n.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{W}/tex/{h}.hdr'); m=n.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rz); t=n.nodes.new('ShaderNodeTexCoord')
    n.links.new(t.outputs['Generated'],m.inputs[0]); n.links.new(m.outputs[0],e.inputs[0]); b=n.nodes['Background']; b.inputs[1].default_value=st; src=e.outputs[0]
    if tint: x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; n.links.new(src,x.inputs[6]); x.inputs[7].default_value=(*tint,1); src=x.outputs[2]
    n.links.new(src,b.inputs[0])
def floor(tex,sc_,lo,hi,dark):
    bpy.ops.mesh.primitive_plane_add(size=400); o=bpy.context.object; m=bpy.data.materials.new('fl'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; L=m.node_tree.links; tc=node(m,'ShaderNodeTexCoord'); mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc_,)*3; L.new(tc.outputs['Object'],mp.inputs[0])
    def im(k,cs):
        t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{W}/tex/{tex}_{k}.jpg'); t.image.colorspace_settings.name=cs; L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    h=node(m,'ShaderNodeBrightContrast'); g=node(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); g.inputs[0].default_value=1; L.new(im('diff','sRGB'),g.inputs[6]); g.inputs[7].default_value=(*dark,1); L.new(g.outputs[2],p.inputs['Base Color'])
    pu=node(m,'ShaderNodeTexNoise'); pu.inputs['Scale'].default_value=.16; pu.inputs['Detail'].default_value=5; L.new(tc.outputs['Object'],pu.inputs['Vector']); r=node(m,'ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.6; r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; L.new(pu.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Roughness'])
    nm=node(m,'ShaderNodeNormalMap'); L.new(im('nor_gl','Non-Color'),nm.inputs[1]); q=node(m,'ShaderNodeMapRange'); q.inputs[1].default_value=.42; q.inputs[2].default_value=.6; q.inputs[3].default_value=.06; q.inputs[4].default_value=.8; L.new(pu.outputs[0],q.inputs[0]); L.new(q.outputs[0],nm.inputs[0]); L.new(nm.outputs[0],p.inputs['Normal']); o.data.materials.append(m)
def fog(d,rgb,size=(120,160,30),loc=(0,-10,15)):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; n=m.node_tree; n.nodes.remove(n.nodes['Principled BSDF']); v=n.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; v.inputs['Color'].default_value=(*rgb,1); v.inputs['Anisotropy'].default_value=.35; n.links.new(v.outputs[0],n.nodes['Material Output'].inputs['Volume']); box('fog',size,loc,m)
cd=bpy.data.cameras.new('c'); cam=link(bpy.data.objects.new('c',cd)); sc.camera=cam; cd.sensor_width=36
def lerp(a,b,t): return a+(b-a)*t
sm=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(max(0,min(1,t)))
def path(keys,t):   # catmull-rom through (t,vec)
    i=max(0,min(len(keys)-2,sum(k[0]<=t for k in keys)-1)); a,b=keys[i],keys[i+1]; p0=keys[max(0,i-1)]; p3=keys[min(len(keys)-1,i+2)]; u=max(0,min(1,(t-a[0])/(b[0]-a[0]))); d=b[0]-a[0]
    A,B=Vector(a[1]),Vector(b[1]); m0=(B-Vector(p0[1]))/(b[0]-p0[0])*d; m1=(Vector(p3[1])-A)/(p3[0]-a[0])*d
    return A*(2*u**3-3*u**2+1)+m0*(u**3-2*u**2+u)+B*(-2*u**3+3*u**2)+m1*(u**3-u**2)
def setcam(f,p,t,lens,fs=None,foc=None,roll=0):
    e=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.location=p; cam.rotation_euler=e; cam.rotation_euler.rotate_axis('Z',roll); cd.lens=lens
    for d,b in((cam,'location'),(cam,'rotation_euler'),(cd,'lens')): d.keyframe_insert(b,frame=f)
    if fs: cd.dof.use_dof=True; cd.dof.aperture_fstop=fs; cd.dof.focus_distance=foc or (Vector(t)-Vector(p)).length; cd.dof.keyframe_insert('focus_distance',frame=f)
fps=30

ENV=os.environ.get
N=1
def ocean(size=60,rep=3,h=.9,wind=9,chop=1.1,t=2.0,rgb=(.004,.016,.026),res=16,foam=True):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; md=o.modifiers.new('o','OCEAN'); md.geometry_mode='GENERATE'; md.repeat_x=md.repeat_y=rep; md.resolution=md.viewport_resolution=res; md.spatial_size=size; md.wave_scale=h; md.wind_velocity=wind; md.choppiness=chop; md.wave_scale_min=.02; md.time=t; md.wave_alignment=.35; md.random_seed=3
    if foam: md.use_foam=True; md.foam_layer_name='foam'; md.foam_coverage=.05
    o.scale=(.1,.1,.1); e=size*rep*.1; o.location=(-e/2+size*.05,-e/2+size*.05,0); m=bpy.data.materials.new('sea'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; I=p.inputs; I['Base Color'].default_value=(*rgb,1); I['Roughness'].default_value=.045; I['IOR'].default_value=1.33; I['Specular IOR Level'].default_value=.6; L=m.node_tree.links
    n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=26; n.inputs['Detail'].default_value=7; g=node(m,'ShaderNodeNewGeometry'); L.new(g.outputs['Position'],n.inputs['Vector']); b=node(m,'ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.02; L.new(n.outputs[0],b.inputs['Height']); L.new(b.outputs[0],I['Normal'])
    if foam:
        a=node(m,'ShaderNodeVertexColor'); a.layer_name='foam'; r=node(m,'ShaderNodeMapRange'); r.inputs[1].default_value=.25; r.inputs[2].default_value=1.1; L.new(a.outputs[0],r.inputs[0]); mu=node(m,'ShaderNodeMath',operation='MULTIPLY'); L.new(r.outputs[0],mu.inputs[0]); L.new(n.outputs[0],mu.inputs[1]); mx=node(m,'ShaderNodeMix',data_type='RGBA'); L.new(mu.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*rgb,1); mx.inputs[7].default_value=(.6,.66,.7,1); L.new(mx.outputs[2],I['Base Color'])
    o.data.materials.append(m)
    for q in o.data.polygons: q.use_smooth=True
    return o
def seams(m,sx=1.6,sz=.9):   # cladding joints: gives the blades building scale
    L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; tc=node(m,'ShaderNodeTexCoord'); br=node(m,'ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.62; br.inputs['Row Height'].default_value=.21; br.inputs['Mortar Size'].default_value=.0035; br.inputs['Mortar Smooth'].default_value=.1; br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.82,.82,.82,1); br.inputs['Mortar'].default_value=(.12,.12,.12,1); mp=node(m,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.92); L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],br.inputs['Vector'])
    mx=node(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; mx.inputs[6].default_value=p.inputs['Base Color'].default_value; L.new(br.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],p.inputs['Base Color'])
def logo(full=True,z=0,seam=True):
    J=json.load(open(W+'/logo.json')); O=blades(.62,.014)
    if seam: [seams(m) for m in(SIL,NAV,DRK)]
    if full: O+=[shape('st',[p for p,h in J['strips']],RED,.3,.08,.01),shape('le',[p for p,h in J['letters']],RED,.46,-.1,.014),shape('s1',[p for p,h in J['sub']],NAV,.12,-.1,.003),shape('s2',[p for p,h in J['tag']],NAV,.26,-.1,.008)]
    for o in O: o.location.z=z
    return O
def screen(src,w,h,loc,rz=0,em=1.,rx=0,crop=None):
    m=bpy.data.materials.new('v'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(src); t.extension='EXTEND'; p.inputs['Base Color'].default_value=(.01,.01,.01,1); p.inputs['Roughness'].default_value=.6; p.inputs['Specular IOR Level'].default_value=.1; m.node_tree.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=em
    bpy.ops.mesh.primitive_plane_add(size=1); q=bpy.context.object; q.scale=(w,h,1); q.rotation_euler=(math.pi/2+rx,0,rz); q.location=loc; q.data.materials.append(m); im=t.image; r=(im.size[0]/im.size[1])/(w/h); uv=q.data.uv_layers[0].data
    for d in uv:
        if r<1: d.uv.y=.5+(d.uv.y-.5)*r
        else: d.uv.x=.5+(d.uv.x-.5)/r
    return q
def person(x,y,z,s=.17):
    m=BLK; bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=s*.15,radius2=s*.11,depth=s*.5,location=(x,y,z+s*.62)); bpy.context.object.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=8,radius=s*.075,location=(x,y,z+s*.95)); bpy.context.object.data.materials.append(m)
    for k in(-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=s*.05,depth=s*.42,location=(x+k*s*.055,y,z+s*.2)); bpy.context.object.data.materials.append(m)
font=bpy.data.fonts.load(W+'/mont.ttf'); TXT=mat('txt',(.95,.96,1),0,.4,emit=1.3); CON=mat('con',(.16,.165,.175),0,.55)
PN=[('faix_arch','FAIX, UTeM',1),('mip_train','MELAKA INLAND PORT',1),('mhh_pecah2','MELAKA HALAL HUB 2.0',0),('gtp_ribbon','GERMAN TECHNOLOGY PARK',0),('maya_aerial','MAYA RESORT, UMBAI',1),('geo_boat','GEOPARK, PULAU BESAR',1),('karn_crowd','TVET MELAKA',1)]
def src(i): k,l,s=PN[i]; return f'{W}/tex/{k}/0040.jpg' if s else f'{W}/clips/{k}.jpg'
def slab(i,x,y,rz,w=5.2,z=0,lab=True):
    h=w*9/16; e=link(bpy.data.objects.new('e',None)); e.location=(x,y,z); e.rotation_euler=(0,0,rz); G=[box('s',(w+.5,.9,h+2.2),(0,.5,h/2+.3),DRK),screen(src(i),w,h,(0,.03,h/2+.95),0,1.0)]
    for a in(-1,1): G+=[box('f',(.09,.34,h+.2),(a*(w/2+.045),-.02,h/2+.95),SIL)]
    for a in(0,1): G+=[box('f',(w+.18,.34,.09),(0,-.02,.95+a*h+(a*2-1)*.045),SIL)]
    if lab:
        c=bpy.data.curves.new('t','FONT'); c.body=PN[i][1]; c.size=.31; c.extrude=.012; c.font=font; c.materials.append(TXT); t=link(bpy.data.objects.new('t',c)); t.rotation_euler=(math.pi/2,0,0); t.location=(-w/2,-.0,.48); G.append(t)
    for o in G: o.parent=e
    return e
def line(pts,r=.035,m=GLOW):
    c=bpy.data.curves.new('l','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.resolution_u=24; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=3
    for q,p in zip(s.points,pts): q.co=(*p,1)
    c.materials.append(m); return link(bpy.data.objects.new('l',c))
def snap(p,t,lens,fs=None,foc=None,roll=0):
    setcam(0,p,t,lens,fs,foc,roll); setcam(1,p,t,lens,fs,foc,roll)
G2=GLOW.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']

def dark(rgb=(.002,.003,.008)):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*rgb,1); b.inputs[1].default_value=1
def glass(z=0,rough=.07):
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,z)); o=bpy.context.object; m=mat('gl',(.006,.007,.011),0,rough,coat=1); L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; g=node(m,'ShaderNodeNewGeometry'); n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.3; n.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n.inputs['Vector']); r=node(m,'ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.7; r.inputs[3].default_value=.04; r.inputs[4].default_value=.3; L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Roughness']); o.data.materials.append(m); return o
BLUE=mat('blue',(.02,.12,1),0,.3,emit=5); WHT=mat('wht',(.8,.9,1),0,.3,emit=6)
def strip(loc,tgt,sx,sy,e,rgb=(1,1,1)):
    l=area(loc,tgt,sx,e,rgb,sy); return l
def shoot(p0,p1,t0,t1,lens,fs=None,foc=None,r0=0):
    setcam(-1,p0,t0,lens,fs,foc,r0); setcam(0,[(a+b)/2 for a,b in zip(p0,p1)],[(a+b)/2 for a,b in zip(t0,t1)],lens,fs,foc,r0); setcam(1,p1,t1,lens,fs,foc,r0)
from mathutils import Euler,noise

def plain(rgb,st=1):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*rgb,1); b.inputs[1].default_value=st
LENS=24
def S(u,v,d): return ((u-.5)*36/LENS*d,d,(.5-v)*20.25/LENS*d)   # screen fraction + depth -> world
if shot[0]=='b':
    sc.render.film_transparent=True; RED.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.001,.004,1); world('kloofendal_misty_morning_puresky',1.0,.8); cam.location=(0,0,0); snap((0,0,0),(0,1,0),LENS); G2.default_value=1.4
    area((-14,-4,16),(0,20,4),6,2500,(1,.97,.92))
    def hold(pts,d):
        me=bpy.data.meshes.new('h'); me.from_pydata([S(u,v,d) for u,v in pts],[],[tuple(range(len(pts)))]); o=link(bpy.data.objects.new('h',me)); o.is_holdout=True; o.visible_shadow=False; o.visible_glossy=False; o.visible_diffuse=False
    if shot=='b1':
        hold([(.383,.19),(.40,.125),(.555,.115),(.615,.185),(.615,.62),(.52,.66),(.383,.60)],20)
        for i in range(7):
            P=[]; 
            for k in range(60):
                t=k/59; a=-2.4+t*11.5; R=.30-.075*t+.012*i; P.append(S(.497+R*math.sin(a)*(1+1.8*max(0,.22-t)/.22), .74-.62*t+i*.0165+.035*math.cos(a), 20-5*math.cos(a)*(1-.3*t)))
            line(P,.062,RED)
    if shot=='b2':
        hold([(.42,.2),(.44,.14),(.60,.14),(.65,.19),(.65,.72),(.42,.70)],20)
        for n,(k,u,v,d,w,rz) in enumerate([(0,.19,.27,15,6.6,.42),(1,.83,.25,14,6.6,-.42),(4,.30,.56,22,6.6,.3),(5,.79,.56,20,6.4,-.3),(6,.10,.60,13,3.8,.45),(2,.95,.52,16,3.6,-.5)]):
            x,y,z=S(u,v,d); h=w*9/16; e=link(bpy.data.objects.new('e',None)); e.location=(x,y,z); e.rotation_euler=(0,0,rz); G=[box('s',(w+.16,.16,h+.16),(0,.1,0),SIL),screen(src(k),w,h,(0,0,0),0,.9),box('r',(w+.16,.2,.09),(0,.08,-h/2-.12),RED)]
            for o in G: o.parent=e
        for i in range(7): line([S(-.05,.86-i*.012,24),S(.25,.80-i*.014,24),S(.5,.42-i*.014,24),S(.75,.10-i*.012,24),S(1.08,-.03-i*.02,24)],.05,RED)
    if shot=='b3':
        hold([(.36,.13),(.41,.04),(.60,.06),(.65,.13),(.65,.72),(.36,.70)],20)
        O=logo(True,0,False); e=link(bpy.data.objects.new('e',None)); e.location=S(.815,.47,15); e.rotation_euler=(0,0,-.2); e.scale=(.55,)*3
        for o in O: o.parent=e
        for i in range(7): line([S(-.1,.10+i*.035,24),S(.15,.22+i*.03,24),S(.4,.36+i*.02,23),S(.60,.345+i*.0172,20.5),S(.692,.3465+i*.0122,15.2)],.034,RED)
if shot[0]=='m':
    plain((.90,.95,1),1.0); random.seed(11); WH=mat('wh',(.86,.86,.85),0,.55); WH2=mat('wh2',(.8,.81,.83),0,.5); RD=mat('rd',(.62,.001,.004),0,.35,coat=.6)
    bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(WH)
    clear=(lambda x,y:abs(x)<1.55) if shot!='m3' else (lambda x,y:abs(x+.2)<6.2 and -9<y<2.6)
    V=[];F=[]
    def bx(x,y,w,d,h,z=0):
        b=len(V); V.extend([(x+a*w/2,y+c*d/2,z+k*h) for k in(0,1) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]); F.extend([(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7),(b+4,b+5,b+6,b+7)])
    for i in range(-26,27):
        for j in range(-12,50):
            x,y=i*1.25+.62,j*1.25
            if clear(x,y) or (shot=='m2' and abs(x)<4.4) or random.random()<.12: continue
            hh=.35+2.6*random.random()**3*(1.7 if shot=='m1' else 1); n=random.randint(1,3)
            if j%6==0 or i%7==0: continue
            for q in range(n):
                w,d=random.uniform(.42,.95),random.uniform(.42,.95); bx(x+random.uniform(-.1,.1),y+random.uniform(-.1,.1),w*(1-q*.2),d*(1-q*.2),hh*(.55+q*.3))
                if random.random()<.5:
                    H=hh*(.55+q*.3)
                    for f in range(1,int(H/.11)): bx(x,y,w*(1-q*.2)+.12,d*(1-q*.2)+.12,.022,f*.11)
    me=bpy.data.meshes.new('city'); me.from_pydata(V,[],F); me.materials.append(WH); o=link(bpy.data.objects.new('city',me)); b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=2
    strip((-12,-6,13),(0,4,0),2.5,8,2600,(1,.94,.86)); strip((14,10,12),(0,6,0),5,8,700,(.72,.84,1))
    if shot=='m1':
        for i in range(7): line([(-1.0+i*.33,-14,.06),(-1.0+i*.33,6,.06),(-1.0+i*.33,14,.06),(-1.0+i*.33+(i-3)*1.2,24,.06),(-1+i*.33+(i-3)*4,44,.06)],.055,RD)
        for y in(0,8,16): box('c',(.5,.18,.12),(random.choice((-.35,.3)),y,.15),SIL)
        snap((-6.4,-9.5,7.6),(.6,5.0,.2),35,1.1,16.5,.10)
    if shot=='m2':
        for i in range(7): line([(-1.0+i*.33,-14,.06),(-1.0+i*.33,60,.06)],.045,RD)
        for n,k in enumerate((0,1,2,4,5,6,3)):
            sx=-1 if n%2==0 else 1; y=-1.5+n*2.9; w=3.6; h=w*9/16; e=link(bpy.data.objects.new('e',None)); e.location=(sx*2.75,y,0); e.rotation_euler=(0,0,-sx*.55); G=[box('s',(w+.16,.22,h+.5),(0,.13,h/2+.25),WH2),screen(src(k),w,h,(0,.0,h/2+.4),0,.95),box('r',(w+.16,.26,.07),(0,.12,.3),RD)]
            for o in G: o.parent=e
        for o in logo(False,0,False): o.scale=(.95,)*3; o.location.y+=25
        snap((.35,-7.0,1.15),(-.05,10,1.75),24,1.6,8.5,.02)
    if shot=='m3':
        logo(True,.42,False); box('pl',(11,1.8,.4),(0,0,.2),WH2)
        for i in range(7): line([(-1.0+i*.33,-20,.06),(-1.2+i*.4,-6,.06),(-2.4+i*.8,-1.0,.06)],.045,RD)
        strip((-5,-12,9),(0,0,3),3,3,650,(1,.97,.92)); snap((-4.6,-13.2,4.4),(-.1,0,2.85),31,1.4,14.2,-.02)
if shot[0]=='g':
    plain((.80,.88,1),.9); 
    def gl(rgb,rough=.02,ior=1.48):
        m=bpy.data.materials.new('g'); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value=(*rgb,1); I['Transmission Weight'].default_value=1; I['Roughness'].default_value=rough; I['IOR'].default_value=ior; I['Coat Weight'].default_value=.5; return m
    CL=gl((.93,.97,1)); BG=gl((.10,.22,.78)); RG=gl((.95,.05,.06))
    # curved studio sweep with soft colour
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(170,110,1); o.location=(0,19,8); o.rotation_euler=(math.pi/2,0,0); m=bpy.data.materials.new('bd'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; tc=node(m,'ShaderNodeTexCoord'); gr=node(m,'ShaderNodeTexNoise'); gr.inputs["Scale"].default_value=4.4; gr.inputs['Detail'].default_value=0; mp=node(m,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.7); L=m.node_tree.links; L.new(tc.outputs['UV'],mp.inputs[0]); L.new(mp.outputs[0],gr.inputs['Vector']); rp=node(m,'ShaderNodeValToRGB'); el=rp.color_ramp.elements; el[0].position=.33; el[0].color=(.05,.16,.62,1); el[1].position=.68; el[1].color=(1,.30,.22,1); q=el.new(.45); q.color=(.45,.68,1,1); q=el.new(.55); q.color=(1,.92,.88,1); L.new(gr.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.0; p.inputs['Base Color'].default_value=(0,0,0,1); o.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,0)); f=mat('fl',(.72,.78,.9),0,.12,coat=1); bpy.context.object.data.materials.append(f)
    strip((-6,-5,9),(0,0,3),1.2,9,1300); strip((7,-5,6),(0,0,3),1,8,800,(1,.9,.85)); 
    if shot!='g2':
        O=logo(shot=='g3',.35 if shot=='g3' else 0,False); mm={'silver':CL,'steel':CL,'navy':BG,'red':RED if shot=='g3' else RG}
        for o in O:
            n=o.data.materials[0].name.split('.')[0]
            if o.name.startswith('b') or o.name.startswith('st'): o.data.materials[0]=mm[n] if not o.name.startswith('st') else RG
            if o.name.startswith('b'): o.data.bevel_depth=.05; o.data.offset=-.05; o.data.bevel_resolution=4
    if shot=='g1':
        for i in range(7): o=box('r',(9,.3,.3),(-5.2,.3,.6+i*.62),RG); bv=o.modifiers.new('b','BEVEL'); bv.width=.06; bv.segments=4
        snap((-3.4,-4.9,2.2),(-.05,0,3.9),30,1.6,5.2,-.22)
    if shot=='g2':
        for n,k in enumerate((0,1,4,5,6,2,3)):
            w=5.0; h=w*9/16; y=n*2.1; x=-3.6+n*2.75; e=link(bpy.data.objects.new('e',None)); e.location=(x,y,2.0+n*.12); e.rotation_euler=(0,0,.5); s=box('s',(w+.5,.34,h+.5),(0,0,0),CL); b=s.modifiers.new('b','BEVEL'); b.width=.1; b.segments=5; s.scale=(1,1,1); s.dimensions=(w+.5,.34,h+.5); bpy.context.view_layer.update(); G=[s,screen(src(k),w,h,(0,-.19,0),0,.95),box('r',(.1,.36,h+.5),(-w/2-.32,0,0),RG)]
            for o in G: o.parent=e
        snap((-1.2,-9.2,2.7),(.75,4,2.2),26,2.2,9.4,-.05)
    if shot=='g3': snap((-2.6,-13.6,2.2),(-.1,0,3.15),32,3,13.6)

r=sc.render; r.engine='CYCLES'; r.fps=fps; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=pct; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; r.image_settings.file_format='PNG'
c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=12 if shot[0]=='g' else 5; c.glossy_bounces=6 if shot[0]=='g' else 4; c.transmission_bounces=10; c.diffuse_bounces=2; c.volume_bounces=0; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.frame_start=0; sc.frame_end=N; os.makedirs(OUT,exist_ok=True); import time
fl=range(int(fr.split('-')[0]),int(fr.split('-')[1])+1) if '-' in fr else [int(x) for x in fr.split(',')]
for f in fl:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-t,1),flush=True)
