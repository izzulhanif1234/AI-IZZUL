"""Samakan ketajaman di sambungan babak supaya tiada 'klik' fokus. python samakan.py DIR KELUAR i/n
Nisbah sasaran ketajaman ditetapkan ikut bingkai; bingkai lain dipaut terus."""
import cv2,numpy as np,sys,os
cv2.setNumThreads(1); A,B,sh=sys.argv[1:4]; i0,n=map(int,sh.split('/')); os.makedirs(B,exist_ok=True)
g=lambda x:x*x*(3-2*x)
def tjm(I): return cv2.Laplacian(cv2.cvtColor(np.clip(I,0,255).astype('u1'),cv2.COLOR_BGR2GRAY),cv2.CV_32F).var()
def nisbah(f):
    if 500<f<=517: return 1+.85*g((f-500)/17)
    if 666<f<=673: return 1-.38*g((f-666)/7)
    if 674<=f<=842: return 1.65
    if 842<f<862: return 1+.65*(1-g((f-842)/20))
    return 1
for f in range(996):
    if f%n!=i0: continue
    p,q=f'{A}/{f:04d}.jpg',f'{B}/{f:04d}.jpg'; r=nisbah(f)
    if os.path.lexists(q): os.remove(q)
    if abs(r-1)<.01: os.link(p,q); continue
    I=cv2.imread(p).astype('f4'); L=tjm(I)*r; D=I-cv2.GaussianBlur(I,(0,0),.9); lo,hi=-1.,2.
    for _ in range(7):
        k=(lo+hi)/2
        if tjm(I+D*k)<L: lo=k
        else: hi=k
    cv2.imwrite(q,np.clip(I+D*k+.5,0,255).astype('u1'),[1,97])
print('siap',sh)
