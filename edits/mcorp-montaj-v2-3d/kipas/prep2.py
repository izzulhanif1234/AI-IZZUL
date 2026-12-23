# Tekstur daun kipas, potongan ibu pejabat, foto bandar dengan langit panel emas.  guna: prep2.py WORK PHOTO_DIR
import sys, numpy as np, cv2
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
W,PH=sys.argv[1:3]; A=W+'/a/'
f=TTFont(PH+'/Montserrat-latin.woff2'); f.flavor=None
if 'fvar' in f: f=instancer.instantiateVariableFont(f,{'wght':800})
f.save(A+'mb.ttf')
# --- daun kipas: x -10..10, y 0..10 -> 4096x2048
g=np.load(A+'gold.npy').astype('f4'); H,Wd=g.shape[:2]
X,Y=np.meshgrid(np.linspace(-10,10,Wd),np.linspace(10,0,H)); R=np.hypot(X,Y); T=np.degrees(np.arctan2(Y,X))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
u=(T-90)/57; sc=.32*np.abs(np.sin(u*np.pi*4.5)); lo=4.95+.25*np.abs(np.sin(u*np.pi*5)); hi=9.15-sc*.8
side=1-.05*np.abs(np.sin(R*3.2)); d=np.minimum(np.minimum(R-lo,hi-R),(side-np.abs(u))*8)
win=ss(-.012,.012,d)                                   # tingkap beralun
t=cv2.imread(A+'relief_c.jpg')[:,:,::-1].astype('f4'); h=cv2.imread(A+'relief.png',-1).astype('f4')/65535
mx=((X+8.1)/16.2*t.shape[1]).astype('f4'); my=((9.3-Y)/6.58*t.shape[0]).astype('f4')
ph=cv2.remap(t,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); hh=cv2.remap(h,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
ph=np.clip((np.clip(ph,0,255)/255)**1.05*255*np.array([1.12,1.0,.86]),0,255)
bord=ss(9.62,9.64,R)*(1-ss(9.97,9.98,R)); pat=.5+.5*np.sign(np.sin(np.radians(T)*260)*np.sin(R*46)); brown=np.stack([92+60*pat,46+42*pat,28+22*pat],-1)
base=g*(1-bord[...,None])+brown*bord[...,None]; plain=base.copy()
leaf=base*(1-win[...,None])+ph*win[...,None]
rim=np.exp(-(d/.05)**2)*(R>4.5)
cv2.imwrite(A+'leaf.png',np.clip(leaf,0,255).astype('u1')[:,:,::-1]); cv2.imwrite(A+'plain.png',np.clip(plain,0,255).astype('u1')[:,:,::-1])
cv2.imwrite(A+'metal.png',((1-win)*(1-bord)*255).astype('u1')); np.savez(A+'h.npz',h=(hh*win*.85+rim*.10-.04*win).astype('f4'))
# --- ibu pejabat: badan ikut garisan, pokok ikut warna
im=cv2.imread(A+'hq.png')[650:1950,200:3500]; k=3300/1600
P=np.array([(328,168),(528,112),(706,118),(752,118),(806,42),(814,42),(850,118),(890,118),(1100,113),(1278,170),(1280,234),(1310,236),(1308,272),(1284,275),(1284,480),(1440,488),(1500,560),(1500,600),(1240,614),(350,614),(60,604),(40,560),(100,510),(200,486),(320,470),(318,270),(292,268),(292,235),(322,232)])*k
m=np.zeros(im.shape[:2],'u1'); cv2.fillPoly(m,[P.astype('i4')],255,cv2.LINE_AA); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
gr=((hsv[:,:,0]>18)&(hsv[:,:,0]<92)&(hsv[:,:,1]>58)).astype('u1')*255; bx=np.zeros_like(m)
for a,b,c,e in((55,125,300,520),(1228,58,1492,560)): cv2.rectangle(bx,(int(a*k),int(b*k)),(int(c*k),int(e*k)),255,-1)
TR=((172,320,200,560),(1306,230,1334,500),(1332,400,1356,552))
gr=cv2.morphologyEx(cv2.bitwise_and(gr,bx),cv2.MORPH_CLOSE,np.ones((7,7),'u1')); n,l,s,_=cv2.connectedComponentsWithStats(gr); gr=np.where(np.isin(l,[i for i in range(1,n) if s[i,4]>9000]),255,0).astype('u1')
for a,b,c,e in TR: cv2.rectangle(gr,(int(a*k),int(b*k)),(int(c*k),int(e*k)),255,-1)
m=cv2.GaussianBlur(np.maximum(m,gr),(0,0),1.2); cv2.imwrite(A+'c_hq.png',np.dstack([im,m]))
q=cv2.imread(A+'c_pal.png',-1); a=(q[:,:,3]>100).astype('u1')*255; a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(75,75))); n,l,s,_=cv2.connectedComponentsWithStats(a); a=(l==1+s[1:,4].argmax()).astype('u1')*255
q[:,:,3]=cv2.GaussianBlur(a,(0,0),1.5); cv2.imwrite(A+'c_pal.png',q)
# --- foto penuh: langit diganti panel emas, warna dihangatkan
pan=cv2.imread(A+'panel.png').astype('f4')
def warm(x): x=x.astype('f4')/255; x=x*np.array([.80,.95,1.10]); x=np.clip(x,0,1); return (x*x*(3-2*x)*.45+x*.55)*255
def sky(name,src,box,tol,cap):
    x0,y0,x1,y1=box; im=cv2.imread(A+src)[y0:y1,x0:x1]; hh_,w=im.shape[:2]; b=cv2.GaussianBlur(im,(3,3),0); m=np.zeros((hh_+2,w+2),'u1')
    for x in range(4,w,40): 
        if not m[4,x+1]: cv2.floodFill(b,m,(x,3),0,(tol,)*3,(tol,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
    s=m[1:-1,1:-1]; s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); s[int(hh_*cap):]=0; s=cv2.GaussianBlur(s,(0,0),1.1)[...,None]/255.
    o=warm(im)*(1-s)+cv2.resize(pan,(w,hh_))*s*.98; yy=np.arange(hh_)[:,None,None]/hh_; hz=np.exp(-((yy-.2)/.10)**2)*.35*(1-s); o=o*(1-hz)+np.array([120,176,226])*hz
    cv2.imwrite(A+name,np.clip(cv2.resize(o,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LANCZOS4),0,255))
sky('p_sky.jpg','sky.png',(0,0,1920,1080),3,.128); sky('p_riv.jpg','riv.png',(330,0,1830,844),4,.24)
x=cv2.imread(A+'hq.png')[250:2106,240:3540]; cv2.imwrite(A+'p_hq.jpg',warm(x))
r=lambda n:cv2.resize(cv2.imread(A+n),(960,540)); c=cv2.imread(A+'c_hq.png',-1); c=c[:,:,:3]*(c[:,:,3:]/255.)+np.array([200,60,200])*(1-c[:,:,3:]/255.)
cv2.imwrite(A+'chk.jpg',np.vstack([np.hstack([r('leaf.png'),cv2.resize(c,(960,540)).astype('u1')]),np.hstack([r('p_sky.jpg'),r('p_riv.jpg')])]))
