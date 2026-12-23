# Bandar Melaka 3D ikut peta sebenar (OSM) - Blender Cycles + titik LiDAR untuk three.js
# guna: bandar.py WORK PHOTO OUT skala sampel babak...
import sys,os,math,pickle,random,numpy as np,cv2; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','three'))
import bpy, melaka as M
from melaka import *
W,PH,OUT=sys.argv[1:4]; SC=float(sys.argv[4]); SPP=int(sys.argv[5]); SHOTS=sys.argv[6:]; A=W+'/a/'; Q=pickle.load(open(W+'/osm/city.pkl','rb')); FONT=A+'mb.ttf'
E=900; N=4096; px=lambda p:np.stack([(np.asarray(p)[:,0]+E)/(2*E)*N,(E-np.asarray(p)[:,1])/(2*E)*N],-1).round().astype('i4')
HILL=(125,-317)                                      # Bukit St Paul
def el(x,y): return 24*math.exp(-(((x-HILL[0])/85)**2+((y-HILL[1])/95)**2)**1.25)
def peta():
    wm=np.zeros((N,N),'u1')
    for p in Q['w']: cv2.fillPoly(wm,[px(p)],255)
    for q in Q['rel']:
        for ro,m in q:
            if m: cv2.fillPoly(wm,[px(m)],255)
    for p,t in Q['wl']:
        if t.get('name')=='Sungai Melaka': cv2.polylines(wm,[px(p)],False,255,int(26/(2*E)*N))
    dd=cv2.distanceTransform(wm,cv2.DIST_L2,5)-cv2.distanceTransform(255-wm,cv2.DIST_L2,5); dd*=2*E/N       # + dalam air
    r=np.random.default_rng(2); nz=lambda n:cv2.resize(r.normal(size=(n,n)).astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC)
    c=np.zeros((N,N,3),'f4')+np.array([132,104,72]); c+=nz(60)[...,None]*7+nz(500)[...,None]*5; gm=nz(26)+.5*nz(90); c=np.where((gm>.35)[...,None],np.array([74,86,40])+nz(700)[...,None]*9,c)
    for p in Q['g']: cv2.fillPoly(c,[px(p)],(82,98,40))
    wd=dict(primary=13,secondary=11,tertiary=9,residential=7,unclassified=7,pedestrian=7,living_street=6,trunk=14,service=4)
    for z in(0,1):
        for p,k in Q['r']: cv2.polylines(c,[px(p)],False,((176,150,118),(112,98,86))[z],max(1,int((wd[k]+(3.5 if z==0 else 0))/(2*E)*N)),cv2.LINE_AA)
    c[(dd>-6)&(dd<0)]=(176,140,102); im=np.clip(c,0,255).astype('u1'); cv2.imwrite(A+'tanah.png',im[:,:,::-1]); return dd
DD=peta(); at=lambda x,y:DD[min(N-1,max(0,int((E-y)/(2*E)*N))),min(N-1,max(0,int((x+E)/(2*E)*N)))]
RP=np.array([a+(np.array(b)-a)*t for p,k in Q['r'] if k!='service' for a,b in zip(map(np.array,p),p[1:]) for t in np.linspace(0,1,max(2,int(math.dist(a,b)/5)))])
from scipy.spatial import cKDTree; RT=cKDTree(RP)
def imgmat(n,f,emit=0,rough=.9,nospec=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f,check_existing=True); i.extension='EXTEND'; b.inputs['Roughness'].default_value=rough
    if emit: t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Specular IOR Level'].default_value=0
    else: t.links.new(i.outputs[0],b.inputs['Base Color'])
    if nospec: b.inputs['Specular IOR Level'].default_value=0
    MATS[n]=m; return m
def grid(name,xs,ys,f,m,uv):
    X,Y=np.meshgrid(xs,ys); Z=f(X,Y); a,b=len(xs),len(ys); me=bpy.data.meshes.new(name); i=(np.arange(b-1)[:,None]*a+np.arange(a-1)[None]).ravel(); me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],np.stack([i,i+1,i+a+1,i+a],-1).tolist()); me.materials.append(m)
    u=np.stack(uv(X,Y),-1).reshape(-1,2).astype('f4'); l=me.uv_layers.new(); idx=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',u[idx].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return put(me)
def extrude(b,p,h,wall,roof,z0=0,win=False,glass='glass'):
    p=np.array(p); 
    if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0: p=p[::-1]
    n=len(p); b.add([(*q,z0-2) for q in p]+[(*q,z0+h) for q in p],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wall); b.add([(*q,z0+h) for q in p],[list(range(n))],roof)
    if win:
        for i in range(n):
            a,c=p[i],p[(i+1)%n]; L=math.dist(a,c)
            if L<5: continue
            u=(c-a)/L; o=np.array([u[1],-u[0]])*.12
            for k in range(int(L/3.6)):
                s=a+u*(L-int(L/3.6)*3.6)/2+u*(k*3.6+.8)+o; e=s+u*2.0
                for f in range(int(h/3.5)):
                    z=z0+f*3.5+1.1; g='glass' if RR.random()<.30 else 'dark'
                    b.add([(*s,z),(*e,z),(*e,z+1.7),(*s,z+1.7)],[(0,1,2,3)],g)
def pokok(v,n=7000):       # kanopi beberapa gumpal, daun sebenar (bukan bola)
    g=np.random.default_rng(90+v); b=B(); lf=f'leaf{1+v%5}'; l2=f'leaf{(1,5,1,5,1)[v%5]}'; h=g.uniform(3.2,4.4)
    b.rod((0,0,0),(.1,.05,h*.7),.26,'trunk',9); C=[]
    for i in range(9):
        a=g.uniform(0,2*pi); d=g.uniform(.4,2.3); c=np.array([d*math.cos(a),d*math.sin(a),h+g.uniform(-.2,1.7)-d*.22]); q=g.uniform(.95,1.6); C.append((c,q)); b.rod((.1,.05,h*.6),tuple(c),.09,'trunk',5)
    ci=g.choice(9,n,p=np.array([q*q for _,q in C])/sum(q*q for _,q in C)); d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2])*np.where(g.random(n)<.75,1,-.6)
    c=np.array([C[i][0] for i in ci])+d*np.array([C[i][1] for i in ci])[:,None]*np.array([1,1,.78])*g.uniform(.55,1.06,n)[:,None]
    o=d*.6+g.normal(size=(n,3))*.55; o/=np.linalg.norm(o,axis=1)[:,None]; t=np.cross(o,g.normal(size=(n,3))); t/=np.linalg.norm(t,axis=1)[:,None]; w=np.cross(o,t); z=g.uniform(.11,.21,n)[:,None]
    V=np.stack([c-t*z*1.5,c-w*z*.7,c+t*z*1.5,c+w*z*.7],1); m=g.random(n)<.72
    for k,nm in((m,lf),(~m,l2)): b.add(V[k].reshape(-1,3).tolist(),[(4*i,4*i+1,4*i+2,4*i+3) for i in range(int(k.sum()))],nm)
    return b.mesh(f'tree_h{v}')
