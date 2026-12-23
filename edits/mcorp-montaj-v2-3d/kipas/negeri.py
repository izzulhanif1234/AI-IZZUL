# Peta timbul Negeri Melaka atas daun kipas (sempadan sebenar: Natural Earth).  guna: negeri.py WORK
import sys, pickle, numpy as np, cv2
W=sys.argv[1]; A=W+'/a/'; q=pickle.load(open(W+'/osm/neg.pkl','rb')); rng=np.random.default_rng(6)
g=np.load(A+'gold.npy').astype('f4'); H,Wd=g.shape[:2]; X,Y=np.meshgrid(np.linspace(-10,10,Wd),np.linspace(10,0,H)); R=np.hypot(X,Y); T=np.degrees(np.arctan2(Y,X))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(s,o=4): return sum(cv2.resize(rng.normal(size=(max(2,int(H/s*2**i)),max(2,int(Wd/s*2**i)))).astype('f4'),(Wd,H),interpolation=cv2.INTER_CUBIC)*.5**i for i in range(o))
S,CX,CY,PX,PY=.098,102.27,2.285,.1,7.12
def poly(ps):
    m=np.zeros((H,Wd),'u1')
    for p in ps: cv2.fillPoly(m,[np.stack([(((p[:,0]-CX)/S+PX)+10)/20*(Wd-1),(10-((p[:,1]-CY)/S+PY))/10*(H-1)],-1).round().astype('i4')],255,cv2.LINE_AA)
    return m/255.
