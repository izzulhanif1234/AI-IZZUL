"""Foto sebenar -> potongan RGBA + peta dalam untuk three.js.  python bahan.py WORK"""
import cv2,numpy as np,onnxruntime as ort,sys,os,json
W=sys.argv[1]; O=W+'/pt/'; B=W+'/peta/besar/'; o=ort.SessionOptions(); o.intra_op_num_threads=4; MT=ort.InferenceSession(W+'/a/isnet-general-use.onnx',o); DP=ort.InferenceSession(W+'/ort/depth.onnx',o)
def mat(im): x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255-.5; m=MT.run(None,{MT.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0].squeeze(); return cv2.resize((m-m.min())/(m.max()-m.min()),im.shape[1::-1],interpolation=cv2.INTER_CUBIC)
def dal(im): x=cv2.resize(im,(924,518),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=DP.run(None,{DP.get_inputs()[0].name:x})[0].squeeze(); return cv2.resize((d-d.min())/(d.max()-d.min()),im.shape[1::-1],interpolation=cv2.INTER_CUBIC)
def nyah(im,m):
    s=(m>.88).astype('f4')[...,None]; a=im.astype('f4')*s; w=s.copy(); q=im.astype('f4'); done=s.copy()
    for r in(2.5,8,30): b=cv2.GaussianBlur(a,(0,0),r); c=cv2.GaussianBlur(w,(0,0),r)[...,None]; f=(c>.02)*(1-done); q=q*(1-f)+b/np.maximum(c,1e-4)*f; done=np.clip(done+f,0,1)
    return np.clip(q,0,255)
def besar(im,k):       # naik saiz + tajam halus
    a=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4).astype('f4'); a+=(a-cv2.GaussianBlur(a,(0,0),1.6*k/2))*.75+(a-cv2.GaussianBlur(a,(0,0),6*k/2))*.18; return np.clip(a,0,255).astype('u1')
def neutral(im,bgr=(1,1,1),g=1.,sat=1.): a=(im.astype('f4')/255)**g*np.array(bgr,'f4'); l=a.mean(-1,keepdims=True); return (np.clip(l+(a-l)*sat,0,1)*255).astype('u1')
def simpan(n,im,m,d=None):
    cv2.imwrite(O+n+'.png',np.dstack([nyah(im,m).astype('u1'),(np.clip(m,0,1)*255).astype('u1')]))
    if d is not None: cv2.imwrite(O+n+'_d.png',(cv2.resize(np.clip(d,0,1),(480,int(480*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)*255).astype('u1'))
    print(n,im.shape)
def langit(im,d,had=.16):  # topeng langit: cerah/biru, jauh, bersambung ke tepi atas
    a=im.astype('f4')/255; v=a.max(-1); biru=a[...,0]-a[...,1]; hij=a[...,1]-a[...,0]; s=((v>.62)&(hij<.06)&(d<had)).astype('u1'); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((3,3))); n,L=cv2.connectedComponents(s); ok=np.unique(L[0]); t=np.isin(L,ok[ok>0]).astype('u1'); t|=((d<had*.8)&(v>.7)&(hij<.05)).astype('u1'); return 1-cv2.GaussianBlur(cv2.dilate(t,np.ones((2,2),np.uint8)).astype('f4'),(0,0),1.0)
im=cv2.imread(B+'24212207641.jpg'); b=besar(im,2.5); d=dal(im); D=cv2.resize(d,b.shape[1::-1],interpolation=cv2.INTER_CUBIC); simpan('istana',b,langit(b,D),d)
im=cv2.imread(B+'35846466695.jpg'); b=besar(im,2.5); m=cv2.resize(mat(im),b.shape[1::-1],interpolation=cv2.INTER_CUBIC); m=np.clip((m-.35)/.4,0,1); m[int(.822*m.shape[0]):]=0; simpan('masjid',neutral(b,(1,1,1),.92,1.02),m,dal(im))
im=cv2.imread(W+'/pc/menara2_dpn.jpg'); m=cv2.imread(W+'/pc/menara2_m.png',0).astype('f4')/255; m=cv2.resize(m,im.shape[1::-1]); simpan('menara',neutral(im,(1.04,1.02,1.0),.74,1.12),m,dal(cv2.imread(W+'/pc/menara2.jpg')))
im=cv2.imread(W+'/pc/hero_dpn.jpg'); m=cv2.resize(cv2.imread(W+'/pc/hero_m.png',0),im.shape[1::-1]).astype('f4')/255; simpan('hero',neutral(im,(1.04,1.02,1.0),.74,1.12),m,dal(cv2.imread(W+'/pc/hero.jpg')))
def poli(n,f,P,bgr,g,sat,k=1,campur=True):
    im=cv2.imread(W+'/pc/k/'+f+'.jpg'); h,w=im.shape[:2]; m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[(np.array(P)*[w/1000,h/1000]).astype(int)],255,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),1.3).astype('f4')/255
    if campur: m*=np.clip((mat(im)-.2)/.5,0,1)
    simpan(n,neutral(im,bgr,g,sat),m,dal(im))
