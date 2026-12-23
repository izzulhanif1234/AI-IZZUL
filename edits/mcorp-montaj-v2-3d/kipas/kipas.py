# Babak kipas (Blender Cycles).  guna: kipas.py WORK PHOTO OUT skala sampel babak...
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
W,PH,OUT=sys.argv[1:4]; SC=float(sys.argv[4]); SPP=int(sys.argv[5]); SHOTS=sys.argv[6:]; A=W+'/a/'
MEL=np.load(A+'h.npz')['mel']; HZ=np.load(A+'h.npz')['h']; HH,HW=HZ.shape
def img(p): return bpy.data.images.load(p,check_existing=True)
def mat(name,col=None,tex=None,rough=.5,metal=0,emit=0,alpha=False,metaltex=None,bump=0,coat=0,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if col: b.inputs['Base Color'].default_value=(*col,1)
    if tex:
        t=n.nodes.new('ShaderNodeTexImage'); t.image=img(tex); t.extension='EXTEND'; c=t.outputs[0]
        if tint: x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; n.links.new(c,x.inputs[6]); x.inputs[7].default_value=(*tint,1); c=x.outputs[2]
        n.links.new(c,b.inputs['Base Color'])
        if alpha: n.links.new(t.outputs[1],b.inputs['Alpha'])
        if emit: n.links.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    elif emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if metaltex:
        t2=n.nodes.new('ShaderNodeTexImage'); t2.image=img(metaltex); t2.image.colorspace_settings.name='Non-Color'; mu=n.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.55; n.links.new(t2.outputs[0],mu.inputs[0]); n.links.new(mu.outputs[0],b.inputs['Metallic'])
    if bump:
        no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=bump; no.inputs['Detail'].default_value=6; bu=n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; co=n.nodes.new('ShaderNodeTexCoord'); n.links.new(co.outputs['Object'],no.inputs['Vector']); n.links.new(no.outputs[0],bu.inputs['Height']); n.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def mesh(name,V,F,m,uv=None,smooth=False,par=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.materials.append(m)
    if uv is not None:
        l=me.uv_layers.new(); idx=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(uv,'f4')[idx].ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.parent=par; return o
def rbox(name,size,loc,m,rot=(0,0,0),bev=.05,par=None,seg=4):
    x,y,z=[s/2 for s in size]; V=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,V,F,m,par=par); o.location=loc; o.rotation_euler=rot; b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.49); b.segments=seg; o.data.polygons.foreach_set('use_smooth',[True]*6); w=o.modifiers.new('w','WEIGHTED_NORMAL'); return o
