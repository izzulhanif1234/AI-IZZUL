"""Bahan laut senja: langit HDR 4K, tekstur ombak FFT, potongan latar projek (isnet) + kedalaman.  bahan.py WORK apa..."""
import sys,os,json,cv2,numpy as np
W=sys.argv[1]; O=W+'/pl/'; P=W+'/pc/'
def langit():
    a=cv2.imread(P+'langit/the_sky_is_on_fire.hdr',-1); h,w=a.shape[:2]; TH,TW=1024,4096          # hanya hemisfera atas; ufuk diangkat 5.5 darjah melepasi bandar
    e=np.linspace(90,0,TH,dtype='f4')[:,None]*np.ones((1,TW),'f4'); src=5.2+e*(90-5.2)/90; x=np.linspace(0,w,TW,endpoint=False,dtype='f4')[None]*np.ones((TH,1),'f4'); b=cv2.remap(a,x,((90-src)/180*h).astype('f4'),cv2.INTER_AREA,borderMode=cv2.BORDER_WRAP)
    f=np.vstack([b,b[::-1]]); cv2.imwrite(O+'langit.hdr',np.clip(f,0,60)); l=cv2.GaussianBlur(b.mean(2),(0,0),6); y,x=np.unravel_index(l.argmax(),l.shape); print('matahari azimut',360*x/TW-180,'tinggi',90-90*y/TH)
def ombak():
    n=512; rng=np.random.default_rng(3); k=np.fft.fftfreq(n)*n; kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1; ang=np.arctan2(ky,kx); s=np.exp(-(4.5/K)**2)/K**1.75*(.35+np.cos(ang-.6)**2)*np.exp(-(K/150)**2); s[0,0]=0; H=np.fft.ifft2(s*np.exp(2j*np.pi*rng.random((n,n)))); kxx=2j*np.pi*kx; kyy=2j*np.pi*ky; sf=np.fft.fft2(H.real); gx=np.fft.ifft2(sf*kxx).real; gy=np.fft.ifft2(sf*kyy).real; r=np.sqrt((gx**2+gy**2).mean()); gx/=r; gy/=r; hh=H.real/H.real.std()
    cv2.imwrite(O+'ombak.png',np.dstack([np.clip(128+hh*32,0,255),np.clip(128+gy*32,0,255),np.clip(128+gx*32,0,255)]).astype('u1'))
def sesi(f):
    import onnxruntime as ort; o=ort.SessionOptions(); o.intra_op_num_threads=2; return ort.InferenceSession(f,o,providers=['CPUExecutionProvider'])
MT=DP=None
def topeng(im):
    global MT; MT=MT or sesi(W+'/a/isnet-general-use.onnx'); x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255-.5; m=MT.run(None,{MT.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0].squeeze(); m=(m-m.min())/(m.max()-m.min()); m=cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_CUBIC); return np.clip((m-.12)/.76,0,1)