def kedai(v):              # rumah kedai + tingkap di dinding tepi dan belakang
    me=m_shop(v); b=B(); r=random.Random(v); g=lambda:'glass' if (M.NIGHT and r.random()<.55) else r.choice(('teal','reddk','wooddk','wood'))
    for sx in(-1,1):
        for y in(2.6,5.4,8.6,10.8):
            for z in(1.2,4.9):
                if r.random()<.72: b.box(sx*3.0,y,z,.12,1.25,1.6,'white'); b.box(sx*3.05,y,z+.12,.12,1.0,1.36,g())
        b.box(sx*3.0,6.8,3.55,.16,11,.22,'white')
    for x in(-1.8,0,1.8):
        for z in(.9,4.9): b.box(x,12.32,z,1.3,.12,1.7,'white'); b.box(x,12.38,z+.12,1.05,.12,1.46,g())
    b.box(0,13.2,3.0,5.6,1.9,.14,'roofdk'); e=b.mesh('t'); k=B(); 
    import bmesh; q=bmesh.new(); q.from_mesh(me); n0=len(me.materials); q.from_mesh(e); q.faces.ensure_lookup_table(); f0=len(me.polygons)
    for i in range(f0,len(q.faces)): q.faces[i].material_index+=n0
    for m in e.materials: me.materials.append(m)
    q.to_mesh(me); return me
