"""Peta 3D Melaka -> awan -> bangunan MCORP bercantum -> projek; penutup: undur keluar, rupa-rupanya maket di atas meja.
BAHAN=<folder> python3 peta.py ADEGAN OUT.jpg [pct] [spp] [t 0..1]"""
import sys,os
_a=sys.argv[1:]; ADG=_a[0]; KE=_a[1]; PCT=int(_a[2]) if len(_a)>2 else 100; SPP=int(_a[3]) if len(_a)>3 else 48; T=float(_a[4]) if len(_a)>4 else .5
_h=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','himpun','/tmp','0']; __file__=_h+'/sinema.py'
exec(compile(open(__file__).read().split("\nKUMP=[")[0],'sinema','exec'))
sys.path.insert(0,_h); import maket as mk; BHN=mk.bahan; STUDIO=False
PD=json.load(open(_h+'/../data/melaka.json')); KJ=W+'/peta/'; PX,PY=PD['mcorp']; R=random.Random(7)
for o in list(bpy.data.objects):
    if o.type in('LIGHT','MESH','CURVE','FONT'): bpy.data.objects.remove(o)
def kad(name,rgb,rough=.85,butir=.12,sk=60):                        # kad/kertas: tak licin sempurna, ada butiran
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.25; L=m.node_tree.links
    tc=node(m,'ShaderNodeTexCoord'); n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sk; n.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],n.inputs['Vector']); b=node(m,'ShaderNodeBump'); b.inputs['Strength'].default_value=butir; b.inputs['Distance'].default_value=.02; L.new(n.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    n2=node(m,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=sk/40; n2.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],n2.inputs['Vector']); mr=node(m,'ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.90; mr.inputs[4].default_value=1.05; L.new(n2.outputs[0],mr.inputs[0]); x=node(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; x.inputs[6].default_value=(*rgb,1); L.new(mr.outputs[0],x.inputs[7]); L.new(x.outputs[2],p.inputs['Base Color']); return m
def rata(polis,z0,z1,m,par=None,bev=.004):                         # kepingan dipotong ikut bentuk sebenar
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=(z1-z0)/2-bev; c.bevel_depth=bev; c.bevel_resolution=1; c.offset=-bev
    for P in polis:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for q,(x,y) in zip(s.points,P): q.co=(x,y,0,1)
    c.materials.append(m); o=link(bpy.data.objects.new('r',c)); o.location.z=(z0+z1)/2; o.parent=par; return o
def huruf(s,size,m,loc,par=None,al='CENTER',ex=.012,sp=1.,rz=0):
    o=tulis(s,size,m,loc,(0,0,rz),al,par,ex); o.data.space_character=sp; return o
H=.05; DS=.13                                                     # tebal lapisan kad / tebal tapak
SM=.0075
def potong(P,kanan):                                               # belah poligon pada tulang buku (x=0)
    o=[]; k=(lambda x:x>=0) if kanan else (lambda x:x<=0)
    for i in range(len(P)):
        a,b=P[i-1],P[i]
        if k(a[0])!=k(b[0]): u=a[0]/(a[0]-b[0]); o.append([0,a[1]+(b[1]-a[1])*u])
        if k(b[0]): o.append(b)
    return o
def peta(par=None,menara=True,sisi=None):
    e=par or emp((0,0,0)); W1=[kad('k%d'%i,c) for i,c in enumerate(((.74,.69,.58),(.66,.66,.50),(.55,.60,.41),(.46,.54,.34),(.38,.48,.29),(.31,.42,.25),(.25,.36,.21),(.20,.30,.18),(.16,.25,.15),(.13,.21,.13)))]
    pt=(lambda Q:Q) if sisi is None else (lambda Q:[r_ for r_ in (potong(q,sisi) for q in Q) if len(r_)>2])
    for k,P in PD['daerah'].items():
        if pt(P): rata(pt(P),0,DS,W1[0],e,.006)
    z=DS
    for i,P in enumerate(PD['lapis']):
        if pt(P): rata(pt(P),z,z+H*.8,W1[i+1],e,.003)
        z+=H*.8
    if menara and sisi is not False: b=bangun(1,par=e); b.scale=(SM,)*3; b.location=(PX-.1,PY-.12,DS); b.rotation_euler=(0,0,.25)
    return e
BK=[]
def buku(u=1.,naik=1.,lbr=6.75,tg=8.6,teks=1.):                     # buku pop-up; u=0 tertutup, 1 terbuka; tulang pada x=0, muka surat pada z=0
    th=math.pi*(1-u); KV=mat('kulit',(.012,.022,.115),0,.42,coat=.15); AIR=kad('air',(.065,.25,.38),.6,.12,30); TP=kad('tp',(.80,.77,.69),.8,.1,40); T_=.46
    n=TP.node_tree; w=n.nodes.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=9; w.inputs['Distortion'].default_value=1.2; tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],w.inputs['Vector']); b=[q for q in n.nodes if q.type=='BUMP'][0]; b.inputs['Strength'].default_value=.6; n.links.new(w.outputs[0],b.inputs['Height'])
    L=emp((0,0,0),(0,th,0)); Rr=emp((0,0,0))
    for e,s_ in((L,-1),(Rr,1)):
        pr=[(0,-.20)]+[(x,-.20*(1-tamb(min(1,x/.55)))) for x in(.08,.16,.25,.35,.45,.55)]+[(lbr-.03,0),(lbr,-.02),(lbr-.02,-T_),(0,-T_)]; V=[(s_*x,y,z) for y in(-tg/2,tg/2) for x,z in pr]; k=len(pr); F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]
        me=bpy.data.meshes.new('bk'); me.from_pydata(V,[],F); me.materials.append(TP); me.materials.append(AIR); me.validate()
        for q in me.polygons: q.material_index=1 if q.index<7 else 0; q.use_smooth=q.index<6
        o=link(bpy.data.objects.new('bk',me)); o.parent=e; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        c=box('kl',(lbr+.2,tg+.36,.1),(s_*(lbr+.2)/2,0,-T_-.055),KV); c.parent=e; bv=c.modifiers.new('b','BEVEL'); bv.width=.03; bv.segments=3
    p1=Vector((0,0,-T_-.055)); p2=Vector((math.sin(th)*(-T_-.055),0,math.cos(th)*(-T_-.055))); bi=p1+p2; bi=bi.normalized() if bi.length>.02 else Vector((-1,0,0)); d=(p2-p1).length
    if d>.02:
        pt=[p1.lerp(p2,i/16)+bi*(.16*d*math.sin(math.pi*i/16)) for i in range(17)]; V=[(p.x,y,p.z) for y in(-tg/2-.18,tg/2+.18) for p in pt]; me=bpy.data.meshes.new('tl'); me.from_pydata(V,[],[(i,i+1,18+i,17+i) for i in range(16)]); me.materials.append(KV); o=link(bpy.data.objects.new('tl',me)); o.modifiers.new('s','SOLIDIFY').thickness=.09; [setattr(q,'use_smooth',True) for q in me.polygons]
    if naik>0:
        for e,sd in((L,False),(Rr,True)): g=emp((0,.62,.0)); BK.append(g); g.parent=e; g.scale=(1,1,max(.02,naik)); peta(g,sisi=sd)
        huruf('MELAKA',.40,WTH,(-4.95,3.35,.004),par=L,sp=1.4,ex=.004)
    if teks>0:
        for q,(s_,sz,y) in enumerate((('MELEBIHI',.50,-3.3),('RM1 BILION',1.22,-3.4))):
            g=emp((0,y,.0),(0,0,0)); g.scale=(1,1,1); o=tulis(s_,sz,WTH,(0,0,1.02 if q==0 else 0),(math.pi/2*teks,0,0),'CENTER',g,.05 if q==0 else .11); o.data.space_character=1.25 if q==0 else 1.04
    # kulit depan: logo rasmi + tajuk
    k=emp((-(lbr+.2)/2,0,-T_-.106),(0,math.pi,0)); k.parent=L; g=emp((.17,-.20,.028),(-math.pi/2,0,0),.50); g.parent=k; g.scale=(.47,.07,.47); PL=box('pl',(5.7,4.9,.02),(0,.72,.0),kad('plt',(.84,.83,.80),.75,.06,20)); PL.parent=k
    bilah(g,.05); lengkap(g); huruf('PENCAPAIAN UTAMA',.42,WTH,(0,-2.72,.0),par=k,sp=1.12,ex=.015); huruf('2026',.42,WTH,(0,-3.35,.0),par=k,sp=1.5,ex=.015)
    return L,Rr
