"""Cantum: bingkai plat (cahaya + klip AI) -> bangunan/logo 3D -> bingkai projek sedia ada.  guna: python cantum.py WORK intro|ending i/n [bingkai,...]"""
import cv2,numpy as np,sys,os,json
S,film,sh=sys.argv[1:4]; i,n=map(int,sh.split('/')); O=f'{S}/{film}_ai'; os.makedirs(O,exist_ok=True); B=json.load(open(f'{S}/pl/beat.json')); W,H=1920,1080; cv2.setNumThreads(1); A=lambda d,f:cv2.imread(f'{S}/{d}/{f:04d}.jpg').astype('f4')
hal=lambda x:x*x*x*(x*(x*6-15)+10); ram=lambda t,a,b:min(1.,max(0.,(t-a)/(b-a)))
def zum(I,z,kb,c=(.5,.45),m=8):
    if z<=1.0005 and kb<.002: return I
    o=0
    for j in range(m): q=z*(1+kb*j/(m-1)); o=o+cv2.warpAffine(I,np.array([[q,0,W*c[0]*(1-q)],[0,q,H*c[1]*(1-q)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/m
def kilat(I,k): return I+(np.array([246,252,255],'f4')-I)*k
def buat(f):
    t=f/30
    if film=='intro':
        T=B['intro'][36]
        if t<T-.10: return A('p_intro',f)
        if t<T+.90: s=hal(ram(t,T-.10,T+.12)); q=np.exp(-max(t-T,0)*4.2); I=A('b3d',f); I=zum(I,1+.16*q,.09*q); I=I if s>=1 else A('p_intro',f)*(1-s)+I*s; return kilat(I,.78*np.exp(-((t-T)/(.11 if t<T else .22))**2))
        return A('b3d',f) if f<=673 else A('intro_v2',f)
    T=B['ending'][7]
    if t<T-.02: k=max(0,(t-(T-.42))/.42)**3; return kilat(zum(A('b3e',f),1+.14*k,.09*k),.92*np.exp(-((t-T)/.12)**2))
    return A('p_ending',f)
N={'intro':996,'ending':498}[film]; L=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else range(N)
for f in list(L)[i::n]:
    o=f'{O}/{f:04d}.jpg'
    if os.path.exists(o) and len(sys.argv)<5: continue
    cv2.imwrite(o,np.clip(buat(f)+.5,0,255).astype('u1'),[1,97])
print('siap',sh)
