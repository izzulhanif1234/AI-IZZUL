"""Ganti kepala menara rekaan AI dengan puncak sebenar (mahkota.mjs).  guna: python puncak.py MASUK.png MAHKOTA.png mk.txt KELUAR.jpg"""
import cv2,numpy as np,sys
I=cv2.imread(sys.argv[1]).astype('f4'); m=cv2.imread(sys.argv[2],-1).astype('f4'); _,ax,ay=open(sys.argv[3]).read().split(); ax,ay=float(ax),float(ay); Y=198; J=I.copy()
for y in range(Y):
    cx=1054-(y-150)*.055; h=50 if y<186 else 42; a,b=int(cx-h),int(cx+h); L=I[max(0,y-2):y+3,a-10:a].mean((0,1)); R=I[max(0,y-2):y+3,b:b+10].mean((0,1)); t=np.linspace(0,1,b-a)[:,None]; t=t*t*(3-2*t); J[y,a:b]=L*(1-t)+R*t
B=J.copy(); B[Y:]=J[Y-1]; B=cv2.GaussianBlur(B,(0,0),3); w=np.zeros(I.shape[:2],'f4'); w[:Y,1000:1108]=1; w=cv2.GaussianBlur(w,(0,0),2); w[Y:]=0; w=w[...,None]; J=J*(1-w)+(B+np.random.default_rng(3).normal(0,1.3,I.shape).astype('f4'))*w
SS=6; Z=1152/965; X0=190; T=np.array([[Z,0,-X0*Z],[0,Z,100*Z]]); J=cv2.warpAffine(J,T,(2048,1152),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)      # tambah langit di atas, buang kabin rekaan di bawah
bl=cv2.GaussianBlur(J,(0,0),14)+np.random.default_rng(5).normal(0,1.2,J.shape); k=np.clip((165-np.arange(1152))/30,0,1)[:,None,None]; J=J*(1-k)+bl*k
hx,hy=1016.5,405.; M=np.array([[1/SS,0,hx-ax],[0,1/SS,hy-ay]]); a=m[...,3:]/255; pre=cv2.GaussianBlur(np.dstack([m[...,:3]*a,a*255]),(0,0),SS*.42); V=cv2.warpAffine(pre,M,(2048,1152),flags=cv2.INTER_LINEAR); f=np.clip((443-np.arange(1152))/11,0,1)[:,None,None]; V=V*f
O=J*(1-V[...,3:]/255)+V[...,:3]*np.array([.98,.99,1.0]); cv2.imwrite(sys.argv[4],np.clip(O,0,255).astype('u1'),[1,95])
