"""Klip digred (1080p30), Masjid Selat, SDF angka dan anak panah, lapisan logo, muzik.  sedia.py WORK -> WORK/pc/"""
import sys,os,json,shutil,subprocess,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
W=sys.argv[1]; O=W+'/pc/'; M='/home/user/AI-IZZUL/edits/mcorp-montaj-v2/public/'; C=M+'clips/'; Lw=np.array([.0722,.7152,.2126],'f4')
# nama: (fail, mula, bingkai, dedahan, (potongan x,y,lebar pecahan), hangat)
K=dict(laut=(W+'/src/pulau.mp4',78.3,90,.62,(.43,.05,.545),.5),bot=(C+'geo_boat.mp4',1.95,50,.78,(0,0,1),.45),faix=(C+'faix_arch.mp4',0,88,.80,(0,0,1),.5),dewan=(C+'faix_hall.mp4',0,100,.95,(0,0,1),.3),ramai=(C+'karn_crowd.mp4',0,110,1.0,(0,0,1),.25),tvet=(C+'karn_entrance.mp4',0,100,.95,(0,0,1),.2),
 pagar=(C+'mip_gate.mp4',0,110,.95,(0,0,1),.4),tren=(C+'mip_train.mp4',0,110,.90,(0,0,1),.4),pelabuhan=(C+'mip_port.mp4',0,100,.95,(0,0,1),.4),mipatas=(C+'mip_aerial.mp4',0,100,.92,(0,0,1),.4),maya=(C+'maya_aerial.mp4',0,100,.92,(0,0,1),.3),
 kedai=(W+'/dr/v/349.mp4',2,120,.52,(0,0,1),.7),rangka=(W+'/dr/v/350.mp4',2,120,.52,(0,0,1),.7),jalan=(W+'/dr/v/356.mp4',3,120,.52,(0,0,1),.7),tapak=(W+'/dr/v/346.mp4',1,120,.50,(0,0,1),.7),anjung=(W+'/raw/m52.mp4',2,120,.55,(0,0,1),.6),papan=(W+'/h/0246.mp4',1,110,.55,(0,0,1),.6),atas=(W+'/raw/m56.mp4',2,120,.55,(0,0,1),.6))
def gred(a,e,h):                       # sinema: bayang teal gelap, sorotan hangat, kontras, cahaya dari kanan atas
    H,w=a.shape[:2]; x=(a.astype('f4')/255)**2.2*e; l=(x@Lw)[...,None]; x=np.clip(l+(x-l)*1.10,0,None); xx=np.linspace(0,1,w)[None,:,None]; yy=np.linspace(0,1,H)[:,None,None]
    L=1-.30*h*yy**1.6*(1-.4*xx)+.42*h*np.exp(-((xx-1)**2/.35+(yy-.0)**2/.30)); hot=np.array([.74,.98,1.26],'f4'); cool=np.array([1.20,1.0,.80],'f4'); t=np.clip((l-.05)/.45,0,1); t=t*t*(3-2*t); x=x*L*(cool*(1-t)+hot*t)**(.55+.45*h)
    x=x/(1+x*.30)*1.30; y=np.clip(x,0,1)**(1/2.2); return y+(y-.5)*.22*(1-np.abs(2*y-1)*.6)
def simpan(p,y): cv2.imwrite(p,(np.clip(y,0,1)*255).astype('u1'),[1,93])
def klip(n):
    f,t,N,e,(x,y,s),h=K[n]; d=O+'k/'+n; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-vf',f'fps=30,crop=iw*{s}:ih*{s}:iw*{x}:ih*{y},scale=1920:1080:flags=lanczos','-frames:v',str(N),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); i=0; Z=1920*1080*3
    while len(b:=p.stdout.read(Z))==Z: simpan(f'{d}/{i:03d}.jpg',gred(np.frombuffer(b,'u1').reshape(1080,1920,3),e,h)); i+=1
    return n,i
def buang(a):                         # buang tanda '+' grafik asal di atas kubah
    a=a.copy(); h,w=a.shape[:2]; x0,x1,y0,y1=int(.36*w),int(.44*w),int(.43*h),int(.54*h); r=a[y0:y1,x0:x1]; g=r.astype('f4').min(2); e=g-cv2.medianBlur(r,15).astype('f4').min(2); m=cv2.dilate((e>22).astype('u1'),np.ones((3,3),'u1')); a[y0:y1,x0:x1]=cv2.inpaint(r,m,4,cv2.INPAINT_TELEA); return a
def pegun():
    v=subprocess.run(['ffmpeg','-v','error','-ss','82.3','-i',W+'/src/pulau.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; a=np.frombuffer(v,'u1').reshape(1080,1920,3)[196:196+712,456:456+1266]
    a=buang(a); a=cv2.resize(a,(2560,1440),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.5,cv2.GaussianBlur(a,(0,0),2.2),-.5,0); simpan(O+'selat.jpg',gred(a,.80,.7))
    for n,f in(('mhh','mhh_pecah'),('gtp','gtp_ribbon')):
        a=cv2.imread(M+f'img/{f}.jpg'); h,w=a.shape[:2]; q=int(w*9/16); y=(h-q)//2; simpan(O+n+'.jpg',gred(cv2.resize(a[y:y+q],(1920,1080),interpolation=cv2.INTER_CUBIC),.86,.3))
def sdf(m,j,k):                        # topeng besar -> medan jarak 8-bit (128 = tepi, j piksel = penuh)
    d=cv2.distanceTransform((m>127).astype('u1'),cv2.DIST_L2,5)-cv2.distanceTransform((m<=127).astype('u1'),cv2.DIST_L2,5); d=cv2.resize(d.astype('f4'),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); return np.clip(128+d/j*127,0,255).astype('u1')
def bentuk():
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype(W+'/kp/tx/M.ttf',1900); f.set_variation_by_axes([780]); J={}
    for c in '206': 
        im=Image.new('L',(2048,2048)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); w,h=b[2]-b[0],b[3]-b[1]; d.text(((2048-w)/2-b[0],(2048-h)/2-b[1]),c,font=f,fill=255); cv2.imwrite(O+f'd{c}.png',sdf(np.array(im),120,2)); J[c]=[w/2048,h/2048]
    a=cv2.imread(M+'img/logo.png',cv2.IMREAD_UNCHANGED); k=a.shape[1]/1100; b,g,r=[a[:,:,i].astype(int) for i in range(3)]; al=a[:,:,3]; H,w=al.shape; Yy,Xx=np.mgrid[0:H,0:w]/k; mer=(r>g+45)&(r>b+45); put=np.minimum(np.minimum(r,g),b); pt=np.clip((246-put)/30.,0,1); bawah=(Yy>588)&(Xx>405)
    L=dict(garis=mer&((Xx<425)|(Yy<485)),mcorp=mer&(Xx>=425)&(Yy>=485),panah=~mer&~bawah&(Yy<650),teks=~mer&(bawah|(Yy>=650)))
    for n,q in L.items(): z=a.copy(); z[...,3]=(al*pt*q).astype('u1'); cv2.imwrite(O+f'l_{n}.png',z)
    json.dump(dict(angka=J,logo=[w,H]),open(O+'bentuk.json','w')); return J
if __name__=='__main__':
    if len(sys.argv)>2: pegun(); bentuk(); sys.exit()
    os.makedirs(O+'k',exist_ok=True); pegun(); print(bentuk())
    for f in('intro.wav','ending.wav','beat.json'): shutil.copy(W+'/kf2/'+f,O+f)
    with ProcessPoolExecutor(4) as p: print(list(p.map(klip,K)))
