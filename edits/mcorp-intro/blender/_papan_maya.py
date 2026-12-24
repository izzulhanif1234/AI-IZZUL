"""Kaca intro MCORP. BAHAN=<folder tex/logo/latar> python3 sinema.py BABAK OUT 0-81 [pct] [spp]  (nombor bingkai global)"""
import bpy,json,sys,os,math,random
from mathutils import Vector
W=os.environ.get('BAHAN') or os.path.dirname(os.path.abspath(__file__)); shot,OUT,fr=sys.argv[1:4]; pct=int(sys.argv[4]) if len(sys.argv)>4 else 100; spp=int(sys.argv[5]) if len(sys.argv)>5 else 40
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
PN=[('faix_arch','FAIX, UTeM',1),('mip_train','MELAKA INLAND PORT',1),('mhh_pecah2','MELAKA HALAL HUB 2.0',0),('gtp_ribbon','GERMAN TECHNOLOGY PARK',0),('maya_aerial','MAYA RESORT, UMBAI',1),('geo_boat','GEOPARK, PULAU BESAR',1),('karn_crowd','TVET MELAKA',1),('retort_group','DANA TVET',1)]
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

world('studio_small_09',.38,1.2); w0=sc.world
def gl(rgb,rough=.0,ior=1.45):
    m=bpy.data.materials.new('g'); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value=(*rgb,1); I['Transmission Weight'].default_value=1; I['Roughness'].default_value=rough; I['IOR'].default_value=ior; L=m.node_tree.links; tc=node(m,'ShaderNodeTexCoord'); nz=node(m,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.7; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.7; mr=node(m,'ShaderNodeMapRange'); mr.inputs[1].default_value=.56; mr.inputs[2].default_value=.74; mr.inputs[3].default_value=rough; mr.inputs[4].default_value=.16; L.new(tc.outputs['Object'],nz.inputs['Vector']); L.new(nz.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],I['Roughness']); return m
CL=gl((.97,.985,1)); BG=gl((.16,.30,.95)); RG=gl((1,.10,.10)); CHR=mat('chr',(.9,.91,.93),1,.06); SRED=mat('sr',(.70,.004,.010),0,.25,coat=1); SNAV=mat('sn',(.004,.014,.15),.1,.22,coat=1)
def emis(f):
    m=bpy.data.materials.new('e'); m.use_nodes=True; n=m.node_tree; t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(f); t.extension='EXTEND'; em=node(m,'ShaderNodeEmission'); n.links.new(t.outputs[0],em.inputs[0]); n.links.new(em.outputs[0],n.nodes['Material Output'].inputs[0]); return m,t.image
def back(f,d=26,k=1.0,o=(0,0)):
    m,im=emis(W+'/e/'+f+'.png'); a=[S(.5-k/2,.5+k/2,d),S(.5+k/2,.5+k/2,d),S(.5+k/2,.5-k/2,d),S(.5-k/2,.5-k/2,d)]; me=bpy.data.meshes.new('b'); me.from_pydata(a,[],[(0,1,2,3)]); u=me.uv_layers.new().data
    for q,v in zip(u,((0,0),(1,0),(1,1),(0,1))): q.uv=v
    me.materials.append(m); link(bpy.data.objects.new('b',me))
def prism(pts,y0,y1,m,bev=.05,par=None):   # polygon in local x,z extruded in y
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]))<0: pts=pts[::-1]
    n=len(pts); V=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(V,[],F); me.materials.append(m); o=link(bpy.data.objects.new('p',me)); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='NONE'; o.parent=par
    for q in me.polygons: q.use_smooth=False
    return o
def pic(pts,y,f,par=None):
    m,im=emis(f); X=[p[0] for p in pts]; Z=[p[1] for p in pts]; w,h=max(X)-min(X),max(Z)-min(Z); r=(im.size[0]/im.size[1])/(w/h)
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]))<0: pts=pts[::-1]
    me=bpy.data.meshes.new('i'); me.from_pydata([(x,y,z) for x,z in pts],[],[tuple(range(len(pts)))]); u=me.uv_layers.new().data
    for l in me.loops:
        x,z=pts[l.vertex_index]; a=(x-min(X))/w; b=(z-min(Z))/h
        if r>1: a=.5+(a-.5)/r
        else: b=.5+(b-.5)*r
        u[l.index].uv=(a,b)
    me.materials.append(m); o=link(bpy.data.objects.new('i',me)); o.parent=par; return o
def emp(loc,rot=(0,0,0),sc_=1):
    e=link(bpy.data.objects.new('e',None)); e.location=loc; e.rotation_euler=rot; e.scale=(sc_,)*3; return e
LP={k:[px(*q) for q in p] for k,p in dict(b1=[(1170,107),(1208,302),(478,1312)],b2=[(1170,107),(1567,981),(1208,302)],b3=[(1208,302),(1567,981),(1201,572),(478,1312)],b4=[(1201,572),(1567,981),(1140,637)]).items()}
def mark(par,foot=None,navy=None,d=.7,bev=.05):
    prism(LP['b1'],-d/2,d/2,CL,bev,par); prism(LP['b2'],-d/2,d/2,CL,bev,par); prism(LP['b3'],-d/2-.06,d/2,CL if foot else (navy or BG),bev,par); prism(LP['b4'],-d*.35,d*.45,CL,bev,par)
    if foot: pic(LP['b3'],d/2+.02,foot,par)
def move(e,dl,dr=(0,0,0)):   # streak across the shutter
    L=Vector(e.location); R=Vector(e.rotation_euler)
    for f,k in((-1,-1),(0,0),(1,1)): e.location=L+Vector(dl)*k; e.rotation_euler=R+Vector(dr)*k; e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
snap((0,0,0),(0,1,0),LENS)
strip((-7,1,6),(0,9,0),1,7,500); strip((8,2,5),(0,9,0),1,7,350); strip((0,3,-6),(0,9,0),6,1,150)

M=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../src/masa.json')); BT=M['beats']; f0,f1=(0,10); DUR=f1-f0
VID=[]; ANIM=[]; clampf=lambda x,a=0.,b=1.:max(a,min(b,x))
def bz(x): x=clampf(x); return 1-(1-x)**4                      # laju masuk, lembut berhenti
def io(x): x=clampf(x); return x*x*(3-2*x)
def spr(t,k=.30,z=.42):                                          # spring terlajak sikit
    if t<=0: return 0.
    w=k; wd=w*math.sqrt(1-z*z); return 1-math.exp(-z*w*t)*(math.cos(wd*t)+z*w/wd*math.sin(wd*t))