# kipas di satah XY, tebal ke +Z; N lipatan, p = pembukaan 0..1
A0,A1=math.radians(12),math.radians(168); NF=44
def fan(p=1,tex='leaf.png',par=None,relief=True,night=False):
    d=(A1-A0)/NF; dm=d*1.085; k=p*NF; acc=[A1]      # terbuka dari kiri ke kanan
    lat=[d if i<k-1 else d*max(.055,min(1,k-i)) if i<k else d*.055 for i in range(NF)]
    for a in lat: acc.append(acc[-1]-a)
    dep=[math.sqrt(max(dm*dm-a*a,0)) for a in lat]
    M,Q=NF*20,420; R0,R1=4.35,10.; s=np.linspace(0,NF,M+1); i=np.minimum(s.astype(int),NF-1); f=s-i; acc=np.array(acc); lat=np.array(lat); dep=np.array(dep)
    th=acc[i]-f*lat[i]; zz=np.where(i%2==0,f,1-f)*dep[i]; tm=A1-s*d; r=np.linspace(R0,R1,Q)
    TH,RR=np.meshgrid(th,r); TM,_=np.meshgrid(tm,r); Z=(zz[None]-dep.min()*.5)*RR; mx,my=RR*np.cos(TM),RR*np.sin(TM)
    # lipatan leper sedikit dalam tingkap
    h=HZ[np.clip(((10-my)/10*(HH-1)).astype(int),0,HH-1),np.clip(((mx+10)/20*(HW-1)).astype(int),0,HW-1)] if relief else 0
    Z=Z*.9+h; V=np.stack([RR*np.cos(TH),RR*np.sin(TH),Z],-1).reshape(-1,3); uv=np.stack([(mx+10)/20,my/10],-1).reshape(-1,2)
    a=(np.arange(Q-1)[:,None]*(M+1)+np.arange(M)[None]).ravel(); F=np.stack([a,a+M+1,a+M+2,a+1],-1)
    mt=mat('daun',tex=A+tex,rough=.42,metaltex=A+'metal.png' if relief else None,metal=.5,bump=3)
    o=mesh('daun',V,F.tolist(),mt,uv,par=par)
    wood=mat('kayu',(.035,.010,.006),rough=.3,coat=.6); red=mat('lakuer',(.20,.012,.010),rough=.18,coat=1)
    for j in range(0,NF+1,2):
        t=acc[j]; rbox('bilah',(4.7,.20 if p==1 else .17,.05),(2.35*math.cos(t),2.35*math.sin(t),-.03+.012*(j%3) if p==1 else -.1+j*.012),wood,(0,0,t),.02,par)
    for t,z in((acc[0]+.012,.12),(acc[-1]-.012,.35 if p<1 else .12)): rbox('induk',(10.35,.62,.26),(4.95*math.cos(t),4.95*math.sin(t),z),red,(0,0,t),.09,par)
    bpy.ops.mesh.primitive_cylinder_add(radius=.3,depth=.9,vertices=64); c=bpy.context.object; c.data.materials.append(mat('pin',(.8,.55,.2),rough=.25,metal=1)); c.parent=par
    return o
def card(name,file,w,loc,par=None,rot=(math.pi/2,0,0),emit=.12,tint=None,crop=None,thick=True):
    im=img(file); r=im.size[1]/im.size[0]; u0,v0,u1,v1=crop or (0,0,1,1); h=w*r*(v1-v0)/(u1-u0); m=mat(name,tex=file,rough=.7,alpha=True,emit=emit,tint=tint)
    for q in range(4 if thick else 1):
        o=mesh(name,[(-w/2,0,q*-.03),(w/2,0,q*-.03),(w/2,h,q*-.03),(-w/2,h,q*-.03)],[(0,1,2,3)],m,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],par=par); o.location=loc; o.rotation_euler=rot
    return o
GOLD=None
def cloud(x,y,z,s=1,seed=0,par=None,rot=(0,0,0),n=4):   # awan emas bertingkat, hujung bulat
    global GOLD
    GOLD=GOLD or mat('emas',tex=None,col=(.78,.50,.19),rough=.62,metal=.12,bump=4)
    g=np.random.default_rng(seed); e=bpy.data.objects.new('awan',None); bpy.context.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=rot; e.scale=(s,)*3; e.parent=par
    for i in range(n): rbox('aw',(g.uniform(2.6,5.0)*(1-.12*abs(i-n/2)),.52,.46),(g.uniform(-1.1,1.1),i*.43,g.uniform(-.10,.10)),GOLD,(0,0,0),.225,e,10)