LM={'Stadthuys','Gereja Christ','Tan Beng Swee Clock Tower','Porta de Santiago','Muzium Istana Kesultanan Melayu Melaka','Menara Taming Sari','Muzium Samudera',"Saint Paul's Church"}
RR=random.Random(5)
def city(night=False,site=None,kini=False):
    global RR; RR=r=random.Random(5); palette(night); M.NIGHT=night; mat('putihm','#eeeae2',.6,var=.05,scale=.1,bump=.02); mat('krimm','#dccfb8',.65,var=.05,scale=.1,bump=.02); mat('bingkai','#cfd3d6',.4,var=.04,bump=0)
    for i,c in enumerate(['#4d6b2a','#7a8a30','#a87c28','#b8402e','#2f5226']): MATS.pop(f'leaf{i+1}',None); mat(f'leaf{i+1}',c,.75,var=.35,scale=1.5)
    for n,c in(('roof','#8a4a2e'),('roofdk','#54382c'),('roof3','#a5613c')): MATS.pop(n,None); mat(n,c,.8,tiles=1.6)
    gm=imgmat('tanah',A+'tanah.png'); xs=np.arange(-E,E+1,3.0); f=lambda X,Y:np.vectorize(el)(X,Y)-np.clip(DD[np.clip(((E-Y)/(2*E)*N).astype(int),0,N-1),np.clip(((X+E)/(2*E)*N).astype(int),0,N-1)]+1.2,0,3)*1.4
    grid('tanah',xs,xs,f,gm,lambda X,Y:((X+E)/(2*E),(Y+E)/(2*E)))
    b=B(); o=E-1; mat('luar','#5b5a30',.95,var=.35,scale=.01)
    for x0,y0,x1,y1 in((-4000,o,4000,4000),(o,-1500,4000,o),(-4000,-300,-o,o)): b.add([(x0,y0,-.15),(x1,y0,-.15),(x1,y1,-.15),(x0,y1,-.15)],[(0,1,2,3)],'luar')
    put(b.mesh('back')); water(6000,'#1f5a66' if not night else '#0c1c30',.10,.25,.25); bpy.data.objects['sea'].location.z=-1.7
    sh=[kedai(i) for i in range(20)]; occ=np.zeros((900,900),'u1'); oc=lambda p:((np.asarray(p)+E)/2).astype('i4')
    def free(x,y,d): i,j=int((y+E)/2),int((x+E)/2); k=max(1,int(d/2)); return occ[max(0,i-k):i+k+1,max(0,j-k):j+k+1].max(initial=0)==0
    lm={}; bb=B(); cnt=0
    def row(c,u,n,L,D,h):    # deretan rumah kedai: c pusat, u arah panjang, n arah depan
        k=max(1,round(L/6.2)); w=L/k; ro=math.atan2(n[1],n[0])+pi/2
        for i in range(k):
            q=c+u*((i+.5)*w-L/2)+n*D/2; z=el(*q); put(r.choice(sh),q[0],q[1],z,ro,(w/6,D/12.6,h*r.uniform(.94,1.08)))
    for p,t in Q['b']:
        nm=t.get('name'); p=np.array(p); c=p.mean(0); (cx,cy),(w,d),a=cv2.minAreaRect(p.astype('f4')); ar=cv2.contourArea(p.astype('f4')); cv2.fillPoly(occ,[oc(p)],1)
        if site and math.dist(site[:2],c)<site[2]: continue
        if nm in LM: lm[nm]=(cx,cy,w,d,a); continue
        if ar<25: continue
        a=math.radians(a); u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]])
        if w<d: u,v,w,d=v,u,d,w
        c=np.array([cx,cy]); 
        try: lv=float(t.get('building:levels',0))
        except: lv=0
        fill=ar/(w*d+1e-6)
        if kini and nm in TINGGI:
            hh=min(TINGGI[nm],26); extrude(bb,p,hh,'putihm' if len(nm)%2 else 'krimm','bingkai',el(*c),True); continue
        if nm and ar>700 or lv>4: hh=(min(lv,16)*3.4 if lv else r.choice((11,14,17))); extrude(bb,p,hh,r.choice(('conc','white','w3','w8')),'roofdk' if hh<16 else 'conc',el(*c),True); continue
        if fill<.62 and ar>500: extrude(bb,p,8,r.choice(('w3','w8','white')),'roof3',el(*c),True); continue
        n=v if RT.query(c+v*d/2)[0]<RT.query(c-v*d/2)[0] else -v; h=r.uniform(.92,1.06)
        if d>26: row(c+n*d/4,u,n,w,d/2-1,h); row(c-n*d/4,u,-n,w,d/2-1,h)
        elif w<8 and d<9: row(c,u,n,w,d,.62)
        else: row(c,u,n,w,d,h)
    if bb.v: put(bb.mesh('besar'))
    print(lm.keys())
    # mercu tanda
    g=lambda k:lm.get(k,(0,0,1,1,0)); put(m_stadthuys(84),84,-151,0,pi+.09); church(94,-130,0,-pi/2+.09)
    mat('bata','#8e4a34',.6,var=.2,scale=.8); q=B(); q.box(64,-131,-.2,56,34,.32,'bata'); q.lathe(66,-133,[(4.4,.1),(4.4,.9),(4,.9),(4,.6)],'white',28); q.lathe(66,-133,[(1,.5),(.7,1.5),(2,1.8),(.4,1.9),(.4,3),(1.1,3.2),(.2,3.3),(.1,4.2)],'white',24); put(q.mesh('dataran'))
    bc=m_beca(); pp=[m_person(i) for i in range(9)]
    for i in range(7): put(bc,50+i*4.6,-141+r.uniform(-.5,.5),.12,-pi/2+r.uniform(-.25,.25)+pi,1.2)
    for i in range(34): put(r.choice(pp),r.uniform(48,88),r.uniform(-140,-121),.12,r.uniform(0,6),1.05)
    bt=m_boat()
    for x,y,a in((-20,-112,.42),(60,-64,.72),(-70,-135,.7),(-130,-210,.9),(150,8,.6)): put(bt,x,y,-1.6,a)
    x,y,*_=g('Tan Beng Swee Clock Tower'); put(m_clock(),x,y,el(x,y),.09)
    x,y,*_=g('Porta de Santiago'); put(m_famosa(),x,y,el(x,y),.1); x,y,w,d,a=g('Muzium Istana Kesultanan Melayu Melaka'); put(m_istana(),230,-322,el(230,-322)-.2,-.10,1.35); x,y,*_=g('Menara Taming Sari'); put(m_taming(),x,y,0)
    x,y,w,d,a=g("Saint Paul's Church"); q=B(); q.box(0,0,-1,12,28,11,'white'); q.lathe(0,-18,[(5,0),(5,17),(4.4,17)],'white',4,pi/4); put(q.mesh('stpaul'),x,y,el(x,y),math.radians(a if w<d else a+90))
    q=B(); mat('laluan','#c08a68',.8,var=.15,scale=.5); mat('rumput2','#5c7f2c',.95,var=.3,scale=.4)
    for i in range(14): X=178+i*2.2; Y=-445+i*8.4; q.box(X,Y,el(X,Y)-.6,9,9,.68,'laluan')
    put(q.mesh('laluan')); hb=[pokok(i) for i in(20,21,24,26)]
    for i in range(60):
        X,Y=r.uniform(150,280),r.uniform(-440,-345); 
        if abs(X-(178+(Y+445)/8.4*2.2))<9 or math.dist((X,Y),(193,-403))<11: continue
        put(r.choice(hb),X,Y,el(X,Y)-r.uniform(.6,1.4),r.uniform(0,6),(.42,.42,.36) if r.random()<.75 else r.uniform(.8,1.1))
    pp=[m_person(i) for i in range(9)]
    for i in range(16): X=r.uniform(176,200); Y=r.uniform(-440,-412); put(r.choice(pp),X,Y,el(X,Y)+.08,r.uniform(0,6),1.0)
    if kini: moden(night)
    else: put(m_ship(),-128,-452,.2,1.0,1.25); occ[int((-452+E)/2)-12:int((-452+E)/2)+12,int((-128+E)/2)-12:int((-128+E)/2)+12]=1
    # pokok: tebing, tepi jalan, taman, belukar luar
    tr=[m_tree(i) for i in range(10)]; hd=[pokok(i) for i in range(10)]; pal=m_palm(); n=0; cv2.rectangle(occ,(int((150+E)/2),int((-475+E)/2)),(int((285+E)/2),int((-300+E)/2)),1,-1); cv2.rectangle(occ,(int((36+E)/2),int((-168+E)/2)),(int((128+E)/2),int((-114+E)/2)),1,-1)
    rd=lambda x,y:RT.query((x,y))[0]
    wts=[0,1,2,3,4,5,6,7,8,9]
    for k in range(60000):
        x,y=r.uniform(-E+5,E-5),r.uniform(-E+5,E-5); q=at(x,y); dr=rd(x,y); green=el(x,y)>3
        pr=.95 if green else .9 if -14<q<-5 else .42 if 5.5<dr<9 else .16 if dr>9 else 0
        if q>-4 or r.random()>pr or not free(x,y,4 if not green else 2): continue
        if site and math.dist(site[:2],(x,y))<site[2]: continue
        put(hd[r.choice((0,1,4,5,6,9,0,1,4,2,3))] if r.random()<.9 else pal,x,y,el(x,y)-.3,r.uniform(0,6),r.uniform(.75,1.5)); n+=1
    print('pokok',n)
    if night:      # lampu jalan dan tebing
        L=B()
        for x,y in RP[::2]:
            if at(x,y)<-2: L.ball(x+r.uniform(-1,1),y+r.uniform(-1,1),5.2,.55,'lamp',6)
        ys,xs_=np.nonzero(np.abs(DD[::8,::8]+3)<1.4)
        for i,j in list(zip(ys,xs_))[::5]: L.ball(j*8/N*2*E-E,E-i*8/N*2*E,3,.36,'lamp',6)
        put(L.mesh('lampu'))
    # luar bandar: deretan rumah + hutan + Gunung Ledang
    def lua(x,y): return max(0,sum(h*math.exp(-(((x-a)/s)**2+((y-c)/s)**2)**.8) for a,c,h,s in HB)-6)
    HB=[(1750,1950,430,360),(2150,1500,210,420),(1100,2500,170,430),(300,2650,140,480),(-700,2500,150,450),(-1600,2100,150,430),(2500,700,150,430),(2600,-200,120,400)]
    gx=np.arange(-3200,3401,40.); grid('bukit',gx,np.arange(E+60,3401,40.),lambda X,Y:np.vectorize(lua)(X,Y)-.4,MATS['leaf5'],lambda X,Y:(X*0,Y*0)); grid('bukit2',np.arange(E+60,3401,40.),np.arange(-1500,E+61,40.),lambda X,Y:np.vectorize(lua)(X,Y)-.4,MATS['leaf5'],lambda X,Y:(X*0,Y*0))
    out=lambda x,y:y>E+8 or x>E+8 or (x<-E-8 and y>-250)
    for k in range(420):
        x,y=r.uniform(-2100,2100),r.uniform(-600,2300)
        if not out(x,y) or lua(x,y)>4 or math.hypot(x,y)>2300: continue
        a=r.choice((.3,.3+pi/2))+r.uniform(-.1,.1); u=np.array([math.cos(a),math.sin(a)]); v=np.array([-u[1],u[0]]); L=r.uniform(40,110)
        for j in range(3): row(np.array([x,y])+v*j*30,u,v,L,13,1)
    m=0
    while m<30000:
        x,y=r.uniform(-2700,2900),r.uniform(-900,2900)
        if not out(x,y): continue
        D_=math.hypot(x,y); hl=lua(x,y)
        if hl<4 and r.random()<.45: continue
        s=r.uniform(1.3,2.3) if D_<1500 else r.uniform(2.6,4.4); put(tr[r.choice((0,1,4,5,6,9,0,4,5,9,2,3,7))],x,y,hl-1.5,r.uniform(0,6),s); m+=1
    langit(night)
