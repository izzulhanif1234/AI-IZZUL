"""Jejak kabin Taming Sari (padanan corak) -> sr/ts_kunci.json [bingkai, x, y, separuh lebar, kepala x,y,separuh lebar, batang, dongak] (px 640x360)"""
import cv2,numpy as np,json,sys
from scipy.ndimage import gaussian_filter1d as gs
S=sys.argv[1]; T=None; P=[]; px,py=318.,118.
for i in range(1,241):
    g=cv2.resize(cv2.imread(f'{S}/sr/k_ts/{i:04d}.png'),(960,540),interpolation=cv2.INTER_AREA)
    if T is None: T=g[int(118*1.5-28):int(118*1.5+24),int(318*1.5-66):int(318*1.5+66)]; T0=T
    G=cv2.copyMakeBorder(g,0,300,60,60,cv2.BORDER_REPLICATE); r=cv2.matchTemplate(G,T0,cv2.TM_CCOEFF_NORMED); cx,cy=int(px*1.5-66+60),int(py*1.5-28); y0,y1,x0,x1=max(0,cy-60),cy+61,max(0,cx-40),cx+41; q=r[y0:y1,x0:x1]; _,v,_,l=cv2.minMaxLoc(q)
    if v<.45: break
    px,py=(l[0]+x0-60+66)/1.5,(l[1]+y0+28)/1.5; P.append([i-1,px,py,v])
P=np.array(P); print(np.round(P[::15],2)); print(np.round(P[-3:],2)); n=len(P); x,y=gs(P[:,1],2.5),gs(P[:,2],1.5); f=P[:,0]; vy=y[-1]-y[-4]; vx=(x[-1]-x[-8])/7
K=[[float(a),float(b),float(c)] for a,b,c in zip(f,x,y)]
for k in range(n,240): K.append([k,K[-1][1]+vx,K[-1][2]+vy/3])
json.dump([[a,b,c,40.,b+1.0,c-20.,12.,9.3,-.20-.25*min(1,max(0,(c-125)/250))] for a,b,c in K],open(f'{S}/sr/ts_kunci.json','w'))
