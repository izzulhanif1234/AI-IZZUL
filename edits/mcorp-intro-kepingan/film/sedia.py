"""Sediakan bahan filem: bingkai klip (digred), label, bentuk huruf dan logo, muzik.  sedia.py WORK -> WORK/kf2"""
import sys,os,json,subprocess,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
W=sys.argv[1]; O=W+'/kf2/'; M='/home/user/AI-IZZUL/edits/mcorp-montaj-v2/'; C=M+'public/clips/'
K=dict(faix=(C+'faix_arch.mp4',0,.95),tangga=(C+'faix_stairs.mp4',0,1.05),bot=(C+'geo_boat.mp4',0,.80),pulau=(C+'geo_aerial.mp4',0,.62),ramai=(C+'karn_crowd.mp4',0,1.1),tvet=(C+'karn_entrance.mp4',0,1.0),pagar=(C+'mip_gate.mp4',0,1.),tren=(C+'mip_train.mp4',0,1.),maya=(C+'maya_aerial.mp4',0,1.),
 tapak=(W+'/dr/v/346.mp4',1,.72),rangka=(W+'/dr/v/350.mp4',2,.74),kedai=(W+'/dr/v/349.mp4',2,.74),jalan=(W+'/dr/v/356.mp4',3,.72),porch=(W+'/raw/m52.mp4',3,.80),papan=(W+'/h/0246.mp4',1,.80))
def gred(a,e,kon=1.16,sat=1.10):
    x=(a.astype('f4')/255)**2.2*e; l=x@np.array([.0722,.7152,.2126],'f4'); x=np.clip(l[...,None]+(x-l[...,None])*sat,0,None); x=x/(1+x*.3)*1.3; y=np.clip(x,0,1)**(1/2.2); y=y+(y-.5)*(kon-1)*(1-np.abs(2*y-1)*.5); b=np.clip(1-l/.22,0,1)[...,None]*.045; y=y+b*np.array([.9,.1,-.4],'f4'); return (np.clip(y,0,1)*255).astype('u1')
def klip(n):
    f,t,e=K[n]; d=O+'k/'+n; os.makedirs(d,exist_ok=True); p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-vf','fps=30,scale=1280:720:flags=lanczos','-frames:v','104','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); i=0
    while True:
        b=p.stdout.read(1280*720*3)
        if len(b)<1280*720*3: break
        cv2.imwrite(f'{d}/{i:03d}.jpg',gred(np.frombuffer(b,'u1').reshape(720,1280,3),e),[1,90]); i+=1
    return n,i
def bentuk():
    from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from fontTools.pens.basePen import decomposeQuadraticSegment
    f=instantiateVariableFont(TTFont(W+'/kp/tx/M.ttf'),{'wght':800}); g=f.getGlyphSet(); cm=f.getBestCmap(); D={}
    for c in '206': 
        p=DecomposingRecordingPen(g); g[cm[ord(c)]].draw(p); v=[]
        for o,a in p.value:
            if o=='qCurveTo': v+=[['qCurveTo',[list(q) for q in z]] for z in decomposeQuadraticSegment(a)]
            else: v.append([o,[list(q) for q in a if q]])
        D[c]={'w':g[cm[ord(c)]].width,'p':v}
    a=cv2.imread(M+'public/img/logo.png',cv2.IMREAD_UNCHANGED); k=1100/a.shape[1]; b,gg,r=[a[:,:,i].astype(int) for i in range(3)]; ok=a[:,:,3]>128
    def kontur(X,mn):
        Q,H=cv2.findContours((X*255).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); q=lambda c:[[round(float(x*k),2),round(float(y*k),2)] for x,y in cv2.approxPolyDP(c,1.4,True)[:,0]]
        return [[q(c)]+[q(Q[j]) for j in range(len(Q)) if H[0][j][3]==i and cv2.contourArea(Q[j])>60] for i,c in enumerate(Q) if H[0][i][3]<0 and cv2.contourArea(c)>mn]
    bl=(b>90)&(r<110)&(gg<120)&ok; bl[:int(596/k)]=0; bl[:int(652/k),:int(412/k)]=0; L=[]
    from shapely.geometry import Polygon,LineString; from shapely.ops import split
    for p,m in(([(591,30),(609,130),(240,641)],'perak'),([(591,30),(792,472),(609,130)],'gelap'),([(609,130),(792,472),(606,267),(240,641)],'biru'),([(606,267),(792,472),(574,300)],'perak')):
        s=[Polygon(p)]
        for l in(((150,215),(900,130)),((150,400),(900,290)),((150,560),(900,440))): s=[q for z in s for q in split(z,LineString(l)).geoms]
        for z in s:
            z=z.buffer(-.35); z=max(z.geoms,key=lambda q:q.area) if hasattr(z,'geoms') else z
            if z.area>30: L.append(['lambang',m,[[list(map(float,q)) for q in z.exterior.coords[:-1]]]])
    L+=[['merah','merah',w] for w in kontur((r>150)&(gg<120)&(b<130)&ok,120)]+[['putih','putih',w] for w in kontur(bl,25)]
    json.dump({'angka':D,'logo':L},open(O+'bentuk.json','w')); print('serpihan logo',len(L))