def text(s,size,loc,m,par=None,ext=.02,align='CENTER',rot=(0,0,0)):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(A+'mb.ttf',check_existing=True); c.size=size; c.extrude=ext; c.bevel_depth=.004; c.align_x=align; c.align_y='CENTER'; c.materials.append(m); o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=par; return o
PROJ=[('faix_arch','FAIX'),('mip_gate','MELAKA INLAND PORT'),('mhh_pecah','MELAKA HALAL HUB 2.0'),('gtp_ribbon','GERMAN TECHNOLOGY PARK'),('maya_aerial','MAYA RESORT, UMBAI'),('geo_aerial','GEOPARK MELAKA')]
def kotak(i,w,loc,rot=(math.pi/2,0,0),par=None,emit=.18,dep=.5,sk=1):   # kotak projek: badan tebal, bingkai putih, foto, plat nama
    f,l=PROJ[i]; p=PH+'/'+f+'.jpg'; e=bpy.data.objects.new('k',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.parent=par; e.scale=(sk,)*3; w/=sk; dep/=sk; h=w*9/16; im=img(p); ar=im.size[0]/im.size[1]; c=(16/9)/ar
    white=mat('putih',(.86,.84,.80),rough=.28,coat=.5); navy=mat('navy',(.020,.030,.16),rough=.25,coat=.8); red=mat('merah',(.72,.02,.03),rough=.3); tw=mat('tw',(1,1,1),rough=.4,emit=.35)
    rbox('badan',(w+.22,h+.62,dep),(0,h/2+.31,-dep/2),white,bev=.07,par=e); u,v=(0,(1-1/c)/2) if c>1 else ((1-c)/2,0)
    z=.012; y0=.50; mesh('foto',[(-w/2,y0,z),(w/2,y0,z),(w/2,y0+h,z),(-w/2,y0+h,z)],[(0,1,2,3)],mat('f',tex=p,rough=.22,emit=emit,coat=.3),[(u,v),(1-u,v),(1-u,1-v),(u,1-v)],par=e)
    rbox('plat',(w,.36,.08),(0,.25,.02),navy,bev=.03,par=e); rbox('no',(.5,.36,.10),(-w/2+.25,.25,.025),red,bev=.03,par=e); text('%02d'%(i+1),.21,(-w/2+.25,.25,.08),tw,e,.006); text(l,min(.20,(w-.8)/(len(l)*.74)),(-w/2+.62,.25,.065),tw,e,.006,'LEFT')
    return e
def area(loc,to,size,pw,col=(1,1,1),spread=180):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; l.spread=math.radians(spread); o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens=35,up=None,fs=None,focus=None,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); d=(Vector(to)-Vector(loc)).normalized(); u=Vector(up or (0,0,1)); x=d.cross(u).normalized(); y=x.cross(d); o.matrix_world=Matrix.Translation(loc)@Matrix((x,y,-d)).transposed().to_4x4()@Matrix.Rotation(roll,4,'Z'); bpy.context.scene.camera=o
    if fs: c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
def world(col,s): w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s
def dust(n,box,seed=1,size=.012,em=1.1):
    g=np.random.default_rng(seed); m=mat('habuk',(1,.62,.22),rough=.3,metal=.7,emit=em); V=[];F=[]
    for _ in range(n):
        c=np.array([g.uniform(*b) for b in box]); a,b=g.normal(size=(2,3))*size*g.uniform(.4,1.3); k=len(V); V+=[c+a,c+b,c-a,c-b]; F.append((k,k+1,k+2,k+3))
    mesh('habuk',V,F,m)
def stand(): e=bpy.data.objects.new('kipas',None); bpy.context.collection.objects.link(e); e.rotation_euler=(math.pi/2,0,0); return e
def wall(night=False):   # dinding: cakera lakuer hitam + skrin emas
    rbox('dinding',(60,.2,40),(0,3.4,10),mat('hitam',(.012,.008,.006) if not night else (.004,.005,.012),rough=.55,coat=.05),bev=.02)
    m=mat('skrin',tex=A+'panel.png',rough=.5,metal=.35,tint=(1,1,1) if not night else (.07,.13,.62)); N=128; V=[];F=[];U=[]
    for j in range(N+1):
        t=math.pi*j/N
        for r in(12.2,60): x,z=r*math.cos(t),r*math.sin(t); V.append((x,2.6,z)); U.append((x/44+.5,z/26))
    for j in range(N): F.append((2*j,2*j+1,2*j+3,2*j+2))
    mesh('skrin',V,F,m,U)
