"""Animasi lembut intro/penutup buku pop-up. BAHAN=.. python3 gerak.py SYOT OUT a-b[:langkah] PCT SPP   (nombor bingkai setempat syot)"""
import os,sys
_g=sys.argv[1:]; _h=os.path.dirname(os.path.abspath(__file__)); SY,OUT,JL=_g[:3]; sys.argv=['x',SY,'/tmp/x.jpg',_g[3],_g[4]]; __file__=_h+'/peta.py'
exec(compile(open(__file__).read().split("\nexec(open(_h+'/peta_adegan.py')")[0],'peta','exec'))
exec(open(_h+'/peta_adegan.py').read())                            # pembantu adegan (ADG=SY tidak sepadan dengan mana-mana gambar pegun)
ss=lambda t,a,b:tamb(clampf((t-a)/(b-a)))                           # mula & berhenti lembut
def ls(t,a,b): x=clampf((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
SEL=[]; KAD=[]                                                     # SEL: kemas kini setiap bingkai; KAD: awan
def setiap(fn): SEL.append(fn)
def laluan(K,t):                                                   # licin (monoton) tetapi mula dari pegun
    a,b=K[0][0],K[1][0]
    if a<t<b and len(K)>2 and K[0][0]>=0: pass
    return licin(K,t)
def kamera_(P,L,Z,R_,F,f=2.8):
    def g(t):
        p,l=laluan(P,t),laluan(L,t); e=(Vector(l)-Vector(p)).to_track_quat('-Z','Y').to_euler(); e.rotate_axis('Z',laluan(R_,t)[0]); return p,tuple(e),1
    an(cam,g); cd.clip_end=3000; cd.clip_start=.02
    def u(t): cd.lens=laluan(Z,t)[0]; cd.dof.use_dof=f>0; cd.dof.aperture_fstop=f or 2.8; cd.dof.focus_distance=laluan(F,t)[0]
    setiap(u)
def awan_(n,loc,w,tint=(1,1,1),gerak=(0,0,0),k=1.25,dekat=.55,muncul=None):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(w,w*560/960,1); m=bpy.data.materials.new('ak'); m.use_nodes=True; t=m.node_tree; L=t.links; t.nodes.remove(t.nodes['Principled BSDF'])
    i=node(m,'ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{W}/awan/{n}.exr'); e=node(m,'ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1); x=node(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; L.new(i.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*[k*c for c in tint],1); L.new(x.outputs[2],e.inputs[0])
    c=node(m,'ShaderNodeCameraData'); r=node(m,'ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=w*.08; r.inputs[2].default_value=w*dekat; L.new(c.outputs['View Distance'],r.inputs[0]); q=node(m,'ShaderNodeMath',operation='MULTIPLY'); L.new(i.outputs[1],q.inputs[0]); L.new(r.outputs[0],q.inputs[1])
    tr=node(m,'ShaderNodeBsdfTransparent'); ms=node(m,'ShaderNodeMixShader'); L.new(q.outputs[0],ms.inputs[0]); L.new(tr.outputs[0],ms.inputs[1]); L.new(e.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],t.nodes['Material Output'].inputs[0]); o.data.materials.append(m)
    for a in('visible_shadow','visible_diffuse','visible_glossy'): setattr(o,a,False)
    KAD.append((o,Vector(loc),Vector(gerak)))
    if muncul: setiap(lambda t:setattr(o,'hide_render',t<muncul)); setiap(lambda t:setattr(o,'scale',tuple(max(.001,ls(t,muncul,muncul+40))*q for q in(w,w*560/960,1))))
def tulang(KV,tg=8.6,T_=.46):                                      # kulit tulang buku ikut sudut bukaan
    n=17; me=bpy.data.meshes.new('tl'); me.from_pydata([(0,0,0)]*(2*n),[],[(i,i+1,n+1+i,n+i) for i in range(n-1)]); me.materials.append(KV); o=link(bpy.data.objects.new('tl',me)); o.modifiers.new('s','SOLIDIFY').thickness=.09; [setattr(q,'use_smooth',True) for q in me.polygons]
    def s(th):
        z=-T_-.055; p1=Vector((0,0,z)); p2=Vector((math.sin(th)*z,0,math.cos(th)*z)); b=p1+p2; b=b.normalized() if b.length>.05 else Vector((-1,0,0)); 
        if th>2.6: b=b.lerp(Vector((-1,0,0)),(th-2.6)/(math.pi-2.6)).normalized()
        d=(p2-p1).length; k=0
        for y in(-tg/2-.18,tg/2+.18):
            for i in range(n): p=p1.lerp(p2,i/(n-1))+b*(.16*d*math.sin(math.pi*i/(n-1))); me.vertices[k].co=(p.x,y,p.z); k+=1
        me.update(); o.hide_render=d<.03
    return s
def dunia_buku(U,N):                                               # U(t)=bukaan 0..1, N(t)=timbul 0..1
    dinding(); meja(-.62); L,Rr=buku(1,1,teks=0); world('kloppenheim_02',.32,1.); s=tulang([o for o in bpy.data.objects if o.name.startswith('kl')][0].data.materials[0])
    suria((1.02,0,-1.05),7.5,(1,.74,.50),.022); d=Vector((math.sin(1.02)*math.sin(-1.05),-math.sin(1.02)*math.cos(-1.05),math.cos(1.02))); g=emp(tuple(d*40),d.to_track_quat('Z','Y').to_euler())
    for a,b,w,h in((1.2,0,.38,30),(0,2.6,30,.36),(-6.2,0,.5,30),(6.2,0,.5,30),(-17,0,13,40),(17,0,13,40),(0,13,40,9),(0,-13,40,9)): o=box('tkp',(w,h,.1),(a,b,0),BLK); o.parent=g; o.visible_camera=False
    an(L,lambda t:((0,0,0),(0,math.pi*(1-U(t)),0),1)); setiap(lambda t:s(math.pi*(1-U(t))))
    for g in BK[-2:]: an(g,lambda t:((0,.62,0),(0,0,0),(1,1,max(.015,N(t)))))
    def h(t):
        for g in BK[-2:]:
            for o in g.children_recursive: o.hide_render=N(t)<.02
    setiap(h)
def gabung(o):                                                     # satukan jejaring bangunan kecil supaya laju
    pass
OUT,JL=_g[1:3]; r=sc.render
if SY=='A':                                                        # 0-262: buku -> terbuka -> hook -> menyelam
    dunia_buku(lambda t:ls(t,34,112),lambda t:ls(t,72,130)); cawan(8.9,3.1,-.62); pensel(8.7,-2.4,1.25,-.62); cetak(FT('faix_arch'),10.4,.2,3.3,.2,-.62)
    g=emp((0,-3.4,0)); a=tulis('RM0 JUTA',1.22,WTH,(0,0,0),(math.pi/2,0,0),'CENTER',g,.11); a.data.space_character=1.04; b=tulis('MELEBIHI',.50,WTH,(0,0,0),(math.pi/2,0,0),'CENTER',g,.05); b.data.space_character=1.25; lbl=huruf('NILAI ASET MCORP',.34,WTH,(0,-3.98,.004),sp=1.35,ex=.004)
    def tx(t):
        u=clampf((t-118)/34); v=int(1000*(1-(1-u)**2.2)); q='RM1 BILION' if v>=1000 or t>=152 else f'RM{v} JUTA'
        if a.data.body!=q: a.data.body=q
        a.hide_render=t<106; b.hide_render=t<150; lbl.hide_render=t<104
        k=ls(t,150,170); b.location=(0,0,.70+.44*k)
    setiap(tx); an(a,lambda t:((0,0,0),(math.pi/2*ls(t,104,126),0,0),1+.05*math.sin(math.pi*clampf((t-150)/16)))); an(lbl,lambda t:((0,-3.98,.004-.02*(1-ls(t,104,122))),(0,0,0),1))
    PYb=PY+.62
    for q,(n,l,w,g_) in enumerate(((0,(-5.6,3.2,2.3),3.6,.004),(2,(5.6,4.4,2.2),3.8,-.003),(3,(-3.9,-1.7,1.5),1.9,-.004),(1,(3.1,.3,1.35),1.7,.004))): awan_(n,l,w,(1,.94,.88),(g_,0,0),muncul=108+q*9)
    awan_(4,(PX-.05,PYb-.25,.72),1.3,(1,.97,.94),muncul=212)
    kamera_([(0,(1.9,-14.6,11.0)),(40,(2.3,-13.9,10.2)),(112,(1.6,-15.4,8.6)),(150,(-.5,-13.9,7.5)),(196,(-.75,-12.4,6.8)),(232,(-.45,-5.6,3.2)),(262,(PX-.12,PYb-1.05,.62))],
            [(0,(3.2,-.4,.3)),(40,(3.0,-.4,.3)),(112,(.5,-.2,1.0)),(150,(0,-.95,.35)),(196,(.05,-.8,.35)),(232,(.6,.35,.25)),(262,(PX+.04,PYb+.1,.38))],
            [(0,(35,)),(112,(31,)),(196,(32,)),(262,(24,))],[(0,(.03,)),(112,(-.01,)),(196,(.015,)),(236,(-.13,)),(262,(-.05,))],[(0,(17.5,)),(112,(16.6,)),(150,(14.6,)),(196,(13.4,)),(232,(6.6,)),(262,(1.15,))],3.2)
if SY=='B':                                                        # 0-66: tembus awan, kepingan menara terapung
    EXP=.25; tapak((.10,.34,.52)); langit(st=.6,rz=1.2); suria((.75,.35,.35),5.,(1,.92,.82)); KB=bangun(0); UB=lambda t:.20+.24*clampf(t/66)
    for n,l,w in((0,(-46,-72,168),120),(1,(44,-66,150),110),(2,(-58,-20,112),110),(3,(66,-26,118),110),(4,(-20,-96,120),84),(0,(40,-104,96),80),(2,(70,50,60),120),(1,(-84,60,58),130)): awan_(n,l,w,(1,1,1),(.03,0,0),1.3)
    kamera_([(0,(0,-92,222)),(66,(-10,-112,62))],[(0,(8,-6,40)),(66,(8,0,30))],[(0,(25,)),(66,(25,))],[(0,(.12,)),(66,(-.03,))],[(0,(200,)),(66,(140,))],0)
if SY=='C':                                                        # 0-150: studio putih, menara bercantum, logo rasmi
    putih(24,95,.5); KB=menara(0,.5,14,.36,.30); UB=lambda t:.18+.82*clampf(t/112)
    e=emp((0,0,0)); bilah(e); lengkap(e); an(e,lambda t:((-2.2,-3,ZL-9*(1-ls(t,84,122))),(0,0,0),1))
    kamera_([(0,(-11,-25,8.0)),(70,(-4.4,-23.5,4.4)),(122,(1.7,-19.2,2.4)),(150,(2.2,-18.2,2.2))],[(0,(2.5,12,10.0)),(70,(1.8,6,7.6)),(122,(.2,0,5.1)),(150,(.1,0,5.0))],[(0,(23,)),(150,(24,))],[(0,(-.06,)),(70,(-.02,)),(150,(.045,))],[(0,(38,)),(150,(17,))],0)
SB=85.5
def nombor(o,akhir,t,a):                                           # kira naik; teks tetap jika bukan nombor
    kp,v,b,d=akhir; u=1-(1-clampf((t-a)/30))**3; q=kp+(f'{v*u:,.{d}f}' if v else '')+b
    if o.data.body!=q: o.data.body=q
if SY=='D':                                                        # 0-342: empat bidang, dua projek setiap satu
    putih(); XG=[.4,6,-1.5,5]; YG=[17,43,69,95]; TS=[int(SB*i) for i in range(5)]
    DT=[('PEMBANGUNAN INDUSTRI',(2,('',6,' EKAR',0),'Dijual kepada Kewpie, Melaka Halal Hub 2.0'),(3,('6 FEB 2026',0,'',0),'Perasmian Galeri Jualan GTP')),
        ('INFRASTRUKTUR STRATEGIK',(1,('',12600,' TEU',0),'Kapasiti sebulan, Melaka Inland Port'),(0,('RM',48.6,' JUTA',1),'Potensi hasil sewaan FAIX, MCORP × UTeM')),
        ('PEMBANGUNAN PELANCONGAN',(4,('NOV 2027',0,'',0),'Jangka siap Maya Resort, Umbai'),(5,('GEOPARK',0,'',0),'Galeri Geopark Melaka, Pulau Besar')),
        ('KOMUNITI & BAKAT',(6,('',13471,'',0),'Pengunjung berdaftar Karnival TVET'),(7,('',27,'/29',0),'Permohonan Dana Inisiatif TVET diluluskan'))]
    for s,(nm,a,b) in enumerate(DT):
        for n,((i,ak,kc),sd) in enumerate(((a,-1),(b,1))):
            e=emp((0,0,0)); bingkai(i,e,off=-(TS[s]),label=False); o=tulis('0',.88,MRD,(-3.75,-.1,-2.78),par=e,ex=.07); tulis(kc,.345,MNV,(-3.75,-.1,-3.33),par=e,ex=.02); st=TS[s]-14+n*6; en=TS[s+1]; setiap(lambda t,o=o,ak=ak,st=st:nombor(o,ak,t,st+14))
            def f(t,s=s,sd=sd,st=st,n=n,en=en):
                u=ls(t,st,st+34); v=ls(t,en-14,en+16); return (XG[s]+sd*(3.95+3.6*v),YG[s]+.4+3*(1-u)-1.2*v,4.35+.04*math.sin(t*.035+n)-8.4*(1-u)),(0,0,-sd*(.20+.75*v)),1
            an(e,f)
        q=emp((0,0,0)); tulis(nm,.52,MNV,(0,0,0),al='CENTER',par=q,ex=.05); an(q,lambda t,s=s:((XG[s],YG[s]-3.2,-.9+.93*ls(t,TS[s]+8,TS[s]+30)-.95*ls(t,TS[s+1]-14,TS[s+1])),(0,0,0),1))
    CP=[(0,(-.6,-1.6,3.5))]; CT=[(0,(.5,17,3.2))]; CP=[(0,(-1.2,.6,3.6))]
    for s in range(4):
        a=TS[s]; x,y=XG[s],YG[s]; dr=.55*(-1)**s; CP+=[(a+26,(x-dr,y-13.9,3.3)),(a+66,(x+dr,y-12.7,3.15))]; CT+=[(a+26,(x,y,3.1)),(a+66,(x+dr*.3,y+1,3.1))]
        if s<3: CP+=[(a+SB+4,((x*.75+XG[s+1]*.25),y-.6,3.2))]; CT+=[(a+SB+4,((x+XG[s+1])/2,y+14,3.15))]
    CP+=[(TS[4]+12,(XG[3],YG[3]-4.,3.2))]; CT+=[(TS[4]+12,(XG[3],YG[3]+12,3.2))]
    kamera_(CP,CT,[(0,(26,)),(360,(26,))],[(0,(.0,)),(60,(.03,)),(146,(-.03,)),(232,(.03,)),(318,(-.02,)),(354,(0,))],[(0,(13,)),(360,(13,))],0); BESAR=True
if SY=='E1':                                                       # 0-124: senja, kamera undur naik
    tapak(); langit('qwantani_dusk_2',.42,2.6,(1.0,.70,.48),(.25,.33,.55)); suria((1.22,0,-.95),5.,SEN); gedung()
    for n,l,w in((0,(-74,120,62),130),(1,(96,110,70),120),(2,(-60,-120,104),84),(3,(-10,-104,122),80),(4,(-86,-60,84),90),(0,(20,-126,142),84),(1,(-70,-150,150),80)): awan_(n,l,w,(1,.80,.68),(.03,0,0),1.15)
    kamera_([(0,(-15,-66,9)),(60,(-34,-92,36)),(124,(-52,-150,168))],[(0,(5,-6,25)),(60,(6,0,23)),(124,(8,0,24))],[(0,(24,)),(124,(25,))],[(0,(.02,)),(60,(.07,)),(124,(-.04,))],[(0,(70,)),(124,(200,))],0)
E0=((.10,-9.6,8.3),(.05,.35,.1))
if SY=='E2':                                                       # 0-134: Melaka dari atas awan, senja
    SM=.0088; g=emp((0,.62,0)); peta(g); laut((.065,.25,.38),pudar=(14,40),kabus=(1.0,.76,.58)); langit('qwantani_dusk_2',.40,2.6,(1.0,.74,.55),(.28,.36,.58)); suria((1.02,0,-1.05),6.5,(1,.70,.45))
    for n,l,w in((0,(-3.4,-1.6,2.6),2.6),(1,(4.6,-.6,2.2),2.8),(2,(-4.9,3.6,1.9),3.2),(3,(1.6,-3.2,3.6),2.0),(4,(5.6,4.6,1.8),3.4),(1,(-1.4,-4.6,5.0),2.0)): awan_(n,l,w,(1,.86,.76),(.005,0,0),1.2)
    kamera_([(0,(1.2,-2.6,2.3)),(134,E0[0])],[(0,(.75,.9,.2)),(134,E0[1])],[(0,(27,)),(134,(30,))],[(0,(-.12,)),(134,(0,))],[(0,(3.6,)),(134,(12.8,))],3.2)
if SY=='E3':                                                       # 0-210 (kemudian dibekukan): undur, buku ditutup
    dunia_buku(lambda t:1-ls(t,84,160),lambda t:1-.985*ls(t,66,118)); z=-.62
    for f,x,y,q in((W+'/clips/gtp_ribbon.jpg',-3.2,1.7,.16),(FT('retort_group'),-2.9,-2.1,-.10)): cetak(f,x,y,3.3,q,z+.004,.001)
    cetak(W+'/clips/mhh_pecah2.jpg',-9.4,-2.0,3.3,.22,z); cetak(FT('karn_crowd'),-9.2,2.0,3.3,-.13,z); cetak(FT('mip_train'),9.7,2.4,3.3,-.16,z); cetak(FT('maya_aerial'),-4.4,-6.3,3.3,-.10,z); cetak(FT('geo_boat'),-.7,-6.6,3.3,.07,z); cetak(FT('faix_arch'),3.0,-6.4,3.3,-.06,z); pensel(6.2,-5.6,.5,z); pensel(6.6,-6.1,.66,z,MRD); cawan(9.6,-2.7,z)
    kamera_([(0,E0[0]),(70,(-1.6,-16.6,13.4)),(110,(-1.2,-16.9,13.6)),(176,(3.0,-12.2,13.2)),(210,(3.3,-11.4,12.9))],[(0,E0[1]),(70,(.1,-1.1,-.2)),(110,(.3,-1.1,-.1)),(176,(3.35,-.4,.3)),(210,(3.4,-.35,.3))],[(0,(30,)),(70,(31,)),(210,(35,))],[(0,(0,)),(70,(.015,)),(210,(0,))],[(0,(12.8,)),(70,(20.6,)),(110,(20.8,)),(210,(17.4,))],2.8)
# ---------------- render ----------------
if 'KB' in globals():
    for o in KB.children:
        L0=tuple(o.location); r0=o.rotation_euler.z; j,n_=o['j'],o['n']
        def f(t,L0=L0,r0=r0,j=j,n_=n_): v=clampf((UB(t)*1.5-j/n_)/.5); w=1-v*v*v*(v*(6*v-15)+10); return tuple(q*w for q in L0),(0,0,r0*w),1
        an(o,f)
r.engine='CYCLES'; r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=PCT; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.fps=30; r.use_motion_blur=PCT>40; r.motion_blur_shutter=.45; r.use_persistent_data=True
c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.volume_bounces=0; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; c.seed=1; c.denoising_prefilter=os.environ.get('PF','NONE'); c.denoising_quality=os.environ.get('DQ','HIGH'); r.use_motion_blur=r.use_motion_blur and os.environ.get('MB','1')=='1'
sc.view_settings.view_transform='Standard' if STUDIO else 'AgX'; sc.view_settings.look='None' if STUDIO else 'AgX - Medium High Contrast'; sc.view_settings.exposure=globals().get('EXP',0.)
sc.frame_start=-1; sc.frame_end=1; os.makedirs(OUT,exist_ok=True); import time
j_,lk=(JL.split(':')+['1'])[:2]; a_,b_=map(int,j_.split('-')); LST=range(a_,b_+1,int(lk))
for f in LST:
    p=f'{OUT}/{SY}_{f:04d}.jpg'
    if os.path.exists(p): continue
    t0=time.time()
    for im,fn in VID: im.filepath=fn(f); im.reload()
    for fn in SEL: fn(f)
    for o,fn in ANIM:
        for k in((-1,0,1) if r.use_motion_blur else (0,)):
            lo,ro,s_=fn(f+k); o.location=lo; o.rotation_euler=ro; o.scale=s_ if isinstance(s_,tuple) else (s_,)*3
            if r.use_motion_blur: [o.keyframe_insert(ch,frame=k) for ch in('location','rotation_euler','scale')]
    cp=Vector(laluan_kam(f)) if 'laluan_kam' in globals() else Vector(ANIM[[o for o,_ in ANIM].index(cam)][1](f)[0]); q=Euler_ if 'Euler_' in globals() else None; rt=ANIM[[o for o,_ in ANIM].index(cam)][1](f)[1]
    for o,l,g in KAD: o.location=l+g*f; o.rotation_euler=rt
    sc.frame_set(0); r.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print(SY,f,round(time.time()-t0,1),flush=True)