def dalam(im):
    global DP; DP=DP or sesi(W+'/ort/depth.onnx'); x=cv2.resize(im,(924,518),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=DP.run(None,{DP.get_inputs()[0].name:x})[0].squeeze(); return (d-d.min())/(d.max()-d.min())
def nyah(im,m):                       # buang warna latar di tepi: isi luar topeng dengan warna dalam
    s=(m>.85).astype('f4')[...,None]; a=im.astype('f4')*s; w=s.copy(); o=im.astype('f4'); done=s.copy()
    for r in(3,9,31): b=cv2.GaussianBlur(a,(0,0),r); c=cv2.GaussianBlur(w,(0,0),r)[...,None]; q=b/np.maximum(c,1e-4); f=(c>.02)*(1-done); o=o*(1-f)+q*f; done=np.clip(done+f,0,1)
    return np.clip(o,0,255).astype('u1')
def simpan(n,im,m,pot=None): 
    if pot: x0,y0,x1,y1=pot; im=im[y0:y1,x0:x1]; m=m[y0:y1,x0:x1]
    cv2.imwrite(n+'.png',np.dstack([nyah(im,m),(m*255).astype('u1')]))
def pegun():
    J={}
    for n,f,i in(('faix','faix',30),('maya','maya',40),('mip','mipatas',40),('gtp','tapak',50),('kereta','tren',30)):
        im=cv2.imread(P+f'k/{f}/{i:03d}.jpg'); m=topeng(im); d=dalam(im); simpan(O+n,im,m); cv2.imwrite(O+n+'_d.png',(cv2.resize(d,(480,270))*255).astype('u1')); y,x=np.where(m>.5); J[n]=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
    im=cv2.imread(P+'menara_dpn.jpg'); a=cv2.imread(P+'menara_m.png',0)/255.; d=dalam(im); cv2.imwrite(O+'menara_d.png',(cv2.resize(d,(480,270))*255).astype('u1')); m2=topeng(im); cv2.imwrite(O+'menara_uji.jpg',cv2.resize((im*m2[...,None]+np.array([200,60,200])*(1-m2[...,None])).astype('u1'),(1280,720))); print(J)
def klip(n,a,b,pot=None):
    os.makedirs(O+'k/'+n,exist_ok=True); s=[]
    for i in range(a,b):
        im=cv2.imread(P+f'k/{n}/{i:03d}.jpg'); m=topeng(im); y,x=np.where(m>.5); s.append([float(x.mean()),float(y.mean()),int(x.min()),int(y.min()),int(x.max()),int(y.max())]) if len(x) else s.append(None); im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA); m=cv2.resize(m,(1280,720),interpolation=cv2.INTER_AREA); simpan(O+f'k/{n}/{i-a:03d}',im,m)
    json.dump(s,open(O+f'k/{n}.json','w')); print(n,s[0],s[-1])
