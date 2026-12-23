# sediakan gambar sebenar (warna senja/sinema).  gambar.py WORK
import sys,cv2,numpy as np
W=sys.argv[1]; C='/home/user/AI-IZZUL/edits/mcorp-montaj-v2/public/'; O=W+'/kp/tx/'
def frm(f,t):
    v=cv2.VideoCapture(f); v.set(cv2.CAP_PROP_POS_MSEC,t*1000); return v.read()[1]
def sin(a,exp=1.,sat=1.08,kon=1.15,sejuk=.06):
    x=(a.astype('f4')/255)**2.2*exp; l=x@np.array([.0722,.7152,.2126],'f4'); x=l[...,None]+(x-l[...,None])*sat; x=np.clip(x,0,None); x=x*(1+.0*x); x=x/(1+x*.25)*1.25
    y=np.clip(x,0,1)**(1/2.2); y=y+(y-.5)*(kon-1)*(1-np.abs(2*y-1)*.5); b=np.clip(1-l/.25,0,1)[...,None]*sejuk; y=y+b*np.array([.9,.15,-.35],'f4'); return (np.clip(y,0,1)*255).astype('u1')
def senja(im,m):         # menara MCORP waktu senja: langit diganti gradien, bangunan disejukkan, cahaya hangat dari kanan
    h,w=im.shape[:2]; x=(im.astype('f4')/255)**2.2; g=np.linspace(0,1,h)[:,None]; hz=.56; u=np.clip(g/hz,0,1)
    st=np.array([[.20,.075,.030],[.38,.17,.09],[.50,.38,.42],[.34,.52,.95],[.30,.62,1.15]],'f4'); k=np.array([0,.4,.68,.9,1.]); sky=np.stack([np.interp(u[:,0],k,st[:,c]) for c in range(3)],1)[:,None,:]*np.ones((1,w,1),'f4')
    xx=np.linspace(0,1,w)[None]; sky*=(.62+.55*np.exp(-((xx-.95)/.55)**2))[...,None]
    n=cv2.resize(np.random.default_rng(4).random((9,14)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(np.random.default_rng(5).random((30,34)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.4; sky*=(.86+.34*n)[...,None]
    l=x@np.array([.0722,.7152,.2126],'f4'); q=x*.42*np.array([1.18,.92,.86],'f4'); q+=(l[...,None]**1.1)*np.array([.05,.17,.34],'f4')*(xx[...,None]**1.6)*.9
    o=q*m[...,None]+sky*(1-m[...,None]); o=o/(1+o*.35)*1.3; return (np.clip(o,0,1)**(1/2.2)*255).astype('u1')
raw=cv2.imread(W+'/h/0318.jpg'); raw=cv2.resize(raw,(1920,1080),interpolation=cv2.INTER_AREA); print(raw.shape)
g=cv2.imread(W+'/pub/d0318.png'); m=cv2.imread(W+'/pub/d0318_m.png',0); mk=(m>6).astype('u1'); mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((9,9),'u1')); mk=cv2.GaussianBlur(mk.astype('f4'),(0,0),.9); cv2.imwrite(O+'menara.png',senja(raw,mk)); cv2.imwrite(O+'topeng.png',(mk*255).astype('u1'))
for n,f,t,e in(('faix','faix_arch',1,.95),('mip','mip_port',1.2,1.05),('mip2','mip_aerial',1,1.),('mipgate','mip_gate',1,1.),('maya','maya_aerial',1,1.),('geo','geo_boat',1,.8),('geo2','geo_aerial',1,.62),('tvet','karn_crowd',1,1.05),('train','mip_train',1,1.)): cv2.imwrite(O+n+'.png',sin(frm(C+'clips/'+f+'.mp4',t),e))
for n,f in(('mhh','mhh_pecah'),('gtp','gtp_ribbon'),('gtp2','gtp_open'),('tvet2','tvet_launch')):
    a=cv2.imread(C+'img/'+f+'.jpg'); print(n,a.shape); h,w=a.shape[:2]; s=max(1920/w,1080/h); a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); y=(a.shape[0]-1080)//2; x=(a.shape[1]-1920)//2; cv2.imwrite(O+n+'.png',sin(a[y:y+1080,x:x+1920],.95))
