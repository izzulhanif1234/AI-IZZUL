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

M=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../src/masa.json')); BT=M['beats']; f0,f1=M['sinema'][shot]; DUR=f1-f0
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

def licin(K,t):                                                    # laluan monoton: tiada terlajak, tiada hentian mengejut
    T=[q[0] for q in K]; V=[q[1] for q in K]; n=len(K)
    if t<=T[0]: return V[0]
    if t>=T[-1]: return V[-1]
    i=max(q for q in range(n-1) if T[q]<=t); o=[]
    for c in range(len(V[0])):
        d=[(V[q+1][c]-V[q][c])/(T[q+1]-T[q]) for q in range(n-1)]
        def m(q):
            if q==0: return d[0]
            if q==n-1: return 0
            return 0 if d[q-1]*d[q]<=0 else 2*d[q-1]*d[q]/(d[q-1]+d[q])
        h=T[i+1]-T[i]; u=(t-T[i])/h; o.append((2*u**3-3*u*u+1)*V[i][c]+(u**3-2*u*u+u)*h*m(i)+(3*u*u-2*u**3)*V[i+1][c]+(u**3-u*u)*h*m(i+1))
    return tuple(o)
KUMP=[('PEMBANGUNAN INDUSTRI',2,3),('INFRASTRUKTUR STRATEGIK',1,0),('PEMBANGUNAN PELANCONGAN',4,5),('KOMUNITI & BAKAT',6,7)]
if shot=='jalan':                                                  # garisan merah & biru membina segi tiga MCORP
    studio(); e=emp((0,0,ZL)); BL=bilah(e); 
    for k,t0 in(('b1',44),('b3',50),('b2',56),('b4',60)):
        o=BL[k]; q=emp((0,0,0)); q.parent=e; o.parent=q; q['mula']=t0; an(q,lambda t,t0=t0:((0,.42*(1-bz((t-t0)/15)),0),(0,0,0),(1,max(.02,bz((t-t0)/15)),1)))
    apx=[(p[0],p[1]+ZL) for p in LP['b1']]; A,Bp,C=apx; D=(LP['b2'][1][0],LP['b2'][1][1]+ZL); I=(LP['b3'][2][0],LP['b3'][2][1]+ZL); y=-.44
    # tujuh garisan merah meluncur di lantai lalu naik jadi jalur logo
    for i in range(7):
        z=px(0,942.5+i*56.5)[1]+ZL; x1=px((770-i*32) if i else 1900,0)[0]; o=tiub([(-34,-15+i*.55,.07),(-20,-8+i*.35,.07),(-11,-2.2+i*.12,.07),(-7.6,-.3,.07+z*.12),(-6.1,-.02,z*.8),(-5.13,0,z),(-4.4,0,z)],.055,MRD,1); tumbuh(o,lambda t,i=i:bz((t+7-i*1.1)/34))
        o=tiub([(-4.4,0,z),(x1,0,z)],.055,MRD); tumbuh(o,lambda t,i=i:bz((t-22-i*1.1)/20))
    o=tiub([(26,-15,.07),(15,-7,.07),(8,-1.5,.07),(5.2,-.3,.07),(D[0]+1.2,y,.12),(D[0],y,D[1])],.06,MNV,1); tumbuh(o,lambda t:bz((t+6)/30))
    o=tiub([(D[0],y,D[1]),(A[0],y,A[1]),(C[0],y,C[1]),(I[0],y,I[1]),(D[0],y,D[1])],.045,MNV); tumbuh(o,lambda t:io((t-14)/34))
    o=tiub([(A[0],y,A[1]),(Bp[0],y,Bp[1]),(C[0],y,C[1])],.035,MNV); tumbuh(o,lambda t:io((t-34)/16))
    TS=[82,178,274,369,464]; XG=[.4,6,-1.5,5]; YG=[17,43,69,95]; LX,LY=1.,133.
    cd.dof.use_dof=True; cd.dof.aperture_fstop=2.4; FOK=lambda t:licin([(0,(11.5,)),(82,(13.2,)),(120,(12.4,)),(464,(12.4,)),(510,(16.,)),(587,(15.4,))],t)[0]
    for s,(nm,a,c) in enumerate(KUMP):
        for n,(i,sd) in enumerate(((a,-1),(c,1))):
            e2=emp((0,0,0)); bingkai(i,e2,off=-(TS[s]+(6 if s==0 else 10))); st=TS[s]+(6 if s==0 else 4)+n*6; en=TS[s+1]
            def f(t,s=s,sd=sd,st=st,n=n,en=en):
                u=bz((t-st)/30); v=io((t-en+10)/26)                # naik dari lantai, kemudian terbuka seperti pintu
                return (XG[s]+sd*(3.75+3.6*v),YG[s]+.4+3*(1-u)-1.2*v,3.45+.05*math.sin(t*.035+n)-6.2*(1-u)),(0,0,-sd*(.22+.75*v)),1
            an(e2,f)
        q=emp((0,0,0)); tulis(nm,.78,MNV,(0,0,0),al='CENTER',par=q,ex=.05); an(q,lambda t,s=s:((XG[s],YG[s]-2.4,-.9+.93*bz((t-TS[s]-24)/22)-.95*io((t-TS[s+1]+14)/14)),(0,0,0),1))
    maket(LX,LY); e3=emp((LX,LY,ZL+.35)); an(e3,lambda t:((LX,LY,ZL+.35-9.5*(1-bz((t-462)/34))),(0,0,0),1)); bilah(e3); q3=lengkap(e3)
    ox,oz=px(1166,835); oz+=ZL; CP=[(0,(-9.5,-9.5,1.0)),(34,(-6.2,-11.2,1.7)),(74,(-1.0,-12.4,2.5)),(102,(ox,-.2,oz))]; CT=[(0,(-3.0,0,1.1)),(34,(-.9,0,3.0)),(74,(-.1,1,3.5)),(102,(ox*.7+.1,14,3.0))]
    for s in range(4):
        a=TS[s]; x,y=XG[s],YG[s]; dr=.5*(-1)**s
        CP+=[(a+44,(x-dr,y-12.6,2.55)),(a+84,(x+dr,y-11.2,2.6)),(TS[s+1]+18,(x,y,2.8))]; CT+=[(a+44,(x,y,2.75)),(a+84,(x+dr*.3,y+1,2.75)),(TS[s+1]+18,((x+(XG+[LX])[s+1])/2,y+14,2.9))]
    CP+=[(518,(LX-3.0,LY-16.2,2.5)),(587,(LX-.4,LY-15.2,3.0))]; CT+=[(518,(LX-.3,LY,3.7)),(587,(LX-.25,LY,3.7))]
    cam_(lambda t:(licin(CP,t),licin(CT,t),0,licin([(0,(30,)),(74,(29,)),(118,(24,)),(470,(24,)),(518,(32,)),(587,(33,))],t)[0]),.6)
