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
def strip(loc,tgt,sx,sy,e,rgb):
    l=area(loc,tgt,sx,e,rgb,sy); return l
def shoot(p0,p1,t0,t1,lens,fs=None,foc=None,r0=0):
    setcam(-1,p0,t0,lens,fs,foc,r0); setcam(0,[(a+b)/2 for a,b in zip(p0,p1)],[(a+b)/2 for a,b in zip(t0,t1)],lens,fs,foc,r0); setcam(1,p1,t1,lens,fs,foc,r0)
from mathutils import Euler,noise
if shot=='1':   # core: titanium blade, energy running in its grooves
    dark(); O=logo(False,0,True); glass(-.2); random.seed(5)
    P=lambda X,Y,y:(px(X,Y)[0],y,px(X,Y)[1])
    def edge(a,b,y,r,m): line([P(*a,y),P((a[0]*2+b[0])/3,(a[1]*2+b[1])/3,y),P((a[0]+b[0]*2)/3,(a[1]+b[1]*2)/3,y),P(*b,y)],r,m)
    edge((1208,302),(478,1312),-.345,.012,GLOW); edge((1201,572),(478,1312),-.365,.007,BLUE); edge((1208,302),(1567,981),-.345,.009,GLOW)
    for k in range(26):   # circuit-like conduits set into the navy face
        u=random.uniform(.06,.93); v=random.uniform(.2,.85); d=random.uniform(.04,.2); a=(1208+(478-1208)*u,302+(1312-302)*u); b=(1201+(478-1201)*u,572+(1312-572)*u); q=lambda uu,vv:(1208+(478-1208)*uu+((1201-1208)+(0)*uu)*vv*(1-uu), 302+1010*uu+(270*(1-uu))*vv)
        m=GLOW if k%4 else WHT; line([P(*q(u,v),-.336),P(*q(min(.97,u+d*.5),v),-.336),P(*q(min(.97,u+d),v),-.336)],.0035,m)
    G2.default_value=3.2
    strip((-6,-2.5,7),(-1,0,3.2),.25,7,420,(.75,.86,1)); strip((4.5,-3,6.5),(0,0,3.4),.2,6,260,(.35,.55,1)); strip((-3,-3,.3),(-1.5,0,2.5),.2,5,60,(1,.15,.1)); strip((0,3,8),(0,0,4),2,2,500,(.6,.76,1))
    for k in range(420):
        x=random.uniform(-4,3); y=random.uniform(-2.3,1.5); z=random.uniform(.2,7); o=link(bpy.data.objects.new('s',None)) if 0 else None
    snap((-2.75,-1.55,1.35),(-.35,-.15,3.75),30,1.4,2.0,-.2)
