"""Peta Melaka sebenar -> bahan three.js: tekstur tanah (Sentinel-2 + jalan OSM), bentuk bukit (DEM), bangunan 3D ikut tapak OSM, pokok.
guna: python tanah.py PETA OUT     x timur, y utara (meter) dari 2.1955 U, 102.2485 T"""
import sys,json,math,pickle,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
P,O=sys.argv[1:3]; cv2.setNumThreads(4); rng=np.random.default_rng(7)
sat=cv2.imread(P+'/dasar.png')[...,:3].astype(np.float32)/255; laut=(np.load(P+'/laut.npy')>0).astype(np.float32); K=pickle.load(open(P+'/kota.pkl','rb')); dem=np.load(P+'/dem.npy')
# ---- warna satelit: cahaya siang, sedikit lebih terang & jelas
def gred(a): l=a.mean(-1,keepdims=True); a=l+(a-l)*1.12; return np.clip(a,0,1)
# muara, sungai & alur Pulau Melaka: piksel air dalam satelit + garis alur dijejak atas satelit yang sama
_b=cv2.GaussianBlur(sat,(0,0),.6); _B,_G,_R=_b[...,0],_b[...,1],_b[...,2]; _w=((_B-_R>.035)&(_G-_R>.06)&(_G>.19)&(_b.max(-1)<.74)&(_G-_B<.135))|((_B-_R>.012)&(_G-_R>.03)&(_G>.33)&(_b.max(-1)<.74)&(_G-_B<.13)); _w=cv2.morphologyEx((_w|(laut>0)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); _w=cv2.morphologyEx(_w,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); _n,_L,_st,_=cv2.connectedComponentsWithStats(_w); _w=np.isin(_L,np.where(_st[:,4]>60)[0][1:]).astype(np.uint8)
for _p,_l in(([(545,375),(520,395),(490,430),(465,480),(455,510),(440,560),(425,600)],7),([(430,670),(540,700),(640,715),(700,745),(780,775),(850,795),(900,810),(960,860),(1020,885),(1080,870),(1130,840)],6),([(880,750),(930,760),(980,800),(1010,850),(1060,845),(1100,790),(1130,730),(1190,710)],9)): cv2.polylines(_w,[np.array([(u/3+1100,v/3+1500) for u,v in _p]).round().astype(np.int32)],False,1,_l)
_y,_x=np.mgrid[0:laut.shape[0],0:laut.shape[1]]; _k=(_y>1550)&(_y<2000)&(_x>1000)&(_x<1700); laut=np.where((laut>0)|((_w>0)&_k),1.,0.).astype(np.float32)
sat=gred(sat)
# ---- tinggi (buang bonjol bangunan), 20 m -> 60 m
h=cv2.erode(np.clip(dem,0,None),np.ones((5,5))); h=cv2.GaussianBlur(h,(0,0),3); L20=cv2.resize(laut,(1300,1400),interpolation=cv2.INTER_AREA); h=1.5+np.clip(h-2.5,0,None)*(1-cv2.GaussianBlur(L20,(0,0),2)); GN=60; gx=np.arange(-13000,13000+1,GN,np.float32); gy=np.arange(16000,-12000-1,-GN,np.float32); mx,my=np.meshgrid((gx+13000)/20-.5,(16000-gy)/20-.5); Hg=cv2.remap(h.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); 
_tk=[np.asarray(p) for p,t,_ in K['w'] if t.get('name')=='Tasik Ayer Keroh'][0].astype(np.float32); _X,_Y=np.meshgrid(gx,gy); _d=np.array([cv2.pointPolygonTest(_tk.reshape(-1,1,2),(float(a),float(b)),True) if 5300<a<7300 and 8100<b<9800 else -9e3 for a,b in zip(_X.ravel(),_Y.ravel())]).reshape(_X.shape); ARAS=float(np.median(Hg[_d>-30])); _q=np.clip((-_d-95)/130,0,1); Hg=np.where(_d>-225,(ARAS+.9)*(1-_q)+np.maximum(Hg,ARAS+.9)*_q,Hg).astype(np.float32)      # tebing tasik rata
Hg.astype(np.float32).tofile(O+'/tinggi.bin')
def tg(x,y): u=np.clip((np.asarray(x)+13000)/GN,0,len(gx)-1.001); v=np.clip((16000-np.asarray(y))/GN,0,len(gy)-1.001); i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; return (Hg[j,i]*(1-a)+Hg[j,i+1]*a)*(1-b)+(Hg[j+1,i]*(1-a)+Hg[j+1,i+1]*a)*b
WJ=dict(motorway=22,trunk=20,primary=15,secondary=12,tertiary=9.5,unclassified=7,residential=6.5,service=4.5,living_street=6,pedestrian=6,footway=2.2,motorway_link=8,trunk_link=8,primary_link=7,secondary_link=7,tertiary_link=6,path=1.6,steps=2)
def derau(H,W,s): return cv2.resize(rng.standard_normal((int(H/s)+3,int(W/s)+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def lapis(nm,x0,x1,y0,y1,m,mutu=93):
    W,H=int((x1-x0)/m),int((y1-y0)/m); X=np.arange(W,dtype=np.float32)*m+x0+m/2; Y=y1-np.arange(H,dtype=np.float32)*m-m/2; mx,my=np.meshgrid((X+13000)/10-.5,(16000-Y)/10-.5); a=cv2.remap(sat,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); lm=cv2.remap(cv2.GaussianBlur(laut,(0,0),.8),mx,my,cv2.INTER_LINEAR)
    S=16; pt=lambda p:np.round(np.stack([(np.asarray(p)[:,0]-x0)/m,(y1-np.asarray(p)[:,1])/m],-1)*S).astype(np.int32); dalam=lambda p:(lambda q:q[:,0].max()>x0 and q[:,0].min()<x1 and q[:,1].max()>y0 and q[:,1].min()<y1)(np.asarray(p))
    a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),12/m))*.35,0,1); hijau=np.clip((a[...,1]-np.maximum(a[...,2],a[...,0]))*14,0,1)
    n=derau(H,W,2.4/m if m<2 else 1)*.35+derau(H,W,6/m if m<5 else 1)*.35+derau(H,W,24/m)*.3; hj=cv2.GaussianBlur(hijau,(0,0),max(1,3/m))[...,None]
    if m<=2:      # dekat bangunan: lantai simen, bukan warna bumbung yang kembang dari piksel 10 m
        k=np.zeros((H,W),np.uint8)
        for p,t,_ in K['b']:
            if dalam(p): cv2.fillPoly(k,[pt(p)],255,cv2.LINE_AA,4)
        k=np.clip(cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3),np.uint8)),(0,0),14/m).astype(np.float32)/255*3.2,0,1)[...,None]*(1-hj); l=cv2.GaussianBlur(a,(0,0),9/m).mean(-1,keepdims=True); a=a*(1-k*.86)+np.array([.50,.535,.55],np.float32)*(.62+.55*np.clip(l,.2,.9))*k*.86
    l=a.mean(-1,keepdims=True); hd=np.clip((l-.56)/.3,0,1); a=a*(1-hd*.8)+np.array([.60,.62,.63],np.float32)*(.86+.28*np.clip((l-.5),0,.4))*hd*.8
    if m<=2: l=a.mean(-1,keepdims=True); a=l*(np.array([.965,1.0,1.03],np.float32))*(1-hj)*.62+a*(1-(1-hj)*.62)
    a*=1+n[...,None]*(.045+.11*hj)
    if m<=2:
        k=np.zeros((H,W),np.uint8)
        for p,t,_ in K['g']:
            if dalam(p) and (t.get('leisure') in('pitch','park','garden') or t.get('landuse') in('grass','recreation_ground')): cv2.fillPoly(k,[pt(p)],255,cv2.LINE_AA,4)
        k=cv2.GaussianBlur(k,(0,0),1)[...,None].astype(np.float32)/255; a=a*(1-k*.55)+np.array([.17,.36,.27],np.float32)*(1+n[...,None]*.12)*k*.55
    J=[(WJ[t['highway']],p,t) for p,t in K['r'] if t.get('highway') in WJ and dalam(p) and WJ[t['highway']]>=(8 if m>8 else 6 if m>3 else 2)]; J.sort(key=lambda q:q[0])
    kk=np.zeros((H,W),np.uint8); jj=np.zeros((H,W),np.uint8); gg=np.zeros((H,W),np.uint8)
    for w,p,t in J:
        q=[pt(p)]; 
        if w>4: cv2.polylines(kk,q,False,255,max(1,round((w+3)/m)),cv2.LINE_AA,4)
        cv2.polylines(jj,q,False,255 if w>4 else 130,max(1,round(w/m)),cv2.LINE_AA,4)
    kk=cv2.GaussianBlur(kk,(0,0),.7)[...,None].astype(np.float32)/255; jj=cv2.GaussianBlur(jj,(0,0),.6)[...,None].astype(np.float32)/255; a=a*(1-kk*.5)+np.array([.50,.53,.54],np.float32)*kk*.5; a=a*(1-jj*.82)+np.array([.36,.36,.355],np.float32)*(1+n[...,None]*.06)*jj*.82
    if m<=1.2:
        for w,p,t in J:
            if w>=9: 
                q=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
                if s[-1]<5: continue
                for d in np.arange(0,s[-1],9): e=np.stack([np.interp([d,min(d+4.5,s[-1])],s,q[:,k]) for k in(0,1)],-1); cv2.polylines(gg,[pt(e)],False,190,1,cv2.LINE_AA,4)
        g=gg[...,None].astype(np.float32)/255; a=a*(1-g*.7)+.86*g*.7
    for p,t,inn in K['w']:
        if dalam(p) and len(p)>3: cv2.fillPoly(lm:=np.ascontiguousarray(lm),[pt(p)],1.,cv2.LINE_AA,4)
    if m<5: cv2.circle(lm,tuple(int(v) for v in ((52-x0)/m,(y1+1872)/m)),int(62/m),1.,-1,cv2.LINE_AA)
    lm=cv2.GaussianBlur(lm,(0,0),max(.8,3/m)); a=np.clip(a,0,1); cv2.imwrite(f'{O}/{nm}.jpg',(a*255).astype(np.uint8),[1,mutu]); cv2.imwrite(f'{O}/{nm}_a.png',(np.clip(lm,0,1)*255).astype(np.uint8)); return nm,(W,H),[x0,x1,y0,y1]