def laut(rgb=(.075,.27,.40),pudar=(16,46),kabus=(.80,.87,.95)):
    bpy.ops.mesh.primitive_plane_add(size=400); o=bpy.context.object; m=kad('laut',rgb,.55,.25,14); L=m.node_tree.links; p=m.node_tree.nodes['Principled BSDF']; c=node(m,'ShaderNodeCameraData'); r=node(m,'ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value,r.inputs[2].default_value=pudar; L.new(c.outputs['View Distance'],r.inputs[0]); em=node(m,'ShaderNodeEmission'); em.inputs[0].default_value=(*kabus,1); x=node(m,'ShaderNodeMixShader'); L.new(r.outputs[0],x.inputs[0]); L.new(p.outputs[0],x.inputs[1]); L.new(em.outputs[0],x.inputs[2]); L.new(x.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]); o.data.materials.append(m); return o
# ---- bangunan MCORP dipecah jadi kepingan; u=0 terapung jauh, u=1 bercantum
def keping():
    keep={}; box_=mk._kotak
    def pal():
        V,F,k0=box_(); G={}
        def k(x0,x1,y0,y1,z0,z1):
            if (x0,y0,z0)==(2.2,2.2,0):                             # teras: potong ikut tingkat
                k('p',0,0,0,0,0) if False else None
                for n in range(-1,9):
                    a=0 if n<0 else 11+n*4.2; b=11 if n<0 else 11+(n+1)*4.2; add(('podium',) if n<0 else ('teras',n),(x0,x1,y0,y1,a,b))
                return
            if z0>=48.7: g=('bumbung',)
            elif x1<=16.8 and y0>=-24.8 and y1<=.01 and x0>=-9.8 and z1<=10.5 and y0<-.4: g=('anjung',)
            elif x0<=-16.9 or (x0<-16.9): g=('dewan',)
            elif x0>=24 or (x0>=23.9 and z1<6): g=('kanan',)
            elif z0>=10.99: g=('depan' if y1<=2.21 and x1>2.21 or y0<2 and y1<=2.21 and (x1-x0)>2.3 else 'kiri',int((z0-11)/4.2+.02))
            else: g=('podium',)
            if g[0]=='kiri': y0=max(y0,2.2); x1=min(x1,2.2)
            if y1>y0: add(g,(x0,x1,y0,y1,z0,z1))
        def add(g,b): keep.setdefault(g,[]).append(b)
        return V,F,k
    mk._kotak=pal; mk.bahan=lambda *a,**k:MAKM
    o=mk.bina(); bpy.data.objects.remove(o); mk._kotak=box_; return keep
MAKM=kad('maket',(.80,.80,.785),.7,.05,3); KP=None
def bangun(u=1,par=None,mat_=None):
    global KP; KP=KP or keping(); e=emp((0,0,0)); e.parent=par; n=len(KP); O={}
    susun=[('podium',)]+[(a,i) for i in range(9) for a in('teras','depan','kiri')]+[('bumbung',),('anjung',),('kanan',),('dewan',)]
    for j,g in enumerate(susun):
        V,F=[],[]
        for bi,(x0,x1,y0,y1,z0,z1) in enumerate(KP.get(g,[])):
            c_=.004+.007*((bi*3+j)%8); x0+=c_; x1-=c_; y0+=c_; y1-=c_; z1-=c_
            q=len(V); V+=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; F+=[tuple(q+i for i in f) for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        if not V: continue
        me=bpy.data.meshes.new('m'); me.from_pydata(V,[],F); me.materials.append(mat_ or (BMAT if STUDIO else MAKM)); o=link(bpy.data.objects.new('m',me)); o.parent=e; O[g]=o; o['j']=j; o['n']=len(susun)
        v=clampf((u*1.5-j/len(susun))/.5); w=1-v*v*v*(v*(6*v-15)+10); i=g[1] if len(g)>1 else 0
        o.location={'podium':(0,0,-14),'teras':(0,0,16+i*2.2),'depan':(3,-30-i*1.5,6+i*1.6),'kiri':(-30-i*1.5,-2,5+i*1.6),'bumbung':(0,0,44),'anjung':(-6,-34,3),'kanan':(40,-6,3),'dewan':(-44,-6,3)}[g[0]]; o.location*=w; o.rotation_euler=(0,0,.22*w*(-1)**(j%2))
    return e
def awan(loc,sz,seed=0,d=5.,cer=.33,warna=(1,1,1)):                # awan isipadu sebenar
    bpy.ops.mesh.primitive_cube_add(size=2,location=loc); o=bpy.context.object; o.scale=sz; m=bpy.data.materials.new('aw'); m.use_nodes=True; t=m.node_tree; L=t.links; t.nodes.remove(t.nodes['Principled BSDF'])
    tc=node(m,'ShaderNodeTexCoord'); sx=node(m,'ShaderNodeVectorMath',operation='LENGTH'); L.new(tc.outputs['Object'],sx.inputs[0]); s=max(sz)
    mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=tuple(q/s for q in sz); mp.inputs['Location'].default_value=(seed*3.7,seed*1.9,seed*5.1); L.new(tc.outputs['Object'],mp.inputs[0])
    n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.56; n.inputs['Distortion'].default_value=.25; L.new(mp.outputs[0],n.inputs['Vector'])
    def mt(op,a,b): q=node(m,'ShaderNodeMath',operation=op); [L.new(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))]; return q.outputs[0]
    f=mt('SUBTRACT',1.,sx.outputs['Value']); g=mt('ADD',mt('MULTIPLY',f,.95),mt('MULTIPLY',mt('SUBTRACT',n.outputs[0],.5),2.3)); r=node(m,'ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=cer; r.inputs[2].default_value=cer+.3; r.inputs[3].default_value=0; r.inputs[4].default_value=d; L.new(g,r.inputs[0]); q=mt('MULTIPLY',r.outputs[0],mt('GREATER_THAN',f,.0))
    v=node(m,'ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*[.985*c for c in warna],1); v.inputs['Anisotropy'].default_value=.3; L.new(q,v.inputs['Density']); v.inputs['Emission Color'].default_value=(.80*warna[0],.87*warna[1],1*warna[2],1); L.new(mt('MULTIPLY',q,ISI),v.inputs['Emission Strength']); L.new(v.outputs[0],t.nodes['Material Output'].inputs['Volume']); m.cycles.volume_step_rate=1.0 if hasattr(m,'cycles') else 1; o.data.materials.append(m); return o
ISI=.035
def langit(h='kloofendal_48d_partly_cloudy_puresky',st=.9,rz=0.,kaki=(.80,.87,.95),atas=(.20,.42,.75)):  # cahaya HDR sebenar; kamera nampak langit bersih yang sambung dengan kabus
    world(h,st,rz); n=sc.world.node_tree; L=n.links; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sx=n.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); cr=n.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*kaki,1); cr.color_ramp.elements[1].color=(*atas,1); cr.color_ramp.elements[1].position=.55; L.new(sx.outputs['Z'],cr.inputs[0]); b=n.nodes.new('ShaderNodeBackground'); L.new(cr.outputs[0],b.inputs[0]); lp=n.nodes.new('ShaderNodeLightPath'); m=n.nodes.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],m.inputs[0]); L.new(bg.outputs[0],m.inputs[1]); L.new(b.outputs[0],m.inputs[2]); L.new(m.outputs[0],n.nodes['World Output'].inputs[0])