def langit(night=False):
    # langit panel emas melengkung
    R0=3300; n=96; V=[];U=[]
    for i in range(n+1):
        t=-1.2+i/n*4.2; V+=[(R0*math.cos(t),R0*math.sin(t),z) for z in(-60,3400)]; U+=[(i/n*2.2%2.2,0),(i/n*2.2%2.2,1)]
    me=bpy.data.meshes.new('langit'); me.from_pydata(V,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]); sm=imgmat('langit',A+('panel_s.png' if not night else 'panel_n.png'),1.0 if not night else .30); me.materials.append(sm); l=me.uv_layers.new()
    sm.node_tree.nodes['Image Texture'].extension='MIRROR'
    for lp in me.loops: l.data[lp.index].uv=U[lp.vertex_index]
    o=put(me); o.visible_shadow=False; o.visible_diffuse=False
def light(night=False):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
    if night: bg.inputs[0].default_value=(.10,.16,.60,1); bg.inputs[1].default_value=.42; sunlight((-.5,-.6,.8),'#8fa8ff',.9,.03)
    else: bg.inputs[0].default_value=(.80,.82,1,1); bg.inputs[1].default_value=.42; sunlight((-1.0,.15,.50),'#ffd2a0',4.6,.02)
def jpg(n): return f'{OUT}/{n}.png'
def pts(name,wd=1920,ht=1080,total=3.2e6,padat=1.):   # titik LiDAR dalam ruang kamera, dibuang yang terlindung
    bpy.context.view_layer.update(); s=bpy.context.scene; co=s.camera; Mi=np.array(co.matrix_world.inverted()); f=co.data.lens/36*wd
    m=bpy.data.materials.new('z'); m.use_nodes=True; t=m.node_tree; cd=t.nodes.new('ShaderNodeCameraData'); em=t.nodes.new('ShaderNodeEmission'); t.links.new(cd.outputs['View Z Depth'],em.inputs[0]); t.links.new(em.outputs[0],t.nodes['Material Output'].inputs[0])
    dof=co.data.dof.use_dof; co.data.dof.use_dof=False; vl=s.view_layers[0]; vl.material_override=m; c=s.cycles; o=(c.samples,c.use_denoising); c.samples=1; c.use_denoising=False; c.max_bounces=0; s.view_settings.view_transform='Raw'; s.render.resolution_percentage=100; s.render.resolution_x,s.render.resolution_y=wd,ht; s.render.image_settings.file_format='OPEN_EXR'; s.render.filepath=A+name+'.exr'; bpy.ops.render.render(write_still=True); vl.material_override=None; co.data.dof.use_dof=dof
    zi=bpy.data.images.load(A+name+'.exr'); zi.colorspace_settings.name='Non-Color'; Z=np.empty(wd*ht*4,'f4'); zi.pixels.foreach_get(Z); Z=Z.reshape(ht,wd,4)[::-1,:,0].copy(); Z=np.where(Z<=0,1e9,Z); rng=np.random.default_rng(1); C={}; P=[]; Zm=cv2.dilate(Z,np.ones((3,3)))
    for ob in s.objects:
        if ob.type!='MESH' or ob.data.name.startswith(('langit',)) or ob.name.startswith(('sea','back','langit','bukit','lampu','rumput')): continue
        me=ob.data; k=me.name
        if k not in C:
            v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); me.calc_loop_triangles(); q=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',q); e=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',e); C[k]=(v.reshape(-1,3),q.reshape(-1,3),e.reshape(-1,2))
        v,q,e=C[k]; T=Mi@np.array(ob.matrix_world)
        if k.startswith(('tanah','besar','menara_moden','promenad','laluan','dataran')): vv=v@T[:3,:3].T+T[:3,3]
        else:
            z=-T[2,3]
            if z<2 or abs(T[0,3]/z*f)>wd*.75 or abs(T[1,3]/z*f)>ht*.9: continue
            vv=v@T[:3,:3].T+T[:3,3]
        def emitp(X,wt):
            z=-X[:,2]; ok=z>1; X,wt=X[ok],wt[ok]; z=z[ok]; u=X[:,0]/z*f+wd/2; w=ht/2-X[:,1]/z*f; ok=(u>=0)&(u<wd-1)&(w>=0)&(w<ht-1); X,wt,z,u,w=X[ok],wt[ok],z[ok],u[ok],w[ok]; ok=z<Zm[w.astype(int),u.astype(int)]*1.004+.25; P.append(np.c_[X[ok],wt[ok]])
        a,b_,c_=vv[q[:,0]],vv[q[:,1]],vv[q[:,2]]; ar=np.linalg.norm(np.cross(b_-a,c_-a),axis=1)/2; zc=np.maximum(-(a+b_+c_)[:,2]/3,3); tree=k.startswith(('tree','palm')); g=k.startswith('tanah'); w=padat*ar*(f/zc)**2*(.035 if g else .05 if tree else .07); 
        cen=(a+b_+c_)/3; w*=(np.abs(cen[:,0]/zc*f)<wd*.7)&(np.abs(cen[:,1]/zc*f)<ht*.8)&(cen[:,2]<-1)
        n=min(rng.poisson(min(w.sum(),3e6)),2500000)
        if n: i=rng.choice(len(w),n,p=w/w.sum()); r1=np.sqrt(rng.random(n))[:,None]; r2=rng.random(n)[:,None]; emitp(a[i]*(1-r1)+b_[i]*r1*(1-r2)+c_[i]*r1*r2,rng.uniform(.10,.38,n)*(.6 if g else 1))
        if not tree and not g:
            x,y=vv[e[:,0]],vv[e[:,1]]; zc=np.maximum(-(x+y)[:,2]/2,3); w=np.linalg.norm(y-x,axis=1)*f/zc*1.1*padat*((x+y)[:,2]<-2); w*=np.minimum(1,(np.linalg.norm(y-x,axis=1)/2.5))**1.2; n=min(rng.poisson(min(w.sum(),2e6)),900000)
            if n: i=rng.choice(len(w),n,p=w/w.sum()); h=rng.random(n)[:,None]; emitp(x[i]*(1-h)+y[i]*h,rng.uniform(.6,1.1,n))
    yy,xx=np.mgrid[0:ht,0:wd]; np.save(A+name+'_z.npy',(Z*np.sqrt(1+((xx-wd/2)/f)**2+((yy-ht/2)/f)**2)<2950).astype('u1'))
    P=np.concatenate(P).astype('<f4'); P=P[rng.permutation(len(P))][:int(total)]; P.tofile(f'{OUT}/{name}.pts'); open(f'{OUT}/{name}.json','w').write('{"f":%f}'%f); print(name,len(P),'titik')
