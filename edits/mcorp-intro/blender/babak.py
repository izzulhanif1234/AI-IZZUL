"""Kaca intro MCORP. BAHAN=<folder tex/logo/latar> python3 babak.py BABAK OUT 0-81 [pct] [spp]  (nombor bingkai global)"""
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

M=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../src/masa.json')); BT=M['beats']; f0,f1=M['scenes'][shot]; DUR=f1-f0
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
    if PN[i][2]: VID.append((im,lambda f,k=PN[i][0]:f'{W}/tex/{k}/{1+(int(f*1.0)+off)%165:04d}.jpg'))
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

if shot=='lakaran':
    latar(14,1.0,False); K=.86*14*1.5/1920*200; X0=((180+1067*.86)/1920-.5)*21; Z0=(.5-(1445*.86-120)/1080)*11.8125; LK=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../src/lakaran.json'))
    e=emp((X0,13.9,Z0),(0,0,0),K)
    for n,(k,m,t0) in enumerate((('b1',CL,50),('b3',BG,53),('b2',CL,56),('b4',CL,57))):
        q=emp((0,0,0)); q.parent=e; prism(LP[k],-.62-.05*n,0,m,.045,q)
        def g(t,t0=t0): u=spr(t-t0,.42,.6); return (0,0,0),(0,0,0),(1,max(.001,u),1)
        an(q,g); q['mula']=t0
    for i in range(7):
        z=px(0,942.5+i*56.5)[1]; L=(770-i*32) if i else 1900; x1=px(L,0)[0]; q=emp((-5.13,0,z)); q.parent=e; prism([(0,-.075),(x1+5.13,-.075),(x1+5.13,.075),(0,.075)],-.34,0,RG,.03,q)
        def g(t,i=i,z=z): u=bz((t-50-i*1.3)/9); return (-5.13,0,z),(0,0,0),(max(.001,u),1,1)
        an(q,g); q['mula']=50+i*1.3
    def lift(t):
        u=io((t-66)/18)**1.6; return mix((X0,13.9,Z0),(X0-.6,9.6,Z0-.6),u),(0,.30*u,-.55*u),K
    an(e,lift)
    # pen marker
    pen=emp((0,0,0)); body=mat('pb',(.93,.93,.92),0,.35,coat=.3); tip=mat('pt',(.02,.02,.025),0,.5); capR=mat('pr',(.65,.004,.01),0,.3); capN=mat('pn',(.01,.03,.18),0,.3)
    def cyl(r1,r2,z0,z1,m):
        bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r1,radius2=r2,depth=z1-z0,location=(0,0,(z0+z1)/2)); o=bpy.context.object; o.data.materials.append(m); o.parent=pen; [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
    cyl(.045,.075,0,.22,tip); cyl(.13,.21,.22,.55,body); cyl(.235,.235,.55,3.6,body); cyl(.24,.24,.62,1.0,capR); cyl(.24,.24,3.6,4.1,capN)
    LD=[s for s in LK if s['lead']]
    def hujung(t):
        s=None
        for q in LD:
            if q['t0']<=t: s=q
        if s is None: s=LD[0]
        n=LD.index(s); ez=lambda x:x*x*2 if x<.5 else 1-(2-2*x)**2/2; u=ez(clampf((t-s['t0'])/(s['t1']-s['t0']))); A,Mm,B=s['A'],s['M'],s['B']; P=[A[i]*(1-u)**2+2*u*(1-u)*Mm[i]+B[i]*u*u for i in(0,1)]
        if t>s['t1'] and n+1<len(LD): N_=LD[n+1]; v=clampf((t-s['t1'])/max(.01,N_['t0']-s['t1'])); P=[P[i]+(N_['A'][i]-P[i])*v for i in(0,1)]
        return P
    def pp(t):
        Z=[hujung(t+k*.12) for k in range(-2,3)]; P=[sum(q[i] for q in Z)/5 for i in(0,1)]
        x,y,z=S(P[0]/1920,P[1]/1080,13.88); out=io((t-54)/9); inn=1-bz((t+3)/6)
        w=nz((t*.13,3,1))*.09; return (x+out*9+inn*5,y-out*3-inn*2,z-out*5-inn*4),(math.radians(52)+w,.0,math.radians(38)+w+out*.5),1
    pen['pen']=1; an(pen,pp); kamera(lambda t:((.05,.55+1.3*io(t/84),0),(.05+.1*t/84,14,-.02),.012*math.sin(t/30),24),.55)

if shot=='taip':
    latar(); e=emp((0,0,0)); mark(e,None,BG,1.0,.09)
    def g(t): u=spr(t+2,.33,.55); return mix((13,4.5,-6),(-.2-t*.012,8.2,-4.5),u),(.0,mix((1.5,),(.42,),u)[0]+t*.0012,mix((1.6,),(-.62,),u)[0]+t*.006),1.18
    an(e,g)
    for i in range(7):
        b=emp((0,0,0)); prism([(-9,-.12),(3.2,-.12),(3.2,.12),(-9,.12)],-.13,.13,RG,.05,b); T=S(.02+.02*i,.98-i*.065,6.2+i*.35)
        an(b,lambda t,i=i,T=T:((T[0]-13*(1-bz((t-1-i*1.1)/12))+t*.018,T[1],T[2]-5.8*(1-bz((t-1-i*1.1)/12))+t*.008),(0,-.42,0),1))
    kamera(lambda t:((0,-.5+.9*bz(t/27),0),(0,8,0),.03-.05*t/27,24),1.3)

if shot=='sinar':
    latar(); R0=emp((0,0,0)); cols=[RG,CL,BG,RG,CL,RG,BG]
    for i in range(7):
        a=i/7*2*math.pi+.3; b=emp((0,0,0)); b.parent=R0; prism([(-.36,-.2),(.36,-.2),(.52,.2),(-.2,.2)],-2,19,cols[i],.07,b)
        an(b,lambda t,i=i,a=a:((math.cos(a)*1.9*(1+.012*t),3+34*(1-bz((t+3-i*.9)/16))-t*.10,math.sin(a)*1.9*.62*(1+.012*t)),(0,-a+math.pi/2,0),1))
    an(R0,lambda t:((0,0,0),(0,.9*(1-bz(t/28))-.10+t*.004,0),1))
    e=emp((0,0,0)); mark(e,None,SNAV); an(e,lambda t:((0,30-19*io((t+4)/32)**1.4,-3.2),(0,0,-1.3+1.2*bz(t/28)),.95))
    kamera(lambda t:((0,0,0),(0,10,0),.0,24),1.3)

if shot=='orang':
    latar(); d=11; cuts=[BT[11]-BT[10],BT[12]-BT[10]]; T=lambda x,y:(S(x/1920,y/1080,d)[0],S(x/1920,y/1080,d)[2]); un=S(1/1920+.5,0,d)[0]
    def tepi(f): return 1500*2**(-10*f/13)+sum(150*2**(-8*(f-c)/10) if f>=c else 0 for c in cuts)-f*.9
    for j,(off,wd,m,y,lag) in enumerate(((-10,-150,CL,0,0),(-190,-70,BG,.2,1.2),(20,60,RG,.1,-.5))):
        b=emp((0,0,0)); prism([T(1070+off,-150),T(300+off,1250),T(300+off+wd,1250),T(1070+off+wd,-150)],d-.4+y,d+.4+y,m,.08,b); an(b,lambda t,l=lag:((tepi(max(-3,t-l))*un,0,0),(0,0,0),1))
    for i in range(7):
        e=emp((0,0,0)); prism([(-6,-.17),(6.6-i*.55,-.17),(6.6-i*.55,.17),(-6,.17)],-.2,.2,CL if i%2 else BG,.06,e); T0=S(-.1,.47+i*.075,12); an(e,lambda t,i=i,T0=T0:((T0[0]-9*(1-bz((t-2-i*1.2)/13))-.25*sum(2**(-(t-c)/3) if t>=c else 0 for c in cuts)+t*.012,T0[1],T0[2]),(0,-.10,.12),1))
    an(cam,lambda t:((0,0,0),(math.pi/2+tangan(t,.4)[1][0],0,0),1))

def keping(i,par,w=1.85,h=7.4,sk=1.45):
    P=[(-w/2-sk,-h/2),(w/2-sk,-h/2),(w/2+sk,h/2),(-w/2+sk,h/2)]; prism(P,-.2,.2,CL,.07,par); vid([(x*.985,z*.985) for x,z in P],.23,i,par,i*9)
    prism([(-w/2-sk,-h/2-.34),(w/2-sk,-h/2-.34),(w/2-sk+.08,-h/2-.1),(-w/2-sk+.08,-h/2-.1)],-.2,.2,SRED if i%2 else SNAV,.03,par)
    t=['FAIX','MIP','MHH 2.0','GTP','MAYA','GEOPARK','TVET'][i]; c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=.52; c.extrude=.03; c.font=font; c.materials.append(TXT); o=link(bpy.data.objects.new('t',c)); o.rotation_euler=(math.pi/2,-math.atan2(h,2*sk),0); o.location=(-w/2-sk+.62,-.3,-h/2+.25); o.parent=par
if shot=='kipas':
    latar(); TXT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
    for i in range(7):
        t0=BT[13+i]-BT[13]-2; dd=11.4+[0,-.5,.3,-.4,.3,-.5,.1][i]; T=S(.125+i*.125,.5+[0,.05,-.04,.04,-.05,.04,-.02][i],dd); e=emp((0,0,0)); keping(i,e); up=1 if i%2==0 else -1
        def g(t,t0=t0,T=T,up=up,i=i):
            u=spr(t-t0,.40,.55); v=1-u; k=9.5*v; return (T[0]+k*.39*up,T[1]-1.5*v,T[2]+k*up+.05*math.sin(t*.05+i)),(0,-.0,-.10-1.1*v*up+.03*math.sin(t*.04+i)),1
        an(e,g)
    kamera(lambda t:((-1.0+2.0*io(t/94),-.9+1.1*io(t/94),.1),(-.35+.7*io(t/94),11,0),.012*math.sin(t*.05),24),1.2)

if shot=='cincin':
    latar(); e=emp((0,0,0)); mark(e,None,SNAV,.9,.07)
    an(e,lambda t:((.1,14.5,-4.1*(1)),(0,0,1.4*(1-bz(t/30))+.25-.006*t),1.18*max(.02,spr(t+3,.3,.6))))
    for n,i in enumerate((2,1,4,0,6,5,3)):
        b=emp((0,0,0)); w,h=4.5,2.53; P=[(-w/2-.4,-h/2),(w/2-.4,-h/2),(w/2+.4,h/2),(-w/2+.4,h/2)]; prism(P,-.15,.15,CL,.06,b); vid([(p*.98,q*.98) for p,q in P],.18,i,b,20+i*9)
        def g(t,n=n):
            r=bz((t-n*.8)/20); c=io((t-70)/13); a=math.radians(-82+n*360/7)+1.5*(1-r)+t*.0105+1.6*c*c; q=(.15+.85*r)*(1-.93*c); u=.5+.375*math.cos(a)*q; v=.5-.33*math.sin(a)*q; d=12.2+2.6*math.sin(a)*q+(1-r)*9+5*c
            return S(u,v,d),(0,.07*math.cos(a)-.05+c*.8,-.42*math.cos(a)-(1-r)*1.5),max(.02,min(1,r*1.4))*(1-.8*c)
        an(b,g)
    kamera(lambda t:((.5*math.sin(t*.02),-.6+1.2*io(t/83),.15),(0,12,0),-.02+.04*t/83,24),1.2)

if shot=='logo':
    latar(); O=logo(True,0,False); e=emp((0,0,0))
    an(e,lambda t:(mix(mix((-.2,16.6,-3.7),(-.2,15.3,-3.7),bz(t/50)),(-.55,3.2,-4.9),io((t-55)/13)**2),(0,0,-.35+.23*bz(t/40)-.0015*t),1.3))
    for o in O:
        if o.name.startswith('b'): bpy.data.objects.remove(o); continue
        k=o.name[:2]; o.data.materials[0]=SRED if k in('st','le') else SNAV; q=emp((0,0,0)); q.parent=e; o.parent=q
        if k=='st': an(q,lambda t:((-26*(1-bz((t-5)/16)),0,0),(0,0,0),1))
        else:
            t0={'le':13,'s1':19,'s2':22}[k]; an(q,lambda t,t0=t0:((0,-9*(1-spr(t-t0,.36,.62)),-.4*(1-bz((t-t0)/12))),(-1.1*(1-spr(t-t0,.36,.62)),0,0),1 if t>t0-1 else .001))
    for (k,m,fr0,rt) in (('b1',CL,(-9,-6,7),1.6),('b2',CL,(9,-5,8),-1.8),('b3',SNAV,(3,-12,-5),1.2),('b4',CL,(8,-4,-6),-2)):
        q=emp((0,0,0)); q.parent=e; prism(LP[k],-.435 if k=='b3' else -.375,.375,m,.06,q); t0=dict(b1=-5,b2=-2,b3=2,b4=5)[k]
        an(q,lambda t,fr0=fr0,rt=rt,t0=t0:(tuple(x*(1-spr(t-t0,.34,.6)) for x in fr0),(0,rt*(1-spr(t-t0,.34,.6)),rt*.6*(1-spr(t-t0,.34,.6))),1))
    for i in range(7):
        z=px(0,929.5+i*56.5)[1]; q=emp((0,0,0)); q.parent=e; prism([(-34,z-.07),(-4.95,z-.07),(-4.95,z+.07),(-34,z+.07)],-.06,.22,SRED,.012,q); an(q,lambda t,i=i:((-32*(1-bz((t-3-i*.9)/15)),0,0),(0,0,0),1))
    kamera(lambda t:((0,0,0),(0,12,0),0,24),1.0)
def frame(par,s,m1,m2,th=.42,d=.6):   # triangular glass gate in the slope of the mark
    A,B,C=(0,2.35*s),(2.05*s,-1.9*s),(-2.05*s,-1.9*s); k=th
    prism([C,A,(A[0],A[1]-k*2.2),(C[0]+k*1.25,C[1])],-d/2,d/2,m1,.06,par); prism([A,B,(B[0]-k*1.25,B[1]),(A[0],A[1]-k*2.2)],-d/2,d/2,m2,.06,par)

if shot=='pintu':
    latar(); w0.node_tree.nodes['Background'].inputs[1].default_value=1.1
    for i in range(8):
        d=6+(7-i)*2.4; r=1.06*1.30**i; e=emp((0,0,0)); frame(e,1,[RG,CL,BG][i%3],[BG,CL,RG][i%3],.36,.9)
        def g(t,i=i,d=d,r=r):
            u=min(1,max(0,t)/DUR); G=.2*math.exp(3.7*u**1.3)*(1+0*t); q=.2*d*.6*G*r*(.55+.45*bz((t+2-i*.9)/14)); return S(.5,.5185,d),(0,(.035*i+.05)*(1-u)**2*(1-.0),0),min(q,60)
        an(e,g)
    an(cam,lambda t:((0,0,0),(math.pi/2+tangan(t,.4)[1][0],0,0),1))

r=sc.render; r.engine='CYCLES'; r.fps=30; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=pct; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=False; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7 if shot=='pintu' else 11; c.glossy_bounces=5; c.transmission_bounces=7 if shot=='pintu' else 9; c.diffuse_bounces=1; c.volume_bounces=0; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.frame_start=-1; sc.frame_end=1; os.makedirs(OUT,exist_ok=True); import time
a,b=(fr.split('-')+[fr])[:2] if '-' in fr else (fr,fr); lst=[int(x) for x in fr.split(',')] if ',' in fr else range(int(a),int(b)+1,int(ENV('LANGKAH','1')))
for f in lst:
    p=f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t=time.time(); L=f-f0
    for im,fn in VID: im.filepath=fn(L); im.reload()
    for o,fn in ANIM:
        for k in(-1,0,1):
            lo,ro,s_=fn(L+k*(.28 if 'pen' in o else 1)); o.location=lo; o.rotation_euler=ro; o.scale=s_ if isinstance(s_,tuple) else (s_,)*3
            for ch in('location','rotation_euler','scale'): o.keyframe_insert(ch,frame=k)
        if 'mula' in o: 
            for ch in o.children: ch.hide_render=L<o['mula']
    sc.frame_set(0); r.filepath=p; bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-t,1),flush=True)
