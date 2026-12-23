# "Kepingan": blok 3D dengan footage sebenar, bercantum bila dilihat dari satu titik.
# blok.py WORK OUT skala sampel shot...
import sys,math,bpy,numpy as np
from mathutils import Vector
W,OUT,SC,SPP,*SHOTS=sys.argv[1:]; SC=float(SC); SPP=int(SPP); TX=W+'/kp/tx/'
LENS=35; KW=36/LENS; KH=KW*9/16                       # lebar/tinggi gambar pada jarak 1
def mat(n,col=(0,0,0),rough=.3,metal=0,emit=None,es=1,coat=0,tex=None,bump=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.04
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if tex:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+tex,check_existing=True); i.extension='EXTEND'; t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=es
    if bump:
        z=t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=bump; z.inputs['Detail'].default_value=3; u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.035; u.inputs['Distance'].default_value=.05; t.links.new(z.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def area(loc,to,size,watt,col,sy=None,spread=180):
    l=bpy.data.lights.new('l','AREA'); l.energy=watt; l.color=col; l.size=size; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens=LENS,roll=0,f=None,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); c.lens=lens; c.clip_end=500; o.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix().to_4x4()@__import__('mathutils').Matrix.Rotation(math.radians(roll),4,'Z')).to_euler(); bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus
    return o
def blok(r,d,tebal,mt,sisi,tepi,bev=.035,putar=0,uv=None,tirus=True):
    """r=(u0,v0,u1,v1) dalam gambar (v ke bawah), d=jarak dari titik cantum"""
    u0,v0,u1,v1=r; x0,x1=(u0-.5)*KW*d,(u1-.5)*KW*d; z1,z0=(.5-v0)*KH*d,(.5-v1)*KH*d; cx,cz=(x0+x1)/2,(z0+z1)/2; a,b=(x1-x0)/2,(z1-z0)/2
    k=tebal/d if tirus else 0; V=[(-a,0,-b),(a,0,-b),(a,0,b),(-a,0,b)]; V+=[(x+(x+cx)*k,tebal,z+(z+cz)*k) for x,_,z in V]; F=[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)]
    me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); L=me.uv_layers.new(name='u'); U0,V0,U1,V1=uv or r
    for p in me.polygons:
        for li in p.loop_indices: x,_,z=V[me.loops[li].vertex_index]; L.data[li].uv=(U0+(x+a)/(2*a)*(U1-U0),1-(V0+(b-z)/(2*b)*(V1-V0)))
    for m in(mt,sisi,tepi): me.materials.append(m)
    me.polygons[0].material_index=0
    for p in list(me.polygons)[1:]: p.material_index=1
    o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); o.location=(cx,d,cz); o.rotation_euler=(0,0,putar)
    m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; m.material=2; m.harden_normals=False; return o
def pecah(seed=2,kol=(.7,1.5),n=13,belah=.62):           # potongan gambar tak sekata
    g=np.random.default_rng(seed); w=g.uniform(*kol,n); x=np.r_[0,np.cumsum(w)/w.sum()]; R=[]
    for i in range(n):
        y=[0.]
        while y[-1]<1:
            h=g.uniform(.22,.62) if g.random()<belah else g.uniform(.6,1.1); q=y[-1]+h; y.append(1. if q>.86 else q)
        for a,b in zip(y,y[1:]): R.append((x[i],a,x[i+1],b))
    return R,g
def studio(z=-7.2,lantai=.16,dunia=(.004,.007,.016)):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*dunia,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,z)); bpy.context.object.data.materials.append(mat('lantai',(.006,.009,.016),rough=lantai,bump=.5))
SISI=lambda: mat('sisi',(.055,.075,.115),rough=.34,metal=1)
TEPI=lambda: mat('tepi',(.75,.80,.88),rough=.18,metal=1)
PIV=Vector((0,13,0))
def orbit(sudut,naik,jarak,lens=LENS,to=PIV,**k):
    a,b=math.radians(sudut),math.radians(naik); to=Vector(to); return cam(to+Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*jarak,to,lens,**k)
PROJ=['faix','mip','maya','geo','mip2','menara','geo2','mipgate','train']
def kepingan(tex='menara.png',es=1.15,seed=2,dmin=8.5,dmax=17,n=13,campur=False):
    R,g=pecah(seed,n=n); m=[mat('t'+t,tex=t+'.png',es=es,rough=.2) for t in PROJ] if campur else [mat('t',tex=tex,es=es,rough=.2)]; s,t=SISI(),TEPI(); D=np.linspace(dmin,dmax,len(R)); g.shuffle(D)
    for i,(r,d) in enumerate(zip(R,D)):
        uv=None
        if campur: c=.5+(r[0]+r[2]-1)*.22; w=(r[2]-r[0])/2*1.5; h=min(1.,(r[3]-r[1])*1.5); a=max(0,min(1-h,(r[1]+r[3])/2-h/2)); uv=(c-w,a,c+w,a+h)
        blok(r,d,.6*d/13,m[i*2%len(m)],s,t,bev=.03*d/13,uv=uv)
