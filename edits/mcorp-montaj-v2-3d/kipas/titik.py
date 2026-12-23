# Footage drone -> titik LiDAR (ruang kamera) untuk three.js.  guna: titik.py WORK gambar OUT nama
import sys,json,numpy as np,cv2,onnxruntime as ort
W,src,O,nm=sys.argv[1:5]; rng=np.random.default_rng(1); H,Wd=1080,1920; im=cv2.resize(cv2.imread(src),(Wd,H),interpolation=cv2.INTER_AREA)
s=ort.InferenceSession(W+'/ort/depth.onnx'); n=s.get_inputs()[0].name; x=(cv2.resize(im[:,:,::-1],(1036,588)).astype('f4')/255-[.485,.456,.406])/[.229,.224,.225]
d=np.squeeze(s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0]); d=(d-d.min())/(d.max()-d.min()); d=cv2.resize(d,(Wd,H),interpolation=cv2.INTER_CUBIC).clip(0,1).astype('f4'); d=cv2.bilateralFilter(d,9,.05,7); z=14/(.09+d*.91)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f4')/255; k=cv2.GaussianBlur(g,(0,0),1); ed=np.hypot(cv2.Sobel(k,cv2.CV_32F,1,0),cv2.Sobel(k,cv2.CV_32F,0,1)); ed=np.clip(ed/np.percentile(ed,97.5),0,1.5); dz=np.hypot(cv2.Sobel(z,cv2.CV_32F,1,0),cv2.Sobel(z,cv2.CV_32F,0,1))/z; ed=np.maximum(ed,np.clip(dz*3,0,1.2)); sky=(d<.02)|((d<.05)&(ed<.05))
pr=(.16+.95*ed**1.2)*(~sky); f=1.25*Wd; P=[]
for _ in range(3):
    y,x=np.nonzero(rng.random((H,Wd))<np.minimum(pr*.7,1)); Z=z[y,x]*(1+rng.normal(size=len(x))*.002); u,v=x+rng.random(len(x)),y+rng.random(len(x)); e=ed[y,x]; P.append(np.c_[(u-Wd/2)/f*Z,(H/2-v)/f*Z,-Z,np.clip(.10+.26*g[y,x]+.75*e,0,1.1)])
P=np.concatenate(P).astype('<f4'); P=P[rng.permutation(len(P))]; P.tofile(f'{O}/{nm}.pts'); json.dump({'f':f},open(f'{O}/{nm}.json','w')); print(nm,len(P))
b=im.astype('f4')/255; b=b*b*(3-2*b)*.5+b*.5; b*=np.array([.90,.98,1.07]); hsv=im.max(-1).astype('f4')-im.min(-1); 
br=((im.min(-1)>(188 if len(sys.argv)<6 else int(sys.argv[5])))&(hsv<34)).astype('u1'); br[int(H*.62):]=0; br[d>.22]=0; nn,lb=cv2.connectedComponents(cv2.morphologyEx(br,cv2.MORPH_OPEN,np.ones((3,3),'u1')),connectivity=4); top=np.unique(lb[0]); sm=np.isin(lb,top[top>0]).astype('f4'); sm=cv2.dilate(sm,np.ones((3,3))); sk=cv2.GaussianBlur(sm,(0,0),.9)[...,None]; yy=np.linspace(0,1,H)[:,None,None]; hz=np.argmax(~sky[:, ::40],0).max()/H; q=np.clip(yy/.55,0,1); gr=np.array([.88,.74,.62])*(1-q)+np.array([.70,.86,1.03])*q; b=b*(1-sk)+b*gr*1.02*sk; b=np.clip(b,0,1); cv2.imwrite(f'{O}/{nm}.png',(b*255).astype('u1'))
cv2.imwrite(f'{O}/{nm}_m.png',(np.clip(g*(1-sm)*.9+.04*(1-sm),0,1)*255).astype('u1'))