if shot=='2':   # shards of metal spiral in and become the mark
    dark(); glass(0); random.seed(9); G2.default_value=3; from shapely.geometry import Polygon,Point
    def shard(m,n):
        me=bpy.data.meshes.new(n); a,b=.5,.09; V=[(-.5,-.05,-.3),(.6,-.05,-.12),(-.15,-.05,.5),(-.5,.05,-.3),(.6,.05,-.12),(-.15,.05,.5)]; me.from_pydata(V,[],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); me.materials.append(m); return me
    O=logo(False,.45,False); O.append(shape('st',[p for p,h in json.load(open(W+'/logo.json'))['strips']],RED,.3,.08,.01)); O[-1].location.z=.45
    M={k:shard(v,k) for k,v in dict(s=SIL,n=NAV,d=DRK,r=RED,g=GLOW).items()}
    PL=[('s',[(1170,107),(1208,302),(478,1312)],0,1500),('n',[(1208,302),(1567,981),(1201,572),(478,1312)],-.05,2600),('d',[(1170,107),(1567,981),(1208,302)],.03,600),('s',[(1201,572),(1567,981),(1140,637)],.08,400)]
    for i in range(7): PL.append(('r',[(61,916+i*56.5),(61,943+i*56.5),(774 if i else 640,943+i*56.5),(774 if i else 640,916+i*56.5)],.08,170))
    for key,poly,yy,n in PL:
        G=Polygon([px(*q) for q in poly]); x0,z0,x1,z1=G.bounds; k=0
        while k<n:
            x=random.uniform(x0,x1); z=random.uniform(z0,z1)
            if not G.contains(Point(x,z)): continue
            k+=1; w=max(0,min(1,(x+.2)/6+(z-5)/14+random.gauss(0,.08)))**2; w=random.random()**1.3 if random.random()<.42 else w; u=random.random()
            def pos(w):
                a=w*3.4+math.atan2(z-3,x+.01)*0; R=w*(3.5+u*9); th=.9+a+u*1.1; return Vector((x*(1-w)+w*x*.4+R*math.cos(th),yy-.3*(1-w)-w*1.0+R*math.sin(th)*.9-w*u*4,z*(1-w)+w*(3.4+R*.28*math.sin(th*1.7+u*6))+w*u*1.2+.45))
            o=link(bpy.data.objects.new('p',M['g'] if (w>.15 and random.random()<.05) else M[key])); sz=random.uniform(.1,.2)*(1+w*.7)*(.6 if key=='r' else 1); o.scale=(sz,sz*.8,sz); rt=Vector([random.uniform(-3,3) for _ in range(3)])*min(1,w*4)
            for f,dw in((-1,.02*w),(1,-.02*w)): o.location=pos(max(0,w+dw)); o.rotation_euler=Euler(rt*(1+dw*4)); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    strip((-7,-6,8),(0,0,3),.8,8,1300,(.8,.9,1)); strip((7,-5,6),(1,0,3.5),.6,7,1100,(.35,.55,1)); strip((1,7,7),(0,0,3.5),4,4,1500,(.45,.62,1)); strip((-6,-3,.5),(0,0,3),.4,5,220,(1,.12,.08)); fog(.005,(.5,.65,1),(50,50,14),(0,4,7))
    shoot((-3.2,-9.4,1.3),(-3.17,-9.36,1.31),(-1.1,0,3.6),(-1.1,0,3.6),25,2.8,9.5,.05)
if shot=='3':   # hyperdrive through repeated MCORP gateways, footage on the walls
    dark((.002,.004,.012)); glass(0); G2.default_value=4.2; fog(.006,(.45,.62,1),(60,170,30),(0,60,14)); H,Wd=9.6,8.2; tilt=math.atan2(Wd,H); Ln=math.hypot(H,Wd)
    def beam(sx,y,th,dp,m,off=0): return box('b',(th,dp,Ln),(sx*(Wd/2+off*math.cos(tilt)),y,H/2+off*math.sin(tilt)),m)
    for g in range(16):
        y=-4+g*7.2
        for sx in(-1,1):
            for th,dp,m,off,dy in((.55,1.1,SIL if sx<0 else NAV,.1,0),(.22,1.35,DRK,-.28,0),(.05,.05,GLOW if g%2==0 else BLUE,-.4,-.62),(.05,.05,WHT,.42,-.5)):
                o=beam(sx,y+dy,th,dp,m,off); o.rotation_euler=(0,-sx*tilt,0)
    for g in range(15):
        y=-4+g*7.2+3.6; i=[0,1,4,5,6,1,2,3,0,5,4,6,1,2,3][g]
        for sx in(-1,1):
            k=(i+(0 if sx<0 else 1+g%3))%7; h=3.7; w=6.3; c=(sx*(Wd*(1-3.6/H)+.05),y,3.6) ; q=screen(src(k),w,h,(0,0,0),0,1.9)
            q.matrix_world=__import__('mathutils').Matrix.Identity(4); fx=Vector((0,-sx*-1.0,0)); X=Vector((0,1 if sx<0 else -1,0)); Z=Vector((-sx*Wd,0,H)).normalized(); Y=X.cross(Z)*-1; R=__import__('mathutils').Matrix((X,Z,X.cross(Z))).transposed(); q.rotation_euler=R.to_euler(); q.scale=(w,h,1); q.location=c
    for i in range(7): box('l',(.06,150,.03),((i-3)*.55,60,.02),GLOW)
    for g in range(40):
        a=random.choice((-1,1)); z=random.uniform(.4,8.6); y=random.uniform(4,80); line([(a*(Wd*(1-z/H)-.5),y,z),(a*(Wd*(1-z/H)-.5),y+2,z),(a*(Wd*(1-z/H)-.5),y+random.uniform(3,9),z)],.012,random.choice((GLOW,BLUE,WHT)))
    strip((0,100,5),(0,0,4),4,4,9000,(.7,.85,1)); [strip((0,g*14,8.4),(0,g*14,0),2,2,260,(.6,.76,1)) for g in range(6)]
    shoot((.3,-7.4,2.6),(.3,-7.28,2.6),(-.3,30,4.2),(-.3,30,4.2),20,None,None,.06)