def lampu(k=1.):
    area((-16,2,9),(0,14,0),6,2600*k,(.55,.70,1.),sy=16); area((17,8,8),(0,14,0),5,3600*k,(1.,.70,.42),sy=16); area((0,34,10),(0,12,0),26,2600*k,(.30,.48,1.),sy=9); area((0,14,20),(0,14,0),18,1500*k,(.8,.88,1.),sy=8)
def cahayalatar(z=-5.4,y=60,w=(.022,.085,.34),e=1.,lebar=70,x=0):       # cahaya ufuk lembut di belakang
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,z+9)); o=bpy.context.object; o.scale=(lebar*2,40,1); o.rotation_euler=(math.pi/2,0,0); m=bpy.data.materials.new('ufuk'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; c=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1.,-.55,0); mp.inputs['Scale'].default_value=(2,2.,0); g=N('ShaderNodeTexGradient'); g.gradient_type='QUADRATIC_SPHERE'; e0=N('ShaderNodeEmission'); r=N('ShaderNodeMixRGB'); r.inputs[1].default_value=(.0035,.006,.014,1); r.inputs[2].default_value=(*[q*e for q in w],1); u=N('ShaderNodeOutputMaterial')
    for a,b in((c.outputs['Generated'],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[1],r.inputs[0]),(r.outputs[0],e0.inputs[0]),(e0.outputs[0],u.inputs[0])): t.links.new(a,b)
    o.data.materials.append(m); o.visible_shadow=False; return o
def latar(c,e=1.):      # latar gradien yang ikut kamera (babak lambang)
    o=cahayalatar(e=e); o.parent=c; o.location=(0,0,-120); o.rotation_euler=(0,0,0); k=120*36/c.data.lens*1.25; o.scale=(k,k*9/16,1); n=[n for n in o.data.materials[0].node_tree.nodes if n.type=='MAPPING'][0]; n.inputs['Location'].default_value=(-1.,-1.,0); o.visible_glossy=False
def papan(tex,w,h,loc,putar,es=1.15,tebal=.32):       # blok projek berdiri: putar dalam darjah
    o=blok((0,0,1,1),1,tebal,mat('p'+tex,tex=tex,es=es,rough=.16),SISI(),TEPI(),bev=.035,tirus=False); me=o.data
    for v in me.vertices: v.co.x*=w/KW; v.co.z*=h/KH
    o.location=loc; o.rotation_euler=(0,0,math.radians(putar)); return o
def i1():    kepingan(campur=True,es=.9); studio(-5.3); area((-6,30,7),(0,12,1),3,6500,(.62,.78,1.),sy=20); area((16,3,3),(0,12,0),1.4,500,(1,.62,.32),sy=16); cahayalatar(-5.3,40,x=-60,e=.0); orbit(72,3,15,62,f=.9,focus=12)
def i2():    kepingan(campur=True); studio(-5.3); lampu(); cahayalatar(); orbit(36,4,18.2,34,to=(-.3,12.2,-.5))
def i3():
    studio(-2.62,.10); cahayalatar(-2.6,90,e=1.5); area((0,40,16),(0,14,0),30,5200,(.45,.6,1.),sy=8); area((0,-2,12),(0,16,0),8,900,(1,.9,.8))
    for i,(x,y) in enumerate(((-5.3,8.5),(5.6,12),(-5.9,17.5),(6.2,22.5),(-6.6,29),(6.9,36),(-7.4,44))): papan('L%d.png'%i,8.4,4.72,(x,y,-.2),(58 if x<0 else -58))
    cam((.0,-1.5,-.5),(0,20,-.15),30)
def i4():
    studio(-2.62,.10); cahayalatar(-2.6,60,e=1.5); area((0,30,12),(0,12,0),30,5200,(.45,.6,1.),sy=6); area((0,-6,14),(0,14,-1),14,1500,(1,.93,.85),sy=5)
    for i in range(7): a=math.radians((i-3)*13.2); papan('P%d.png'%i,2.42,5.1,(math.sin(a)*13.2,20-math.cos(a)*7.4+(abs(i-3)*.0),0),-math.degrees(a)*1.25)
    cam((0,-3.4,.15),(0,14,-.12),28.5)
