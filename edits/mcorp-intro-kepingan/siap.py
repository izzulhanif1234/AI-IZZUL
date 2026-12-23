# kemasan akhir: cahaya lembut, vignet, butiran filem, teks.  siap.py WORK OUT
import sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,OUT=sys.argv[1:3]; T=W+'/kp/tx/M.ttf'; os.makedirs(OUT,exist_ok=True)
def fon(s,w): f=ImageFont.truetype(T,s); f.set_variation_by_axes([w]); return f
SET=[('i1','Intro_1',None),('i2','Intro_2','Setiap pencapaian, satu kepingan.'),('i3','Intro_3','Setiap kepingan, ada ceritanya.'),('i4','Intro_4',None),('i5','Intro_5','Bila disatukan,'),('i6','Intro_6','inilah MCORP hari ini.'),('e1','Ending_1','Banyak pencapaian. Satu hala tuju.'),('e2','Ending_2',None),('e3','Ending_3',None),('e4','Ending_4','*')]
for n,o,t in SET:
    p=f'{W}/kp/fin/{n}.png'
    if not os.path.exists(p): continue
    a=cv2.imread(p)[:,:,:3]; a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC).astype('f4')/255; L=a**2.2; h=np.clip(L-.45,0,None); g=sum(cv2.GaussianBlur(h,(0,0),q) for q in(6,18,50))*.20; L=L+g; a=np.clip(L,0,1)**(1/2.2); y,x=np.mgrid[-1:1:1080j,-1:1:1920j]; v=1-.26*np.clip((x*x*.8+y*y*.9)/1.7,0,1)**1.6; a*=v[...,None]
    if t and t!='*': k=np.clip((np.linspace(0,1,1080)-.62)/.38,0,1)**1.4*(.72 if n in('i6','i3','e1') else .4); a=a*(1-k[:,None,None])+np.array([.055,.022,.010])*k[:,None,None]
    a=np.clip(a+np.random.default_rng(1).normal(0,.007,(1080,1920,1)),0,1); im=Image.fromarray((a[:,:,::-1]*255).astype('u1')); d=ImageDraw.Draw(im)
    if t=='*':
        f=fon(38,600); s='PENCAPAIAN UTAMA 2026'; tr=13; w=sum(d.textlength(c,font=f)+tr for c in s)-tr; X=(1920-w)/2
        for c in s: d.text((X,922),c,font=f,fill=(255,255,255)); X+=d.textlength(c,font=f)+tr
    elif t: f=fon(62,650); d.text((960,960),t,font=f,fill=(255,255,255),anchor='mm')
    im.save(f'{OUT}/{o}.jpg',quality=95)