if shot=='4':   # lock-up
    dark(); glass(-.02); O=logo(True,.35,False); G2.default_value=4
    for i in range(7): line([(-16,7+i*.2,.6+i*.5),(-8,3+i*.1,.5+i*.42),(-5.15,.3,px(0,1268-i*56.5)[1]+.35),(-5.02,.08,px(0,1268-i*56.5)[1]+.35)],.018)
    strip((-7,-7,8),(0,0,3),.7,9,1500,(.86,.93,1)); strip((7,-6,7),(0,0,3),.5,8,1100,(.6,.76,1)); strip((0,-9,9),(0,0,3),5,2,650,(1,.97,.95)); strip((0,9,4),(0,0,3.4),7,5,2200,(.12,.28,1)); [setattr(o,'visible_glossy',False) for o in bpy.data.objects if o.type=='LIGHT' and o.location.y>6]; [o.data.materials.__setitem__(0,SIL) for o in O[-2:]]; fog(.006,(.45,.6,1),(60,40,16),(0,12,8))
    strip((-.5,-8,2.2),(0,0,1.2),9,1.2,260,(.75,.85,1))
    snap((-2.3,-13.4,1.25),(.0,0,3.05),32,4,13.4,.0)
if shot=='5':   # tiles of real drone footage fly in and lock together
    dark((.002,.004,.012)); import mathutils; random.seed(3); w,h=16,9; nx,ny=56,32; me=bpy.data.meshes.new('t'); V=[];F=[];UV=[]
    for i in range(nx):
        for j in range(ny):
            q=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]; T=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if (i+j)%2 else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]
            for t in T:
                cx=sum(a[0] for a in t)/3; cy=sum(a[1] for a in t)/3; d=math.hypot((cx-.5)*1.25,(cy-.47)*1.0); a=max(0,(d-.43)*2.4+random.gauss(0,.07)+.12*noise.noise((cx*5,cy*5,0))); a=a**1.7; C=Vector(((cx-.5)*w,0,(cy-.5)*h)); out=Vector((C.x,0,C.z)).normalized()
                off=out*a*2.2+Vector((0,-a*(3+7*random.random()),0)); th=math.atan2(C.z,C.x); off+=Vector((-math.sin(th),0,math.cos(th)))*a*2.0; R=Euler([random.uniform(-2.6,2.6)*min(1,a*1.6) for _ in range(3)]).to_matrix(); b=len(V)
                for uv in t: V.append(C+off+R@(Vector(((uv[0]-.5)*w,0,(uv[1]-.5)*h))-C)*(.985 if a>.02 else 1)); UV.append(uv)
                F.append((b,b+1,b+2))
    me.from_pydata(V,[],F); ul=me.uv_layers.new(); [setattr(ul.data[l.index],'uv',UV[l.vertex_index]) for l in me.loops]
    m=bpy.data.materials.new('r'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(W+'/real.jpg'); m.node_tree.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.15; p.inputs['Base Color'].default_value=(.02,.02,.03,1); p.inputs['Roughness'].default_value=.25; p.inputs['Metallic'].default_value=.4; me.materials.append(m); me.materials.append(NAV); me.materials.append(RED)
    o=link(bpy.data.objects.new('t',me)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.05; md.offset=1; md.material_offset=1; md.material_offset_rim=2; G2.default_value=1.6
    strip((-9,-8,6),(0,0,0),1,8,1600,(.7,.84,1)); strip((9,-7,-3),(0,0,0),.8,7,900,(.3,.5,1)); strip((0,4,0),(0,-6,0),8,5,2600,(.5,.7,1)); fog(.003,(.5,.65,1),(50,30,24),(0,0,0))
    snap((.6,-14.2,-.5),(0,0,.05),30,None,None,-.04)

if shot=='6':   # kinetic LED wall: blocks push out to form the mark, footage plays on the rest
    dark(); random.seed(4); from shapely.geometry import Polygon,Point; nx,ny=192,104; w,h=24,13; c=w/nx; g=c*.46
    S=[(1,[(1170,107),(1208,302),(478,1312)]),(2,[(1208,302),(1170,107),(1567,981),(1201,572),(478,1312)]),(1,[(1201,572),(1567,981),(1140,637)])]
    for q in range(7): S.append((3,[(61,916+q*56.5),(61,946+q*56.5),(760 if q else 1900,946+q*56.5),(760 if q else 1900,916+q*56.5)]))
    J=json.load(open(W+'/logo.json')); PG=[(m,Polygon([px(*q) for q in p])) for m,p in S]
    V=[];F=[];M=[];UV=[]
    for i in range(nx):
        for j in range(ny):
            x=(i+.5)*c-w/2; z=(j+.5)*c-h/2; X,Z=x*.8-.6,z*.8+3.75; k=0
            rowz=(1.24-3.75)/.8 if 0 else 0
            for m,p in PG:
                if m==3: continue
                if p.contains(Point(X,Z)): k=m; break
            if not k:
                j0=int((px(0,1268)[1]-3.75)/.8/c+h/2/c); q=(j-j0)/3
                if 0<=j-j0<=18 and (j-j0)%3!=2 and X>px(61,0)[0] and X<(px(1900,0)[0] if j-j0>=18 else px(760,0)[0]): k=3
            d=.25+.32*math.sin(x*.9+z*.6)+.22*math.sin(x*2.1-z*1.4+1)+random.random()*.12+.5*max(0,abs(x)-5)*.2
            if k: d=1.75+(.25 if k==1 else .12 if k==2 else 0)+random.random()*.05
            b=len(V); V+=[(x-g,-d,z-g),(x+g,-d,z-g),(x+g,-d,z+g),(x-g,-d,z+g),(x-g,1,z-g),(x+g,1,z-g),(x+g,1,z+g),(x-g,1,z+g)]
            F+=[(b,b+1,b+2,b+3),(b+4,b,b+3,b+7),(b+1,b+5,b+6,b+2),(b+3,b+2,b+6,b+7),(b+4,b+5,b+1,b)]; M+=[k]+[4 if not k else (k if k!=3 else 5)]*4
            a=[((i+e)/nx,(j+f)/ny) for e,f in((0,0),(1,0),(1,1),(0,1))]; UV+=a+[(0,0)]*16
    me=bpy.data.meshes.new('k'); me.from_pydata(V,[],F); ul=me.uv_layers.new(); [setattr(ul.data[n],'uv',u) for n,u in enumerate(UV)]
    m=bpy.data.materials.new('wl'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(W+'/wall.jpg'); m.node_tree.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.1; p.inputs['Base Color'].default_value=(.01,.01,.012,1); p.inputs['Roughness'].default_value=.2
    [me.materials.append(q) for q in(m,SIL,NAV,GLOW,BLK,RED)]; [setattr(f,'material_index',M[n]) for n,f in enumerate(me.polygons)]; link(bpy.data.objects.new('k',me)); G2.default_value=1.3
    strip((-9,-8,7),(0,0,0),1,8,1500,(.85,.93,1)); strip((8,-6,5),(0,0,0),.8,6,700,(.35,.55,1)); strip((0,-9,8),(0,0,0),3,2,350,(1,1,1))
    snap((-5.0,-11.4,-2.4),(-.35,-.6,-.35),25,5.6,12.2,-.03)

r=sc.render; r.engine='CYCLES'; r.fps=fps; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=pct; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; r.image_settings.file_format='PNG'
c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.glossy_bounces=4; c.diffuse_bounces=2; c.volume_bounces=0; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Punchy'
except Exception as e: print(e)
sc.frame_start=0; sc.frame_end=N; os.makedirs(OUT,exist_ok=True); import time
fl=range(int(fr.split('-')[0]),int(fr.split('-')[1])+1) if '-' in fr else [int(x) for x in fr.split(',')]
for f in fl:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-t,1),flush=True)
