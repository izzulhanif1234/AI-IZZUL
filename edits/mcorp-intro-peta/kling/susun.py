"""Susun klip AI (1080p) ikut rentak muzik -> plat 30 fps + jejak.json untuk plat.js. Aliran optik mengisi bingkai antara supaya gerakan halus.
guna: python susun.py WORK intro|ending i/n [bingkai,...]   (i/n = 0/0: tulis jejak.json sahaja)"""
import cv2,numpy as np,sys,os,json
S,film,sh=sys.argv[1:4]; i,n=map(int,sh.split('/')); FPS=30; W,H=1920,1080; O=f'{S}/plat/{film}'; os.makedirs(O,exist_ok=True); B=json.load(open(f'{S}/pl/beat.json')); BI=B['intro']; BE=B['ending']; cv2.setNumThreads(1)
jep=lambda x,a=0.,b=1.:np.minimum(b,np.maximum(a,x)); ram=lambda t,a,b:float(jep((t-a)/(b-a))); hal=lambda x:x*x*x*(x*(x*6-15)+10); lin=lambda a,b,t:a+(b-a)*t
HD=lambda c,k:cv2.imread(f'{S}/sr/h_{c}/{k+1:04d}.jpg') if os.path.exists(f'{S}/sr/h_{c}/{k+1:04d}.jpg') else cv2.resize(cv2.imread(f'{S}/sr/k_{c}/{k+1:04d}.png'),(W,H),interpolation=cv2.INTER_CUBIC)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX,GY=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
def ambil(c,s):
    N=len(os.listdir(f'{S}/sr/k_{c}')); s=float(np.clip(s,0,N-1)); k=int(s); u=s-k; a=HD(c,k)
    if u<.04 or k+1>=N: return a.astype('f4')
    if u>.96: return HD(c,k+1).astype('f4')
    b=HD(c,k+1); g=[cv2.cvtColor(cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for v in(a,b)]; F=[cv2.resize(cv2.GaussianBlur(dis.calc(p,q,None),(0,0),2),(W,H))*2 for p,q in((g[0],g[1]),(g[1],g[0]))]
    A=cv2.remap(a,GX-F[0][...,0]*u,GY-F[0][...,1]*u,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(b,GX-F[1][...,0]*(1-u),GY-F[1][...,1]*(1-u),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return A*(1-u)+C.astype('f4')*u
def zum(I,z,kb=0.,c=(.5,.5),pt=0.):
    if z<=1.0005 and kb<.002 and abs(pt)<.02: return I
    out=0; m=1 if kb<.002 else 9
    for j in range(m): q=z*(1+kb*j/max(m-1,1)); M=cv2.getRotationMatrix2D((W*c[0],H*c[1]),pt,q); out=out+cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return out/m
# kunci menara (px 640x360): bingkai, kabin x,y,separuh lebar, kepala x,y,separuh lebar, separuh lebar batang, dongak kamera
KT=np.array([[1,317,288,33,329,42,14,9.5,.14],[25,321,280,37,333,38,15,10,.11],[49,325,263,41,335,26,17,11,.09],[73,327,241,47,334,14,20,12.5,.06],[97,330,218,54,333,12,24,14,.02],[121,330,200,63,328,17,27,16,-.02],[145,330,197,74,325,53,31,18,-.06],[169,332,240,88,328,143,36,21,-.10],[185,336,302,106,333,245,44,24,-.22],[193,339,372,116,336,310,51,27,-.32],[201,340,465,128,340,372,60,30,-.42],[212,341,620,142,342,480,68,34,-.52],[240,342,1050,170,342,900,80,40,-.70]])
from scipy.interpolate import PchipInterpolator as P; kT=P(KT[:,0]-1,KT[:,1:]); RK=json.load(open(f'{S}/sr/kapal_mentah.json')) if os.path.exists(f'{S}/sr/kapal_mentah.json') else []
wl=np.polyfit(np.arange(len(RK)),np.array(RK)[:,1],3) if RK else None
T1,T2,T3=BI[11],BI[24],BI[36]; babak=[{'jenis':'kapal','t0':0.,'t1':T1+.1,'eko':1.75,'lebar':.085},{'jenis':'ts','t0':T1-.1,'t1':T2,'eko':1.55,'lebar':.125},{'jenis':'mitc','t0':T2,'t1':T3+.3,'eko':1.6,'lebar':.09}]
KM=json.load(open(f'{S}/sr/mitc_kunci.json')) if os.path.exists(f'{S}/sr/mitc_kunci.json') else None; kM=P(np.array(KM)[:,0],np.array(KM)[:,1:]) if KM else None
def masa(t):      # -> [(klip, bingkai sumber, berat, zum, kabur)], medan jejak
    if t<T1: s=6+t*34; q=max(0,(t-(T1-.42))/.42)**3; return 0,'kapal',s,1+.16*q,.10*q
    if t<T2: u=t-T1; s=2+u*30.5+3.6*max(0,u-4.6)**2; q=np.exp(-u*5.); w=max(0,(t-(T2-.75))/.75)**2; return 1,'ts',s,1+.10*q+.9*w,.09*q+.10*w
    u=t-T2; q=np.exp(-u*3.2); w=max(0,(t-(T3-.40))/.40)**3; return 2,'mitc',2+u*36+2.9*u*u,1+.55*w,.05*q+.10*w
def pus(t,c):      # pusat zum & putaran perlahan (darjah)
    if c!='mitc': return (.5,.45),0.
    w=float(hal(ram(t,T3-1.1,T3))); return (lin(.5,.12,w),lin(.5,.27,w)),0.
def jejak(f):
    t=f/FPS; b,c,s,z,kb=masa(t); o={'s':b,'t':t,'hi':hal(ram(t,-.03,.6))}; o['kl']=float(.92*np.exp(-((t-T1)/(.13 if t<T1 else .24))**2)); o['pt']=float(hal(ram(t,T2-.62,T2-.06)) if t<T2 else 1-hal(ram(t,T2+.02,T2+.85)))*.97; pc,_=pus(t,c); X0,Y0=pc[0]*W,pc[1]*H; x=lambda v,m:(v-(X0 if m==960 else Y0))*z+(X0 if m==960 else Y0)
    if c=='kapal': w=np.polyval(wl,s); o.update(cx=x(279*3,960),cy=x((w-34)*3,540),sk=float(lin(112,120,s/240)*3*z),az=float(-.87*hal(jep(s/250))-.05),el=.13,i=ram(t,.35,1.0)*(1+1.2*ram(t,T1-.35,T1)),air=[.394,-.078,float(1-(w-3)/360)],m=f'm/kapal/{int(round(s))+1:04d}.png')
    elif c=='ts': k=kT(s); L=ram(s,186,212); o.update(cx=float(x(k[0]*3,960)),cy=float(x(lin(k[1],min(k[1],345),L)*3,540)),sk=float(k[2]*1.30*3*min(z,1.3)),az=float(s/240*1.9),el=float(k[7]),i=float(ram(t,T1-.05,T1+.25)*(1-ram(t,T2-.30,T2-.05))),m=f'm/ts/{int(round(s))+1:04d}.png')
    elif KM: k=kM(jep(s,0,239)); o.update(cx=float(x(k[0]*3,960)),cy=float(x(k[1]*3,540)),sk=float(k[2]*3*z),az=float(k[3]),el=float(k[4]),i=ram(t,T2+.35,T2+.9))
    else: o.update(cx=960,cy=540,sk=300,az=0,el=1.3,i=0)
    return {k:(float(v) if isinstance(v,(np.floating,)) else v) for k,v in o.items()}
N=int(round((T3+.45)*FPS))
if n==0:
    json.dump({'babak':babak,'bingkai':[jejak(f) for f in range(N)]},open(f'{O}/jejak.json','w')); os.makedirs(f'{S}/plat/m/ts',exist_ok=True); os.makedirs(f'{S}/plat/m/kapal',exist_ok=True)
    for q in range(240):
        k=kT(q)*3; m=np.zeros((1080,1920),'u1'); a=np.array([k[3],k[4]]); c=np.array([k[0],k[1]]); d=(c-a)/max(np.hypot(*(c-a)),1); e=c+d*1500; nrm=np.array([-d[1],d[0]]); h=k[6]; cv2.fillPoly(m,[np.array([a+nrm*h*.82,a-nrm*h*.82,e-nrm*h*1.1,e+nrm*h*1.1]).round().astype(int)],255); r=k[2]
        cv2.rectangle(m,(int(c[0]-r),int(c[1]-r*.20)),(int(c[0]+r),int(c[1]+r*.22)),255,-1); cv2.rectangle(m,(int(a[0]-k[5]),int(a[1]-k[5]*.45)),(int(a[0]+k[5]),int(a[1]+k[5]*.55)),255,-1); cv2.imwrite(f'{S}/plat/m/ts/{q+1:04d}.png',cv2.GaussianBlur(cv2.resize(m,(960,540),interpolation=cv2.INTER_AREA),(0,0),.8))
        v=cv2.imread(f'{S}/sr/m_kapal/{q+1:04d}.png',0); v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); cv2.imwrite(f'{S}/plat/m/kapal/{q+1:04d}.png',cv2.GaussianBlur(cv2.resize(v,(960,540),interpolation=cv2.INTER_CUBIC),(0,0),1.2))
    print(N,'bingkai'); sys.exit()
L=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else range(N)
for f in list(L)[i::n]:
    o=f'{O}/{f:04d}.jpg'
    if os.path.exists(o) and len(sys.argv)<5: continue
    b,c,s,z,kb=masa(f/FPS); I=zum(ambil(c,s),z,kb,*pus(f/FPS,c)); cv2.imwrite(o,np.clip(I+.5,0,255).astype('u1'),[1,96])
print('siap',sh)