def dusk(n): render(jpg(n),1920,1080,SPP,EXPO,'AgX - Medium High Contrast')
EXPO=.22
def pic(f,w,loc,emit=.0,rot=(pi/2,0,0),par=None):
    im=bpy.data.images.load(f,check_existing=True); h=w*im.size[1]/im.size[0]; n=os.path.basename(f)
    if n not in MATS:
        m=imgmat(n,f,0,.5); t=m.node_tree; i=t.nodes['Image Texture']; p=t.nodes['Principled BSDF']; t.links.new(i.outputs[1],p.inputs['Alpha']); t.links.new(i.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    for q in range(6):
        me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,0,q*-.035),(w/2,0,q*-.035),(w/2,h,q*-.035),(-w/2,h,q*-.035)],[],[(0,1,2,3)]); me.materials.append(MATS[n]); l=me.uv_layers.new()
        for i,u in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=u
        o=put(me); o.location=loc; o.rotation_euler=rot; o.parent=par
def porch(x,y,rot=0,night=False):       # porch pendek Perbadanan Melaka, ikut footage drone
    mat('kon','#8f8c88',.8,var=.13,scale=.35,bump=.12); mat('kon2','#a5a29d',.8,var=.10,scale=.35,bump=.1); mat('kondk','#4d4b49',.85,var=.2); mat('rumput','#31601f',.95,var=.3,scale=2); mat('asp','#6d675f',.9,var=.12,scale=.3)
    mat('huruf','#f4f2ee',.35,emit=(1.6 if night else .05)); mat('hitam','#141414',.6); mat('putih2','#ece8e0',.6); mat('bunga','#d9b81c',.8,var=.4,scale=3); mat('pasu','#8a4a2c',.7); mat('besi','#d8d8d8',.3,.6); mat('siling','#ffd9a0' if night else '#cfcac2',.6,emit=5 if night else .15); mat('wall2','#b9b4ab',.8,var=.08); mat('tileM','#7a4a34',.5)
    e=bpy.data.objects.new('porch',None); bpy.context.scene.collection.objects.link(e); e.location=(x,y,.35); e.rotation_euler=(0,0,rot); b=B(); D_=17
    b.box(0,4,-1,96,90,.95,'asp')
    for i in range(-15,16): b.box(i*3,-22,-.05,.10,38,.012,'kondk')
    for j in range(13): b.box(0,-4-j*3,-.05,92,.10,.012,'kondk')                                       # halaman
    for sx in(-1,1):
        b.box(sx*11.6,D_/2,0,2.4,D_,6.2,'kon'); 
    b.box(0,1.0,5.0,20.8,2.0,1.3,'kon'); b.box(0,D_-1,5.0,20.8,2,1.3,'kon'); b.box(0,D_/2,6.1,25.6,D_,.4,'kon2')
    b.box(0,D_/2,6.4,27.6,D_+2,1.15,'kon2')                             # jalur menonjol
    for (w,d,cx,cy) in((25.8,.5,0,.1),(25.8,.5,0,D_-.1),(.5,D_,12.65,D_/2),(.5,D_,-12.65,D_/2)): b.box(cx,cy,7.5,w,d,1.9,'kon')
    b.box(0,D_/2,7.4,25,D_-.6,.25,'putih2'); b.box(0,D_/2,5.95,20,D_-3,.08,'siling'); b.box(0,D_/2-1,-.05,20.6,D_+1,.12,'tileM')
    # pulau taman kiri kanan + pokok bunga dalam pasu
    for sx in(-1,1):
        pts_=[(sx*(17+5.2*math.cos(t)),1+6.2*math.sin(t)) for t in np.linspace(0,2*pi,41)[:-1]]
        b.lathe(sx*17,1,[(5.0,-.05),(5.0,.28),(4.7,.30)],'rumput',40)
        for i in range(40):
            a=2*pi*i/40; q=Matrix.Rotation(a,4,'Z'); bb=B(); bb.box(5.1,0,-.05,.3,.82,.42,'hitam' if i%2 else 'putih2'); b.add([Vector((sx*17,1,0))+q@Vector(v) for v in bb.v],bb.f,'hitam' if i%2 else 'putih2')
    b.box(0,-2.2,-.05,20.4,1.7,.16,'rumput')
    for i in range(5):
        X=-8+i*4; b.lathe(X,-2.2,[(.38,.1),(.55,.9),(.62,.95)],'pasu',16)
        for k in range(16): a,d=RR.uniform(0,6.3),RR.uniform(0,.85); b.ball(X+d*math.cos(a),-2.2+d*math.sin(a),1.45+RR.uniform(-.15,.35)-d*.2,RR.uniform(.28,.45),'bunga',8)
    for X,h in((-2.8,9.2),(0,9.8),(2.8,9.2)): b.rod((X,-5.2,0),(X,-5.2,h),.07,'besi',10); b.ball(X,-5.2,h,.13,'gold')
    # sayap rendah di belakang
    b.box(0,30,0,64,13,8.2,'wall2'); b.box(0,30,8.2,65,14,.5,'kondk')
    for i in range(20):
        for z in(1.2,5): b.box(-30+i*3.15,23.45,z,1.9,.2,1.9,'glass' if (night and RR.random()<.7) else 'dark'); b.box(-31.6+i*3.15,23.3,0,.35,.5,8.2,'kon')
    if night:
        for X in(-9.6,-4.8,0,4.8,9.6): b.ball(X,-.9,.25,.16,'lamp',8)
        for X in(-36,-24,24,36): b.rod((X,-9,0),(X,-9,5),.08,'dark'); b.ball(X,-9,5.1,.45,'lamp',12)
    o=put(b.mesh('porch')); o.parent=e
    # bendera Melaka/Malaysia ringkas sebagai kain berombak
    for X,h,f in((-2.8,9,'bk'),(0,9.6,'bm'),(2.8,9,'bk')):
        n=24; V=[];U=[]
        for j in(0,1):
            for i in range(n+1): t=i/n; V.append((X+.07+t*2.7,-5.2+.30*math.sin(t*7+X)*t,h-.1-j*1.4-t*.45+.06*math.sin(t*6))); U.append((t,1-j))
        me=bpy.data.meshes.new(f); me.from_pydata(V,[],[(i,i+1,n+2+i,n+1+i) for i in range(n)]); me.materials.append(MATS.get(f) or imgmat(f,A+f+'.png',0,.7)); l=me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv=U[lp.vertex_index]
        q=put(me); q.parent=e
    c=text('PERBADANAN MELAKA',0,-1.08,6.97,.98,'huruf',ext=.06,font=FONT); c.parent=e
    pic(A+'jawi.png',4.6,(0,-.22,7.95),.9 if night else .1,par=e); pic(A+'papan.png',6.2,(0,.25,9.25),.75 if night else .08,par=e); u=B(); u.box(0,.6,9.2,5.9,.35,1.9,'putih2'); q=put(u.mesh('papanbelakang')); q.parent=e
    pl=m_palm()
    for X,Y,s in((-17,1,.78),(-15,-1,.55),(17,2,.72),(18.5,-.5,.6),(-26,9,.8),(27,10,.85),(-34,12,.8),(35,13,.75)): q=put(pl,X,Y,.1,RR.uniform(0,6),s); q.parent=e
    ts=[pokok(i) for i in(0,1,4,5,6)]
    for X in range(-46,47,6):
        if abs(X)>30: q=put(RR.choice(ts),X,RR.uniform(-14,24),0,RR.uniform(0,6),RR.uniform(.7,1.1)); q.parent=e
    if night:
        def ar(l,t,s,p,c):
            L=bpy.data.lights.new('a','AREA'); L.size=s; L.energy=p; L.color=c; o=bpy.data.objects.new('a',L); bpy.context.scene.collection.objects.link(o); o.parent=e; o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
        for X in(-11.6,-5,5,11.6): ar((X,-3.4,.3),(X,0,7),.8,420,(1,.62,.28))
        ar((0,-7,9.5),(0,0,8.4),1.5,500,(1,.8,.55)); ar((0,8,5.6),(0,8,0),8,900,(1,.66,.32)); ar((0,14,1),(0,24,6),20,900,(1,.62,.3))
