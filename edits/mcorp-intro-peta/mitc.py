"""Kawasan MITC Ayer Keroh dari dekat: tanah 0.35 m (warna Sentinel-2 + tapak, jalan, petak letak kereta OSM), kereta, pokok, unit bumbung, Menara MITC di tapaknya.
guna: python mitc.py PETA OUT   (selepas tanah.py)"""
import sys,json,math,pickle,numpy as np,cv2
P,O=sys.argv[1:3]; cv2.setNumThreads(4); rng=np.random.default_rng(11); K=pickle.load(open(P+'/kota.pkl','rb')); sat=cv2.imread(P+'/dasar.png')[...,:3].astype(np.float32)/255
g=json.load(open(O+'/tanah.json')); nx,ny,GN=g['g']; Hg=np.fromfile(O+'/tinggi.bin',np.float32).reshape(ny,nx)
def tg(x,y): u=np.clip((np.asarray(x)+13000)/GN,0,nx-1.001); v=np.clip((16000-np.asarray(y))/GN,0,ny-1.001); i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; return (Hg[j,i]*(1-a)+Hg[j,i+1]*a)*(1-b)+(Hg[j+1,i]*(1-a)+Hg[j+1,i+1]*a)*b
C0=np.array([4305.,8617.]); M=.35; W=4000; x0,y0=3545.,7767.; x1,y1=x0+W*M,y0+W*M; Z=16
pt=lambda p:np.round(np.stack([(np.asarray(p,float)[:,0]-x0)/M,(y1-np.asarray(p,float)[:,1])/M],-1)*Z).astype(np.int32)
dalam=lambda p,t=0:(lambda q:q[:,0].max()>x0-t and q[:,0].min()<x1+t and q[:,1].max()>y0-t and q[:,1].min()<y1+t)(np.asarray(p))
def derau(s): return cv2.resize(rng.standard_normal((int(W*M/s)+3,)*2).astype(np.float32),(W,W),interpolation=cv2.INTER_CUBIC)
kanvas=lambda:np.zeros((W,W),np.uint8); lembut=lambda k,s=.7:cv2.GaussianBlur(k,(0,0),s)[...,None].astype(np.float32)/255
n1,n2,n3,n4=derau(.7),derau(2.2),derau(7),derau(28); mx,my=np.meshgrid(np.arange(W,dtype=np.float32)*M+x0,y1-np.arange(W,dtype=np.float32)*M)
sx=(mx+n3*2.6+n2*1.1+13000)/10-.5; sy=(16000-my+np.roll(n3,99,0)*2.6+np.roll(n2,77,1)*1.1)/10-.5; a=cv2.remap(sat,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=np.clip(a,0,1); L=a.mean(-1)
hj=a[...,1]-np.maximum(a[...,2],a[...,0]); rumput=1/(1+np.exp(-(hj-.006+n2*.006)*420)); merah=1/(1+np.exp(-(a[...,2]-a[...,1]*1.10-.03)*160))*(1-rumput)
lr=cv2.GaussianBlur(L,(0,0),14/M)
simen=np.array([.475,.495,.505],np.float32)*(.80+.55*np.clip(lr,.25,.75))[...,None]*(1+.030*n3+.022*n2+.030*n1)[...,None]
hijau=(np.array([.135,.300,.235],np.float32)*(1+.18*np.clip(n4,-1.5,1.5))[...,None]*.92+a*.40)*(1+.055*n1+.060*n2+.05*n3)[...,None]
tanah=np.array([.33,.44,.56],np.float32)*(1+.07*n2+.05*n1)[...,None]
im=simen*(1-rumput)[...,None]+hijau*rumput[...,None]; im=im*(1-merah*.75)[...,None]+tanah*(merah*.75)[...,None]
# tapak bangunan: kaki lima simen + bayang sentuhan
bn=kanvas()
for p,t,_ in K['b']:
    if dalam(p): cv2.fillPoly(bn,[pt(p)],255,cv2.LINE_AA,4)
kl=lembut(cv2.dilate(bn,np.ones((17,17),np.uint8)),1.); im=im*(1-kl*.8)+np.array([.60,.62,.63],np.float32)*(1+.03*n1+.03*n3)[...,None]*kl*.8
for p,t,_ in K['g']:
    if dalam(p): 
        k=kanvas(); cv2.fillPoly(k,[pt(p)],255,cv2.LINE_AA,4); k=lembut(k,1.); im=im*(1-k)+hijau*1.06*k
# ---- jalan & petak
LB=dict(trunk=10,primary=9.5,secondary=9,tertiary=8.5,unclassified=8,residential=6.5,service=5.2,primary_link=6.5,secondary_link=6,tertiary_link=6,trunk_link=6.5)
def ukur(p): p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return p,s
def di(p,s,d): i=min(max(np.searchsorted(s,d,'right')-1,0),len(p)-2); u=(d-s[i])/max(s[i+1]-s[i],1e-6); q=p[i]+(p[i+1]-p[i])*u; t=(p[i+1]-p[i])/max(s[i+1]-s[i],1e-6); return q,t
J=[]; PK=[]
for p,t in K['r']:
    h=t.get('highway')
    if h not in LB or not dalam(p): continue
    q,s=ukur(p)
    if s[-1]<3: continue
    w=LB[h]; 
    if t.get('lanes')=='2' and h=='unclassified': w=9
    (PK if t.get('service')=='parking_aisle' else J).append((w,q,s,t))
petak=kanvas(); bahu=kanvas(); aspal=kanvas(); putih=kanvas()
for w,q,s,t in PK: cv2.polylines(petak,[pt(q)],False,255,round(17/M),cv2.LINE_AA,4)
for w,q,s,t in J+PK: cv2.polylines(bahu,[pt(q)],False,255,round((w+1.5)/M),cv2.LINE_AA,4); cv2.polylines(aspal,[pt(q)],False,255,round(w/M),cv2.LINE_AA,4)
petak[bn>0]=0; KR=[]; WK=[0,0,0,0,1,1,1,2,2,2,3,3,4,5,6,7]; kjl=cv2.dilate(np.where(True,0,0).astype(np.uint8)+0*bn,np.ones((3,3),np.uint8)); jl=kanvas()
for w,q,s,t in J: cv2.polylines(jl,[pt(q)],False,255,round((w+1)/M),cv2.LINE_AA,4)
halang=cv2.dilate(np.maximum(bn,jl),np.ones((7,7),np.uint8)); ada=kanvas()
def bebas(c,r=4):
    i,j=int((c[0]-x0)/M),int((y1-c[1])/M)
    return 0<=i<W and 0<=j<W and halang[j,i]==0 and ada[max(j-r,0):j+r+1,max(i-r,0):i+r+1].max()==0
for w,q,s,t in PK:
    isi=rng.uniform(.45,.95)
    for d in np.arange(2,s[-1]-1.5,2.55):
        c,u=di(q,s,d); n=np.array([-u[1],u[0]])
        for sg in(-1,1):
            e=np.stack([c+n*sg*3.0-u*1.27,c+n*sg*8.0-u*1.27]); m=c+n*sg*5.5
            if not bebas(m,3): continue
            cv2.polylines(putih,[pt(e)],False,255,1,cv2.LINE_AA,4); 
            if rng.random()<isi: KR.append((*(m+n*rng.normal(0,.18)),math.atan2(u[0]*0+n[0]*sg,n[1]*sg)+(math.pi if rng.random()<.5 else 0)+rng.normal(0,.03),WK[rng.integers(16)]))
            i,j=int((m[0]-x0)/M),int((y1-m[1])/M); cv2.circle(ada,(i,j),2,255,-1)
# kereta di jalan
for w,q,s,t in J:
    h=t['highway']
    if h=='residential' and rng.random()<.5: continue
    jr={'service':90,'residential':60}.get(h,34); d=rng.uniform(3,jr)
    while d<s[-1]-3:
        c,u=di(q,s,d); n=np.array([u[1],-u[0]]); of=(rng.choice([-1,1])*w*.24) if t.get('oneway')=='yes' and w>7 else (0 if t.get('oneway')=='yes' else -w*.22); arah=1 if t.get('oneway')=='yes' or rng.random()<.5 else -1
        c=c+n*of*(1 if arah>0 else -1); i,j=int((c[0]-x0)/M),int((y1-c[1])/M)
        if 0<=i<W and 0<=j<W and ada[max(j-14,0):j+15,max(i-14,0):i+15].max()==0 and bn[j,i]==0: KR.append((*c,math.atan2(u[0]*arah,u[1]*arah),WK[rng.integers(16)])); cv2.circle(ada,(i,j),3,255,-1)
        d+=rng.exponential(jr)+7
for w,q,s,t in J:
    if w<8: continue
    for sg in(-1,1): cv2.polylines(putih,[pt(q+0*q) if False else pt(np.stack([di(q,s,d)[0]+sg*(w/2-.45)*np.array([-di(q,s,d)[1][1],di(q,s,d)[1][0]]) for d in np.linspace(0,s[-1],max(2,int(s[-1]/6)))]))],False,150,1,cv2.LINE_AA,4)
    for d in np.arange(1,s[-1]-3,8): cv2.polylines(putih,[pt(np.stack([di(q,s,d)[0],di(q,s,min(d+3.2,s[-1]))[0]]))],False,235,1,cv2.LINE_AA,4)
kp,kb,ka=lembut(petak,1.2),lembut(bahu),lembut(aspal); tx=(1+.030*n1+.035*n3+.05*np.clip(n4,-1,1))[...,None]
im=im*(1-kp)+np.array([.475,.485,.485],np.float32)*tx*kp; im=im*(1-kb*.85)+np.array([.66,.68,.68],np.float32)*kb*.85; im=im*(1-ka)+np.array([.355,.36,.36],np.float32)*tx*ka
pu=lembut(putih,.55); pu=np.clip(pu*1.5,0,1); im=im*(1-pu*.72)+.90*pu*.72
ao=lembut(bn,1.6/M); im*=1-.42*ao; im=np.clip(im,0,1); cv2.imwrite(O+'/t4.jpg',(im*255).astype(np.uint8),[1,93]); g['t4']=[x0,x1,y0,y1]
KR=np.array(KR); np.stack([KR[:,0],tg(KR[:,0],KR[:,1]),-KR[:,1],KR[:,2],KR[:,3]],1).astype(np.float32).tofile(O+'/kereta.bin'); print('kereta',len(KR))
# ---- pokok: kawasan hijau + tepi jalan & petak
kel=cv2.dilate(np.maximum(np.maximum(bn,aspal),petak),np.ones((9,9),np.uint8)); T=[]
for p,t in K['w'] and [(q[0],q[1]) for q in K['w']]: 
    if dalam(p): cv2.fillPoly(kel,[pt(p)],255,cv2.LINE_AA,4)
def tanam(x,y,s): 
    i,j=int((x-x0)/M),int((y1-y)/M)
    if 0<=i<W and 0<=j<W and kel[j,i]==0: T.append((x,y,s)); return True
for w,q,s,t in J:
    if w<8 and t['highway']!='service': continue
    for sg in(-1,1):
        if rng.random()<.35: continue
        for d in np.arange(4,s[-1]-2,rng.uniform(8,11)):
            c,u=di(q,s,d); c=c+sg*(w/2+rng.uniform(3.2,4.4))*np.array([-u[1],u[0]]); 
            if rng.random()<.8: tanam(*c,rng.uniform(1.9,3.4))
X=rng.uniform(x0,x1,120000); Y=rng.uniform(y0,y1,120000); i=((X-x0)/M).astype(int).clip(0,W-1); j=((y1-Y)/M).astype(int).clip(0,W-1); gl=np.clip((.40-lr[j,i])*7,.02,1)*rumput[j,i]*np.clip((n4[j,i]+n3[j,i]*.5+.35),0,1); ok=rng.random(len(X))<gl*.30
for x,y in zip(X[ok],Y[ok]): tanam(x,y,1.7+3.2*rng.random()**1.7)
T=np.array(T[:15000]); r=rng.random; np.stack([T[:,0],tg(T[:,0],T[:,1]),-T[:,1],T[:,2],r(len(T))*6.28,r(len(T))],1).astype(np.float32).tofile(O+'/pokok4.bin'); print('pokok',len(T))
# ---- bangunan tambahan
import mapbox_earcut as ec
V=[]
def tri(v,n,c,u): v=np.asarray(v,float); k=len(v); V.append(np.concatenate([v,np.broadcast_to(n,(k,3)),np.broadcast_to(c,(k,3)),u],1))
def blok(p,y0,y1,wc,rc,id_,jenis=None,hh=None):
    p=np.asarray(p,float); A=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p[::-1] if A<0 else p; Q=np.roll(p,-1,0); h=y1-y0; s0=0
    for a,b in zip(p,Q):
        d=b-a; l=np.hypot(*d)+1e-6; v=[[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y0,-a[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]]; z=h if jenis is None else jenis; tri(v,[d[1]/l,0,d[0]/l],wc,np.array([[s0,0,z,id_],[s0+l,0,z,id_],[s0+l,h,z,id_],[s0,0,z,id_],[s0+l,h,z,id_],[s0,h,z,id_]])); s0+=l
    ix=ec.triangulate_float64(p,np.array([len(p)],np.uint32)); v=p[ix]; F=np.stack([v[:,0],np.full(len(v),y1),-v[:,1]],-1); F=F[::-1] if np.cross(F[1]-F[0],F[2]-F[0])[1]<0 else F; tri(F,[0,1,0],rc,np.stack([F[:,0],F[:,2],np.full(len(F),-2.),np.full(len(F),id_)],-1))
def petak4(c,e,w,l): f=np.array([-e[1],e[0]]); return np.array([c-e*w/2-f*l/2,c+e*w/2-f*l/2,c+e*w/2+f*l/2,c-e*w/2+f*l/2])
ez=np.array([math.cos(math.radians(13.8)),math.sin(math.radians(13.8))]); fz=np.array([-ez[1],ez[0]]); ne=C0+[-392,-55]; pusat=ne-ez*14-fz*21; zt=float(tg(*pusat)); kel_=np.array([.52,.53,.545])
TM=64; blok(petak4(pusat,ez,28,42),zt-3,zt+TM,kel_,kel_*.70,.31)
# bumbung menara: parapet, pergola, bilik mesin, papan tanda
for o,(w,l) in(((0,20.7),(28,.7)),((0,-20.7),(28,.7)),((13.7,0),(.7,42)),((-13.7,0),(.7,42))): blok(petak4(pusat+ez*o[0]+fz*o[1],ez,w,l),zt+TM,zt+TM+1.2,kel_*1.05,kel_*1.1,.3,-3.)
blok(petak4(pusat-ez*2-fz*4,ez,14,20),zt+TM,zt+TM+4.5,kel_*1.05,kel_*1.0,.3,-3.); blok(petak4(pusat+ez*5+fz*14,ez,11,6),zt+TM,zt+TM+2.6,kel_*1.3,kel_*.7,.3,-3.)
for d in np.arange(-19,20,3.2): blok(petak4(pusat+ez*15.2+fz*d,ez,3.2,.5),zt+TM+2.4,zt+TM+2.9,kel_*1.2,kel_*1.35,.3,-3.)
blok(petak4(pusat+ez*16.8,ez,.6,41),zt+TM+2.3,zt+TM+3.1,kel_*1.2,kel_*1.35,.3,-3.)
an=C0+[-368,-36]      # anjung datang bersama foto
# dewan MITC: dinding putih kosong (rakaman drone), ganti bangunan bertingkap generik
dw=[np.asarray(p[:-1],float) for p,t,_ in K['b'] if t.get('name')=='Pusat Perdagangan Antarabangsa Melaka'][0]; q_=dw.astype(np.float32).reshape(-1,1,2); dw=np.array([q for q in dw if not(-383<q[0]-C0[0]<-356 and q[1]-C0[1]>-46)]); bb=np.fromfile(O+'/bangunan.bin',np.float32).reshape(-1,3,13); ct=bb[:,:,[0,2]].mean(1); dk=np.where(np.abs(ct-[C0[0]-330,-(C0[1]-130)]).max(1)<150)[0]; bu=[i for i in dk if cv2.pointPolygonTest(q_,(float(ct[i,0]),float(-ct[i,1])),True)>-.6]; bb=np.delete(bb,bu,0); bb.tofile(O+'/bangunan.bin'); print('dewan diganti',len(bu)); pu_=np.array([.74,.75,.76]); blok(dw,zt-3,zt+17,pu_,pu_*.80,.5,-3.); blok(petak4(C0+[-318,-128],ez,96,.8),zt+17,zt+17.9,pu_,pu_,.5,-3.)
for d in np.arange(-88,60,11.5): blok(petak4(C0+[-318,-140]+fz*d,ez,92,.5),zt+17,zt+17.5,pu_*.9,pu_*.92,.5,-3.)
BESAR={'retail':11,'commercial':13,'hotel':38,'apartments':36,'house':6.2,'school':11,'industrial':9,'roof':4.5,'office':34,'university':16,'residential':14}; nu=0
for p,t,_ in K['b']:
    p=np.asarray(p[:-1] if p[0]==p[-1] else p,float)
    if len(p)<3 or not dalam(p): continue
    c=p.mean(0); A=abs(.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])); r=np.random.default_rng(int(abs(c[0]*31+c[1]*17))%99991); j=t.get('building','yes')
    if A<700: continue
    try: lv=float(str(t.get('building:levels','')).split(';')[0])
    except: lv=0
    hh=(lv*3.4+1.2 if lv else BESAR.get(j,(9.5 if A<1500 else 12))*r.uniform(.85,1.2)); zb=float(tg(*c)); 
    if t.get('name')=='Elements Mall': hh=26
    if math.hypot(*(c-C0))<62: blok(p,zb-3,zb+hh,np.array([.62,.60,.55]),np.array([.62,.63,.64]),.42)
    if j=='roof': continue
    if 'Pusat Perdagangan' in str(t.get('name')): hh=17; zb=zt
    bx=cv2.minAreaRect(p.astype(np.float32)); an_=math.radians(bx[2]); e=np.array([math.cos(an_),math.sin(an_)]); nn=int(min(26,A/260)); poly=p.astype(np.float32).reshape(-1,1,2); lo,hi=p.min(0),p.max(0)
    for _k in range(nn*4):
        if nn<=0: break
        q=rng.uniform(lo,hi)
        if cv2.pointPolygonTest(poly,(float(q[0]),float(q[1])),True)<3.5: continue
        w,l=rng.uniform(1.6,3.6),rng.uniform(1.6,5.); f=rng.uniform(.30,.62); blok(petak4(q,e,w,l),zb+hh-.1,zb+hh+rng.uniform(.9,2.2),np.array([f,f,f*1.02]),np.array([f,f,f])*1.12,.3,-3.); nn-=1; nu+=1
V=np.concatenate(V).astype(np.float32); V.tofile(O+'/bangunan4.bin'); print('segi tiga',len(V)//3,'unit bumbung',nu); g['menara']=[float(ne[0]),float(tg(*an)),float(-ne[1]),float(pusat[0]),float(-pusat[1])]; print(g['menara']); json.dump(g,open(O+'/tanah.json','w'))
