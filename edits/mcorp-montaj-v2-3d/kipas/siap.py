# kumpul render ke folder public Remotion.  guna: siap.py WORK FIN PUB
import sys,os,shutil,cv2,numpy as np
W,F,O=sys.argv[1:4]
for n in ('b6','b8'):
    if not os.path.exists(f'{F}/{n}.pts'): continue
    for e in ('pts','json','png'): shutil.copy(f'{F}/{n}.{e}',f'{O}/{n}.{e}')
    g=cv2.cvtColor(cv2.imread(f'{F}/{n}.png'),cv2.COLOR_BGR2GRAY).astype('f4')/255; m=cv2.GaussianBlur(np.load(f'{W}/a/{n}_z.npy').astype('f4'),(0,0),.8); cv2.imwrite(f'{O}/{n}_m.png',(np.clip(g**.6*1.05*m,0,1)*255).astype('u1'))
for n in ('00','01','02','03','09','10','b7'):
    if os.path.exists(f'{F}/{n}.png'): cv2.imwrite(f'{O}/{n if n[0]=="b" else "k"+n}.jpg',cv2.imread(f'{F}/{n}.png'),[1,96])
for n in ('07','08'):
    if os.path.exists(f'{F}/{n}.png'): shutil.copy(f'{F}/{n}.png',f'{O}/k{n}.png')
