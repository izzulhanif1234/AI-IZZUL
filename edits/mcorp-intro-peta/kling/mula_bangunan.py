import cv2,numpy as np,sys
S=sys.argv[1]; p=cv2.imread(S+'/pt/menara.png',-1).astype('f4')/255; H,W=p.shape[:2]; F,m=p[...,:3],p[...,3:]
# langit sebenar (HDR Poly Haven) -> pandangan kamera
E=cv2.imread(S+'/peta/hdr/kloofendal_48d_partly_cloudy_puresky.hdr',-1).astype('f4'); eh,ew=E.shape[:2]
yaw=float(sys.argv[2])*np.pi/180; pit=6*np.pi/180; f=W/2/np.tan(30*np.pi/180)
y,x=np.mgrid[0:H,0:W].astype('f4'); X=(x-W/2)/f; Y=-(y-H*.62)/f; Z=np.ones_like(X); Y,Z=Y*np.cos(pit)+Z*np.sin(pit),Z*np.cos(pit)-Y*np.sin(pit)
lon=np.arctan2(X,Z)+yaw; lat=np.arctan2(Y,np.hypot(X,Z)); L=cv2.remap(E,((lon/(2*np.pi)+.5)%1*ew).astype('f4'),((.5-lat/np.pi)*eh).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
L=np.maximum(L,0)*.95; L=(L*(2.51*L+.03))/(L*(2.43*L+.59)+.14); L=np.clip(L,0,1)**(1/2.2)
# nyah jerebu: tolak cahaya berselerak (saluran gelap) yang licin, kemudian neutralkan rona kuning
mm=(m[...,0]>.9).astype('f4'); s=8; f_=cv2.resize(F,(W//s,H//s),interpolation=cv2.INTER_AREA); ms=cv2.resize(mm,(W//s,H//s))
D=[]
for c in range(3):
    d=np.where(ms>.9,f_[...,c],1); d=cv2.erode(d,np.ones((19,19))); d=np.where(d>.95,0,d); w=(d>0).astype('f4'); D.append(cv2.GaussianBlur(d,(0,0),14)/np.maximum(cv2.GaussianBlur(w,(0,0),14),1e-3))
D=cv2.resize(np.stack(D,-1),(W,H)); D=np.clip(D-.035,0,.45)*.8; G=np.clip((F-D)/(1-D),0,1)
g=G**.76*np.array([1.03,1.0,1.0],"f4")*1.17; l=g.mean(-1,keepdims=True); g=l+(g-l)*1.18; g=g-.12*g*(1-g)*(1-2*g)*-1
h=cv2.cvtColor(np.clip(g,0,1),cv2.COLOR_BGR2HSV); H_,S_=h[...,0],h[...,1]; tp=lambda a,b,v:np.clip((v-a)/(b-a),0,1)
yy=np.mgrid[0:H,0:W][0]/H; daun=tp(18,26,H_)*(1-tp(62,75,H_))*tp(.12,.28,S_)*tp(.38,.44,yy)*(1-tp(.70,.76,yy)); h[...,0]=H_+daun*np.clip(78-H_,0,60)*.42; h[...,1]=S_*(1-.12*daun)     # pokok oren -> hijau
ungu=tp(195,215,H_)*(1-tp(300,330,H_))*(1-tp(.22,.35,S_)); h[...,1]*=1-.72*ungu                                                          # dinding ungu -> neutral
g=cv2.GaussianBlur(cv2.cvtColor(h.astype('f4'),cv2.COLOR_HSV2BGR),(0,0),.6)
g=np.where(g>.8,.8+(1-np.exp(-(g-.8)/.2))*.2,g); cv2.imwrite(S+'/omni/b_dpn.png',(np.dstack([np.clip(g,0,1),m])*255+.5).astype('u1')); O=np.clip(g*m+L*(1-m),0,1)
O=cv2.resize(O,(1920,1080),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(O,(0,0),1.1); O=np.clip(O+(O-b)*.35,0,1); cv2.imwrite(sys.argv[3],(O*255).astype('u1'),[1,96])