def menara():
    im=cv2.imread(P+'menara_dpn.jpg'); a=cv2.imread(P+'menara_m.png',0)/255.; h,w=im.shape[:2]; d=dalam(cv2.resize(cv2.imread(P+'menara.jpg'),(1920,1080))); cv2.imwrite(O+'menara_d.png',(cv2.resize(d,(480,270))*255).astype('u1')); D=cv2.resize(d,(w,h)); rg=np.random.default_rng(5); n=cv2.resize(rg.random((60,107)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(rg.random((200,356)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.4; x=np.linspace(0,1,w)[None]; y=np.linspace(0,1,h)[:,None]
    m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[(np.array([[0,0],[1,0],[1,.765],[.86,.775],[.70,.785],[.62,.80],[.55,.815],[.40,.83],[.20,.845],[0,.85]])*[w,h]).astype('i4')],255); m=cv2.GaussianBlur(m.astype('f4')/255,(0,0),7)
    pokok=np.clip((D-.52)/.05,0,1); ki=np.where((x<.150)&(y<.70),pokok,1.); atas=.50+np.clip((x-.80)/.20,0,1)**1.4*.24+(n-.5)*.05; kr=np.where(x<.13,np.clip((y-(.49+np.clip(1-x/.13,0,1)**2.2*.26+(n-.5)*.06))/.010,0,1),1.); ka=np.where(x>.70,np.clip((y-atas)/.010,0,1),1.); lo=np.clip((.79+.0*x-y)/.02,0,1); tk=np.clip((x-.004-(n-.5)*.03-np.clip(y-.60,0,1)*.0)/.006,0,1)
    cv2.imwrite(O+'menara.png',np.dstack([im,(m*a*ki*kr*ka*tk*255).astype('u1')]))
def pulau():
    J={}                          # projek udara -> jaringan 3D sebenar: kedalaman monokular dipadankan dengan satah tanah
    for n,f,i,pit,fov,had in(('maya','maya',40,22,66,(.07,.985,.26,1)),('mip','mipatas',40,16,66,(.39,.95,.18,.86)),('gtp','tapak',50,25,70,(.27,.80,.23,.90))):
        im=cv2.imread(P+f'k/{f}/{i:03d}.jpg'); m=topeng(im); d=dalam(im); nx,ny=320,180; hh,ww=m.shape; X=np.linspace(0,1,ww)[None]; Yy=np.linspace(0,1,hh)[:,None]; sf=lambda v,a:np.clip((v-a)/.02,0,1); m=m*sf(X,had[0])*sf(-X,-had[1])*sf(Yy,had[2])*sf(-Yy,-had[3]); lb=cv2.connectedComponentsWithStats((m>.4).astype('u1')); q=lb[1]==1+lb[2][1:,4].argmax(); m*=cv2.dilate(q.astype('u1'),np.ones((9,9),'u1')); simpan(O+n,im,m)
        dg=cv2.resize(cv2.GaussianBlur(d.astype('f4'),(0,0),.8),(nx,ny),interpolation=cv2.INTER_AREA); mg=cv2.resize(m.astype('f4'),(nx,ny),interpolation=cv2.INTER_AREA); t=np.tan(np.radians(fov/2)); u,v=np.meshgrid((np.arange(nx)+.5)/nx,(np.arange(ny)+.5)/ny); xc=(u-.5)*2*t; yc=(.5-v)*2*t*9/16; p=np.radians(pit); G=np.sin(p)-yc*np.cos(p); k=mg>.6; w=np.ones(k.sum()); A=np.stack([dg[k],np.ones(k.sum())],1)
        for _ in range(25): c=np.linalg.lstsq(A*w[:,None],G[k]*w,rcond=None)[0]; r=A@c-G[k]; s=np.abs(r).mean()*.6+1e-6; w=np.where(r>0,1/(1+(r/s)**2),1.)
        iz=np.maximum(c[0]*dg+c[1],G*.98); z=1/np.maximum(iz,.05); wy=1-z*G; wx=z*xc; wz=-z*(np.cos(p)+yc*np.sin(p)); cx=np.average(wx[k]); cz=np.average(wz[k]); print(n,'alfa',c,'tinggi maks',np.percentile(wy[k],99),'lebar',np.ptp(wx[k]),'dalam',np.ptp(wz[k]),'pusat',cx,cz); J[n]=[float(cx),float(cz)]; json.dump(J,open(O+'pulau.json','w')); np.stack([wx-cx,wy,wz-cz],-1).astype('f4').tofile(O+n+'.bin')
def faix():
    a=cv2.imread(O+'faix.png',-1); h,w=a.shape[:2]; m=a[...,3]; y,x=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]; m[(x>.765)&(y<.435+(x-.775)*1.55)]=0; m[(x<.098)&(y<.77)]=0; lb=cv2.connectedComponentsWithStats((m>90).astype('u1')); q=lb[1]==1+lb[2][1:,4].argmax(); m*=cv2.dilate(q.astype('u1'),np.ones((5,5),'u1')); a[...,3]=m; cv2.imwrite(O+'faix.png',a)
def logo():                           # plat logo: garis luar sebenar (termasuk jidar putih), muka warna rasmi
    a=cv2.imread('/home/user/AI-IZZUL/edits/mcorp-montaj-v2/public/img/logo.png',-1); al=cv2.GaussianBlur(a[...,3],(0,0),2.5); al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(75,75))); h,w=al.shape; c,_=cv2.findContours((cv2.dilate(al,np.ones((9,9),'u1'))>127).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); L=[cv2.approxPolyDP(x,2.2,True)[:,0].tolist() for x in c if cv2.contourArea(x)>4000]; k=a[...,3:]/255.; b=a[...,:3]*k+255*(1-k); cv2.imwrite(O+'logo.jpg',b,[1,96]); json.dump(dict(w=w,h=h,p=L),open(O+'logo.json','w')); print('logo',w,h,len(L),[len(x) for x in L])
E={'menara':menara,'pulau':pulau,'faix':faix,'logo':logo,'langit':langit,'ombak':ombak,'pegun':pegun,'bot':lambda:klip('bot',0,50),'tren1':lambda:klip('tren',0,55),'burung':lambda:klip('pelabuhan',0,70)}
for a in sys.argv[2:]: E[a]()
