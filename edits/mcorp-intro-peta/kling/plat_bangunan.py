"""Foto dron sebenar Menara MITC -> bingkai bergerak (paralaks ikut peta dalam) dengan langit HDR berasingan. Tiada tepi pudar: foto sentiasa melepasi bingkai.
guna: python plat_bangunan.py WORK intro|ending i/n [bingkai,...]"""
import cv2,numpy as np,sys,os
S,film,sh=sys.argv[1:4]; i,n=map(int,sh.split('/')); cv2.setNumThreads(1); W,H=1920,1080; O=f'{S}/plat/b_{film}'; os.makedirs(O,exist_ok=True); L_=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else None
F=cv2.imread(S+'/omni/b_dpn.png',-1).astype('f4')/255; FH,FW=F.shape[:2]; k=FW/1920; D=cv2.imread(S+'/pt/menara_d.png',0).astype('f4')/255; D=cv2.resize(cv2.GaussianBlur(D,(0,0),7),(960,540),interpolation=cv2.INTER_CUBIC)
Pm=np.dstack([F[...,:3]*F[...,3:],F[...,3]]); E=cv2.imread(S+'/peta/hdr/kloofendal_48d_partly_cloudy_puresky.hdr',-1).astype('f4'); eh,ew=E.shape[:2]
q=np.quantile(D,[.02,.98]); inv=lambda d:1/250+(1/42-1/250)*np.clip((d-q[0])/(q[1]-q[0]),0,1); I=inv(D).astype("f4"); f=1663.; ZT=1/float(I[230:300,440:500].mean())      # songsang jarak; menara = ZT meter
y,x=np.mgrid[0:H,0:W].astype('f4'); X0,Y0=950.,62.             # paksi menara, puncak bumbung dalam foto (ukuran 1920)
jd=lambda a,b,u:a+(b-a)*u; hal=lambda u:u*u*(3-2*u)
def bingkai(u,film):
    if film=='intro': tx,z,ty,cx=jd(-1.5,1.1,u),jd(1.10,1.27,u),jd(92,62,u),jd(985,955,u)
    else: tx,z,ty,cx=jd(1.3,-1.2,u),jd(1.27,1.10,u),jd(62,92,u),jd(950,980,u)
    xs=((x-cx)/z+X0).astype("f4"); ys=((y-ty)/z+Y0).astype("f4"); sx=xs.copy()
    for _ in range(6): d=cv2.remap(I,sx/2,np.clip(ys/2,0,539),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); sx=(xs+f*tx*(d-1/ZT)).astype("f4")
    g=cv2.remap(Pm,(sx+.5)*k-.5,(ys+.5)*k-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); luar=(ys<1); g[luar]=0
    fk=f*(1+(z-1)*.35); X=(x-W/2+f*tx/ZT)/fk; Y=-(y-H*.66)/fk; p=.10; Z=np.cos(p)-Y*np.sin(p); Y=Y*np.cos(p)+np.sin(p); lon=np.arctan2(X,Z)+np.radians(150+1.2*u*(1 if film=='intro' else -1)); lat=np.arctan2(Y,np.hypot(X,Z))
    L=cv2.remap(E,((lon/(2*np.pi)+.5)%1*ew).astype('f4'),((.5-lat/np.pi)*eh).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); L=np.maximum(L,0)*.95; L=np.clip((L*(2.51*L+.03))/(L*(2.43*L+.59)+.14),0,1)**(1/2.2)
    o=np.clip(g[...,:3]+L*(1-np.clip(g[...,3:],0,1)),0,1); b=cv2.GaussianBlur(o,(0,0),1.0); return np.clip(o+(o-b)*.30,0,1), float(sx.min()),float(sx.max()),float(ys.max())
A,Zf=(480,680) if film=='intro' else (0,130)
for fr in (L_ or range(A,Zf))[i::n]:
    o,a,b,c=bingkai((fr-A)/(Zf-A),film); cv2.imwrite(f'{O}/{fr:04d}.jpg',(o*255+.5).astype('u1'),[1,95])
    if a<0 or b>1919 or c>1079: print('TEPI',fr,round(a),round(b),round(c))