def board(file,w=32,y=14,z=9,em=.8,tint=None):
    im=img(file); h=w*im.size[1]/im.size[0]; mesh('foto',[(-w/2,y,z-h/2),(w/2,y,z-h/2),(w/2,y,z+h/2),(-w/2,y,z+h/2)],[(0,1,2,3)],mat('foto',tex=file,rough=.9,emit=em,tint=tint),[(0,0),(1,0),(1,1),(0,1)]); b=bpy.data.materials['foto'].node_tree; [b.links.remove(l) for l in list(b.nodes['Principled BSDF'].inputs['Base Color'].links)]; b.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); b.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; return h
WARM=(1,.80,.55); COOL=(.55,.70,1)
def key(night=False):
    if night: area((-9,-11,15),(0,0,6),3,2100,(1,.66,.34)); area((12,-8,12),(0,0,5),8,500,(.35,.5,1)); world((.05,.08,.25),.35)
    else: area((-11,-10,15),(0,0,6),3.5,4300,WARM); area((13,-9,8),(0,0,5),9,700,(1,.85,.7)); world((1,.75,.5),.22)
def pop(par,night=False):
    t=(1,.72,.45) if night else None; rbox('alas',(7.2,.34,1.0),(0,4.78,.95),mat('alas',(.05,.012,.008),rough=.2,coat=1),bev=.1,par=par)
    card('hq',A+'c_hq.png',6.7,(0,4.92,1.35),par,(0,0,0),.10 if not night else .35,t); card('ist',A+'c_pal.png',3.7,(-5.25,5.35,1.05),par,(0,0,.10),.05 if not night else .25,t)
    card('mas',A+'c_mos.png',4.6,(5.35,5.2,1.0),par,(0,0,-.10),.45 if night else .3,None,(.05,.36,.90,.95))
def lampu(par,n=1500):
    g=np.random.default_rng(3); m=mat('lampu',(1,.36,.05),emit=7); V=[];F=[]
    while len(F)<n:
        t=g.uniform(math.radians(36),math.radians(144)); r=g.uniform(5.2,9.0); x,y=r*math.cos(t),r*math.sin(t); h=HZ[int((10-y)/10*(HH-1)),int((x+10)/20*(HW-1))]
        if not MEL[int((10-y)/10*(HH-1)),int((x+10)/20*(HW-1))] or math.hypot((x+.15)*.55,(y-5.9)*1.2)>g.exponential(.8)+.15: continue
        k=len(V); s=g.uniform(.008,.019); z=h+.42; V+=[(x-s,y-s,z),(x+s,y-s,z),(x+s,y+s,z),(x-s,y+s,z)]; F.append((k,k+1,k+2,k+3))
    mesh('lampu',V,F,m,par=par)
