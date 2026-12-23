# LiDAR dari footage drone sebenar: kedalaman -> awan titik 3D -> biru; dan imbasan bertukar jadi gambar sebenar.
# guna: lidar.py WORK gambar out [mod=lidar|imbas] [geser x,y,z] [prog]
import sys, numpy as np, cv2, onnxruntime as ort
W,src,out,mode=sys.argv[1:5]; mv=[float(v) for v in sys.argv[5].split(',')]; prog=float(sys.argv[6]) if len(sys.argv)>6 else .5
rng=np.random.default_rng(1); im=cv2.imread(src); im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA); H,Wd=1080,1920
s=ort.InferenceSession(W+'/ort/depth.onnx'); n=s.get_inputs()[0].name
x=(cv2.resize(im[:,:,::-1],(1036,588)).astype('f4')/255-[.485,.456,.406])/[.229,.224,.225]
d=np.squeeze(s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0]); d=(d-d.min())/(d.max()-d.min()); d=cv2.resize(d,(Wd,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
gd=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); d=cv2.bilateralFilter(d.astype('f4'),9,.05,7)
z=1/(.09+d*.91); g=gd.astype('f4')/255
ed=np.hypot(cv2.Sobel(cv2.GaussianBlur(g,(0,0),1),cv2.CV_32F,1,0),cv2.Sobel(cv2.GaussianBlur(g,(0,0),1),cv2.CV_32F,0,1)); ed=np.clip(ed/np.percentile(ed,97.5),0,1.6)
dz=np.hypot(cv2.Sobel(z,cv2.CV_32F,1,0),cv2.Sobel(z,cv2.CV_32F,0,1))/z; ed=np.maximum(ed,np.clip(dz*3,0,1.3)); sky=(d<.02)|((d<.05)&(ed<.05))
S=3; f=1.25*Wd; canvas=np.zeros((H,Wd,3),'f4')
prob=(.10+.95*ed**1.2)*(~sky); pick=lambda k:np.nonzero(rng.random((H,Wd))<np.minimum(prob*k,1))
def splat(cv,k,amp,refl=False):
    for _ in range(3):
        y,x=pick(k); jx,jy=x+rng.random(len(x))-.5,y+rng.random(len(y))-.5; Z=z[y,x]*(1+rng.normal(size=len(x))*.0025); X=(jx-Wd/2)/f*Z; Y=(jy-H/2)/f*Z
        X,Y,Z=X-mv[0],Y-mv[1],Z-mv[2]; ok=Z>.15; X,Y,Z=X[ok],Y[ok],Z[ok]; e=ed[y,x][ok]; l=g[y,x][ok]; u=X/Z*f+Wd/2; v=Y/Z*f+H/2
        a=amp*(.16+.35*l+1.15*e)*np.clip(1.9/Z,.22,1.5); c=np.stack([np.clip(.95*a+.1*e,0,3),a*(.30+.36*np.clip(e,0,1)),a*(.045+.30*np.clip(e-.55,0,1))],-1)
        ui,vi=np.round(u).astype(int),np.round(v).astype(int); ok=(ui>=0)&(ui<Wd)&(vi>=0)&(vi<H)
        for ch in range(3): cv[:,:,ch]+=np.bincount(vi[ok]*Wd+ui[ok],c[ok,ch],Wd*H).reshape(H,Wd)
splat(canvas,.62,.55); canvas=np.minimum(canvas,3.2)
fill=(cv2.GaussianBlur(g,(0,0),1.5)*.10+ed*.05)*(~sky)*np.clip(d*2.2,.25,1)
if sum(abs(v) for v in mv)<.02: canvas+=fill[...,None]*np.array([1.,.34,.06])
bl=sum(cv2.GaussianBlur(np.maximum(canvas-.5,0),(0,0),q)*w for q,w in((2,.45),(8,.32),(30,.30),(80,.22)))
L=canvas+bl; yy=np.linspace(0,1,H)[:,None,None]; L+=np.array([.050,.018,.006])*np.exp(-((yy-.45)/.35)**2)
L=1-np.exp(-L*1.25)
if mode=='imbas':
    re=im.astype('f4')/255; re=re*np.array([.86,.96,1.08]); re=np.clip(re,0,1); re=re*re*(3-2*re)*.4+re*.6
    xx=np.arange(Wd)[None]/Wd+ (np.linspace(0,1,H)[:,None]-.5)*-.10; q=xx-prog; m=np.clip(q/.012+.5,0,1); near=np.exp(-(np.maximum(q,0)/.10)**2)
    mix=m*(1-.75*near*(rng.random((H,Wd))>.45)*(m)); mix=cv2.GaussianBlur(mix.astype('f4'),(0,0),.6)[...,None]
    o=L*(1-mix)+re*mix+L*(near*m)[...,None]*.8; ln=np.exp(-(q/.0016)**2); gl=np.exp(-(np.abs(q)/.030)); o+=ln[...,None]*np.array([1.4,1.25,1.0])+gl[...,None]*np.array([.42,.20,.05]); L=o
vx=np.linspace(-1,1,Wd)[None]; vy=np.linspace(-1,1,H)[:,None]; L*=(1-.35*np.clip((vx**2+vy**2)/2,0,1)**1.3)[...,None]
L+=rng.normal(size=(H,Wd,1))*.008; cv2.imwrite(out,(np.clip(L,0,1)*255).astype('u1'),[1,95])