def i5():    kepingan(); studio(-5.3); lampu(); cahayalatar(); orbit(12,2.2,15.4,33,to=(-.2,13,-.15))
def i6():    kepingan(); studio(-5.3); lampu(); cam((0,0,0),(0,1,0))
# ---------------- lambang MCORP dari serpihan (setiap huruf, jalur dan muka lambang ialah satu kepingan)
SK=.64; L0=lambda x,y:((x-552)/741*KH*SK,(398-y)/741*KH*SK)
def bentuk(polys,d,tebal,m,bev=.02):
    c=bpy.data.curves.new('k','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=tebal/2; c.bevel_depth=bev; c.bevel_resolution=2; c.offset=-bev
    for p in polys:
        s=c.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True
        for q,(x,y) in zip(s.points,p): q.co=(x*d,y*d,0,1)
    o=bpy.data.objects.new('k',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,d,0); c.materials.append(m); return o
def lambang(serak=1.,jarak=13.):
    import cv2; from shapely.geometry import Polygon,LineString; from shapely.ops import split
    pk=mat('perak',(.74,.76,.80),rough=.26,metal=.55,coat=.6); gl=mat('gelap',(.20,.21,.24),rough=.26,metal=.6,coat=.6); bi=mat('biru',(.020,.036,.36),rough=.22,metal=.2,coat=1,emit=(.012,.03,.40),es=.30); me=mat('merah',(.72,.010,.014),rough=.24,coat=1,emit=(1,.015,.02),es=.22); pu=mat('putih',(.88,.90,.94),rough=.3,emit=(.85,.9,1),es=.40)
    F=[([(591,30),(609,130),(240,641)],pk),([(591,30),(792,472),(609,130)],gl),([(609,130),(792,472),(606,267),(240,641)],bi),([(606,267),(792,472),(574,300)],pk)]; g=np.random.default_rng(11); D=lambda a=4.6: jarak+serak*g.uniform(-a,a)
    for p,m in F:
        S=[Polygon(p)]
        for l in(((150,215),(900,130)),((150,400),(900,290)),((150,560),(900,440))): S=[q for s in S for q in split(s,LineString(l)).geoms]
        for s in S:
            s=s.buffer(-.55); s=max(s.geoms,key=lambda q:q.area) if hasattr(s,'geoms') else s
            if s.area>60: d=D(); bentuk([[L0(*q) for q in s.exterior.coords[:-1]]],d,.42*d/13,m,bev=.02*d/13)
    a=cv2.imread('/home/user/AI-IZZUL/edits/mcorp-montaj-v2/public/img/logo.png',cv2.IMREAD_UNCHANGED); k=1100/a.shape[1]; b,gg,r=[a[:,:,i].astype(int) for i in range(3)]; ok=a[:,:,3]>128
    def kontur(M):
        C,H=cv2.findContours((M*255).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); q=lambda c:[L0(x*k,y*k) for x,y in cv2.approxPolyDP(c,1.5,True)[:,0]]; o=[]
        for i,c in enumerate(C):
            if H[0][i][3]<0 and cv2.contourArea(c)>25: o.append([q(c)]+[q(C[j]) for j in range(len(C)) if H[0][j][3]==i and cv2.contourArea(C[j])>60])
        return o
    for w in kontur((r>150)&(gg<120)&(b<130)&ok): d=D(3.6); bentuk(w,d,.30*d/13,me,bev=.012*d/13)
    bl=(b>90)&(r<110)&(gg<120)&ok; bl[:int(596/k)]=0; bl[:int(652/k),:int(412/k)]=0
    for w in kontur(bl): d=D(2.); bentuk(w,d,.12*d/13,pu,bev=.004)
def lampulogo():
    area((-9,3,7),(0,13,1),3,1500,(.62,.78,1.),sy=12); area((10,5,5),(0,13,0),2.4,1900,(1,.74,.46),sy=12); area((-3,-9,9),(0,13,0),13,2300,(.9,.95,1),sy=7); area((0,24,9),(0,12,0),18,2200,(.35,.52,1.),sy=5); area((0,8,13),(0,13,0),12,700,(1,1,1),sy=4)
def e1():                       # tujuh blok dalam formasi anak panah
    studio(-2.62,.10); cahayalatar(-2.6,70,e=1.5); area((0,34,14),(0,12,0),30,6200,(.45,.6,1.),sy=6).visible_glossy=False; k=area((-7,-6,15),(0,12,-1),9,2600,(1,.88,.74),sy=5); k.visible_glossy=False
    for i,j in enumerate((-3,-2,-1,0,1,2,3)): papan('P%d.png'%i,2.42,5.1,(j*3.35,9.2+abs(j)*2.3,0),-j*5)
    cam((-1.0,-5.6,3.0),(.05,11.8,-.95),29)
def e2():    lambang(); studio(-90,.12); lampulogo(); latar(orbit(48,7,13.2,35))
def e3():    lambang(); studio(-90,.12); lampulogo(); latar(orbit(9,1.8,13.4,37))
def e4():    lambang(); studio(-90,.12); lampulogo(); latar(cam((0,0,0),(0,1,0)),1.35)
for s in SHOTS:
    import time; _t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); globals()[s](); c=bpy.context.scene; c.render.engine='CYCLES'; c.cycles.device='CPU'; c.cycles.samples=SPP; c.cycles.use_denoising=True; c.cycles.max_bounces=5; c.cycles.sample_clamp_indirect=6; c.cycles.adaptive_threshold=.03
    c.render.resolution_x,c.render.resolution_y=1920,1080; c.render.resolution_percentage=int(SC*100); c.view_settings.view_transform='Khronos PBR Neutral'; c.render.image_settings.file_format='PNG'; c.render.filepath=f'{OUT}/{s}.png'; bpy.ops.render.render(write_still=True); print('siap',s,round(time.time()-_t,1),flush=True)