# ---------------------------------------------------------------- babak
def s00():      # pembuka: kipas tertutup berdiri macam monolit atas air hitam, lambang MCORP timbul
    import json
    lak=mat('lak',(.13,.005,.005),rough=.2,coat=1); em=mat('emasp',(1.0,.60,.18),rough=.42,metal=.8); da=mat('daunt',(.86,.52,.16),rough=.42,metal=.75); nv=mat('nv',(.010,.020,.24),rough=.42,coat=.15); pr=mat('perak',(.86,.88,.92),rough=.16,metal=1)
    e=bpy.data.objects.new('m',None); bpy.context.collection.objects.link(e); e.rotation_euler=(0,0,-.36); W2,H2=1.9,10.4
    for y in(-.62,.62): rbox('induk',(W2,.24,H2),(0,y,H2/2),lak,bev=.07,par=e)
    for i in range(22): rbox('dn',(W2-.16-.05*(i%2),.034,H2-.35-.04*(i%3)),(.03*((i%2)*2-1),-.46+i*.0438,H2/2+.02),da,bev=.006,par=e,seg=1)
    for sx in(-1,1): rbox('jalur',(.05,.03,H2-.5),(sx*(W2/2-.13),-.752,H2/2),em,bev=.012,par=e)
    for z in(.26,H2-.26,3.1,3.35): rbox('jalur',(W2-.24,.03,.05),(0,-.752,z),em,bev=.012,par=e)
    for i in range(9):
        z=.62+i*.27; q=rbox('songket',(.25,.03,.25),(0,-.752,z),em,(0,math.pi/4,0),.012,e); 
        for sx in(-1,1): rbox('songket',(.15,.03,.15),(sx*.42,-.752,z),em,(0,math.pi/4,0),.01,e)
    k=1.42/1230; cx,cy=1155,752; zc=6.6
    def timbul(ps,y0,y1,m):
        P=[((x-cx)*k,zc-(y-cy)*k) for x,y in ps]; n=len(P); o=mesh('lambang',[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m,par=e); b=o.modifiers.new('b','BEVEL'); b.width=.014; b.segments=3; b.limit_method='ANGLE'
    timbul([(1320,70),(540,1435),(1285,672),(1770,1060)],-.90,-.74,pr); timbul([(1365,292),(549,1423),(1356,597),(1761,1044)],-.97,-.86,nv)
    mw=mat('mc',(1.0,.66,.24),rough=.36,metal=.85); text('MCORP',.40,(0,-.76,5.30),mw,e,.05,rot=(math.pi/2,0,0)); text('PERBADANAN MELAKA',.118,(0,-.76,4.93),mw,e,.02,rot=(math.pi/2,0,0))
    bpy.ops.mesh.primitive_cylinder_add(radius=.2,depth=1.75,vertices=48,location=(0,0,.95),rotation=(math.pi/2,0,0)); c=bpy.context.object; c.data.materials.append(em); c.parent=e
    # air hitam beriak
    n=360; g=np.linspace(-1,1,n); X,Y=np.meshgrid(np.sign(g)*np.abs(g)**2*45,np.sign(g)*np.abs(g)**2*45+4); d=np.hypot(X,Y); Z=.035*np.sin(d*5.5)*np.exp(-d*.16)/(1+d*.25)
    i=(np.arange(n-1)[:,None]*n+np.arange(n-1)[None]).ravel(); mesh('air',np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),np.stack([i,i+1,i+n+1,i+n],-1).tolist(),mat('air',(.002,.004,.012),rough=.05,coat=1),smooth=True)
    # cahaya emas menjalar di tepi + percikan
    ln=mat('nyala',(1,.42,.08),emit=12); 
    for z0,z1,w in((0,7.4,.035),): rbox('nyala',(w,w,z1-z0),(-W2/2-.03,-.75,(z0+z1)/2),ln,bev=.01,par=e)
    rng=np.random.default_rng(4); V=[];F=[]
    for _ in range(620):
        a=rng.normal(0,1); r=rng.exponential(1.5); p=np.array([-1.15-r*rng.uniform(.0,1)+rng.normal()*.25,-1.1+rng.normal()*1.1,7.4-r*rng.uniform(-.7,1.6)]); s_=rng.uniform(.006,.022); v=np.array([-.5,0,-1.])*s_*rng.uniform(1,5)
        if p[2]<.1: continue
        q=len(V); V+=[p+v,p+[s_*.5,0,0],p-v,p-[s_*.5,0,0]]; F.append((q,q+1,q+2,q+3))
    mesh('percik',V,F,mat('percik',(1,.34,.05),emit=8))
    l=bpy.data.lights.new('p','POINT'); l.energy=330; l.color=(1,.55,.2); l.shadow_soft_size=.15; o=bpy.data.objects.new('p',l); bpy.context.collection.objects.link(o); o.location=(-1.5,-1.35,7.4); o.visible_glossy=False
    area((-6,-9,17),(0,0,5.5),2.2,1500,(1,.78,.52)); area((7,5,9),(0,0,5),2.5,2600,(.16,.36,1)); area((-7,6,7),(0,0,5),2,1500,(.20,.42,1)); area((3.5,-10,3),(0,0,5.5),5,260,(.6,.7,1)).visible_glossy=False; world((.004,.010,.04),.5); mesh('kabus',[(-40,26,-14),(40,26,-14),(40,26,31),(-40,26,31)],[(0,1,2,3)],mat('kabus',tex=A+'kabus.png',rough=1,emit=1.0),[(0,0),(1,0),(1,1),(0,1)])
    dust(130,((-9,9),(-6,3),(.4,12)),size=.010,em=3); cam((-1.2,-15.8,1.5),(0.0,0,4.85),27,fs=2.0,focus=(0,-1,6))
