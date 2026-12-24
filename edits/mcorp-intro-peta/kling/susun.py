"""Susun klip AI (1080p) ikut rentak muzik -> plat 30 fps + jejak.json untuk plat.js. Aliran optik mengisi bingkai antara supaya gerakan halus.
guna: python susun.py WORK intro|ending i/n [bingkai,...]   (i/n = 0/0: tulis jejak.json sahaja)"""
import cv2,numpy as np,sys,os,json
S,film,sh=sys.argv[1:4]; i,n=map(int,sh.split('/')); FPS=30; W,H=1920,1080; O=f'{S}/plat/{film}'; os.makedirs(O,exist_ok=True); B=json.load(open(f'{S}/pl/beat.json')); BI=B['intro']; BE=B['ending']; cv2.setNumThreads(1)
jep=lambda x,a=0.,b=1.:np.minimum(b,np.maximum(a,x)); ram=lambda t,a,b:float(jep((t-a)/(b-a))); hal=lambda x:x*x*x*(x*(x*6-15)+10); lin=lambda a,b,t:a+(b-a)*t
HD=lambda c,k:cv2.imread(f'{S}/sr/h_{c}/{k+1:04d}.jpg') if os.path.exists(f'{S}/sr/h_{c}/{k+1:04d}.jpg') else cv2.resize(cv2.imread(f'{S}/sr/k_{c}/{k+1:04d}.png'),(W,H),interpolation=cv2.INTER_CUBIC)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX,GY=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
def tjm(I): return cv2.Laplacian(cv2.cvtColor(np.clip(I,0,255).astype('u1'),cv2.COLOR_BGR2GRAY),cv2.CV_32F).var()   # ketajaman; bingkai antara disamakan dengan bingkai asal
def ambil(c,s):
    N=len(os.listdir(f'{S}/sr/k_{c}')); s=float(np.clip(s,0,N-1)); k=int(s); u=s-k; a=HD(c,k)
    if u<.04 or k+1>=N: return a.astype('f4')
    if u>.96: return HD(c,k+1).astype('f4')
    b=HD(c,k+1); g=[cv2.cvtColor(cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for v in(a,b)]; F=[cv2.resize(cv2.GaussianBlur(dis.calc(p,q,None),(0,0),2),(W,H))*2 for p,q in((g[0],g[1]),(g[1],g[0]))]
    A=cv2.remap(a,GX-F[0][...,0]*u,GY-F[0][...,1]*u,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(b,GX-F[1][...,0]*(1-u),GY-F[1][...,1]*(1-u),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); R=(A*(1-u)+C.astype('f4')*u).astype('f4')
    X,Y,Z=[tjm(v) for v in(a,b,R)]; T=X*(1-u)+Y*u; D=R-cv2.GaussianBlur(R,(0,0),1.1); k=0.
    for n in range(3): k=min(1.6,k+(np.sqrt(T/max(Z,1))-1)*1.3) if Z<T else k; Z=tjm(R+D*k)
    return np.clip(R+D*k,0,255)
def zum(I,z,kb=0.,c=(.5,.5),pt=0.):
    if z<=1.0005 and kb<.002 and abs(pt)<.02: return I
    out=0; m=1 if kb<.002 else 9
    for j in range(m): q=z*(1+kb*j/max(m-1,1)); M=cv2.getRotationMatrix2D((W*c[0],H*c[1]),pt,q); out=out+cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return out/m
# kunci menara (px 640x360): bingkai, kabin x,y,separuh lebar, kepala x,y,separuh lebar, separuh lebar batang, dongak kamera
KY=345; KT=np.array([[1,317,288,33,329,42,14,9.5,.14],[25,321,280,37,333,38,15,10,.11],[49,325,263,41,335,26,17,11,.09],[73,327,241,47,334,14,20,12.5,.06],[97,330,218,54,333,12,24,14,.02],[121,330,200,63,328,17,27,16,-.02],[145,330,197,74,325,53,31,18,-.06],[169,332,240,88,328,143,36,21,-.10],[185,336,302,106,333,245,44,24,-.22],[193,339,372,116,336,310,51,27,-.32],[201,340,465,128,340,372,60,30,-.42],[212,341,620,142,342,480,68,34,-.52],[240,342,1050,170,342,900,80,40,-.70]])
if os.path.exists(f'{S}/sr/ts_kunci.json'): KT=np.array(json.load(open(f'{S}/sr/ts_kunci.json'))); KT[:,0]+=1; KY=2000
from scipy.interpolate import PchipInterpolator as P; kT=P(KT[:,0]-1,KT[:,1:]); RK=json.load(open(f'{S}/sr/kapal_mentah.json')) if os.path.exists(f'{S}/sr/kapal_mentah.json') else []
WL={}
for q in('kapal','kapal2'):
    if os.path.exists(f'{S}/sr/{q}_mentah.json'): v=np.array(json.load(open(f'{S}/sr/{q}_mentah.json')))[:,1]; g=np.isfinite(v); WL[q]=np.polyfit(np.arange(len(v))[g],v[g],3)
KP={'kapal':[279,279,34,112,120,-.87,.394,-.078],'kapal2':[320,320,24,70,70,-.3,.30,0.]}; LY,LW=330,.46
if os.path.exists(f'{S}/sr/kapal2_kunci.json'): q=json.load(open(f'{S}/sr/kapal2_kunci.json')); KP['kapal2'],LY,LW=q['k'],q['ly'],q['lw']      # x0,x1,naik,jejari0,jejari1,putar,ufuk,condong
E1,E2,E3=BE[7],BE[14],BE[21]
T1,T2,T3=BI[11],BI[24],BI[36]; babak=[{'jenis':'kapal','t0':0.,'t1':T1+.1,'eko':1.75,'lebar':.085},{'jenis':'ts','t0':T1-.1,'t1':T2,'eko':1.55,'lebar':.125},{'jenis':'mitc','t0':T2,'t1':T3+.3,'eko':1.6,'lebar':.09}]
KM=json.load(open(f'{S}/sr/mitc_kunci.json')) if os.path.exists(f'{S}/sr/mitc_kunci.json') else None; kM=P(np.array(KM)[:,0],np.array(KM)[:,1:]) if KM else None
def pos(c,s,z,pc,L=0.):      # kedudukan objek dalam bingkai (px 1920x1080) selepas zum
    X0,Y0=pc[0]*W,pc[1]*H; x=lambda v:(v-X0)*z+X0; y=lambda v:(v-Y0)*z+Y0
    if c in('kapal','kapal2'):
        w=float(np.polyval(WL[c],s)); q=KP[c]; return dict(cx=x(lin(q[0],q[1],s/240)*3),cy=y((w-q[2])*3),sk=lin(q[3],q[4],s/240)*3*z,az=float(q[5]*hal(jep(s/250))-.05),el=.13,air=[q[6],q[7],float(1-(w-3)/360)],m=f'm/{c}/{int(round(s))+1:04d}.png')
    if c=='ts': k=kT(s); return dict(cx=float(x(k[0]*3)),cy=float(y(lin(k[1],min(k[1],KY),L)*3)),sk=float(k[2]*1.30*3*min(z,1.45)),az=float(s/240*1.9),el=float(k[7]),m=f'm/ts/{int(round(s))+1:04d}.png')
    k=kM(jep(s,0,239)); return dict(cx=float(x(k[0]*3)),cy=float(y(k[1]*3)),sk=float(k[2]*3*z),az=float(k[3]),el=float(k[4]))
def masa(t):      # -> babak, klip, bingkai sumber, zum, kabur
    if film=='intro':
        if t<T1: q=max(0,(t-(T1-.42))/.42)**3; return 0,'kapal',6+round(t*30),1+.16*q,.10*q
        if t<T2: u=t-T1; q=np.exp(-u*5.); w=max(0,(t-(T2-.75))/.75)**2; return 1,'ts',2+round(t*30)-round(T1*30)+11.6*max(0,u-4.2)**2,1.0+.07*float(hal(ram(u,0,5.2)))+.12*q+.8*w,.09*q+.10*w
        u=t-T2; q=np.exp(-u*3.2); w=max(0,(t-(T3-.40))/.40)**3; return 2,'mitc',2+u*36+2.9*u*u,1+.55*w,.05*q+.10*w
    if t<E1: return 0,'mitc',215,1.35,.1
    if t<E2: u=(t-E1)/(E2-E1); q=np.exp(-(t-E1)*4.); w=max(0,(t-(E2-.55))/.55)**2; return 1,'mitc',214*(1-u)**1.25,1+.35*q,.10*q+.05*w
    if t<E3: u=(t-E2)/(E3-E2); q=np.exp(-(t-E2)*3.5); w=max(0,(t-(E3-.42))/.42)**3; return 2,'ts',TS0+(4-TS0)*(1-(1-u)**1.35),1+.55*q+.16*w,.08*q+.10*w
    u=t-E3; q=np.exp(-u*4.5); return 3,'kapal2',min(4+round(t*30)-round(E3*30),232),1+.12*q,.09*q
TS0=226
def pus(t,c):      # pusat zum
    if c=='ts': return (.505,.03)
    if c!='mitc': return (.5,.45)
    w=float(hal(ram(t,T3-1.1,T3))) if film=='intro' else float(1-hal(ram(t,E1,E1+1.0))); return (lin(.5,.12,w),lin(.5,.27,w))
def jejak(f):
    t=f/FPS; b,c,s,z,kb=masa(t); o={'s':b,'t':t}; den=lambda T,a,d:.92*np.exp(-((t-T)/(a if t<T else d))**2)
    if film=='intro':
        o['hi']=hal(ram(t,-.03,.6)); o['kl']=den(T1,.13,.24); o['pt']=(hal(ram(t,T2-.62,T2-.06)) if t<T2 else 1-hal(ram(t,T2+.02,T2+.85)))*.97; o.update(pos(c,s,z,pus(t,c),ram(s,186,212)))
        o['i']=[ram(t,.35,1.0)*(1+1.2*ram(t,T1-.35,T1)),ram(t,T1-.05,T1+.25)*(1-ram(t,T2-.30,T2-.05)),ram(t,T2+.35,T2+.9)][b]
    else:
        o['hi']=1-hal(ram(t,15.75,16.5)); o['kl']=den(E1,.12,.26)+den(E3,.13,.26); o['pt']=(hal(ram(t,E2-.55,E2-.04)) if t<E2 else 1-hal(ram(t,E2+.02,E2+.8)))*.97; o.update(pos(c,s,z,pus(t,c),1.) if c!='kapal2' or WL.get('kapal2') is not None else dict(cx=960,cy=700,sk=300,az=0,el=.1,m=None))
        o['i']=[0,ram(t,E1+.1,E1+.6)*(1-ram(t,E2-.4,E2-.1)),ram(t,E2+.3,E2+.8)*(1+ram(t,E3-.3,E3)),ram(t,E3,E3+.3)*lin(1,.5,ram(t,13.0,14.4))][b]
        if b==3 and t>BE[25]-.05: o.update(lx=960.,ly=float(LY),lw=lin(LW*.94,LW,hal(ram(t,BE[25],16.5))),lg=1,kil=.55*np.exp(-abs(t-BE[28])*6)*(t>BE[28]-.04))
    return {k:(float(v) if isinstance(v,(np.floating,)) else v) for k,v in o.items()}
N=int(round((T3+.45)*FPS)) if film=='intro' else 498
if film=='ending': babak=[{'t0':0,'t1':E1},{'jenis':'mitcB','t0':E1,'t1':E2,'eko':1.4,'lebar':.09},{'jenis':'tsB','t0':E2+.2,'t1':E3,'eko':1.3,'lebar':.125},{'jenis':'kapalB','t0':E3,'t1':16.6,'eko':1.8,'lebar':.12}]
if n==0:
    json.dump({'babak':babak,'logo':[BE[25],BE[27]],'siap':BE[28],'bingkai':[jejak(f) for f in range(N)]},open(f'{O}/jejak.json','w')); os.makedirs(f'{S}/plat/m/ts',exist_ok=True); os.makedirs(f'{S}/plat/m/kapal',exist_ok=True); os.makedirs(f'{S}/plat/m/kapal2',exist_ok=True)
    for q in range(240):
        k=kT(q)*3; m=np.zeros((1080,1920),'u1'); a=np.array([k[3],k[4]]); c=np.array([k[0],k[1]]); d=(c-a)/max(np.hypot(*(c-a)),1); e=c+d*1500; nrm=np.array([-d[1],d[0]]); h=k[6]; cv2.fillPoly(m,[np.array([a+nrm*h*.82,a-nrm*h*.82,e-nrm*h*1.1,e+nrm*h*1.1]).round().astype(int)],255); r=k[2]
        cv2.ellipse(m,(int(c[0]),int(c[1])),(int(r),int(r*.33)),3,0,360,255,-1); cv2.rectangle(m,(int(a[0]-k[5]),int(a[1]-k[5]*.45)),(int(a[0]+k[5]),int(a[1]+k[5]*.55)),255,-1); cv2.imwrite(f'{S}/plat/m/ts/{q+1:04d}.png',cv2.GaussianBlur(cv2.resize(m,(960,540),interpolation=cv2.INTER_AREA),(0,0),.8))
        for z in WL: v=cv2.imread(f'{S}/sr/m_{z}/{q+1:04d}.png',0); v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); cv2.imwrite(f'{S}/plat/m/{z}/{q+1:04d}.png',cv2.GaussianBlur(cv2.resize(v,(960,540),interpolation=cv2.INTER_CUBIC),(0,0),1.2))
    print(N,'bingkai'); sys.exit()
L=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else range(N)
for f in list(L)[i::n]:
    o=f'{O}/{f:04d}.jpg'
    if os.path.exists(o) and len(sys.argv)<5: continue
    b,c,s,z,kb=masa(f/FPS); I=zum(ambil(c,s),z,kb,pus(f/FPS,c)); cv2.imwrite(o,np.clip(I+.5,0,255).astype('u1'),[1,96])
print('siap',sh)
