# python3 helaian.py DIR_GAMBAR GAMBAR_UDARA_MAYA FONT OUT : babak idea baru -> JPEG berasingan + satu helaian ringkas
import sys,os
from PIL import Image,ImageDraw,ImageFont
D,MA,FT,O=sys.argv[1:]; os.makedirs(O,exist_ok=True); W,H=1920,1080
def op(k): return Image.open(f'{D}/{k}.jpg').convert('RGB').resize((W,H),3)
m=op('maya'); r=Image.open(MA).convert('RGB').resize((W,H),3); s=.52*H                      # sapuan condong ikut sudut logo
k=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(k); x0=1130; d.polygon([((x0+s/2)*2,0),(W*2,0),(W*2,H*2),((x0-s/2)*2,H*2)],fill=255); m.paste(r,(0,0),k.resize((W,H),1))
b=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(b).polygon([((x0+s/2-9)*2,0),((x0+s/2+9)*2,0),((x0-s/2+9)*2,H*2),((x0-s/2-9)*2,H*2)],fill=255); m.paste((200,16,46),(0,0,W,H),b.resize((W,H),1))
B=[('gtp','GTP','Rakaman dron bangunan kuning'),('hub','Melaka Halal Hub','Rakaman udara, tanpa model 3D'),('kereta','Melaka Inland Port','Kereta api putih melintas depan'),('maya','Maya Resort, Umbai','Model putih bertukar jadi gambar sebenar'),('bot','Pulau Besar','Bot ikut rakaman dron'),('tvet','TVET','Gear, spanar dan nat')]
cw,ch=1160,652; g=40; lb=112; S=Image.new('RGB',(cw*2+g*3,(ch+lb)*3+g*2),'white'); d=ImageDraw.Draw(S)
def F(z,w):
    f=ImageFont.truetype(FT,z)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
for i,(n,t,c) in enumerate(B):
    im=m if n=='maya' else op(n); im.save(f'{O}/{i+1}-{n}.jpg',quality=93); x=g+(i%2)*(cw+g); y=g+(i//2)*(ch+lb); S.paste(im.resize((cw,ch),1),(x,y)); d.text((x,y+ch+14),f'{i+1}. {t}',font=F(34,800),fill='#262b6e'); d.text((x,y+ch+56),c,font=F(25,500),fill='#3c4260')
op('maya').save(f'{O}/4-maya-model.jpg',quality=93); S.save(f'{O}/semua.jpg',quality=92)