def buka(f,n=62):      # animasi kipas terbuka, bersambung ke s02
    u=max(0,min(1,f/(n-1))); q=u*u*(3-2*u); e=stand(); fan(.03+.97*q if u<1 else 1,par=e); wall(); key(); dust(90,((-11,11),(-9,-2),(0,13))); m=lambda a,b:tuple(x+(y-x)*q for x,y in zip(a,b)); cam(m((-4.6,-9.6,3.2),(0,-15.2,4.4)),m((-5.6,0,3.0),(0,0,6.35)),26+4*q,fs=2.4+1.6*q,focus=m((-5,-.5,3),(0,-.5,7)))
def s01(): e=stand(); fan(.46,par=e); wall(); key(); dust(130,((-11,11),(-9,1),(0,13))); cam((-2.6,-13.2,4.6),(-3.3,0,5.5),29,fs=2.4,focus=(-5,-.5,6))
def s02(): e=stand(); fan(1,par=e); wall(); key(); dust(90,((-11,11),(-9,-2),(0,13))); cam((0,-15.2,4.4),(0,0,6.35),30,fs=4,focus=(0,-.5,7))
def ground(tex='leaf.png',relief=True): return fan(1,tex,relief=relief)
def s03():      # menyelam ke dalam peta: rendah atas laut, pantai Melaka di depan
    e=stand(); fan(1,par=e); wall(); key(); dust(160,((-6,6),(-4,-.4),(4,10)),size=.007); cam((-3.0,-4.6,3.9),(.35,0,7.45),27,fs=2.0,focus=(-.3,0,7.0))
def foto(file,cl,em=1.0,tint=None,night=False):
    h=board(file,32,14,9,em,tint); area((-16,-6,26),(0,12,8),4,5200,WARM); world((1,.8,.6),.35)
    for x,y,z,s,k,n in cl: cloud(x,y,z,s,k,None,(1.5708,0,0),n)
    dust(120,((-10,10),(-4,11),(1,17)),size=.02); cam((0,-19.2,9),(0,14,9),37.2,fs=2.2,focus=(0,14,9))
def s04(): foto(A+'p_sky.jpg',[])
def s05(): foto(A+'p_riv.jpg',[])
def s06(): foto(A+'p_hq.jpg',[])
def hall(night=False):   # lantai kipas emas + ibu pejabat + kotak projek
    ground('plain.png',False); rbox('lantai',(80,60,.2),(0,5,-.4),mat('lantai',(.012,.008,.006),rough=.25,coat=.5),bev=.02)
    w,y=34,14; z0=-1.; m=mat('skrin',tex=A+'panel.png',rough=.5,metal=.3,emit=.10 if not night else .02,tint=None if not night else (.10,.15,.45)); mesh('skrin',[(-w/2,y,z0),(w/2,y,z0),(w/2,y,z0+19),(-w/2,y,z0+19)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)])
    rbox('alas',(7.6,1.9,.3),(0,9.5,.55),mat('alas',(.05,.012,.008),rough=.2,coat=1),bev=.1); card('hq',A+'c_hq.png',7.0,(0,9.2,.72),emit=.12 if not night else .32,tint=(1,.74,.48) if night else (1,.95,.88))