TP=[('t0',-13000,13000,-12000,16000,10),('t1',-4000,8240,-4000,12384,4),('t2',-1600,1676.8,-2400,1286.4,.8),('t3',3300,5553.6,7500,9548,1.1)]
R=[lapis(*q) for q in TP]; print(R); json.dump({n:b for n,_,b in R}|{'g':[len(gx),len(gy),GN],'aras':ARAS},open(O+'/tanah.json','w'))
# ---- bangunan
satS=cv2.GaussianBlur(sat,(0,0),.6); V=[];N=[];C=[];U=[];I=[]; nb=0; nv=0
BESAR={'retail':11,'commercial':13,'hotel':38,'apartments':36,'house':6.2,'detached':6.6,'semidetached_house':7,'terrace':7.4,'school':11,'industrial':9,'roof':4.5,'office':34,'university':16,'residential':14}
DIN=np.array([[.90,.88,.82],[.93,.92,.90],[.86,.82,.74],[.88,.85,.78],[.80,.78,.75],[.92,.86,.76],[.84,.86,.86]],np.float32)
def tri(v,n,c,u):
    global nv; k=len(v); V.append(v); N.append(np.broadcast_to(n,(k,3))); C.append(np.broadcast_to(c,(k,3))); U.append(u); I.append(np.arange(nv,nv+k)); nv+=k
