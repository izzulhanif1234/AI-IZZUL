"""Foto drone Menara MITC -> potongan RGBA dengan bumbung penuh (pergola, papan tanda, antena): alfa dikira daripada beza dengan langit licin, bukan model.
guna: python menara.py WORK   (selepas bahan.py)"""
import sys,cv2,numpy as np
W=sys.argv[1]; im=cv2.imread(W+'/pc/menara2_dpn.jpg').astype('f4')/255; H,w_=im.shape[:2]; s=w_/1600; old=cv2.resize(cv2.imread(W+'/pc/menara2_m.png',0),(w_,H)).astype('f4')/255
y,x=np.mgrid[0:H,0:w_].astype('f4'); Y,X=y/H,x/w_; sky=(cv2.dilate((old>.05).astype('u1'),np.ones((61,61),np.uint8))==0)&(y<420*s)&~((x>560*s)&(x<1060*s)&(y>25*s))
B=np.stack([X**i*Y**j for i in range(5) for j in range(5-i)],-1); k=np.where(sky.ravel())[0][::97]; bg=np.stack([B@np.linalg.lstsq(B.reshape(-1,B.shape[-1])[k],im[...,c].ravel()[k],rcond=None)[0] for c in range(3)],-1)
d=cv2.GaussianBlur(np.abs(im-bg).max(-1),(0,0),.6); a=np.clip((d-.045)/.075,0,1); R=(x>570*s)&(x<1050*s)&(y>30*s)&(y<430*s); t=cv2.morphologyEx((a>.5).astype('u1'),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); n,L,st,_=cv2.connectedComponentsWithStats(t); a=np.where(cv2.dilate((L==1+np.argmax(st[1:,4])).astype('u1'),np.ones((15,15),np.uint8))>0,a,0)
m=np.where(R,np.maximum(a,cv2.erode((old>.9).astype('u1'),np.ones((9,9),np.uint8)).astype('f4')),old)
F=np.where((R&(m>.03))[...,None],np.clip((im-bg*(1-m[...,None]))/np.maximum(m[...,None],.15),0,1),im)          # buang warna langit asal di tepi
def nyah(q,m):
    k=(m>.6).astype('f4')[...,None]; a=q*k; done=k.copy(); o=q.copy()
    for r in(2.5,8,30): b,c=cv2.GaussianBlur(a,(0,0),r),cv2.GaussianBlur(k,(0,0),r)[...,None]; f=(c>.02)*(1-done)*(m[...,None]<.35); o=o*(1-f)+b/np.maximum(c,1e-4)*f; done=np.clip(done+f,0,1)
    return o
F=nyah(F,m); F=F**.74*np.array([1.04,1.02,1.0],'f4'); l=F.mean(-1,keepdims=True); F=np.clip(l+(F-l)*1.12,0,1); cv2.imwrite(W+'/pt/menara.png',np.dstack([(F*255).astype('u1'),(m*255).astype('u1')]))
# peta dalam: bawa kedalaman badan bangunan naik ke bumbung supaya benda halus tak terherot
D=cv2.imread(W+'/pt/menara_d.png',0) if len(sys.argv)<3 else cv2.imread(sys.argv[2],0); D=D.astype('f4')/255; mm=cv2.resize(cv2.erode((old>.9).astype('u1'),np.ones((31,31),np.uint8)).astype('f4'),D.shape[1::-1]); mm=(mm>.9).astype('f4'); o=D*mm; dn=mm.copy()
for r in(2,5,12,30,80): b,c=cv2.GaussianBlur(D*mm,(0,0),r),cv2.GaussianBlur(mm,(0,0),r); f=(c>.01)*(1-dn); o=o+b/np.maximum(c,1e-5)*f; dn=np.clip(dn+f,0,1)
at=np.arange(D.shape[0])[:,None]<D.shape[0]*.5; D=np.where(at,o,D); cv2.imwrite(W+'/pt/menara_d.png',(np.clip(cv2.GaussianBlur(D,(0,0),1.2),0,1)*255).astype('u1')); print('menara siap',im.shape)