def mix(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
def an(o,fn): ANIM.append((o,fn)); return o
def vid(pts,y,i,par,off=0):
    o=pic(pts,y,src(i),par); im=[n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0].image
    if PN[i][0]=='geo_boat': VID.append((im,lambda f:f'{W}/tex/geo_boat/{92+int((f-268 if f>=250 else f)*.6)%72:04d}.jpg'))
    elif PN[i][2]: VID.append((im,lambda f,k=PN[i][0]:f'{W}/tex/{k}/{1+(int(f*1.0)+off)%(150 if k=='retort_group' else 165):04d}.jpg'))
    return o
def latar(d=40,k=1.,ikut=True):
    m,im=emis(f'{W}/latar/element-{f0:03d}.jpeg'); a=[S(.5-k/2,.5+k/2,d),S(.5+k/2,.5+k/2,d),S(.5+k/2,.5-k/2,d),S(.5-k/2,.5-k/2,d)]; me=bpy.data.meshes.new('b'); u=[((.5+(x-.5)*k),(.5+(y-.5)*k)) for x,y in((0,0),(1,0),(1,1),(0,1))]
    if ikut: a=[(x,z,-y) for x,y,z in a]                         # ruang kamera
    me.from_pydata(a,[],[(0,1,2,3)]); l=me.uv_layers.new().data
    for q,v in zip(l,((0,0),(1,0),(1,1),(0,1))): q.uv=v
    me.materials.append(m); o=link(bpy.data.objects.new('b',me)); o.parent=cam if ikut else None; VID.append((im,lambda f:f'{W}/latar/element-{f+f0:03d}.jpeg')); return o
nz=noise.noise if 'noise' in globals() else __import__('mathutils').noise.noise
def tangan(t,a=1.):                                              # kamera dipegang tangan
    s=(t+f0)/30; return Vector((nz((s*.9,1,0)),nz((s*.8,5,0))*.4,nz((s*1.0,9,0))))*.09*a, (nz((s*1.3,2,3))*.0055*a,nz((s*.7,4,3))*.006*a,nz((s*1.2,7,3))*.0055*a)
def kamera(fn,a=1.):
    def g(t):
        p,l,roll,lens=fn(t); dp,dr=tangan(t,a); e=(Vector(l)-Vector(p)).to_track_quat('-Z','Y').to_euler(); e.rotate_axis('Z',roll+dr[1]); e.rotate_axis('X',dr[0]); e.rotate_axis('Y',dr[2]); cd.lens=LENS; return tuple(Vector(p)+dp),tuple(e),1
    an(cam,g)
for o in (cam,): o.animation_data_clear()
cd.animation_data_clear(); cd.dof.use_dof=False; cd.lens=LENS


# ---------- dunia putih: studio 3D sebenar, satu set untuk intro dan penutup ----------
def studio(floorz=0.):
    w=sc.world; n=w.node_tree; bg=n.nodes['Background']; bg.inputs[1].default_value=.62; [setattr(q.inputs['Rotation'],'default_value',(0,0,.38+1.9)) for q in n.nodes if q.type=='MAPPING']
    lp=n.nodes.new('ShaderNodeLightPath'); wb=n.nodes.new('ShaderNodeBackground'); wb.inputs[0].default_value=(.90,.925,.96,1); ms=n.nodes.new('ShaderNodeMixShader'); tc=n.nodes.new('ShaderNodeTexCoord'); sx=n.nodes.new('ShaderNodeSeparateXYZ'); mp=n.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.1; mp.inputs[2].default_value=.25; mm=n.nodes.new('ShaderNodeMath'); mm.operation='MAXIMUM'; n.links.new(tc.outputs['Generated'],sx.inputs[0]); n.links.new(sx.outputs['Y'],mp.inputs[0]); n.links.new(mp.outputs[0],mm.inputs[0]); n.links.new(lp.outputs['Is Camera Ray'],mm.inputs[1]); n.links.new(mm.outputs[0],ms.inputs[0]); n.links.new(bg.outputs[0],ms.inputs[1]); n.links.new(wb.outputs[0],ms.inputs[2]); n.links.new(ms.outputs[0],n.nodes['World Output'].inputs[0])
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    # lantai putih yang larut ke latar (tiada garis ufuk)
    bpy.ops.mesh.primitive_plane_add(size=600,location=(0,60,floorz)); o=bpy.context.object; m=bpy.data.materials.new('lt'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.84,.86,.89,1); p.inputs['Roughness'].default_value=.24; p.inputs['Specular IOR Level'].default_value=.6; L=m.node_tree.links
    cdn=node(m,'ShaderNodeCameraData'); mr=node(m,'ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=14; mr.inputs[2].default_value=58; L.new(cdn.outputs['View Distance'],mr.inputs[0]); em=node(m,'ShaderNodeEmission'); em.inputs[0].default_value=(.90,.925,.96,1); mx=node(m,'ShaderNodeMixShader'); L.new(mr.outputs[0],mx.inputs[0]); L.new(p.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]); o.data.materials.append(m)
    sn=bpy.data.lights.new('s','SUN'); sn.energy=2.0; sn.specular_factor=.15; sn.angle=.12; so=link(bpy.data.objects.new('s',sn)); so.rotation_euler=(.62,.42,.2)
MET=mat('met',(.72,.735,.76),1,.20,brush=.07,aniso=.4); MDK=mat('mdk',(.30,.315,.34),1,.24,brush=.06); MNV=mat('mnv',(.004,.012,.13),.2,.3,coat=.5); MRD=mat('mrd',(.50,.0,.004),0,.38,coat=.25)
def lens(fn): LENSA.append(fn)
LENSA=[]
def cam_(fn,a=1.):                                                 # fn -> (kedudukan, sasaran, roll, lens)
    def g(t):
        p,l,roll,ln=fn(t); dp,dr=tangan(t,a); e=(Vector(l)-Vector(p)).to_track_quat('-Z','Y').to_euler(); e.rotate_axis('Z',roll+dr[1]*.6); e.rotate_axis('X',dr[0]*.6); e.rotate_axis('Y',dr[2]*.6); return tuple(Vector(p)+dp),tuple(e),1
    an(cam,g); LENSA.append(lambda t:fn(t)[3])
def pth(K,t):                                                      # laluan kamera licin
    return tuple(path(K,t))
ZL=.42                                                             # tinggi logo dari lantai
def bilah(par,tk=.42):
    return {k:prism(LP[k],-(tk+.05 if k=='b3' else tk),tk,m,.05,par) for k,m in(('b1',MET),('b2',MDK),('b3',MNV),('b4',MET))}
def lengkap(e):                                                    # huruf & jalur rasmi daripada fail logo
    O=[o for o in logo(True,0,False) if not o.name.startswith('b')]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='CURVE' and o.name[:2] in('b1','b2','b3','b4')]; q={}
    for o in O: k=o.name[:2]; o.data.materials[0]=MRD if k in('st','le') else MNV; z=emp((0,0,0)); z.parent=e; o.parent=z; q[k]=z
    return q
def tiub(pts,r,m,sm=0.):
    c=bpy.data.curves.new('g','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('NURBS' if sm else 'POLY'); s.points.add(len(pts)-1)
    if sm: s.use_endpoint_u=True; s.order_u=3
    for q,p in zip(s.points,pts): q.co=(*p,1)
    c.materials.append(m); c.bevel_factor_mapping_end='SPLINE'; o=link(bpy.data.objects.new('g',c)); return o
TUMBUH=[]
def maket(x,y,sk=.56,rz=.40):                                      # bangunan MCORP putih kosong di belakang logo
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import maket as mk; o=mk.bina(); o.location=(x+17.5,y+66,0); o.rotation_euler=(0,0,rz); o.scale=(sk,)*3; return o
def tumbuh(o,fn): TUMBUH.append((o,fn))
def tulis(s,size,m,loc,rot=(math.pi/2,0,0),al='LEFT',par=None,ex=.02):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ex; c.font=font; c.align_x=al; c.materials.append(m); o=link(bpy.data.objects.new('t',c)); o.rotation_euler=rot; o.location=loc; o.parent=par; return o
STAT={0:'RM48.6 juta potensi hasil sewaan',1:'12,600 TEU kapasiti sebulan',2:'6 ekar dijual kepada Kewpie Malaysia',6:'7,148 pelajar daripada 62 institusi',7:'27 daripada 29 permohonan diluluskan'}
NAMA=['FAIX, MCORP × UTeM','Melaka Inland Port','Melaka Halal Hub 2.0','German Technology Park','Maya Resort, Umbai','Geopark, Pulau Besar','TVET Negeri Melaka','Dana Inisiatif TVET Melaka']
def bingkai(i,par,w=6.0,h=3.375,off=0,label=True):                 # bingkai logam bercerun ikut sudut logo
    sk=h*.27; P=lambda g:[(-w/2-sk-g*1.05,-h/2-g),(w/2-sk+g*.95,-h/2-g),(w/2+sk+g*1.05,h/2+g),(-w/2+sk-g*.95,h/2+g)]
    prism(P(.13),-.02,.30,MET,.03,par); vid(P(0),-.045,i,par,off); a=P(.13); prism([a[0],(a[0][0]+.34,a[0][1]),(a[3][0]+.34,a[3][1]),a[3]],-.10,.32,MNV if i%2 else MRD,.02,par)
    if label: tulis(NAMA[i],.44,MNV,(-w/2-sk+.1,0,-h/2-.58),par=par); i in STAT and tulis(STAT[i],.32,MRD,(-w/2-sk+.1,0,-h/2-1.02),par=par)

# ---- adegan storyboard peralihan kategori; digabung dengan pembantu dalam sinema.py oleh tools/papan.sh ----
X=W+'/sbx/'
def rangka(f,w,h,loc,rz=0,bar=MRD,sk=.27,tepi=.13):
    e=emp(loc,(0,0,rz)); s=h*sk; Pn=lambda g:[(-w/2-s-g*1.05,-h/2-g),(w/2-s+g*.95,-h/2-g),(w/2+s+g*1.05,h/2+g),(-w/2+s-g*.95,h/2+g)]
    prism(Pn(tepi),-.02,.30,MET,.03,e); pic(Pn(0),-.045,f,e); a=Pn(tepi); prism([a[0],(a[0][0]+.34,a[0][1]),(a[3][0]+.34,a[3][1]),a[3]],-.10,.32,bar,.02,e); return e
def beam(a,b,r,m,rh=None):                                        # rasuk keluli profil I antara dua titik
    a,b=Vector(a),Vector(b); d=b-a; L=d.length; rh=rh or r*1.5; t=r*.22; Vv,Ff=[],[]
    for x0,x1,y0,y1 in((-r,r,-rh,-rh+t),(-r,r,rh-t,rh),(-t/2,t/2,-rh,rh)):
        n=len(Vv); Vv+=[(x,y,z) for z in(0,L) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; Ff+=[tuple(n+i for i in q) for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me=bpy.data.meshes.new('b'); me.from_pydata(Vv,[],Ff); me.materials.append(m); o=link(bpy.data.objects.new('b',me)); o.location=a; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def gear(n,R,m,loc,rot=0,tb=.5,rx=math.pi/2,spok=5,hub=None):
    c=bpy.data.curves.new('g','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=tb/2; c.bevel_depth=.035; c.bevel_resolution=3; p=2*math.pi/n; a=R*2/n*1.02
    def sp(pts):
        s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for q,v in zip(s.points,pts): q.co=(v[0],v[1],0,1)
    O=[]
    for i in range(n):
        for da,r in((-.27,R-a*1.15),(-.15,R+a*.95),(.15,R+a*.95),(.27,R-a*1.15),(.5,R-a*1.2)): O.append((r*math.cos((i+da)*p),r*math.sin((i+da)*p)))
    sp(O); sp([(R*.13*math.cos(t*.1309),R*.13*math.sin(t*.1309)) for t in range(48)])
    for i in range(spok):                                          # bukaan antara jejari
        a0,a1=(i+.13)*2*math.pi/spok,(i+.87)*2*math.pi/spok; ro,ri=R*.76-a*.3,R*.32
        sp([(ro*math.cos(a0+(a1-a0)*t/14),ro*math.sin(a0+(a1-a0)*t/14)) for t in range(15)]+[(ri*math.cos(a1-.12-(a1-a0-.24)*t/8),ri*math.sin(a1-.12-(a1-a0-.24)*t/8)) for t in range(9)])
    c.materials.append(m); o=link(bpy.data.objects.new('g',c)); o.location=loc; o.rotation_euler=(rx,rot,0); bpy.ops.mesh.primitive_cylinder_add(radius=R*.125,depth=tb*1.7,vertices=48,location=loc,rotation=(rx,0,0)); bpy.context.object.data.materials.append(hub or MDK); bpy.ops.object.shade_smooth(); return o
def garis(P_,r=.02,m=MNV,cyc=False): return tiub(P_+(P_[:1] if cyc else []),r,m)
LG=[(p[0]-px(1090,0)[0],p[1]) for p in (LP['b1'][0],LP['b1'][2],LP['b3'][2],LP['b2'][1])]     # garis luar segi tiga logo

if shot=='pelan':                                                  # segi tiga logo rebah jadi pelan; rangka mula naik dari garisan
    studio(); sh=mat('kertas',(.045,.10,.34),0,.55); lt=mat('dakwat',(.9,.94,1),0,.6); hl=mat('halus',(.22,.32,.62),0,.7)
    prism([(-15,-.02),(15,-.02),(15,.03),(-15,.03)],-3,19,sh,.01)
    for i in range(-14,15): garis([(i,-2.6,.035),(i,18.6,.035)],.007 if i%5 else .014,hl)
    for j in range(-2,19): garis([(-14.6,j,.035),(14.6,j,.035)],.007 if j%5 else .014,hl)
    G=[(x*1.35,1.0+z*1.75) for x,z in LG]; garis([(x,y,.06) for x,y in G],.05,lt,True); garis([(LP['b1'][1][0]*1.35-px(1090,0)[0]*1.35,1+LP['b1'][1][1]*1.75,.06),(G[1][0],G[1][1],.06)],.03,lt); garis([(LP['b1'][1][0]*1.35-px(1090,0)[0]*1.35,1+LP['b1'][1][1]*1.75,.06),(G[3][0],G[3][1],.06)],.03,lt)
    for x0,x1,y in((-6.5,6.5,-.6),): garis([(x0,y,.06),(x1,y,.06)],.018,lt); [garis([(x,y-.3,.06),(x,y+.3,.06)],.018,lt) for x in(x0,x1)]
    garis([(8.2,1,.06),(8.2,14.6,.06)],.018,lt); [garis([(7.9,y,.06),(8.5,y,.06)],.018,lt) for y in(1,14.6)]
    for k_,(r,x,y) in enumerate(((1.6,-10.2,13),(1.1,10.8,4.2),(.7,-10.5,3.2))): garis([(x+r*math.cos(t*.1309),y+r*math.sin(t*.1309),.06) for t in range(49)],.02,lt); garis([(x-r*1.3,y,.06),(x+r*1.3,y,.06)],.012,lt); garis([(x,y-r*1.3,.06),(x,y+r*1.3,.06)],.012,lt)
    A,Bk,In,Rt=G
    def lr(a,b,u): return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u
    for n in range(7):                                             # tiang & kekuda naik berturutan di sepanjang garisan
        u=.06+n*.15; l=lr(Bk,A,u); q=lr(Rt,A,u*.93); hh=2.9*max(0,1-n*.13); 
        if hh<=.3: continue
        beam((*l,0),(*l,hh),.13,MET); beam((*q,0),(*q,hh),.13,MET)
        if n<4: c=((l[0]+q[0])/2,(l[1]+q[1])/2); beam((*l,hh),(*c,hh+.95),.11,MRD if n==0 else MET); beam((*q,hh),(*c,hh+.95),.11,MRD if n==0 else MET)
    cam_(lambda t:((-6.6,-9.6,11.2),(.5,6.3,.4),0,29),0)
if shot=='struktur':                                               # dewan keluli berbentuk segi tiga -> kilang sebenar di hujung
    studio()
    for i in range(9):
        y=i*3.2; m=MRD if i==8 else MET; beam((-6,y,0),(-6,y,4.4),.17,m); beam((6,y,0),(6,y,4.4),.17,m); beam((-6,y,4.4),(0,y,8.2),.16,m); beam((6,y,4.4),(0,y,8.2),.16,m); beam((-4.2,y,5.5),(4.2,y,5.5),.07,MDK); beam((0,y,5.5),(0,y,8.1),.06,MDK)
        for sx in(-1,1): beam((sx*2.1,y,5.5),(sx*2.1,y,6.8),.05,MDK); beam((sx*2.1,y,5.5),(0,y,8.0),.05,MDK)
    for sx in(-1,1):
        for u in(.05,.35,.68,.97): beam((sx*6*(1-u),0,4.4+3.8*u),(sx*6*(1-u),25.6,4.4+3.8*u),.07,MNV if u<.1 else MET)
        beam((sx*6,0,2.4),(sx*6,25.6,2.4),.06,MET)
        for i in range(0,8,2): beam((sx*6,i*3.2,0),(sx*6,(i+1)*3.2,4.4),.04,MRD); beam((sx*6,i*3.2,4.4),(sx*6,(i+1)*3.2,0),.04,MRD)
    pic([(-5.85,.02),(5.85,.02),(5.85,4.3),(0,8.0),(-5.85,4.3)],25.7,X+'gtp_invest.jpg')
    cam_(lambda t:((-1.6,-7.5,2.0),(.3,25,3.7),0,30),0)
if shot=='gear':                                                   # gear logam membuka bingkai projek
    studio(); rangka(W+'/clips/mhh_pecah2.jpg',6.4,3.6,(1.2,5.0,3.5),0)
    a=.0; n1,n2,n3=28,18,14; R=lambda n:n*.093
    c1=(-3.4,1.6,2.9); th=.62; d=R(n1)+R(n2)+.04; c2=(c1[0]+d*math.cos(-.32),1.6,c1[2]+d*math.sin(-.32)); d3=R(n2)+R(n3)+.04; c3=(c2[0]+d3*math.cos(.30),1.6,c2[2]+d3*math.sin(.30))
    def fasa(n0,r0,ang,n): return ang+math.pi+math.pi/n+(ang-r0)*n0/n
    r1=0.; r2=fasa(n1,r1,-.32,n2); r3=fasa(n2,r2,.30,n3)
    gear(n1,R(n1),MET,c1,-r1,.62); gear(n2,R(n2),MNV,c2,-r2,.62,hub=MET); gear(n3,R(n3),MRD,c3,-r3,.62,spok=4,hub=MET)
    beam((-9,3.4,.9),(9.5,3.4,.9),.16,MET); beam((-6.9,3.4,.9),(-6.9,3.4,7.5),.16,MET); beam((7.6,3.4,.9),(7.6,3.4,7.5),.16,MET); beam((-6.9,3.4,7.3),(.4,3.4,8.8),.14,MRD); beam((7.6,3.4,7.3),(.4,3.4,8.8),.14,MRD)
    cam_(lambda t:((-1.6,-11.6,3.3),(.5,3,3.75),0,27),0)
def nilai(x,y): return nz((x*.055+3,y*.055,1.7))+.45*nz((x*.13,y*.13+7,.3))
def tinggi(x,y): h=nilai(x,y)*4.2+.6-abs(x)*.0; h*=min(1,max(0,(abs(x-1.5*math.sin(y*.09))-1.8)/7)); return max(0,round(h*3)/3)
if shot in('rangkaian',):                                          # peta relief putih; laluan cahaya merah & biru menyambung titik
    studio(); N=230; Vv=[]; Ff=[]; sx,sy=80,95
    for j in range(N):
        for i in range(N): x=-sx/2+sx*i/(N-1); y=-12+sy*j/(N-1); Vv.append((x,y,tinggi(x,y)*.55+.01))
    for j in range(N-1):
        for i in range(N-1): q=j*N+i; Ff.append((q,q+1,q+N+1,q+N))
    me=bpy.data.meshes.new('peta'); me.from_pydata(Vv,[],Ff); me.materials.append(mat('peta',(.40,.44,.53),0,.8)); link(bpy.data.objects.new('peta',me))
    def sinar(rgb,s):
        m=bpy.data.materials.new('sn'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value=(*rgb,1); p['Emission Color'].default_value=(*rgb,1); p['Emission Strength'].default_value=s; return m
    SR_,SB=sinar((.80,.0,.01),.75),sinar((.01,.05,.55),.8); H=lambda x,y,o=.16:(x,y,tinggi(x,y)*.55+o)
    PT=[(-9,9),(8,14),(-13,27),(12,31),(0,24),(-5,44),(9,50),(1,58)]
    def laluan(a,b,m,r=.06,bow=2.):
        a,b=PT[a],PT[b]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); Q=[]
        for i in range(41): u=i/40; o=math.sin(u*math.pi)*bow; x,y=a[0]+dx*u-dy/L*o,a[1]+dy*u+dx/L*o; Q.append((x,y,tinggi(x,y)*.55+.12+math.sin(u*math.pi)*.55))
        tiub(Q,r,m,1)
    for a,b,m,bw in((0,4,SR_,2),(1,4,SB,-2),(2,4,SB,1.5),(3,4,SR_,-1.6),(4,5,SR_,1.4),(4,6,SB,-1.7),(5,7,SB,1),(6,7,SR_,1.2),(0,2,SR_,1.3),(1,3,SB,-1.4)): laluan(a,b,m,.075,bw)
    for i in range(3): tiub([(-.55+i*.55,-13,.12),(-.5+i*.5,0,.12),(-.3+i*.3,12,.12),(0,24,.14)],.06,(SR_,MET,SB)[i],1)
    for i,(x,y) in enumerate(PT):
        z=tinggi(x,y)*.55; s=.30 if i!=4 else .52; e=emp((x,y,z+.55),(0,0,0),s); [prism(LP[k_],-.35,.35,m,.05,e) for k_,m in(('b1',MET),('b2',MDK),('b3',MNV),('b4',MET))]; garis([(x,y,z),(x,y,z+.7)],.04,MET)
    cam_(lambda t:((-3.5,-9.5,7.6),(.3,22,.6),0,27),0)
if shot=='landasan':                                               # dua cahaya jadi rel dan jalan -> Melaka Inland Port
    studio(); ln=mat('jalan',(.30,.32,.37),0,.6); wh=mat('putih',(.9,.9,.92),0,.6)
    def lkg(y): return -2.6+.0*y+1.7*math.sin(max(0,(y+8))*.055)
    ys=[-12+i*1. for i in range(46)]
    for o_,m in((-.75,MRD),(.75,MRD)): tiub([(lkg(y)+o_-1.6,y,.22) for y in ys],.075,m,1)
    for i in range(64): y=-11+i*.68; x=lkg(y)-1.6; prism([(x-1.25,.0),(x+1.25,.0),(x+1.25,.13),(x-1.25,.13)],y-.13,y+.13,MET,.015)
    Vv=[];Ff=[]
    for i,y in enumerate(ys): x=lkg(y)+3.4; Vv+=[(x-1.9,y,.03),(x+1.9,y,.03)]; i and Ff.append((2*i-2,2*i-1,2*i+1,2*i))
    me=bpy.data.meshes.new('r'); me.from_pydata(Vv,[],Ff); me.materials.append(ln); link(bpy.data.objects.new('r',me))
    for o_ in(-1.75,1.75): tiub([(lkg(y)+3.4+o_,y,.05) for y in ys],.05,MNV,1)
    for i in range(16): y=-11+i*2.6; tiub([(lkg(y)+3.4,y,.05),(lkg(y+1.3)+3.4,y+1.3,.05)],.045,wh)
    rangka(X+'v_mip_aerial.jpg',15.5,8.7,(.4,22,5.0),0,MNV,.27,.2)
    cam_(lambda t:((-1.4,-9.6,2.7),(.3,20,3.6),0,27),0)
if shot=='riak':                                                   # riak air; pulau sebenar muncul bersama pantulannya
    studio(); N=420; Vv=[]; Ff=[]; sx,sy=64,60
    def rk(x,y):
        z=0
        for cx,cy,a,f in((0,3.2,.075,2.6),(-5.5,7,.03,3.1),(7,6,.026,3.3)): d=math.hypot(x-cx,y-cy); z+=a*math.cos(d*f)*math.exp(-d*.17)*min(1,.35+d*.5)
        return z+.012*nz((x*.6,y*.9,0))
    for j in range(N):
        for i in range(N): x=-sx/2+sx*i/(N-1); y=-10+sy*(j/(N-1))**1.5; Vv.append((x,y,.12+rk(x,y)))
    for j in range(N-1):
        for i in range(N-1): q=j*N+i; Ff.append((q,q+1,q+N+1,q+N))
    me=bpy.data.meshes.new('air'); me.from_pydata(Vv,[],Ff); m=mat('air',(.012,.085,.20),0,.035); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=1.; me.materials.append(m); [setattr(q,'use_smooth',True) for q in me.polygons]; link(bpy.data.objects.new('air',me))
    rangka(X+'v_geo_aerial.jpg',12.4,7.0,(.2,13,4.3),0,MNV,.27,.17)
    cam_(lambda t:((-1.2,-8.4,2.7),(.2,13,2.9),0,28),0)
if shot=='bumbung':                                                # padanan bentuk: segi tiga logo = bumbung Maya Resort
    studio(); w,h=19.2,10.8; o=pic([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],0,X+'v_maya_entrance.jpg'); o.location=(0,12,5.2)
    ax,az=(.866-.5)*w,5.2+(.5-.035)*h; s=1.02; apx_=LP['b1'][0]; e=emp((ax-apx_[0]*s*.86,10.6,az-apx_[1]*s*.86+.0),(0,0,0),s*.86); [prism(LP[k_],-.35,.35,m,.05,e) for k_,m in(('b1',MET),('b2',MDK),('b3',MNV),('b4',MET))]
    cam_(lambda t:((2.3,-3.2,6.45),(2.3,12,6.45),0,38),0)
if shot=='siluet':                                                 # pintu cahaya; siluet sebenar pengunjung Karnival TVET
    studio(); w=sc.world; [setattr(n_.inputs[1],'default_value',v) for n_,v in zip([q for q in w.node_tree.nodes if q.type=='BACKGROUND'],(.16,.05))]; [setattr(q.inputs[0],'default_value',(.05,.08,.2,1)) for q in w.node_tree.nodes if q.type=='BACKGROUND' and not q.inputs[0].is_linked]
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.data.energy=.05
    for m in bpy.data.materials:
        if m.name=='lt':
            for q in m.node_tree.nodes:
                if q.type=='EMISSION': q.inputs[0].default_value=(.004,.007,.02,1)
            m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.13
    wl=mat('dinding',(.045,.075,.22),0,.5); d0,d1=4.0,9.2                      # dinding dengan bukaan segi tiga
    prism([(-30,0),(-d0,0),(0,d1),(0,16),(-30,16)],8,9.2,wl,.03); prism([(30,0),(d0,0),(0,d1),(0,16),(30,16)],8,9.2,wl,.03)
    for sg in(-1,1): beam((sg*(d0-.1),7.95,0),(0,7.95,d1-.2),.09,MRD if sg<0 else MNV)
    pic([(-9.6,0),(9.6,0),(9.6,10.8),(-9.6,10.8)],13.5,X+'v_karn_entrance.jpg')
    for ex,ez,en,cl,sz in((0,5,420,(1,.86,.66),7),): 
        l=bpy.data.lights.new('p','AREA'); l.energy=en; l.color=cl; l.size=sz; o=link(bpy.data.objects.new('p',l)); o.location=(ex,12.8,ez); o.rotation_euler=(-math.pi/2,0,0); o.visible_camera=False
    v=bpy.data.materials.new('kabus'); v.use_nodes=True; nt=v.node_tree; nt.nodes.clear(); vs=nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value=.007; vs.inputs['Anisotropy'].default_value=.55; ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vs.outputs[0],ou.inputs['Volume']); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,2,7)); q=bpy.context.object; q.scale=(40,24,16); q.data.materials.append(v)
    cam_(lambda t:((-1.2,-7.2,1.75),(.1,9,3.6),0,28),0)

# ---- idea pengguna (Dis 2026): model putih kosong yang melintas/dibina di depan rakaman sebenar ----
PTH=mat('putihk',(.60,.615,.64),0,.5); KLB=mat('kelabuk',(.20,.225,.28),0,.3); BTL=mat('bantal',(.40,.42,.46),0,.6)
def bx(x0,x1,y0,y1,z0,z1,m=None,e=None,b=.02): return prism([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m or PTH,b,e)
def roda(x,y,z,r,d,m,e):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=40,location=(x,y,z),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(m); o.parent=e; b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=2; return o
def bogi(x,e,n=2):
    bx(x-1.15*n/2-.25,x+1.15*n/2+.25,-1.12,-1.0,.42,.72,PTH,e,.04)
    for i in range(n):
        xx=x+(i-(n-1)/2)*1.3
        for y in(-.86,.86): roda(xx,y,.44,.44,.14,BTL,e); roda(xx,y-.09,.44,.14,.1,PTH,e)
def keretapi(e,gerabak=4):                                         # lokomotif menghala +x, muncung di x=0; gerabak kontena di belakang
    L=10.2; w=1.38
    prism([(-L,.95),(-.25,.95),(-.05,1.25),(-.05,1.95),(-.62,3.45),(-1.0,3.72),(-L+.5,3.72),(-L,3.45)],-w,w,PTH,.10,e)
    prism([(-.135,2.18),(-.50,3.14),(-.44,3.17),(-.075,2.20)],-w+.22,w-.22,KLB,.01,e)                     # cermin depan
    bx(-1.95,-1.05,-w-.02,-w+.05,2.2,3.0,KLB,e,.02); bx(-2.75,-2.2,-w-.02,-w+.05,1.2,3.1,BTL,e,.02)      # tingkap & pintu kabin
    for i in range(4):
        x=-4.0-i*1.35
        for j in range(7): bx(x-.55,x+.55,-w-.05,-w+.05,1.75+j*.17,1.83+j*.17,BTL,e,.012)
    bx(-L+.1,-.1,-w-.03,-w+.05,1.28,1.40,BTL,e,.01); bx(-L,-.1,-w+.1,w-.1,.72,.98,BTL,e,.03); bx(-6.3,-4.0,-w+.1,w-.1,.38,.9,PTH,e,.08)
    for x in(-3.9,-5.6,-7.3): roda(x,0,3.72,.01,.01,BTL,e); bx(x-.6,x+.6,-.6,.6,3.7,3.86,BTL,e,.05)
    for y in(-.85,.85): bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=(-.06,y,1.62)); o=bpy.context.object; o.data.materials.append(KLB); o.parent=e; bx(-.1,.22,y-.17,y+.17,.98,1.16,BTL,e,.05)
    bogi(-2.0,e,2); bogi(-L+2.0,e,2)
    x=-L-.6
    for g in range(gerabak):
        l=8.4; bx(x-l,x,-1.25,1.25,.86,1.06,BTL,e,.03); bogi(x-1.4,e); bogi(x-l+1.4,e)
        for a,b in(((x-l+.12,x-l/2-.06),(x-l/2+.06,x-.12)) if g%2==0 else ((x-l+.12,x-.12),)):
            bx(a,b,-1.2,1.2,1.09,3.6,PTH,e,.03); n=int((b-a-.3)/.24)
            for i in range(n): u=a+.2+i*(b-a-.4)/max(1,n-1); bx(u-.055,u+.055,-1.245,-1.18,1.24,3.45,PTH,e,.015)
            for u in(a+.05,b-.05): bx(u-.07,u+.07,-1.26,-1.1,1.09,3.6,BTL,e,.015)
        x-=l+.55
def rel(y,x0=-50,x1=30):
    for d in(-.86,.86): bx(x0,x1,y+d-.05,y+d+.05,.02,.12,BTL,None,.01)
    for i in range(int((x1-x0)/.75)): bx(x0+i*.75,x0+i*.75+.3,y-1.4,y+1.4,-.05,.03,PTH,None,.01)
if shot=='kereta':                                                 # kereta api putih melintas depan bingkai MIP
    studio(); rangka(X+'v_mip_aerial.jpg',13.6,7.65,(1.1,16.5,4.9),0,MNV,.27,.18)
    e=emp((4.3,5.6,.12),(0,0,-.13),1.12); keretapi(e); r0=emp((4.3,5.6,.0),(0,0,-.13),1.12); n0=len(bpy.data.objects); q0=set(bpy.data.objects); rel(0); [setattr(o,'parent',r0) for o in set(bpy.data.objects)-q0]
    cam_(lambda t:((2.9,-9.8,2.2),(.4,8,3.55),0,29),0)
def badan(L,B):                                                    # badan bot: keratan lunas-dagu-bibir
    Vv,Ff=[],[]; n=36
    for i in range(n+1):
        s=i/n; x=-L/2+L*s; b=B*(1-max(0,(s-.45)/.55)**2.3)*(.93+.07*min(1,s*5)); zs=.92+.55*s**2.6; k=-.35+1.55*max(0,(s-.72)/.28)**2.2; c=.18+.75*max(0,(s-.55)/.45)**1.7
        Vv+=[(x,-b,zs),(x,-b*1.0,zs-.16),(x,-b*(.86-.45*max(0,(s-.6)/.4)),c),(x,0,min(k,zs-.05)),(x,b*(.86-.45*max(0,(s-.6)/.4)),c),(x,b,zs-.16),(x,b,zs)]
    for i in range(n):
        for j in range(6): a=i*7+j; Ff.append((a,a+7,a+8,a+1))
        Ff.append((i*7,i*7+6,i*7+13,i*7+7))
    Ff.append(tuple(range(7))); return Vv,Ff
def bot(e):                                                        # bot putih kosong, bentuk ikut bot dalam rakaman dron Pulau Besar
    V_,F_=badan(9.4,1.42); me=bpy.data.meshes.new('bot'); me.from_pydata(V_,[],F_); me.materials.append(PTH); o=link(bpy.data.objects.new('bot',me)); o.parent=e; bv=o.modifiers.new('b','BEVEL'); bv.width=.03; bv.segments=2; bv.limit_method='ANGLE'
    for s in(-1,1): tiub([(V_[i*7+(0 if s<0 else 6)][0],V_[i*7+(0 if s<0 else 6)][1]*1.02,V_[i*7][2]-.05) for i in range(37)],.06,BTL).parent=e
    prism([(-1.6,.9),(2.35,1.05),(1.15,1.62),(.35,2.62),(-1.6,2.66)],-1.02,1.02,PTH,.08,e)                 # kabin
    prism([(-.95,1.62),(-.05,1.62),(-.28,2.38),(-.95,2.38)],-1.05,-.9,KLB,.03,e); prism([(.18,1.58),(1.0,1.58),(.42,2.36),(.0,2.36)],-1.05,-.9,KLB,.03,e)
    prism([(1.12,1.70),(.42,2.55),(.46,2.59),(1.17,1.72)],-.85,.85,KLB,.01,e)
    prism([(-3.5,2.66),(.7,2.60),(.95,2.70),(.6,2.82),(-3.4,2.86)],-1.15,1.15,PTH,.05,e)
    for x in(-3.3,-2.4):
        for y in(-1.0,1.0): tiub([(x,y,.9),(x,y,2.7)],.035,PTH).parent=e
    bx(-1.3,-.7,-.5,.5,2.84,3.05,BTL,e,.06); tiub([(-.9,-.6,2.85),(-1.0,-.6,3.3),(-1.0,.6,3.3),(-.9,.6,2.85)],.035,PTH).parent=e; tiub([(-.4,.5,2.85),(-1.9,.5,4.3)],.018,PTH).parent=e
    for y in(-.48,.48): prism([(-5.35,.75),(-4.75,.75),(-4.72,1.55),(-4.95,1.72),(-5.3,1.65),(-5.42,1.35)],y-.24,y+.24,PTH,.07,e); bx(-5.12,-4.92,y-.08,y+.08,-.3,.8,BTL,e,.02)
    for s in(-1,1):
        P=[(V_[i*7][0],s*(-V_[i*7][1])*.94,V_[i*7][2]) for i in range(24,36)]; tiub([(x,y,z+.5) for x,y,z in P],.028,PTH).parent=e; tiub([(x,y,z+.26) for x,y,z in P],.018,PTH).parent=e
        for x,y,z in P[::3]: tiub([(x,y,z),(x,y,z+.5)],.022,PTH).parent=e
if shot=='bot':                                                    # bot putih melintas depan rakaman Pulau Besar
    studio(); N=460; Vv=[]; Ff=[]; sx,sy=64,60; BX,BY,AZ=.6,5.4,-.13; ca,sa=math.cos(AZ),math.sin(AZ)
    def rk(x,y):
        dx,dy=x-BX,y-BY; u=dx*ca+dy*sa; v=-dx*sa+dy*ca; z=.022*math.sin(x*1.7+.6*y+2*nz((x*.3,y*.3,0)))+.035*nz((x*.55,y*.8,0))+.02*nz((x*1.6,y*2.1,4)); b=4.2-u
        if b>0:
            w=.55+b*.33; d=abs(v)-w; z+=.26*math.exp(-(d/.42)**2)*math.exp(-b*.075)*min(1,b*.6)-.10*math.exp(-(v/max(.5,w*.75))**2)*math.exp(-b*.10)*min(1,b*.5)
            if u<-4.4: z+=.20*math.exp(-(v/.75)**2)*math.exp((u+4.4)*.16)*(1+.8*nz((x*2.2,y*2.2,1)))
        return z
    for j in range(N):
        for i in range(N): x=-sx/2+sx*i/(N-1); y=-10+sy*(j/(N-1))**1.5; Vv.append((x,y,.12+rk(x,y)))
    for j in range(N-1):
        for i in range(N-1): q=j*N+i; Ff.append((q,q+1,q+N+1,q+N))
    me=bpy.data.meshes.new('air'); me.from_pydata(Vv,[],Ff); m=mat('air',(.02,.15,.20),0,.05); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.9
    at=me.color_attributes.new('buih','FLOAT_COLOR','POINT')
    for k_,(x,y,z) in enumerate(Vv):
        dx,dy=x-BX,y-BY; u=dx*ca+dy*sa; v=-dx*sa+dy*ca; b=4.2-u; f_=0
        if b>0: d=abs(v)-(.55+b*.33); f_=1.0*math.exp(-(d/.22)**2)*math.exp(-b*.13)
        if u<-4.3: f_+=1.3*math.exp(-(v/.8)**2)*math.exp((u+4.3)*.13)
        f_=max(0,min(1,f_*(.75+1.1*nz((x*3.1,y*3.1,2)))*1.25)); at.data[k_].color=(f_,f_,f_,1)
    va=node(m,'ShaderNodeVertexColor'); va.layer_name='buih'; mx=node(m,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=(.02,.15,.20,1); mx.inputs[7].default_value=(.92,.95,.97,1); m.node_tree.links.new(va.outputs[0],mx.inputs[0]); m.node_tree.links.new(mx.outputs[2],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    me.materials.append(m); [setattr(q,'use_smooth',True) for q in me.polygons]; link(bpy.data.objects.new('air',me))
    rangka(W+'/tex/geo_boat/0020.jpg',13.2,7.43,(.6,16,4.9),0,MNV,.27,.18); e=emp((BX,BY,.02),(0,-.045,AZ)); bot(e)
    cam_(lambda t:((1.7,-9.2,2.7),(.4,8,3.2),0,29),0)
if shot=='tvet':                                                   # gear, spanar dan nat membuka bingkai TVET
    studio(); rangka(X+os.environ.get('TV','tvet_tech.jpg'),9.6,5.4,(1.5,6.5,4.2),0,MRD,.27,.15)
    R=lambda n:n*.093; n1,n2,n3=28,18,14; c1=(-4.7,2.6,3.05); d=R(n1)+R(n2)+.04; c2=(c1[0]+d*math.cos(-.24),2.6,c1[2]+d*math.sin(-.24)); d3=R(n2)+R(n3)+.04; c3=(c2[0]+d3*math.cos(-.16),2.6,c2[2]+d3*math.sin(-.16))
    fs=lambda n0,r0,ang,n: ang+math.pi+math.pi/n+(ang-r0)*n0/n
    r2=fs(n1,0,-.24,n2); r3=fs(n2,r2,-.16,n3); gear(n1,R(n1),MET,c1,0,.62); gear(n2,R(n2),MNV,c2,-r2,.62,hub=MET); gear(n3,R(n3),MRD,c3,-r3,.62,spok=4,hub=MET)
    hx=[(.62*math.cos(i*math.pi/3),.62*math.sin(i*math.pi/3)) for i in range(6)]; H=emp((5.1,1.4,0)); H.rotation_euler=(-math.pi/2,0,.3); prism(hx,-.62,0,MET,.05,H)
    bpy.ops.mesh.primitive_cylinder_add(radius=.33,depth=.02,vertices=48,location=(5.1,1.4,.63)); bpy.context.object.data.materials.append(MDK)
    def spanar(e,m,L=3.6,s=1.):                                    # spanar terbuka, rebah atas lantai
        P=[(L*.5,.17),(-L*.5,.17)]; a0=.62
        def kep(cx,dr):
            Q=[]
            for i in range(25): a=a0+(2*math.pi-2*a0)*i/24; Q.append((cx+dr*.62*math.cos(a),.62*math.sin(a)*1.0))
            return Q+[(cx+dr*.02,-.30),(cx-dr*.12,0),(cx+dr*.02,.30)]
        prism([(-L/2,-.18),(L/2,-.18),(L/2,.18),(-L/2,.18)],-.17,-.03,m,.04,e); prism(kep(L/2+.35,1),-.22,0,m,.04,e); prism(kep(-L/2-.35,-1),-.22,0,m,.04,e)
    sp=emp((2.0,-.6,.0),(-math.pi/2,0,.16)); spanar(sp,MET)
    cam_(lambda t:((-.9,-10.6,3.5),(.35,3,3.35),0,27),0)
if shot in('gtp','hub'):                                           # dewan keluli membuka ke rakaman dron GTP | bingkai besar Halal Hub
    studio()
    if shot=='hub': rangka(X+'v_hub.jpg',16.4,9.2,(1.2,15.5,5.7),0,MRD,.27,.2); tiub([(-22,-1.0,.07),(-9,2.0,.07),(-7.9,9,.07),(-7.4,15.3,.12)],.07,MRD,1); tiub([(-22,-1.8,.07),(-8.0,1.2,.07),(-7.0,9,.07),(-6.9,15.3,.12)],.07,MNV,1); cam_(lambda t:((-2.4,-7.4,2.6),(.75,14,5.0),0,33),0)
    else:
        for i in range(7):
            y=i*3.2; m=MRD if i==6 else MET; beam((-6,y,0),(-6,y,4.4),.17,m); beam((6,y,0),(6,y,4.4),.17,m); beam((-6,y,4.4),(0,y,8.2),.16,m); beam((6,y,4.4),(0,y,8.2),.16,m)
        for sx in(-1,1):
            for u in(.05,.5,.97): beam((sx*6*(1-u),0,4.4+3.8*u),(sx*6*(1-u),19.2,4.4+3.8*u),.07,MNV if u<.1 else MET)
            beam((sx*6,0,2.4),(sx*6,19.2,2.4),.06,MET)
        pic([(-5.85,.02),(5.85,.02),(5.85,4.3),(0,8.0),(-5.85,4.3)],19.3,X+'v_gtp_dron.jpg'); cam_(lambda t:((-1.2,-2.4,2.6),(.1,19,3.85),0,27),0)
if shot=='maya':                                                   # model putih Maya Resort, kamera dipadankan dengan gambar udara sebenar
    studio(-.35); U=.2; HC,PT_,FP=14.,math.radians(float(os.environ.get('PT','40'))),float(os.environ.get('FP','1850')); cp,sp_=math.cos(PT_),math.sin(PT_)
    def g(u,v,z=0): a,b=(u-960)/FP,(540-v)/FP; dx,dy,dz=a,cp+b*sp_,-sp_+b*cp; t=(z-HC)/dz; return dx*t,dy*t
    def mbl(Vv,Ff,m,b=.0):
        me=bpy.data.meshes.new('m'); me.from_pydata(Vv,[],Ff); me.materials.append(m); o=link(bpy.data.objects.new('m',me)); return o
    def poli(P,z0,z1,m): n=len(P); return mbl([(*p,z0) for p in P]+[(*p,z1) for p in P],[tuple(range(n,2*n)) ]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    tan_=mat('tanah',(.47,.51,.51),0,.8); jln=mat('jalank',(.58,.60,.63),0,.7); kol=mat('kolam',(.16,.42,.62),0,.08); bmb=mat('bumbungk',(.60,.61,.63),0,.55); btu=mat('batu',(.30,.33,.37),0,.8); pkk=mat('pokok',(.33,.38,.37),0,.8); lut=mat('lautk',(.30,.42,.52),0,.12)
    pan=[(290,272),(330,300),(420,300),(440,335),(520,350),(590,380),(625,415),(560,500),(480,585),(440,660),(430,740),(440,830),(480,905),(560,960),(680,995),(850,1020),(1000,1032),(1250,1012),(1450,972),(1660,905),(1700,915),(1800,965),(1920,1030),(2150,1150)]
    darat=[g(*p) for p in pan+[(2900,700),(2500,60),(1700,-120),(1200,40),(900,95),(600,130),(400,200),(330,235)]]; poli(darat,-.45,0,tan_)
    mbl([(-80,-5,-.33),(80,-5,-.33),(80,90,-.33),(-80,90,-.33)],[(0,1,2,3)],lut)
    G_=[g(*p) for p in pan]; tiub([(x,y,-.06) for x,y in G_],.10,btu); tiub([(x,y,-.26) for x,y in G_],.16,btu)
    global_z=[0]
    def jalan_(P,w=.5):
        Q=[Vector(g(*p)) for p in P]; L_,R_=[],[]
        for i,q in enumerate(Q): d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); n_=Vector((-d.y,d.x))*w/2; L_.append(q+n_); R_.append(q-n_)
        global_z[0]+=.0015; zz=.01+global_z[0]; n=len(L_); mbl([(*p,zz) for p in L_+R_],[(i,i+n,i+n+1,i+1) for i in range(n-1)],jln)
    jalan_([(690,765),(960,620),(1180,505),(1400,395)],.6); jalan_([(660,670),(720,745)],.4); jalan_([(920,590),(970,640),(905,680),(935,725)],.4); jalan_([(480,320),(590,320),(690,415)],.5); jalan_([(600,320),(595,250),(640,205),(760,180)],.45); jalan_([(1790,480),(1850,560),(1910,660)],.45); jalan_([(1880,700),(1740,795)],.45); jalan_([(1200,30),(1400,130),(1560,230)],1.2); jalan_([(1300,150),(860,175)],.4)
    poli([g(*p) for p in((1500,70),(1640,30),(1950,215),(1700,280))],0,.02,jln)
    KB,KH=.64,.60
    def rumah(c,u,b,h,hip=True,ov=.12,rh=None,rata=False,um=None):   # c=penjuru terdekat (px), u=hujung sepanjang jalan (px) , b=dalam (m, ke kiri-belakang)
        A=Vector(g(*c)); B=Vector(g(*u)); d=(B-A); a=um*U if um else d.length; d.normalize(); n_=Vector((-d.y,d.x)); b*=U*KB; h=h*U*KH+(c[0]%17)*.004; q=lambda s,t:tuple(A+d*s+n_*t)
        poli([q(0,0),q(a,0),q(a,b),q(0,b)],0,h,PTH); R_=min(a,b)
        for s0,ln,f in((0,a,lambda s,t:q(s,t)),(1,b,lambda s,t:q(-t,s))):                                # tingkap di dua muka yang nampak
            k=max(1,round(ln/.62)); ts=[.18,.62] if h>.85 else [.32]; hh=.22*h if h>.85 else .42*h
            for i in range(k):
                m0=(i+.22)*ln/k; m1=(i+.78)*ln/k
                for tz in ts: z0=h*tz; P=[f(m0,-.012),f(m1,-.012)]; mbl([(*P[0],z0),(*P[1],z0),(*P[1],z0+hh),(*P[0],z0+hh)],[(0,1,2,3)],KLB)
        if rata: poli([q(-ov,-ov),q(a+ov,-ov),q(a+ov,b+ov),q(-ov,b+ov)],h,h+.07,bmb); return
        r_=rh*U if rh else R_*.30; e4=[q(-ov,-ov),q(a+ov,-ov),q(a+ov,b+ov),q(-ov,b+ov)]; W_=R_/2+ov
        if a>=b: k=W_ if hip else 0; t1,t2=q(-ov+k,b/2),q(a+ov-k,b/2); Ff=[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)]
        else: k=W_ if hip else 0; t1,t2=q(a/2,-ov+k),q(a/2,b+ov-k); Ff=[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
        mbl([(*p,h-.03) for p in e4]+[(*t1,h+r_),(*t2,h+r_)],Ff+[(3,2,1,0)],bmb)
    for c,u,b,h in(((740,672),(818,632),9,6),((672,618),(765,572),9,6),                                   # C
        ((868,612),(930,578),7,3.6),((842,560),(930,512),9,6),((1016,530),(1066,497),7,3.6),((985,505),(1066,460),9,6),((1152,468),(1207,436),7,3.6),((1118,428),(1207,382),9,6),((1277,402),(1325,378),7,3.6),((1240,362),(1326,318),9,6),((1020,362),(1175,292),10,5),   # B1
        ((1062,732),(1118,695),10,6),((1200,692),(1302,640),8,4),((1130,640),(1215,590),12,5),((1330,590),(1442,543),8,4),((1262,560),(1330,515),10,5),((1478,540),(1553,492),8,4),((1395,478),(1470,435),10,5),((1370,706),(1430,690),9,5),     # B2
        ((1510,665),(1625,598),10,5),((1650,640),(1790,540),11,5),((1185,268),(1365,190),10,4)): rumah(c,u,b,h)
    rumah((1735,498),(1795,465),36,4.5); rumah((1425,330),(1545,268),34,6,rh=5); rumah((1480,398),(1632,325),16,6,False,rh=5)
    for c,u in(((800,888),(1000,912)),((1075,908),(1288,905)),((1360,885),(1560,848))):                    # vila A dengan kolam
        A,B=Vector(c),Vector(u); f=lambda s,t:tuple(A+(B-A)*s+Vector((6,-62))*t); 
        rumah(f(0,1.15),f(1,1.15),8,5); rumah(f(0,0),f(.26,0),12,4.2,False); rumah(f(.74,0),f(1,0),8,3.6); poli([g(*p) for p in(f(.32,.05),f(.68,.05),f(.68,.6),f(.32,.6))],0,.035,kol)
    for c,u,b in(((745,392),(852,392),8),((478,245),(546,212),12),((740,292),(803,262),10),((735,182),(800,165),9),((690,492),(790,455),12)): rumah(c,u,b,6,rata=True,ov=.2)
    for c in((1840,905),(2010,1010),(1935,830),(2080,900)): rumah(c,(c[0]+150,c[1]+62),13,7,False,rh=5)
    rumah((605,828),(668,797),9,12,rh=4); x,y=g(985,290); [bx(x+a-.03,x+a+.03,y+b-.03,y+b+.03,0,2.2,PTH,None,.005) for a in(-.4,.4) for b in(-.4,.4)]; bx(x-.55,x+.55,y-.55,y+.55,1.3,1.38,PTH,None,.01); bx(x-.35,x+.35,y-.35,y+.35,2.2,2.75,PTH,None,.03)
    poli([g(*p) for p in((1690,692),(1745,730),(1862,660),(1800,615))],0,.03,kol); poli([g(*p) for p in((1540,700),(1560,722),(1690,690),(1845,592),(1800,560))],0,.015,jln)
    for P in(((1708,362),(1775,402),(1832,372),(1755,336)),((1778,402),(1840,432),(1880,405),(1815,373))): poli([g(*p) for p in P],0,.03,kol)
    x,y=g(1690,850); bpy.ops.mesh.primitive_cylinder_add(radius=.70,depth=.42,vertices=64,location=(x,y,.25)); bpy.context.object.data.materials.append(PTH); bpy.ops.mesh.primitive_cone_add(radius1=.78,radius2=0,depth=.28,vertices=64,location=(x,y,.56)); bpy.context.object.data.materials.append(bmb)
    jt=[(462,322),(420,350),(370,375),(300,398),(205,418)]; Q=[Vector(g(*p)) for p in jt]; tiub([(p.x,p.y,-.02) for p in Q],.13,PTH,1)                 # jeti
    for p,q in zip(Q,Q[1:]):
        for i in range(4): s=p+(q-p)*i/4; bx(s.x-.03,s.x+.03,s.y-.03,s.y+.03,-.5,-.02,BTL,None,.004)
    x,y=g(145,425); bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=.2,vertices=48,location=(x,y,-.1)); bpy.context.object.data.materials.append(PTH); bpy.ops.mesh.primitive_cone_add(radius1=.6,radius2=0,depth=.35,vertices=4,location=(x,y,.75)); bpy.context.object.data.materials.append(bmb); bpy.ops.mesh.primitive_cylinder_add(radius=.4,depth=.6,vertices=8,location=(x,y,.3)); bpy.context.object.data.materials.append(PTH)
    random.seed(4); bm=None
    def pokok(u,v,s=1.,z=0):
        x,y=g(u,v); h=s*random.uniform(.55,.85); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.30*h,location=(x,y,z+.62*h)); o=bpy.context.object; o.scale=(1,1,.82); o.data.materials.append(pkk); [setattr(k,'co',k.co*(1+.28*nz(tuple(k.co*9+Vector((x,y,0)))))) for k in o.data.vertices]; [setattr(q,'use_smooth',True) for q in o.data.polygons]
        bpy.ops.mesh.primitive_cylinder_add(radius=.03,depth=.6*h,vertices=6,location=(x,y,z+.3*h)); bpy.context.object.data.materials.append(PTH)
    for u,v in((450,600),(470,570),(500,545),(530,520),(560,475),(590,450),(480,640),(465,690),(470,745),(490,790),(520,835),(560,880),(590,900),(940,670),(965,700),(990,690),(945,700),(360,215),(385,235),(410,255),(385,270),(600,170),(630,180),(560,170),(690,320),(680,330),(870,330),(880,300),(1370,130),(1410,120),(1510,190),(1540,300),(1380,300),(1520,380),(950,350),(830,440),(1310,680),(1450,640),(1580,740),(1600,790),(1620,800),(1300,770),(1310,790),(1050,800),(1045,820),(1780,240),(1800,270),(1840,300),(1870,300),(1730,160),(1540,110),(1430,60),(1250,60),(1220,60),(1100,140),(1130,150),(1330,440),(1560,470),(1090,590),(1240,470),(1165,680),(1900,690)): pokok(u,v,1.15)
    for i in range(170): u,v=random.uniform(30,1150),random.uniform(10,120); v<150-(u<400)*0 and pokok(u,v+ (60 if u<330 else 0)*random.random(),1.7,0)
    poli([g(*p) for p in((-900,215),(330,215),(420,160),(700,115),(1200,40),(1500,-160),(-900,-160))],-.45,-.01,tan_)
    cam_(lambda t:((0,0,HC),(0,cp*10,HC-sp_*10),0,FP/1920*36),0)
FOK=globals().get('FOK',lambda t:13.0)
r=sc.render; r.engine='CYCLES'; r.fps=30; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=pct; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=False; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=11; c.glossy_bounces=5; c.transmission_bounces=9; c.diffuse_bounces=1; c.volume_bounces=0; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.frame_start=-1; sc.frame_end=1; os.makedirs(OUT,exist_ok=True); import time
a,b=(fr.split('-')+[fr])[:2] if '-' in fr else (fr,fr); lst=[int(x) for x in fr.split(',')] if ',' in fr else range(int(a),int(b)+1,int(ENV('LANGKAH','1')))
for f in lst:
    p=f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t=time.time(); L=f-f0
    for im,fn in VID: im.filepath=fn(L); im.reload()
    for o,fn in TUMBUH: o.data.bevel_factor_end=max(0.,min(1.,fn(L))); o.hide_render=fn(L)<=.001
    if LENSA: cd.lens=LENSA[0](L)
    for o,fn in ANIM:
        for k in(-1,0,1):
            lo,ro,s_=fn(L+k*(.28 if 'pen' in o else 1)); o.location=lo; o.rotation_euler=ro; o.scale=s_ if isinstance(s_,tuple) else (s_,)*3
            for ch in('location','rotation_euler','scale'): o.keyframe_insert(ch,frame=k)
        if 'mula' in o:
            for ch in o.children: ch.hide_render=L<o['mula']
        if 'habis' in o:
            for ch in o.children: ch.hide_render=L>o['habis']+8
    if cd.dof.use_dof: cd.dof.focus_distance=FOK(L)
    sc.frame_set(0); r.filepath=p; bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-t,1),flush=True)
