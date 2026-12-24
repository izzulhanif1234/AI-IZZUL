"""Padam serpihan besi hantu di atas hujung antena (bingkai AI semasa kamera mendongak): isi langit dari kiri-kanan."""
import cv2,numpy as np,json,sys
S=sys.argv[1]; K=json.load(open(f'{S}/sr/ts_kunci.json')); g=np.random.default_rng(1)
for i in range(168,192):
    p=f'{S}/sr/k_ts/{i:04d}.png'; I=cv2.imread(p).astype('f4'); y=int(K[i-1][2]*2-144)-1; x=int(K[i-1][1]*2)
    if y<4: continue
    a,b=x-92,x+62; L=cv2.GaussianBlur(I[:y+1,a-14:a].mean(1,keepdims=True),(1,31),0) if y>32 else I[:y+1,a-14:a].mean((0,1),keepdims=True); R=cv2.GaussianBlur(I[:y+1,b:b+14].mean(1,keepdims=True),(1,31),0) if y>32 else I[:y+1,b:b+14].mean((0,1),keepdims=True)
    t=np.linspace(0,1,b-a)[None,:,None]; F=L.reshape(-1,1,3)*(1-t)+R.reshape(-1,1,3)*t; F=np.broadcast_to(F,(y+1,b-a,3))+g.normal(0,1.,(y+1,b-a,3)); w=np.minimum(1,np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/10)[None,:,None]; v=np.clip((y-np.arange(y+1))/6,0,1)[:,None,None]
    I[:y+1,a:b]=I[:y+1,a:b]*(1-w*v)+F*w*v; cv2.imwrite(p,np.clip(I+.5,0,255).astype('u1'))