def suria(rot,e,rgb=(1,.93,.83),ang=.03): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=rgb; l.angle=ang; o=link(bpy.data.objects.new('s',l)); o.rotation_euler=rot; return o
def kam(p,t,lens,roll=0,f=None,foc=None):
    e=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.location=p; e.rotate_axis('Z',roll); cam.rotation_euler=e; cd.lens=lens; cd.clip_end=2000
    if f: cd.dof.use_dof=True; cd.dof.aperture_fstop=f; cd.dof.focus_distance=foc or (Vector(t)-Vector(p)).length
VOL=False
def rakam(i,loc,rz,sk,besar,kecil=None,off=20):                     # bingkai projek + nombor besar
    e=emp(loc,(0,0,rz),sk); bingkai(i,e,off=off,label=False); tulis(besar,.98,MRD,(-3.75,-.1,-2.95),par=e,ex=.07); tulis(kecil or NAMA[i],.36,MNV,(-3.75,-.1,-3.5),par=e,ex=.02); return e
def cetak(f,x,y,w,rz,z=0,lk=.02,rasio=1.5):                        # gambar bercetak atas kertas foto, tepi putih, melentik sikit
    N_=14; h=w/rasio; V=[];F=[]; U=[]
    for j in range(N_+1):
        for i in range(N_+1): u,v=i/N_,j/N_; V.append(((u-.5)*w,(v-.5)*h,lk*w*((2*u-1)**2*(.5+v)+.3*(2*v-1)**2)+.006)); U.append((u,v))
    for j in range(N_):
        for i in range(N_): a=j*(N_+1)+i; F.append((a,a+1,a+N_+2,a+N_+1))
    im=bpy.data.images.load(f); m=bpy.data.materials.new('ck'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.32; t=node(m,'ShaderNodeTexImage'); t.image=im; m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']); me=bpy.data.meshes.new('ck'); me.from_pydata(V,[],F); l=me.uv_layers.new().data; b=.05; ra=(im.size[0]/im.size[1])/rasio
    pt=kad('ptp',(.86,.86,.84),.4,.02); me.materials.append(m); me.materials.append(pt)
    for q in me.polygons:
        q.use_smooth=True; us=[U[me.loops[k].vertex_index] for k in q.loop_indices]; q.material_index=1 if (min(u for u,_ in us)<.01 or max(u for u,_ in us)>.99 or min(v for _,v in us)<.01 or max(v for _,v in us)>.99) else 0
        for k in q.loop_indices:
            u,v=U[me.loops[k].vertex_index]; u=(u-1/N_)/(1-2/N_); v=(v-1/N_)/(1-2/N_); l[k].uv=((.5+(u-.5)/max(1,ra)),(.5+(v-.5)*min(1,ra)))
    o=link(bpy.data.objects.new('ck',me)); o.location=(x,y,z); o.rotation_euler=(0,0,rz); o.modifiers.new('s','SOLIDIFY').thickness=.008; return o
def meja(z=0):                                                     # meja oak sebenar (imbasan tekstur)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,z)); o=bpy.context.object; o.scale=(60,34,1); m=bpy.data.materials.new('mj'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; L=m.node_tree.links; tc=node(m,'ShaderNodeTexCoord'); mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(34/14,60/14,1); mp.inputs['Rotation'].default_value=(0,0,math.pi/2); L.new(tc.outputs['UV'],mp.inputs[0])
    def im(k,cs): t=node(m,'ShaderNodeTexImage'); t.image=bpy.data.images.load(KJ+f'oak_veneer_01_{k}.jpg'); t.image.colorspace_settings.name=cs; L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    x=node(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; L.new(im('diff','sRGB'),x.inputs[6]); x.inputs[7].default_value=(.80,.68,.56,1); L.new(x.outputs[2],p.inputs['Base Color']); q=node(m,'ShaderNodeMath',operation='MULTIPLY'); q.inputs[1].default_value=.75; L.new(im('rough','Non-Color'),q.inputs[0]); L.new(q.outputs[0],p.inputs['Roughness']); nm=node(m,'ShaderNodeNormalMap'); nm.inputs[0].default_value=.6; L.new(im('nor_gl','Non-Color'),nm.inputs[1]); L.new(nm.outputs[0],p.inputs['Normal']); o.data.materials.append(m)
def silinder(r,h,loc,rot,m,n=48,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot); o=bpy.context.object; o.data.materials.append(m); n>8 and bpy.ops.object.shade_auto_smooth(); return o
def pensel(x,y,rz,z=0,m=None):
    e=emp((x,y,z+.05),(0,0,rz)); L_=2.1; ry=(0,math.pi/2,0)
    for o in (silinder(.047,L_,(0,0,0),ry,m or MNV,6),silinder(.047,.22,(L_/2+.11,0,0),ry,kad('kyu',(.62,.42,.24),.7),24,.012),silinder(.012,.05,(L_/2+.235,0,0),ry,BLK,12,.001),silinder(.05,.13,(-L_/2-.06,0,0),ry,MET,24),silinder(.045,.12,(-L_/2-.18,0,0),ry,kad('pdm',(.72,.32,.32),.8),24)): o.parent=e
def cawan(x,y,z=0):
    m=mat('srm',(.80,.79,.76),0,.18,coat=.4); c=bpy.data.curves.new('cw','CURVE')
    pr=[(0,.05),(.40,.05),(.44,0),(.47,.06),(.50,1.12),(.485,1.15),(.465,1.12),(.44,.12),(0,.11)]; V=[];F=[]; N_=64
    for r_,h_ in pr: V+=[(r_*math.cos(a*2*math.pi/N_),r_*math.sin(a*2*math.pi/N_),h_) for a in range(N_)]
    for j in range(len(pr)-1): F+=[(j*N_+i,j*N_+(i+1)%N_,(j+1)*N_+(i+1)%N_,(j+1)*N_+i) for i in range(N_)]
    me=bpy.data.meshes.new('cw'); me.from_pydata(V,[],F); me.materials.append(m); o=link(bpy.data.objects.new('cw',me)); o.location=(x,y,z); o.modifiers.new('s','SUBSURF').render_levels=1; [setattr(q,'use_smooth',True) for q in me.polygons]
    tiub([(x-.48,y,z+.9),(x-.75,y,z+.95),(x-.88,y,z+.62),(x-.75,y,z+.28),(x-.47,y,z+.25)],.055,m,1); silinder(.462,.01,(x,y,z+.93),(0,0,0),mat('kopi',(.035,.012,.004),0,.06))
def tapak(rgb=(.62,.68,.74)):                                                       # tapak MITC sebagai maket: plat kad + jalan + pokok
    G=kad('tpk',rgb,.9,.1,2); bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,-.6)); bpy.context.object.data.materials.append(G)
WTH2=kad('w2',(.8,.8,.78))
def putih(j0=60,j1=230,kb=.45):                                    # studio putih yang dipersetujui
    global STUDIO,BMAT; STUDIO=True; BMAT=BHN(j0,j1,kb); w=sc.world; bpy.data.worlds.remove(w); world('kloofendal_misty_morning_puresky',.62,.38+1.9); studio()
exec(open(_h+'/peta_adegan.py').read())
r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=PCT; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.filepath=os.path.abspath(KE)
c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=3; c.volume_bounces=3 if VOL else 0; c.transparent_max_bounces=8; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
try: c.volume_step_rate=2.; c.volume_max_steps=96
except Exception as x: print(x)
sc.view_settings.view_transform='Standard' if STUDIO else 'AgX'; sc.view_settings.look='None' if STUDIO else 'AgX - Medium High Contrast'; sc.view_settings.exposure=globals().get('EXP',0.)
import time; t=time.time(); bpy.ops.render.render(write_still=True); print(ADG,round(time.time()-t,1))