def label():
    from PIL import Image,ImageDraw,ImageFont
    for n,s in dict(faix='FAIX',pagar='Melaka Inland Port',mhh='Melaka Halal Hub 2.0',gtp='German Technology Park',maya='Maya Resort',bot='Geopark Melaka',tvet='Karnival TVET').items():
        im=Image.new('RGBA',(1280,720)); g=np.zeros((720,1280,4),'u1'); g[...,:3]=(3,7,18); g[...,3]=(np.clip((np.linspace(0,1,720)-.62)/.38,0,1)**1.3*205)[:,None]; im=Image.fromarray(g,'RGBA'); f=ImageFont.truetype(W+'/kp/tx/M.ttf',74); f.set_variation_by_axes([700]); ImageDraw.Draw(im).text((58,582),s,font=f,fill=(255,255,255,255)); im.save(O+'label_'+n+'.png')
def muzik():
    from scipy.io import wavfile
    sr,x=wavfile.read(W+'/song48.wav'); bt=np.load(M+'audio-src/song_beats.npy'); N=lambda s:int(round(s*sr))
    t0=bt[444]; b=[float(v-t0) for v in bt[444:493]]; D=b[-1]+.55; y=x[N(t0):N(t0)+N(D)].copy(); t=np.arange(len(y))/sr; y*=np.interp(t,[0,.6,b[16]-.03,b[16],b[48]-.02,D],[0,1.15,1.35,1,1,0])[:,None]; y*=.80/np.abs(y).max(); wavfile.write(O+'intro.wav',sr,(y*32767).astype('<i2'))
    t1=bt[523]; e=[float(v-t1) for v in bt[523:]]; z=x[N(t1):].copy(); E=len(z)/sr; t=np.arange(len(z))/sr; z*=np.interp(t,[0,.3,E-.6,E],[0,.95,1,0])[:,None]; z*=.80/np.abs(z).max(); wavfile.write(O+'ending.wav',sr,(z*32767).astype('<i2')); json.dump({'intro':b,'ending':e,'tamat':[D,E]},open(O+'beat.json','w')); print('intro',D,b[16],'ending',E,e[14],e[16])
if __name__=='__main__' and sys.argv[2:]==['bentuk']: bentuk()
elif __name__=='__main__':
    os.makedirs(O+'k',exist_ok=True); bentuk(); label(); muzik()
    for n,e in(('mhh',.92),('gtp',.92)): cv2.imwrite(O+n+'.jpg',cv2.resize(cv2.imread(W+f'/kp/tx/{n}.png'),(1280,720),interpolation=cv2.INTER_AREA),[1,92])
    cv2.imwrite(O+'menara.jpg',cv2.imread(W+'/kp/tx/menara.png'),[1,95])
    with ProcessPoolExecutor(4) as p: print(list(p.map(klip,K)))
