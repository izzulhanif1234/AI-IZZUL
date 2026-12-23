import sys,glob,os
from PIL import Image,ImageDraw
d,out=sys.argv[1],sys.argv[2]
fs=sorted(glob.glob(os.path.join(d,'*.jpg')))
W,H=480,320;cols=4;rows=(len(fs)+cols-1)//cols
sh=Image.new('RGB',(W*cols,H*rows),'black');dr=ImageDraw.Draw(sh)
for i,f in enumerate(fs):
  im=Image.open(f).convert('RGB');im.thumbnail((W,H))
  x,y=(i%cols)*W,(i//cols)*H;sh.paste(im,(x,y));dr.rectangle([x,y,x+40,y+28],fill='red');dr.text((x+6,y+6),str(i+1),fill='white')
sh.save(out,quality=80)
