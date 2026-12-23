# papan tanda + Jawi sebenar dari footage drone -> PNG telus.  guna: porch.py WORK
import sys,cv2,numpy as np
A=sys.argv[1]+'/a/'; im=cv2.imread(A+'hq2.png'); k=lambda x,y:(int((x-2)*1.25*1200/1200+1000),int((y-568)*1.25+620))
x0,y0=k(460,592); x1,y1=k(772,814); c=im[y0:y1,x0:x1]; m=np.zeros(c.shape[:2],'u1'); q=lambda *p:np.array([[k(a,b)[0]-x0,k(a,b)[1]-y0] for a,b in p])
cv2.fillPoly(m,[q((466,724),(560,724),(628,597),(633,597),(684,724),(766,722),(766,809),(466,809))],255); s=4; f=lambda i:cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
cc=f(c); cc=cv2.addWeighted(cc,1.5,cv2.GaussianBlur(cc,(0,0),4),-.5,0); cc=np.clip((cc.astype('f4')-30)*1.25,0,255).astype('u1'); cv2.imwrite(A+'papan.png',np.dstack([cc,f(m)]))
x0,y0=k(496,815); x1,y1=k(742,876); c=f(im[y0:y1,x0:x1]); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype('f4'); b=cv2.GaussianBlur(g,(0,0),40); d=cv2.GaussianBlur(g-b,(0,0),2); a=(np.clip((d-26)/14,0,1)*255).astype('u1')
n,l,st,_=cv2.connectedComponentsWithStats((a>90).astype('u1')); 
for i in range(1,n):
    if st[i,4]<260: a[l==i]=0
cv2.imwrite(A+'jawi.png',np.dstack([np.full(c.shape,235,'u1'),a])); print(cc.shape,a.shape)