L=dict(q['L']); mel=poly(L['Melaka']); oth=np.clip(sum(poly(v) for k,v in q['L'] if k!='Melaka'),0,1); land=np.clip(mel+oth,0,1)
xy=lambda lo,la:((lo-CX)/S+PX,(la-CY)/S+PY)
# gunung ganang: Gunung Ledang (sebenar) dan banjaran di utara
pk=lambda lo,la,h,w:h*np.exp(-(((X-xy(lo,la)[0])**2+(Y-xy(lo,la)[1])**2)/w**2)**.8)
rid=1-.55*np.abs(nz(70,3))/1.2; mt=(pk(102.61,2.375,1.55,.52)+pk(102.70,2.44,.7,.5)+pk(102.05,2.62,.9,.55)+pk(101.90,2.68,.8,.6)+pk(102.33,2.62,.45,.5)+pk(102.95,2.55,.7,.7))*np.clip(rid,.35,1.2)*oth
fn=nz(150,3); forest=np.clip(oth*ss(-.75,-.35,fn)+mel*ss(.95,1.15,nz(110,3))*.95+ss(.1,.3,mt),0,1)*land
# pokok: sel bulat rapat
def bub(st):
    gy,gx=np.mgrid[0:H//st+2,0:Wd//st+2]; px=(gx+rng.random(gx.shape))*st; py=(gy+rng.random(gx.shape))*st; rr=rng.uniform(.55,1.,gx.shape); yy,xx=np.mgrid[0:H,0:Wd]; b=np.full((H,Wd),9.,'f4'); c=np.zeros((H,Wd),'f4')
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            i,j=np.clip(yy//st+dy,0,gx.shape[0]-1),np.clip(xx//st+dx,0,gx.shape[1]-1); d=np.hypot(px[i,j]-xx,py[i,j]-yy)/(st*rr[i,j]*.95); m=d<b; b[m]=d[m]; c[m]=rr[i,j][m]
    return np.sqrt(np.clip(1-b*b,0,1)),c
tb,tc=bub(15)
shore=cv2.distanceTransform(((1-land)>.5).astype('u1'),cv2.DIST_L2,5)/204.8; ins=cv2.distanceTransform((mel>.5).astype('u1'),cv2.DIST_L2,5)/204.8; k=lambda *c:np.array(c,'f4')
sea=k(26,92,104)*(1+.05*nz(40,3))[...,None]; sea=sea*(1-np.exp(-shore/.10)[...,None]*.6)+k(98,190,186)*np.exp(-shore/.10)[...,None]*.6
clay=k(150,58,30)*(1+.05*nz(30,4))[...,None]; ct=np.abs(((nz(420,2)*2.4+ins*2)%1)-.5); clay=clay*(1-.16*np.exp(-(ct/.05)**2))[...,None]; ocl=k(112,60,34)*(1+.06*nz(30,4))[...,None]
gc=k(46,74,28)*(0.55+.75*tb)[...,None]*(.75+.5*tc)[...,None]+k(40,26,0)*(tc>.93)[...,None]
m3=lambda m:m[...,None]
C=sea*(1-m3(land))+(clay*m3(mel)+ocl*m3(1-mel))*m3(land); C=C*(1-m3(forest))+gc*m3(forest)
hh=-.10*(1-land)+land*.06+mel*.20*ss(0,.10,ins)+mt*.62+forest*tb*.13+.012*nz(60,4)*land
# sungai dan lebuh raya emas
def line(pts,w,smooth=True):
    p=np.array([xy(*a) for a in pts]); t=np.arange(len(p)); u=np.linspace(0,len(p)-1,400); from scipy.interpolate import CubicSpline as CS; p=np.stack([CS(t,p[:,0])(u),CS(t,p[:,1])(u)],-1)
    m=np.zeros((H,Wd),'u1'); cv2.polylines(m,[np.stack([(p[:,0]+10)/20*(Wd-1),(10-p[:,1])/10*(H-1)],-1).round().astype('i4')],False,255,w,cv2.LINE_AA); return m/255.
rv=np.maximum.reduce([line([(102.245,2.185),(102.250,2.225),(102.228,2.258),(102.252,2.292),(102.232,2.33),(102.262,2.365),(102.245,2.41),(102.275,2.45)],15),line([(102.43,2.10),(102.452,2.16),(102.42,2.21),(102.46,2.26),(102.44,2.32),(102.49,2.37)],10),line([(101.99,2.41),(102.03,2.44),(102.02,2.49),(102.08,2.53)],11)])
rd=np.maximum.reduce([line([(101.97,2.52),(102.10,2.44),(102.20,2.385),(102.30,2.33),(102.42,2.27),(102.55,2.22),(102.72,2.16)],5),line([(102.248,2.20),(102.27,2.27),(102.255,2.36),(102.22,2.45)],4),line([(102.02,2.39),(102.14,2.29),(102.25,2.205),(102.38,2.14),(102.52,2.06)],4)])*land
C=C*(1-m3(rv))+k(70,170,176)*m3(rv); C=C*(1-m3(rd))+k(226,158,70)*m3(rd); hh=hh-.055*rv; hh+=rd*.012
# tingkap: tepi awan emas beralun dan tebal
u=(T-90)/61; sg=np.sign(X); w1=.42*np.abs(np.sin(np.radians(T-90)*7.2)); d=np.minimum(np.minimum(R-5.0,9.45-R),(1-np.abs(u))*8.3)
g2=np.random.default_rng(12); cl=np.full((H,Wd),9.,'f4')      # awan emas: bulatan bertindih di tepi tingkap
def bul(t,r,q): global cl; a=np.radians(t); cl=np.minimum(cl,np.hypot((X-r*np.cos(a))*.82,Y-r*np.sin(a))-q)
for t in np.arange(31,150,5.2): bul(t+g2.uniform(-1,1),4.95+g2.uniform(-.12,.2),g2.uniform(.26,.46))
for t in np.arange(35,146,5.6): e=abs(t-90)/61; bul(t,9.62+g2.uniform(-.1,.1)-max(0,e-.72)*2.6,g2.uniform(.24,.40))
for sg_ in(-1,1):
    for r in np.arange(5.1,9.4,.55): bul(90+sg_*(60-3*(r%1.1>.5)+g2.uniform(-1.5,1.5)),r,g2.uniform(.45,.75))
d=np.minimum(d,cl)
win=ss(-.012,.012,d); bd=ss(9.60,9.62,R)*(1-ss(9.97,9.98,R)); pat=.5+.5*np.sign(np.sin(np.radians(T)*230)*np.sin(R*44)); zig=(np.abs(((np.radians(T)*46)%1)-.5)*2*.16+9.68>R)&(R>9.62)
br=np.stack([96+56*pat,44+36*pat,26+18*pat],-1); br[zig]=k(58,22,14); base=g*np.array([.97,.93,.80])*(1-m3(bd))+br*m3(bd)
leaf=base*(1-m3(win))+C*m3(win); sh=np.exp(-np.clip(d,0,9)/.10)*win*.35; leaf*=(1-m3(sh))
swell=(1-win)*np.exp(-(np.clip(-d,0,9)/.55)**2)*(R>5.0)*.20
cv2.imwrite(A+'leaf.png',np.clip(leaf,0,255).astype('u1')[:,:,::-1]); cv2.imwrite(A+'plain.png',np.clip(base,0,255).astype('u1')[:,:,::-1]); cv2.imwrite(A+'metal.png',((1-win)*(1-bd)*255).astype('u1')); np.savez(A+'h.npz',mel=(mel*win>.5),h=(hh*win+swell+.05*(1-win)*(R>5)).astype('f4'))
cv2.imwrite(A+'chk.jpg',cv2.resize(leaf.astype('u1')[:,:,::-1],(1800,900)))