def tapak():    # tapak sebenar: kamera dipadankan dengan gambar drone 0318 (tinggi 14 m, ufuk 54%), bayang ditangkap atas tanah
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,100,0)); bpy.context.object.is_shadow_catcher=True; bpy.context.scene.render.film_transparent=True
    cam((0,0,14),(0,100,14+3.4),24); area((-24,10,96),(0,46,4),9,250000,(1,.86,.68)); area((60,-20,40),(0,48,10),40,14000,(.75,.85,1)); world((.80,.88,1),.42)
def s07(): tapak(); kotak(0,17,(19.0,42,0),(math.pi/2,0,-.62),emit=.10,dep=5.2,sk=5.9)
def s08():
    tapak()
    for i,(x,y,z,r) in enumerate([(-21.8,43,0,.60),(-21.8,46,12.0,.52),(-19.4,49,24.4,.44),(23.0,49,24.4,-.44),(24.2,46,12.0,-.52),(23.6,43,0,-.60)]): kotak(i,11.6,(x,y,z),(math.pi/2,0,r),emit=.10,dep=3.4,sk=4.05)
def bulan(l,r): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=l,segments=64,ring_count=32); o=bpy.context.object; o.data.materials.append(mat('bulan',(1,.93,.78),emit=2.2)); o.scale=(1,.12,1)
def s09(): e=stand(); fan(1,par=e); lampu(e); wall(True); key(True); bulan((9.6,2.2,11.2),.75); dust(140,((-11,11),(-9,-2),(0,13)),em=2.5); cam((0,-16.5,4.8),(0,0,6.5),30,fs=4,focus=(0,-1,6))
def s10():
    e=stand(); fan(1,'plain.png',e,False); wall(True); area((-9,-12,15),(0,0,6),3,3300,(1,.72,.42)); area((12,-8,12),(0,0,5),8,500,(.45,.6,1)); world((.05,.08,.25),.35); bulan((9.6,2.2,11.2),.75)
    [card('logo%d'%q,PH+'/logo.png',6.4,(0,5.75,.95+q*.05),e,(0,0,0),(.42 if q==6 else 0),None if q==6 else (.50,.52,.58),thick=False) for q in range(7)]; rbox('plat',(9.4,.96,.2),(0,4.95,.95),mat('merah',(.50,.010,.014),rough=.22,coat=1),bev=.08,par=e); cr=mat('krim',(1,.95,.85),rough=.35,emit=.25); text('PENCAPAIAN UTAMA 2026',.58,(0,4.95,1.07),cr,e,.03)
    dust(190,((-11,11),(-9,-2),(0,13)),em=2.5); cam((0,-20.5,5.6),(0,0,5.9),36,fs=5,focus=(0,-1,6))
import os
import time; _0=time.time()
for s in SHOTS:
    if s[0]=='f' and os.path.exists(f'{OUT}/{s}.png'): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); GOLD=None; print('mula',round(time.time()-_0,1),flush=True); (buka(int(s[1:])) if s[0]=='f' else globals()['s'+s]()); c=bpy.context.scene; c.render.engine='CYCLES'; c.cycles.device='CPU'; c.cycles.samples=SPP; c.cycles.use_denoising=True; c.cycles.adaptive_threshold=.02; c.cycles.max_bounces=6; c.cycles.transparent_max_bounces=40; c.cycles.sample_clamp_indirect=4
    c.render.resolution_x,c.render.resolution_y=1920,1080; c.render.resolution_percentage=int(SC*100); ft=s in('07','08')
    if s[0]=='f': c.cycles.adaptive_threshold=.08; c.cycles.max_bounces=3; c.cycles.transparent_max_bounces=8
    c.view_settings.view_transform='Khronos PBR Neutral' if ft else 'AgX'; c.view_settings.look='None' if ft else 'AgX - Medium High Contrast'; c.render.image_settings.file_format='PNG'; c.render.filepath=f'{OUT}/{s}.png'; import time; _t=time.time(); bpy.ops.render.render(write_still=True); print('masa',s,round(time.time()-_t,1),flush=True)