import mapbox_earcut as ec
langkau=[(-139,-503,26),(-170,-498,26),(217,-304,48),(192,-403,14),(62,-1850,60),(4305,8617,62),(5883,8855,6)]; ada=[]
for p,t,inn in K['b']:
    p=np.asarray(p[:-1] if p[0]==p[-1] else p,np.float64)
    if len(p)<3: continue
    c=p.mean(0); dk=(-1700<c[0]<2300 and -2500<c[1]<1900) or (2900<c[0]<6200 and 7000<c[1]<10000) or (-1500<c[0]<6000 and -500<c[1]<10000)
    if not dk or any(math.hypot(c[0]-a,c[1]-b)<r for a,b,r in langkau): continue
    A=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); 
    if abs(A)<14: continue
    if A<0: p=p[::-1]
    A=abs(A); r=np.random.default_rng(int(abs(c[0]*31+c[1]*17))%99991); j=t.get('building','yes')
    try: lv=float(str(t.get('building:levels','')).split(';')[0])
    except: lv=0
    try: tt=float(str(t.get('height','')).replace('m',''))
    except: tt=0
    hh=tt or (lv*3.4+1.2 if lv else BESAR.get(j,(6.5 if A<260 else 9.5 if A<1500 else 12))*r.uniform(.85,1.2)); zb=float(tg(c[0],c[1])); _r=cv2.minAreaRect(p.astype(np.float32))[1]; hh=26. if t.get('name')=='Elements Mall' else hh; hh=4. if max(_r)>170 and min(_r)<.2*max(_r) and not tt else hh; 
    px,py=int((c[0]+13000)/10),int((16000-c[1])/10); k=satS[py,px][::-1]; g=k.mean(); sat_=k.max()-k.min(); merah=k[0]>k[1]*1.12 and k[0]>k[2]*1.15
    rc=np.clip(g+(k-g)*1.5,0,1)*1.35 if not merah else (lambda u:np.array([.60,.39,.30])*(1-u)+np.array([.40,.335,.30])*u)(r.random()**1.4)*r.uniform(.82,1.08)
    if k[1]>k[0]*1.05: rc=np.array([.62,.60,.58])*r.uniform(.75,1.2) if r.random()<.55 else (lambda u:np.array([.58,.40,.32])*(1-u)+np.array([.38,.33,.30])*u)(r.random())*r.uniform(.82,1.08)
    rc=np.clip(rc,.10,.76)**2.2; wc=DIN[r.integers(len(DIN))]*r.uniform(.9,1.03); wc=wc**2.2*r.uniform(.62,.92); 
    if 'Stadthuys' in str(t.get('name')) or 'Christ' in str(t.get('name')): wc=np.array([.42,.075,.055]); rc=np.array([.26,.10,.06])
    y0,y1=zb-3,zb+hh; Q=np.roll(p,-1,0); d=Q-p; ln=np.hypot(d[:,0],d[:,1])+1e-6; s0=0; id_=r.random()
    for a,b,l,dd in zip(p,Q,ln,d):
        n=[dd[1]/l,0,dd[0]/l]; v=np.array([[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y0,-a[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]]); u=np.array([[s0,-3,hh,id_],[s0+l,-3,hh,id_],[s0+l,hh,hh,id_],[s0,-3,hh,id_],[s0+l,hh,hh,id_],[s0,hh,hh,id_]]); tri(v,n,wc,u); s0+=l
    (cx,cy),(w,l),an=cv2.minAreaRect(p.astype(np.float32)); isi=A/max(w*l,1)
    if isi>.80 and min(w,l)<26 and hh<17 and j!='roof':       # bumbung limas/perabung
        if w>l: w,l,an=l,w,an+90
        a=math.radians(an); ex=np.array([math.cos(a),math.sin(a)]); ey=np.array([-ex[1],ex[0]]); o=.45; hw,hl=w/2+o,l/2+o; rh=hw*.62; lim=hw*.9 if r.random()<.5 else 0; cc=np.array([cx,cy]); q=[cc-ex*hw-ey*hl,cc+ex*hw-ey*hl,cc+ex*hw+ey*hl,cc-ex*hw+ey*hl]; e=[cc-ey*(hl-lim),cc+ey*(hl-lim)]; f=lambda v,z:np.array([v[0],z,-v[1]]); B=[f(v,y1-.2) for v in q]; T=[f(v,y1+rh) for v in e]
        for F in ([B[1],B[2],T[1],B[1],T[1],T[0]],[B[3],B[0],T[0],B[3],T[0],T[1]],[B[0],B[1],T[0]],[B[2],B[3],T[1]]):
            F=np.array(F); n=np.cross(F[1]-F[0],F[2]-F[0]); n/=np.linalg.norm(n)+1e-9; sl=np.linalg.norm(F[2]-F[0]); gb=len(F)==3 and lim==0; tri(F,n,wc if gb else rc,np.stack([F@np.r_[ey[0],0,-ey[1]] if len(F)==6 else F@np.r_[ex[0],0,-ex[1]],F[:,1]*1.9,np.full(len(F),-1. if not gb else -3.),np.full(len(F),id_)],-1))
    else:
        ix=ec.triangulate_float64(p,np.array([len(p)],np.uint32)); v=p[ix]; F=np.stack([v[:,0],np.full(len(v),y1),-v[:,1]],-1); 
        if len(F): 
            if np.cross(F[1]-F[0],F[2]-F[0])[1]<0: F=F[::-1]
            tri(F,[0,1,0],rc if merah else rc*.6+np.array([.30,.30,.29])*.4,np.stack([F[:,0],F[:,2],np.full(len(F),-2.),np.full(len(F),id_)],-1))
    nb+=1
V=np.concatenate(V).astype(np.float32); print('bangunan',nb,'segi tiga',len(V)//3); np.concatenate([V,np.concatenate(N),np.concatenate(C),np.concatenate(U)],1).astype(np.float32).tofile(O+'/bangunan.bin')
# ---- pokok: hanya di tempat satelit hijau, bukan atas jalan/bangunan/air
def pokok(nm,n,tk=None,hd=.012,bs=1.):
    b=[q for q in TP if q[0]==nm][0]; x0,x1,y0,y1,m=b[1:]; ax0,ay1=x0,y1; W,H=int((x1-x0)/m),int((y1-y0)/m); k=np.zeros((H,W),np.uint8); pt=lambda p:np.round(np.stack([(np.asarray(p)[:,0]-x0)/m,(y1-np.asarray(p)[:,1])/m],-1)).astype(np.int32)
    for p,t,_ in K['b']: cv2.fillPoly(k,[pt(p)],1)
    k=cv2.dilate(k,np.ones((5,5),np.uint8))
    for p,t in K['r']:
        if t.get('highway') in WJ: cv2.polylines(k,[pt(p)],False,1,max(1,round((WJ[t['highway']]+4)/m)))
    for p,t,_ in K['g']:
        if t.get('leisure')=='pitch' : cv2.fillPoly(k,[pt(p)],1)
    k|=(cv2.imread(f'{O}/{nm}_a.png',0)>25).astype(np.uint8); X=rng.uniform(*(tk[:2] if tk else (x0,x1)),n*7); Y=rng.uniform(*(tk[2:] if tk else (y0,y1)),n*7); i=((X-x0)/m).astype(int).clip(0,W-1); j=((y1-Y)/m).astype(int).clip(0,H-1); c=satS[((16000-Y)/10).astype(int),((X+13000)/10).astype(int)]; hj=c[:,1]-.5*(c[:,0]+c[:,2]); l=c.mean(1); w=np.clip((hj-hd)*22,.03,1)*np.clip((.52-l)*4,.05,1); ok=(k[j,i]==0)&(rng.random(len(X))<w); X,Y,c=X[ok][:n],Y[ok][:n],c[ok][:n]; s=(2.4+4.2*rng.random(len(X))**1.6)*bs; print(nm,'pokok',len(X)); return np.stack([X,tg(X,Y),-Y,s,rng.uniform(0,6.28,len(X)),rng.random(len(X))],1)
np.concatenate([pokok('t2',46000),pokok('t3',7000),pokok('t1',17000,(5480,6500,8450,9500),-.02,1.25)]).astype(np.float32).tofile(O+'/pokok.bin')
for n,a,b in [('taming',-155,-500),('istana',217,-304),('mitc',4305,8617),('masjid',62,-1850),('famosa',192,-403)]: print(n,round(float(tg(a,b)),1))
