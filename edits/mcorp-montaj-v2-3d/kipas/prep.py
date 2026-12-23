# Sediakan bahan: potongan latar, peta ketinggian, tekstur kipas.  guna: prep.py WORK
import sys, numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFilter
W=sys.argv[1]; A=W+'/a/'; rng=np.random.default_rng(4)
sess=ort.InferenceSession(A+'isnet-general-use.onnx')
def matte(im):
    a=cv2.resize(im[:,:,::-1],(1024,1024)).astype('f4')/255-.5
    m=sess.run(None,{sess.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    return cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
def depth(im):
    d=ort.InferenceSession(W+'/ort/depth.onnx'); i=d.get_inputs()[0]; w,h=1036,518
    x=(cv2.resize(im[:,:,::-1],(w,h)).astype('f4')/255-[.485,.456,.406])/[.229,.224,.225]
    o=np.squeeze(d.run(None,{i.name:x.transpose(2,0,1)[None].astype('f4')})[0]); return cv2.resize((o-o.min())/(o.max()-o.min()),im.shape[1::-1],interpolation=cv2.INTER_CUBIC)
def cut(name,src,box=None):
    im=cv2.imread(src); 
    if box: x0,y0,x1,y1=box; im=im[y0:y1,x0:x1]
    m=matte(im); m=np.clip((m-.3)/.45,0,1); cv2.imwrite(A+name,np.dstack([im,m*255]).astype('u1'))
cut('c_pal.png',A+'pal.png',(180,0,1850,760)); cut('c_mos.png',W+'/wm/MalaccaStraightsMosque.jpg'); cut('c_hq.png',A+'hq.png',(200,650,3500,1950))
# peta sungai (tanpa tulisan) + ketinggian
t=cv2.imread(A+'top.png')[0:780]; d=depth(t); d=d-cv2.GaussianBlur(d,(0,0),160); d=np.clip((d-np.percentile(d,3))/(np.percentile(d,99.5)-np.percentile(d,3)),0,1)
cv2.imwrite(A+'relief.png',(cv2.bilateralFilter(d.astype('f4'),9,.1,5)*65535).astype('u2')); cv2.imwrite(A+'relief_c.jpg',t)
def noise(h,w,s): return cv2.resize(rng.normal(size=(max(2,h//s),max(2,w//s))).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
# kertas emas: kepingan kerajang emas dengan sambungan halus
def gold(w,h,leaf=150,base=(214,160,78)):
    g=np.ones((h,w),'f4')
    for y in range(0,h,leaf):
        for x in range(0,w,leaf): g[y:y+leaf,x:x+leaf]*=1+rng.normal()*.02
    g[::leaf]*=1.12; g[:,::leaf]*=1.12
    g*=1+.03*noise(h,w,90)+.03*noise(h,w,6)+.02*rng.normal(size=(h,w)); return np.clip(g[...,None]*np.array(base,'f4'),0,255)
np.save(A+'gold.npy',gold(4096,2048).astype('u1'))
cv2.imwrite(A+'gold.png',gold(2048,2048)[:,:,::-1])
def panel(w,h,n):   # langit panel emas
    g=gold(w,h,h//7,(226,172,96)); yy=np.linspace(0,1,h)[:,None,None]
    g*=1.08-.25*yy**2
    for k in range(1,n): x=int(w*k/n); g[:,x-2:x+1]*=.35; g[:,x+1:x+9]*=.86
    return g
cv2.imwrite(A+'panel.png',np.clip(panel(3200,1800,14),0,255)[:,:,::-1])
montage=[cv2.imread(A+n,-1) for n in('c_pal.png','c_mos.png','c_hq.png')]
v=[cv2.resize((m[:,:,:3]*(m[:,:,3:]/255.)+np.array([200,60,200])*(1-m[:,:,3:]/255.)).astype('u1'),(800,450)) for m in montage]+[cv2.resize(cv2.cvtColor((d*255).astype('u1'),cv2.COLOR_GRAY2BGR),(800,450))]
cv2.imwrite(A+'chk.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