P=lambda *a:[(x/640*1000,y/360*1000) for x,y in a]
poli('p_faix','faix/030',P((36,360),(60,290),(92,212),(140,140),(200,90),(260,62),(312,51),(372,71),(432,106),(492,166),(542,236),(576,300),(588,352),(500,356),(300,350),(120,356)),(1,1.0,1.02),.80,1.0,campur=False)
poli('p_gtp','tapak/050',P((158,216),(212,180),(211,108),(232,91),(357,86),(449,98),(470,140),(500,240),(390,264),(163,230)),(1.12,1.02,.95),.82,1.02,campur=False)
poli('p_mip','mipatas/040',P((266,126),(400,112),(594,92),(596,190),(594,300),(470,264),(360,238),(266,207)),(1.42,1.12,.95),.66,.86,campur=False)
poli('p_maya','maya/040',P((82,132),(180,120),(285,118),(372,108),(430,96),(505,104),(565,138),(638,150),(638,236),(560,246),(430,286),(330,303),(230,282),(180,252),(165,212),(188,190),(150,178)),(1.60,1.14,.90),.62,.82,campur=False)
poli('p_tren','tren/030',P((195,168),(210,140),(262,122),(300,108),(362,76),(408,38),(490,20),(560,0),(640,0),(640,34),(520,86),(450,126),(348,214),(292,304),(283,328),(196,324)),(1.10,1.02,.96),.74,.98,campur=False)
for n,f,bgr,g,s in(('j_mip','mipatas/040',(1.42,1.12,.95),.66,.86),('j_tren','tren/030',(1.10,1.02,.96),.74,.98),('j_faix','faix/030',(1,1,1.02),.8,1.),('j_gtp','tapak/050',(1.12,1.02,.95),.82,1.02),('j_maya','maya/040',(1.6,1.14,.9),.62,.82)): cv2.imwrite(O+n+'.jpg',neutral(cv2.imread(W+'/pc/k/'+f+'.jpg'),bgr,g,s),[1,95])
# klip projek bergerak, warna siang yang sama
from concurrent.futures import ThreadPoolExecutor as TP
import os,glob
for n,f,bgr,g,s in(('mip','mipatas',(1.42,1.12,.95),.66,.86),('tren','tren',(1.10,1.02,.96),.74,.98),('faix','faix',(1,1,1.02),.8,1.),('gtp','tapak',(1.12,1.02,.95),.82,1.02),('maya','maya',(1.6,1.14,.9),.62,.82)):
    os.makedirs(O+'k/'+n,exist_ok=True); L=sorted(glob.glob(W+'/pc/k/'+f+'/*.jpg'))
    with TP(4) as p: list(p.map(lambda q:cv2.imwrite(O+'k/%s/%03d.jpg'%(n,q[0]),neutral(cv2.resize(cv2.imread(q[1]),(1280,720),interpolation=cv2.INTER_AREA),bgr,g,s),[1,93]),enumerate(L)))
    print('klip',n,len(L))
