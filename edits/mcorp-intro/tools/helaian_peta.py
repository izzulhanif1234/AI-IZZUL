"""helaian_peta.py FOLDER : JPEG intro & penutup daripada bingkai peta.py"""
import sys
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1]; F=lambda s:ImageFont.truetype('public/mont.ttf',s); W,H,G=1100,619,28
def buat(tajuk,L,out):
    r=(len(L)+1)//2; I=Image.new('RGB',(W*2+G*3,120+r*(H+92)+10),(250,250,248)); d=ImageDraw.Draw(I); d.text((G,34),tajuk,font=F(46),fill=(24,34,96))
    for i,(f,t) in enumerate(L):
        x=G+(i%2)*(W+G); y=120+(i//2)*(H+92); I.paste(Image.open(f if '/' in f else f'{D}/{f}.jpg').convert('RGB').resize((W,H),Image.LANCZOS),(x,y)); d.text((x,y+H+12),str(i+1),font=F(34),fill=(214,30,38)); d.text((x+52,y+H+16),t,font=F(27),fill=(50,54,70))
    I.save(out,quality=92)
buat('INTRO',[('b1','Buku di atas meja'),('b2','Buku dibuka, Melaka timbul'),('b3','Hook: melebihi RM1 bilion'),('i2','FPV menyelam ke arah menara'),('i3','Tembus awan'),('i4','Menara bercantum satu-satu'),('i5','Menara siap dengan logo rasmi'),('i6','Projek keluar dengan nombor'),('i7','Nombor besar setiap projek'),(sys.argv[2],'Dron sebenar, terus ke Pencapaian Utama')],'semakan_intro_buku.jpg')
buat('ENDING',[('e1','Senja, kamera undur dari menara'),('e2','Naik melepasi awan, nampak Melaka'),('e3','Undur lagi: semuanya dalam buku'),('e4','Buku ditutup, logo rasmi')],'semakan_ending_buku.jpg')
