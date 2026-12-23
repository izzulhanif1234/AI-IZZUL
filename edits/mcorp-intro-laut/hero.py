"""Hero MCORP: foto drone 8K + langit senja sebenar (Poly Haven, CC0).  hero.py WORK -> WORK/pc/{hero*,langit*}.  Bangunan asal, cuma cahaya dan langit digred."""
import sys,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
W=sys.argv[1]; O=W+'/pc/'; X,Y=3072,1728; Lw=np.array([.0722,.7152,.2126],'f4')
def nada(x): x=x/(1+x*.32)*1.32; return np.clip(x,0,1)**(1/2.2)
def langit(n,yaw,pitch,fov,ex,w=X+400,h=Y):          # pandangan perspektif dari HDRI
    H=cv2.imread(O+f'langit/{n}.hdr',cv2.IMREAD_ANYDEPTH|cv2.IMREAD_COLOR); hh,ww=H.shape[:2]; f=.5*X/np.tan(np.radians(fov)/2); u,v=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); p=np.radians(pitch); d=np.sqrt(u*u+v*v+f*f); a,b,c=u/d,-v/d,f/d; y=b*np.cos(p)+c*np.sin(p); z=c*np.cos(p)-b*np.sin(p); lon=np.arctan2(a,z)+np.radians(yaw); lat=np.arcsin(np.clip(np.abs(y)+.004,-1,1))
    return cv2.remap(H,((lon/(2*np.pi)+.5)%1*ww).astype('f4'),((.5-lat/np.pi)*hh).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)*ex
def topeng(im,had):                                   # langit mendung rata: banjir dari tepi atas, berhenti pada tepi bangunan
    l=cv2.GaussianBlur(im,(0,0),.8).astype('f4')@Lw; g=np.hypot(cv2.Sobel(l,5,1,0),cv2.Sobel(l,5,0,1)); g=cv2.dilate(g,np.ones((3,3),'u1')); k=((g<9)&(l>had[0])).astype('u1'); k[int(Y*.72):]=0; k[:int(Y*.12),int(had[1]*X):int(had[2]*X)]=0; n,lb,st,_=cv2.connectedComponentsWithStats(k,connectivity=4); at=np.unique(lb[:3][k[:3]>0]); s=np.isin(lb,at)
    lat=cv2.GaussianBlur(np.where(s,l,0),(0,0),60)/np.maximum(cv2.GaussianBlur(s.astype('f4'),(0,0),60),1e-3); d=cv2.dilate(s.astype('u1'),np.ones((15,15),'u1')); hal=np.clip(1-(lat-l-8)/38,0,1)*d; lob=(st[lb,4]<90000)&(l>lat-9)&(np.arange(Y)[:,None]<Y*.5)&(cv2.GaussianBlur(s.astype('f4'),(0,0),30)>.55); m=np.maximum(np.maximum(s,hal),lob*.0); return cv2.GaussianBlur(m.astype('f4'),(0,0),.8)
def buat(a):
    n,src,cr,had,sk,yaw,pitch,ex,hang=a; im=cv2.imread(W+f'/h/{src}.jpg'); h,w=im.shape[:2]; x0,y0,s=cr; im=im[int(y0*h):int((y0+s)*h),int(x0*w):int((x0+s)*w)]; im=cv2.resize(im,(X,Y),interpolation=cv2.INTER_AREA); m=topeng(im,had)
    sky=langit(sk,yaw,pitch,73*s,ex); x=(im.astype('f4')/255)**2.2; l=(x@Lw)[...,None]; xx=np.linspace(0,1,X)[None,:,None]; yy=np.linspace(0,1,Y)[:,None,None]; q=1-xx if hang<0 else xx
    b=cv2.bilateralFilter(l[...,0].astype('f4'),9,.1,9)[...,None]; det=l/np.maximum(b,1e-3); x=x*det**.35                                        # detail
    amb=np.array([1.12,.86,.72],'f4'); hot=np.array([.34,.80,1.45],'f4'); y=l+(x-l)*1.12; y=y*(.17*np.array([1.15,.80,.92],'f4')+(.03+.60*q**1.8)*hot*np.clip(l*1.5,.10,1.1)*.72); y*=1.06-.42*yy**2.0
    e=cv2.GaussianBlur(m,(0,0),14)[...,None]; y+=e*(1-m[...,None])*sky[:,200:200+X]*.16; kabus=np.exp(-((yy-.60)/.10)**2)*(.10+.30*q)*.22; y+=kabus*np.array([.42,.66,1.],'f4')*(1-m[...,None])
    cv2.imwrite(O+f'{n}_dpn.jpg',(nada(y)*255).astype('u1'),[1,95]); cv2.imwrite(O+f'{n}_m.png',((1-m)*255).astype('u1')); cv2.imwrite(O+f'{n}_langit.jpg',(nada(sky)*255).astype('u1'),[1,95]); o=y*(1-m[...,None])+sky[:,200:200+X]*m[...,None]; cv2.imwrite(O+f'{n}.jpg',(nada(o)*255).astype('u1'),[1,94]); return n,float(sky.mean())
A=[('menara','0318',(.02,.0,.96),(188,.5,.5),'the_sky_is_on_fire',14,7.5,.30,1),('sisi','0324',(0,0,1.),(188,.322,.708),'the_sky_is_on_fire',22,12,.30,1),('bendera','0325',(0,0,1.),(188,.268,.688),'the_sky_is_on_fire',30,12,.30,1)]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: print(list(p.map(buat,A)))
