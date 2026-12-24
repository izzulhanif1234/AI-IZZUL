"""Hingar 3D berjubin (Perlin-Worley) untuk awan.  python awan.py OUT -> awan.bin (128^3, 2 saluran)"""
import sys,numpy as np
from scipy.ndimage import gaussian_filter,zoom
from scipy.spatial import cKDTree
N=128; r=np.random.default_rng(3); G=np.stack(np.meshgrid(*[np.arange(N)/N]*3,indexing='ij'),-1).reshape(-1,3)
def worley(k): p=(np.stack(np.meshgrid(*[np.arange(k)]*3,indexing='ij'),-1).reshape(-1,3)+r.random((k**3,3)))/k; d,_=cKDTree(p,boxsize=1).query(G,workers=4); return 1-np.clip(d.reshape(N,N,N)*k,0,1)
def licin(k): a=r.standard_normal((N,)*3); a=gaussian_filter(a,N/k/2.6,mode='wrap'); a/=a.std(); return a
fb=sum(licin(k)*w for k,w in((4,.55),(8,.27),(16,.13),(32,.06))); fb=np.clip(.5+fb*.42,0,1); w=worley(5)*.6+worley(10)*.27+worley(20)*.13; w=(w-w.min())/(w.max()-w.min()); a=np.clip((fb-(1-w)*.55)/(1-(1-w)*.55)*1.1+.12,0,1); b=worley(9)*.6+worley(18)*.28+worley(34)*.12; b=(b-b.min())/(b.max()-b.min())
print(a.mean(),a.std(),b.mean()); (np.stack([a,b],-1)*255).astype(np.uint8).tofile(sys.argv[1]+'/awan.bin')
