"""trace.py LOGO_DIR OUT_DIR : silhouettes (for the solid) and enlarged faces of the group's logos."""
import sys,glob,os,json,cv2,numpy as np
out=[];os.makedirs(sys.argv[2],exist_ok=True)
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    im=cv2.imread(f,-1)
    if im.shape[2]==3:im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    k=1200/max(im.shape[1],im.shape[0]*1.6);p=70
    a=im[...,3:].astype(np.float32)/255;pre=np.dstack([im[...,:3]*a,a*255]).astype(np.float32)   # premultiplied so edges stay clean when enlarged
    b=cv2.resize(pre,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);b=cv2.copyMakeBorder(b,p,p,p,p,cv2.BORDER_CONSTANT)
    al=np.clip(b[...,3],0,255);al=cv2.GaussianBlur(al,(0,0),max(.6,k*.3));al=np.clip((al-70)*255/115,0,255)
    col=np.clip(b[...,:3]/np.maximum(b[...,3:],1)*255,0,255);solid=(b[...,3]>120).astype(np.uint8)
    if abs(im.shape[0]/im.shape[1]-1)<.06:                                                      # round seal: a true circle, the small file has a ragged edge
        q=np.zeros_like(al);cv2.circle(q,(al.shape[1]//2,al.shape[0]//2),int(min(al.shape)/2-p-7),255,-1,cv2.LINE_AA);al=q
    # push the edge colour outwards so the face never shows a dark fringe
    col=cv2.inpaint(col.astype(np.uint8),((1-solid)*(al>0)).astype(np.uint8),3,cv2.INPAINT_TELEA) if k<8 else col.astype(np.uint8)
    n=os.path.basename(f);cv2.imwrite(f'{sys.argv[2]}/{n}',np.dstack([col,al.astype(np.uint8)]))
    m=cv2.dilate((al>110).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)));m=(cv2.GaussianBlur(m,(0,0),4)>127).astype(np.uint8)
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);sh=[]
    if h is None:continue
    pts=lambda c:cv2.approxPolyDP(c,.9,True)[:,0].tolist()
    for i,c in enumerate(cs):
        if h[0][i][3]<0 and cv2.contourArea(c)>250:
            H=[];j=h[0][i][2]
            while j>=0:
                if cv2.contourArea(cs[j])>160:H.append(pts(cs[j]))
                j=h[0][j][0]
            sh.append([pts(c),H])
    out.append(dict(f=n,w=m.shape[1],h=m.shape[0],s=sh));print(n,m.shape,len(sh))
json.dump(out,open(sys.argv[2]+'/logos.json','w'))