TINGGI={'The Shore Mall':22,'Mahkota Parade':20,'Hatten Square':26,'Hatten Hotel':92,'Terminal Pahlawan':18,'Estadia Hotel':46,'Imperial Heritage Hotel':52,'Equatorial Melaka':78,'The Straits Hotel And Suites':70,'Noble Resort Hotel':46,'Hotel Orkid':40,'Bayview Hotel Melaka':56,'Casa del Rio Hotel':17,'Casa del Rio Residences':17,'Ibis Melaka':62,'Dusit Princess Melaka':48}
def menara(b,x,y,w,d,h,rot,gaya,z=0):       # menara masa kini: 0 kaca, 1 balkoni kondominium, 2 hotel jalur putih
    q=Matrix.Rotation(rot,4,'Z'); t=B(); f=3.6; n=int(h/f)
    if gaya==0:
        t.box(0,0,0,w,d,h,'kaca'); 
        for k in range(0,n+1): t.box(0,0,k*f,w+.35,d+.35,.45,'bingkai')
        for i in range(int(w/4)+1):
            for sy in(-1,1): t.box(-w/2+i*w/int(w/4),sy*d/2,0,.35,.5,h,'bingkai')
        for i in range(int(d/4)+1):
            for sx in(-1,1): t.box(sx*w/2,-d/2+i*d/int(d/4),0,.5,.35,h,'bingkai')
    else:
        wl='putihm' if gaya==2 else 'krimm'; t.box(0,0,0,w,d,h,wl)
        for k in range(1,n):
            z0=k*f
            for sy in(-1,1):
                m=int(w/4.2)
                for i in range(m):
                    X=-w/2+(i+.5)*w/m; t.box(X,sy*d/2,z0+.7,w/m*.72,.25,2.1,'glass' if RR.random()<(.45 if NIGHT_() else .06) else 'kaca')
                    if gaya==1 and i%2==0: t.box(X+w/m*.5,sy*(d/2+.7),z0+.1,w/m*1.7,1.5,.25,wl); t.box(X+w/m*.5,sy*(d/2+1.4),z0+.3,w/m*1.7,.08,.9,'kaca')
            for sx in(-1,1):
                m=max(1,int(d/4.2))
                for i in range(m): t.box(sx*w/2,-d/2+(i+.5)*d/m,z0+.7,.25,d/m*.66,2.1,'glass' if RR.random()<(.45 if NIGHT_() else .06) else 'kaca')
            if gaya==2: t.box(0,0,z0+3.1,w+.7,d+.7,.35,'putihm')
    t.box(0,0,h,w*.9,d*.9,1.4,'bingkai'); t.box(w*.12,0,h+1.4,w*.4,d*.55,4.6,'putihm'); t.rod((0,0,h+6),(0,0,h+15),.18,'bingkai',5)
    base=len(b.v); b.v+=[tuple(q@Vector(v)+Vector((x,y,z))) for v in t.v]
    for fc,mi in zip(t.f,t.m): b.f.append([base+i for i in fc]); b.m.append(b.mi(t.names[mi]))