def frame(par,s,m1,m2,th=.42,d=.6):   # triangular glass gate in the slope of the mark
    A,B,C=(0,2.35*s),(2.05*s,-1.9*s),(-2.05*s,-1.9*s); k=th
    prism([C,A,(A[0],A[1]-k*2.2),(C[0]+k*1.25,C[1])],-d/2,d/2,m1,.06,par); prism([A,B,(B[0]-k*1.25,B[1]),(A[0],A[1]-k*2.2)],-d/2,d/2,m2,.06,par)


if shot=='gerbang':
    latar(); w0.node_tree.nodes['Background'].inputs[1].default_value=1.1
    for i in range(2):
        d=9-i*2.5; r=[1.06,1.42][i]; e=emp((0,0,0)); frame(e,1,[MNV,MET][i],[MNV,MET][i],[.26,.36][i],.9)
        def g(t,i=i,d=d,r=r): u=min(1,max(0,t)/DUR); return S(.5,.5185,d),(0,0,0),min(.2*d*.6*.8*math.exp(2.375*u**1.3)*r,60)
        an(e,g)
    an(cam,lambda t:((0,0,0),(math.pi/2+tangan(t,.4)[1][0],0,0),1))
if shot=='himpun':                                                 # tujuh bingkai berkumpul -> menara segi tiga -> logam MCORP
    studio(); maket(0,0); e=emp((0,0,ZL)); BL=bilah(e); cx=px(1090,0)[0]
    for kk,o in BL.items():
        z=emp((0,0,0)); z.parent=e; o.parent=z; t0=dict(b1=78,b3=84,b2=90,b4=94)[kk]; z['mula']=t0; an(z,lambda t,t0=t0:((0,0,0),(0,0,0),(1,1,max(.02,bz((t-t0)/22)))))
    TG=[(0,5.0,.25),(-.95,3.7,.25),(.95,3.7,.25),(-2.55,2.4,.225),(-.85,2.4,.225),(.85,2.4,.225),(2.55,2.4,.225)]
    for n,i in enumerate((3,2,4,1,0,5,6)):
        a=[0,-1,1,-3,-2,2,3][n]; b=emp((0,0,0)); bingkai(i,b,off=n*11,label=False); b['habis']=100
        def f(t,n=n,a=a):
            u=io((t-22-abs(a)*3)/44); v=io((t-76-n*1.2)/16); th=a*.36; A_=(15*math.sin(th),4-abs(a)*.9,3.5+.06*math.sin(t*.04+n)); x,z,s=TG[n]; Bq=(cx+x,-.9,z+ZL); return (A_[0]+(Bq[0]-A_[0])*u,A_[1]+(Bq[1]-A_[1])*u-2.2*math.sin(u*math.pi),A_[2]+(Bq[2]-A_[2])*u),(0,0,-th*.8*(1-u)),max(.001,(.74+(s-.74)*u)*(1-v))
        an(b,f)
    cam_(lambda t:(licin([(0,(-1.5,-11.5,2.3)),(70,(-.6,-13.2,2.6)),(141,(cx,-13.4,3.4))],t),licin([(0,(0,4,3.4)),(70,(cx*.8,0,3.7)),(141,(cx,0,3.7))],t),0,licin([(0,(22,)),(70,(27,)),(141,(30,))],t)[0]),.6)
if shot=='tamat':                                                  # logo rasmi, kamera hampir pegun
    studio(); maket(0,0); e=emp((0,0,ZL+1.15)); bilah(e); q=lengkap(e); o=tulis('PENCAPAIAN UTAMA 2026',.42,MNV,(px(1190,0)[0],-.1,.55),al='CENTER'); o.data.space_character=1.35
    z=emp((0,0,0)); o.parent=z; an(z,lambda t:((0,0,-1.2*(1-bz((t-34)/26))),(0,0,0),1))
    cam_(lambda t:(licin([(0,(-3.2,-15.6,2.5)),(165,(-.1,-16.6,3.4))],t),licin([(0,(-.2,0,4.05)),(165,(-.1,0,3.95))],t),0,33),.5)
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
