import sys,glob,os
from PIL import Image
A,P=sys.argv[1],sys.argv[2]
dirs=sorted(d for d in glob.glob(os.path.join(A,'*/')))
pick={0:{'faix_ext':3,'faix_group':10,'faix_visit':11,'faix_inside':6},
      1:{'mip_pecah':6,'mip_stage':2},
      2:{'mhh_pecah':2,'mhh_sign':3,'mhh_pecah2':1},
      3:{'gtp_ribbon':8,'gtp_open':6,'gtp_invest':10,'gtp_invest2':9},
      4:{'maya_dig':6,'maya_sign':3,'maya_plan':4},
      5:{'geo_model':3,'geo_tour':2,'geo_map':6},
      6:{'tvet_scaffold':2,'tvet_booth':6,'tvet_tech':3,'tvet_vip':7,'tvet_stage':8,'tvet_crew':1,'tvet_launch':5}}
for i,m in pick.items():
  fs=sorted(glob.glob(os.path.join(dirs[i],'*.jpg')))
  for name,idx in m.items():
    im=Image.open(fs[idx-1]).convert('RGB');im.thumbnail((2200,2200),Image.LANCZOS);im.save(os.path.join(P,'img',name+'.jpg'),quality=90);print(name,im.size)
lg=Image.open(os.path.join(A,'LOGO MCROP.png')).convert('RGBA');bb=lg.getbbox();lg=lg.crop(bb);lg.save(os.path.join(P,'img','logo.png'))
w=Image.new('RGBA',lg.size,(255,255,255,0));a=lg.getchannel('A');w.putalpha(a);Image.alpha_composite(Image.new('RGBA',lg.size,(255,255,255,0)),Image.merge('RGBA',(*Image.new('RGB',lg.size,'white').split(),a))).save(os.path.join(P,'img','logo_white.png'));print('logo',lg.size)