NIGHT_=lambda:M.NIGHT
def moden(night):
    mat('kaca','#35586a',.10,metal=.55,var=.12,scale=.03,bump=0); mat('bingkai','#cfd3d6',.4,var=.04,bump=0); mat('putihm','#eeeae2',.6,var=.05,scale=.1,bump=.02); mat('krimm','#dccfb8',.65,var=.05,scale=.1,bump=.02)
    b=B(); L=[(130,770,26,22,142,.3,1),(185,800,26,22,150,.3,1),(150,835,26,22,128,.3,0),(377,-741,58,20,92,.35,2),(583,-469,64,19,78,.5,2),(525,-632,34,20,58,.2,0),(619,-813,44,20,72,.4,1),(415,-850,36,18,48,.35,2),
      (265,-862,60,17,82,.0,2),(560,-868,24,22,138,.35,0),(612,-866,24,22,126,.35,0),(250,-866,30,20,96,.1,1),(700,-700,30,22,104,.4,1),(760,-540,28,22,88,.2,0),(517,666,40,18,58,.4,2),(700,420,28,22,82,.6,1),(780,180,26,20,96,.1,1),(640,200,30,20,64,.4,0),(-560,560,30,20,72,.5,1),(-700,300,26,20,84,.2,1),(330,560,28,20,66,.3,0),(-300,700,30,22,90,.6,1),(820,-260,28,20,112,.3,0)]
    for a in L: menara(b,*a)
    r=random.Random(77)
    for i in range(46):
        a=r.uniform(.05,2.5); d=r.uniform(1050,1900); x,y=d*math.cos(a),d*math.sin(a)
        menara(b,x,y,r.uniform(22,40),r.uniform(18,26),r.uniform(45,130),r.uniform(0,1.5),r.choice((0,1,1,2)),-1)
    put(b.mesh('menara_moden'))
    # pesisir: benteng, promenad, lampu; masjid atas air
    q=B(); mat('promenad','#c9b79c',.8,var=.1,scale=.2); q.box(0,-E-7,-4,2*E,16,4.6,'promenad'); q.box(0,-E-15.2,-4,2*E,.6,5.6,'putihm'); q.box(-190,-E-40,.4,8,62,1,'putihm'); 
    for i in range(60): q.rod((-E+i*30,-E-13,.6),(-E+i*30,-E-13,7),.12,'bingkai',5); q.ball(-E+i*30,-E-13,7.2,.45,'lamp',8)
    put(q.mesh('promenad')); put(m_masjid(),-190,-E-94,0,.12,1.25); pl=m_palm()
    for i in range(110): put(pl,-E+i*16+r.uniform(-3,3),-E-4+r.uniform(-3,3),.4,r.uniform(0,6),r.uniform(.9,1.3))
    cs=[m_car(i) if m_car.__code__.co_argcount else m_car() for i in range(6)]
    for p,k in Q['r']:
        if k=='service': continue
        for a,c in zip(map(np.array,p),p[1:]):
            Lh=math.dist(a,c); u=(np.array(c)-a)/max(Lh,1e-6); s_=r.uniform(4,20)
            while s_<Lh:
                sd=r.choice((-1,1)); o=np.array([u[1],-u[0]])*sd*2.1; z=a+u*s_+o; put(r.choice(cs),z[0],z[1],el(*z)+.05,math.atan2(u[1],u[0])+(0 if sd>0 else pi)); s_+=r.uniform(9,60)
