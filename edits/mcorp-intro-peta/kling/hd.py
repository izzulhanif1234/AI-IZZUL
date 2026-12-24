"""720p -> 1080p guna Real-ESRGAN general x4v3 (BSD-3), dicampur dengan asal supaya tekstur tak nampak plastik.
guna: python hd.py MODEL_DIR MASUK_DIR KELUAR_DIR i/n [bingkai,...]"""
import torch,torch.nn as N,cv2,numpy as np,sys,os,glob,time
M,A,B,sh=sys.argv[1:5]; i,n=map(int,sh.split('/')); torch.set_num_threads(int(os.environ.get('T','1')))
class G(N.Module):
    def __init__(s):
        super().__init__(); b=[N.Conv2d(3,64,3,1,1),N.PReLU(64)]
        for _ in range(32): b+=[N.Conv2d(64,64,3,1,1),N.PReLU(64)]
        s.body=N.ModuleList(b+[N.Conv2d(64,48,3,1,1)]); s.up=N.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+N.functional.interpolate(x,scale_factor=4,mode='nearest')
a,b=[torch.load(f'{M}/{q}.pth',map_location='cpu',weights_only=True) for q in('g','gw')]; a,b=[v.get('params',v) for v in(a,b)]; w=.35; g=G(); g.load_state_dict({k:a[k]*w+b[k]*(1-w) for k in a}); g.eval().to(memory_format=torch.channels_last)
os.makedirs(B,exist_ok=True); L=sorted(glob.glob(A+'/*')); L=[L[int(v)] for v in sys.argv[5].split(',')] if len(sys.argv)>5 else L
with torch.inference_mode(), torch.autocast('cpu',dtype=torch.bfloat16):
    for p in L[i::n]:
        o=f'{B}/{os.path.basename(p)[:-4]}.jpg'
        if os.path.exists(o): continue
        t=time.time(); m=cv2.imread(p); x=torch.from_numpy(m[...,::-1].copy()).permute(2,0,1)[None].float().div(255).to(memory_format=torch.channels_last); y=g(x)[0].float().permute(1,2,0).numpy()[...,::-1]
        y=cv2.resize(np.clip(y,0,1),(1920,1080),interpolation=cv2.INTER_AREA); l=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255; z=np.clip(y*.80+l*.20,0,1); cv2.imwrite(o+'.tmp.jpg',(z*255+.5).astype('u1'),[1,96]); os.rename(o+'.tmp.jpg',o); print(os.path.basename(o),round(time.time()-t,2),flush=True)
