# kemasan akhir: cahaya lembut, vignet, butiran filem.  siap.py WORK OUT
import sys,os,cv2,numpy as np
from PIL import Image
W,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
SET=[('i%d'%i,'Intro_%d'%i) for i in range(1,7)]+[('e%d'%i,'Ending_%d'%i) for i in range(1,5)]      # tiada teks di bawah (permintaan pengguna)
for n,o in SET:
    p=f'{W}/kp/fin/{n}.png'
    if not os.path.exists(p): continue
    a=cv2.imread(p)[:,:,:3]; a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC).astype('f4')/255
    if n=='e4': a=cv2.warpAffine(a,np.float32([[1,0,0],[0,1,42]]),(1920,1080),borderMode=cv2.BORDER_REPLICATE)     # logo ke tengah
    L=a**2.2; h=np.clip(L-.45,0,None); g=sum(cv2.GaussianBlur(h,(0,0),q) for q in(6,18,50))*.20; L=L+g; a=np.clip(L,0,1)**(1/2.2); y,x=np.mgrid[-1:1:1080j,-1:1:1920j]; v=1-.26*np.clip((x*x*.8+y*y*.9)/1.7,0,1)**1.6; a*=v[...,None]
    a=np.clip(a+np.random.default_rng(1).normal(0,.007,(1080,1920,1)),0,1); im=Image.fromarray((a[:,:,::-1]*255).astype('u1'))
    im.save(f'{OUT}/{o}.jpg',quality=95)
