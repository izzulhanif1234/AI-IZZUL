"""Topeng objek + penjejakan (kapal, menara) dalam klip AI, supaya cahaya three.js mengelilingi objek dan hilang di belakangnya.
guna: python jejak.py WORK kapal|ts  -> sr/m_X/%04d.png (640x360) + sr/X.json"""
import cv2,numpy as np,sys,os,json,glob
from scipy.ndimage import gaussian_filter1d as gs, median_filter as mf
S,c=sys.argv[1:3]; L=sorted(glob.glob(f'{S}/sr/k_{c}/*.png')); O=f'{S}/sr/m_{c}'; os.makedirs(O,exist_ok=True); R=[]
for p in L:
    I=cv2.imread(p); I=cv2.resize(I,(640,360),interpolation=cv2.INTER_AREA).astype('f4'); b,g,r=cv2.split(I); H,W=b.shape; y,x=np.mgrid[0:H,0:W]
    if c.startswith('kapal'):
        m=((r-b>10)&(r>=g-2)).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); n,Q,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5),np.uint8))); k=1+np.argmax(st[1:,4]); m=m*(Q==k); t=m.sum(0).astype(int); xs=np.where(t>3)[0]; h=np.where((m*(r<140)).sum(1)>40)[0]; ys=np.where(m.sum(1)>0)[0]
        cx=float((m*x).sum()/max(m.sum(),1)); R.append([cx,float(h.max()) if len(h) else np.nan,float(ys.min()),float(np.percentile(np.repeat(np.arange(W),t),1)),float(np.percentile(np.repeat(np.arange(W),t),99))])
    else:
        lo=np.abs(r-b)<34; w=(np.minimum(np.minimum(r,g),b)>120)&lo; q=np.array([0.]*5)
        # batang: jalur putih menegak dekat tengah; cari lajur dengan liputan tertinggi
        col=w[int(H*.45):].mean(0); cc=np.convolve(col,np.ones(13)/13,'same'); cc[:220]=0; cc[420:]=0; kx=int(cc.argmax()); a=kx
        while a>1 and col[a]>.55: a-=1
        z=kx
        while z<W-2 and col[z]>.55: z+=1
        rd=(r>120)&(r-g>55)&(r-b>45)&(np.abs(x-kx)<130); rw=rd.sum(1); ry=np.where(rw>max(14,.45*rw.max()))[0]; R.append([kx,a,z,float(cc.max()),float(ry.min()) if len(ry) else np.nan,float(ry.max()) if len(ry) else np.nan,float(rw.max())]); m=np.zeros((H,W),'u1')
    cv2.imwrite(f'{O}/{os.path.basename(p)}',m*255)
R=np.array(R); json.dump(R.tolist(),open(f'{S}/sr/{c}_mentah.json','w')); print(np.round(R[::20],1))