SITE=(-20,-478,62)
def b1(): city(); light(); camera((-560,-640,215),(130,30,0),32)                      # udara: muara -> bandar
def b2(): city(); light(); camera((-104,-172,21),(120,-40,2),25)                   # atas sungai
def b3(): city(site=SITE); porch(SITE[0],SITE[1]); light(); camera((-33,-519,6.5),(-17,-470,7.6),27)
def b4(): city(True,site=SITE); porch(SITE[0],SITE[1],0,True); light(True); camera((-31,-528,13),(-16,-470,12),27); mat('bln','#fff2d8',.5,emit=2.4,bump=0); b=B(); b.ball(-330,2300,820,78,'bln',48); put(b.mesh('lampu_bulan',True))
def b5(): city(); light(); camera((33,-117,4.6),(84,-137,7.2),24)                   # Dataran Merah
def b6(): city(kini=True); light(); camera((-395,-1168,46),(-60,-700,44),25)      # Melaka masa kini: Masjid Selat -> Taming Sari -> bandar
def b7(): city(True,kini=True); light(True); camera((-395,-1168,46),(-60,-700,44),25)
def batu(n,c1,c2,mort,w=1.0,h=.42):       # batu blok lusuh: sela, retak, kesan lumut
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; N=t.nodes.new; k=t.links.new; tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); k(tc.outputs['Object'],sx.inputs[0]); ad=N('ShaderNodeMath'); k(sx.outputs[0],ad.inputs[0]); k(sx.outputs[1],ad.inputs[1]); cb=N('ShaderNodeCombineXYZ'); k(ad.outputs[0],cb.inputs[0]); k(sx.outputs[2],cb.inputs[1])
    wn=N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=1.3; k(tc.outputs['Object'],wn.inputs[0]); vm=N('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs['Scale'].default_value=.16; k(wn.outputs[1],vm.inputs[0]); va=N('ShaderNodeVectorMath'); k(cb.outputs[0],va.inputs[0]); k(vm.outputs[0],va.inputs[1])
    b=N('ShaderNodeTexBrick'); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=.028; b.inputs['Mortar Smooth'].default_value=.6; b.inputs['Color1'].default_value=(*rgb(c1),1); b.inputs['Color2'].default_value=(*rgb(c2),1); b.inputs['Mortar'].default_value=(*rgb(mort),1); k(va.outputs[0],b.inputs[0])
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.55; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.7; k(tc.outputs['Object'],n1.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(.16,.15,.12,1); r.color_ramp.elements[1].position=.60; r.color_ramp.elements[1].color=(1.1,1.05,1,1); k(n1.outputs[0],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; k(b.outputs[0],x.inputs[6]); k(r.outputs[0],x.inputs[7]); k(x.outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.92
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=7; n2.inputs['Detail'].default_value=9; k(tc.outputs['Object'],n2.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=-1.1; k(b.outputs[1],mu.inputs[0]); k(n2.outputs[0],mu.inputs[2]); bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.09; k(mu.outputs[0],bu.inputs['Height']); k(bu.outputs[0],p.inputs['Normal']); MATS[n]=m
def b8():      # set khas: A Famosa di depan, Istana Kesultanan di belakang
    global RR; RR=r=random.Random(3); palette(); 
    for i,c in enumerate(['#4d6b2a','#6d8030','#a87c28','#b8402e','#2f5226']): MATS.pop(f'leaf{i+1}',None); mat(f'leaf{i+1}',c,.75,var=.35,scale=1.5)
    batu('stone','#a89274','#86705a','#4a4034'); batu('stonedk','#80694f','#6a5642','#3a3128',1.4,.6)
    mat('tanahr','#4a5a24',.95,var=.35,scale=.35); mat('rum1','#5f8128',.7,var=.3,scale=.2); mat('rum2','#87963a',.7,var=.3,scale=.2); mat('batup','#b08a6a',.75,var=.22,scale=.7,bump=.3); mat('batuk','#6d5442',.85,var=.2)
    hb=lambda x,y:4.2*math.exp(-(((x-54)/40)**2+((y-58)/30)**2)**2)+22*math.exp(-(((x+62)/40)**2+((y-105)/42)**2)**1.2)+max(0,(y-160)*.02)+sum(h*math.exp(-(((x-a)/q)**2+((y-c)/q)**2)**.8) for a,c,h,q in((420,1150,230,250),(-300,1200,120,300),(900,1000,110,280),(60,1300,110,300),(-800,1000,110,280)))
    ax=np.r_[np.arange(-1300,-150,30.),np.arange(-150,150,2.5),np.arange(150,1301,30.)]; ay=np.r_[np.arange(-60,170,2.5),np.arange(170,1500,30.)]; grid('tanah',ax,ay,lambda X,Y:np.vectorize(hb)(X,Y),MATS['tanahr'],lambda X,Y:(X*0,Y*0))
    put(m_famosa(),0,0,-.1,.0,1.15); put(m_istana(),52,56,hb(52,56)-.2,-.42,1.3)
    q=B(); q.box(0,0,0,12,26,10,'white'); q.lathe(0,-16,[(5,0),(5,17),(4.4,17)],'white',4,pi/4); q.gable(0,0,10,26,12,4,'roofdk'); put(q.mesh('stpaul'),-60,100,hb(-60,100)-1,.5)
    p=B()       # laluan batu: jubin sebenar dengan sela
    for a in range(-5,6):
        for b_ in range(-34,14):
            w=1.0; p.box(a*w+(.5 if b_%2 else 0),b_*w*1.05-1,-.02,w-.07,w*1.05-.07,.11+r.uniform(-.015,.02),'batup')
    for sx in(-1,1): p.box(sx*6.2,-12,-.02,.4,50,.22,'batuk')
    put(p.mesh('laluan'))
    g=np.random.default_rng(1); n=5200; tl=[]
    for v in range(4):
        c=g.uniform(-2,2,(n,2)); a=g.uniform(0,2*pi,n); h=g.uniform(.10,.26,n); w=.012; d=np.stack([np.cos(a),np.sin(a)],-1); ln=g.normal(size=(n,2))*.05; V=np.zeros((n,3,3)); V[:,0,:2]=c-d*w; V[:,1,:2]=c+d*w; V[:,2,:2]=c+ln; V[:,2,2]=h
        m=g.random(n)<.7; bb=B(); bb.add(V[m].reshape(-1,3).tolist(),[(3*i,3*i+1,3*i+2) for i in range(int(m.sum()))],'rum1'); bb.add(V[~m].reshape(-1,3).tolist(),[(3*i,3*i+1,3*i+2) for i in range(int((~m).sum()))],'rum2'); tl.append(bb.mesh(f'rumput{v}'))
    for x in np.arange(-46,47,3.6):
        for y in np.arange(-30,48,3.6):
            if abs(x)<8 and y<16: continue
            put(r.choice(tl),x,y,hb(x,y),r.choice((0,pi/2,pi,-pi/2)))
    for sx in(-1,1):
        for y in np.arange(-28,20,3.6): put(r.choice(tl),sx*8.6,y,hb(8.6,y),0)
    hd=[pokok(i,11000) for i in range(6)]; tr=[m_tree(i) for i in range(10)]
    for x,y,z in((-17,6,1.35),(-23,-4,1.1),(-13,18,1.5),(14,22,1.2),(-30,16,1.6),(-9,24,1.5),(94,50,1.6),(86,30,1.2),(-3,34,1.3),(-36,2,1.2),(30,2,.55)): put(hd[r.choice((0,1,4,5,0,1,4,3))],x,y,hb(x,y)-.2,r.uniform(0,6),z)
    for i in range(230):
        x,y=r.uniform(-120,150),r.uniform(26,170)
        if (14<x<92 and 20<y<82) or math.dist((x,y),(-60,100))<17: continue
        put(hd[r.choice((0,1,4,5,0,1,4,2))],x,y,hb(x,y)-.3,r.uniform(0,6),r.uniform(1.2,1.9))
    for i in range(46): x=r.choice((-1,1))*r.uniform(7.6,11); y=r.uniform(-20,6); put(hd[r.choice((0,3,2,1))],x,y,-.75,r.uniform(0,6),(.30,.30,.26))
    m=0
    while m<5200:
        x,y=r.uniform(-1200,1200),r.uniform(175,1300); m+=1; put(tr[r.choice((0,1,4,5,6,9,0,4,5,9,2,3))],x,y,hb(x,y)-1.5,r.uniform(0,6),r.uniform(1.6,3.2))
    langit(); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.80,.84,1,1); bg.inputs[1].default_value=.45; sunlight((-.95,-.62,.55),'#ffca92',4.8,.015); camera((-7,-33,2.6),(9.5,8,8.2),25)
if __name__=='__main__':
    for s in SHOTS:
        s,*o=s.split('+'); reset(); globals()['b'+s](); sc=bpy.context.scene; 
        import types; rs=sc.render; w,h=int(1920*SC),int(1080*SC)
        if 'p' not in o or 'r' in o: render(jpg('b'+s),w,h,SPP,EXPO)
        if 'p' in o: pts('b'+s,padat=3. if s=='8' else 1.6)
