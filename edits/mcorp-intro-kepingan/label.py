# gambar projek dengan label untuk blok (landskap dan potret).  label.py WORK
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
W=sys.argv[1]; T=W+'/kp/tx/'; F='/home/user/AI-IZZUL/edits/mcorp-montaj-v2/public/fonts/Montserrat-latin.woff2'
import os
if not os.path.exists(T+'M.ttf'):
    from fontTools.ttLib import TTFont; f=TTFont(F); f.flavor=None; f.save(T+'M.ttf')
def fon(s,w): f=ImageFont.truetype(T+'M.ttf',s); f.set_variation_by_axes([w]); return f
P=[('faix','FAIX','UTeM dan MCORP',.50),('mip','Melaka\nInland Port','Logistik',.72),('mhh','Melaka\nHalal Hub 2.0','Pecah tanah',.62),('gtp','German\nTechnology Park','Galeri dibuka',.42),('maya','Maya Resort','Umbai',.52),('geo','Geopark\nMelaka','Pulau Besar',.60),('tvet2','Karnival\nTVET','Negeri Melaka',.44)]
for i,(n,a,b,cx) in enumerate(P):
    im=Image.open(T+n+'.png').convert('RGB'); w=1080*9//19; x=int(np.clip(cx*1920-w/2,0,1920-w)); p=im.crop((x,0,x+w,1080)).resize((900,1900),Image.LANCZOS)
    for q,nm in((im,'L'),(p,'P')):
        W0,H0=q.size; g=np.linspace(0,1,H0)[:,None,None]; k=np.clip((g-.52)/.48,0,1)**1.25*.90; A=np.asarray(q).astype('f4'); A=A*(1-k)+np.array([4,9,24])*k; q=Image.fromarray(A.astype('u1')); d=ImageDraw.Draw(q); m=64
        f1,f2,f0=fon(92,700),fon(40,500),fon(44,600); h=a.count('\n')*98+98; y=H0-m-46-h-18
        d.text((m,y-74),f'{i+1:02d}',font=f0,fill=(255,176,92)); d.multiline_text((m,y),a,font=f1,fill=(255,255,255),spacing=2); d.text((m,H0-m-44),b,font=f2,fill=(190,203,226)); q.save(f'{T}{nm}{i}.png')
