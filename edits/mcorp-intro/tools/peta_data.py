"""peta_data.py KERJA : sempadan daerah Melaka (DOSM) + ketinggian terrarium (AWS) -> data/melaka.json (lapisan kontur, unit: 10 = lebar negeri)"""
import json,sys,os,math,numpy as np,cv2,glob
K=sys.argv[1]; Z=11; n=2**Z; x0,x1,y0,y1=1602,1608,1009,1012
def px(lon,lat): r=math.radians(lat); return ((lon+180)/360*n-x0)*256,((1-math.asinh(math.tan(r))/math.pi)/2*n-y0)*256
D=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for f in glob.glob(K+'/ter/*.png'):
    a,b=map(int,os.path.basename(f)[:-4].split('_')); i=cv2.imread(f).astype(np.float32); D[(b-y0)*256:(b-y0+1)*256,(a-x0)*256:(a-x0+1)*256]=i[:,:,2]*256+i[:,:,1]+i[:,:,0]/256-32768
U=2; D=cv2.GaussianBlur(cv2.resize(D,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC),(0,0),4.5)
g=json.load(open(K+'/daerah.geojson')); M=np.zeros(D.shape,np.uint8); DA={}
for f in g['features']:
    p=f['properties']
    if p['state']!='Melaka': continue
    c=f['geometry']; m=np.zeros(D.shape,np.uint8)
    for q in (c['coordinates'] if c['type']=='MultiPolygon' else [c['coordinates']]):
        cv2.fillPoly(m,[np.array([[v*U for v in px(*t)] for t in q[0]]).round().astype(np.int32)],255)
    DA[p['district']]=m; M|=m
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); ys,xs=np.nonzero(M); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; s=10/(xs.max()-xs.min())
def poli(m,luas=60,eps=.9):
    m=(cv2.GaussianBlur(m,(0,0),1.6)>127).astype(np.uint8)*255; C,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for c in C:
        if cv2.contourArea(c)<luas: continue
        c=cv2.approxPolyDP(c,eps,True)[:,0]; 
        if len(c)>3: o.append([[round((x-cx)*s,4),round((cy-y)*s,4)] for x,y in c.tolist()])
    return o
LV=[14,26,40,58,80,110,150,205,280]; out={'daerah':{k:poli(cv2.erode(m,np.ones((3,3),np.uint8)),25) for k,m in DA.items()},'lapis':[],'aras':LV}
for l in LV: out['lapis'].append(poli(np.where((D>l)&(cv2.erode(M,np.ones((5,5),np.uint8))>0),255,0).astype(np.uint8),150))
a,b=px(102.2867368,2.2695651); out['mcorp']=[(a*U-cx)*s,(cy-b*U)*s]; out['aras_mcorp']=float(D[int(b*U),int(a*U)]); print(out['mcorp'],out['aras_mcorp'],[(l,len(p),sum(map(len,p))) for l,p in zip(LV,out['lapis'])],{k:len(v) for k,v in out['daerah'].items()},'maks',D[M>0].max())
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/../data/melaka.json','w'))
