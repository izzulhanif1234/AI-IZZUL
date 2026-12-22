"""Diamond-glass wipe: refracts the two real pictures through a travelling wave of cut-glass facets.
glass.py test A.png B.png OUT.jpg            contact sheet
glass.py film A.mp4 B.mp4 OUT.mp4            A = render with late cuts, B = render with early cuts"""
import sys,subprocess,numpy as np,cv2
from multiprocessing import Pool
cv2.setNumThreads(1);W,H,Q=1920,1080,1.5;w,h=int(W*Q),int(H*Q)
WIN=[(5.5,1.2),(28.35,1.2),(35.3,1.2),(55.5,1.3)]
F=np.float32
def geo():
    y,x=np.mgrid[0:h,0:w].astype(F)/Q;a,b=190.,270.                      # half-diagonals of one stone
    u,v=x/a+y/b,x/a-y/b;i,j=np.floor(u/2),np.floor(v/2);U,V=u/2-i-.5,v/2-j-.5  # stone-local, -.5...5
    cx,cy=(i+j+1)*a,(i-j)*b;px,py=(x-cx)/a,(y-cy)/b
    r=2*np.maximum(abs(U),abs(V));table=r<.46
    an=np.arctan2(py,px);k=np.floor(an/(np.pi/4));th=(k+.5)*np.pi/4          # eight crown facets
    tilt=np.where((k.astype(int)%2)==0,.62,.86);tilt=np.where(r>.8,tilt*1.35,tilt)
    nx,ny=np.where(table,0,np.cos(th)*tilt),np.where(table,0,np.sin(th)*tilt)
    ln=lambda d,s:np.clip(1-abs(d)/s,0,1)
    sp=np.hypot(px*a,py*b)*abs(np.sin(an-np.round(an/(np.pi/4))*np.pi/4))
    e=np.maximum.reduce([ln((r-.46)*115,1.3),ln((r-.8)*115,1.)*.7,ln((1-r)*115,2.2),np.where(table,0,ln(sp,1.1)*.75)])
    rnd=np.modf(abs(np.sin(i*12.99+j*78.23)*43758.5))[0].astype(F);fr=np.modf(abs(np.sin(i*3.1+j*7.7+k*5.3+(r>.8)*2.2)*9631.7))[0].astype(F)
    return[z.astype(F) for z in(x,y,cx,cy,nx,ny,e,rnd,fr,table.astype(F),r)]
G=None
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def wipe(A,B,t):
    global G
    if G is None:G=geo()
    x,y,cx,cy,nx,ny,e,rnd,fr,tb,r=G
    t=float(t);band=980.;s=cx+cy*.42;lo,hi=-250.,W+H*.42+250
    p=np.clip((lo+t*(hi-lo+band)-s+(rnd-.5)*150)/band,0,1)
    g=np.clip(np.sin(np.pi*p),0,1)**.75;m=sm(.0,1,(p-.36-fr*.16)/.12)                      # facets turn over one after another
    off=g*150;z=1-.16*g
    def look(I,k):  # stone shrinks the view and each facet bends it
        mx=(cx+(x-cx)*z+nx*off*k)*1.;my=(cy+(y-cy)*z+ny*off*k)*1.
        return mx,my
    out=np.empty((h,w,3),F);sf=np.clip(g*1.7,0,1)*.93;Ab,Bb=(cv2.GaussianBlur(I,(0,0),26) for I in(A,B))   # thick crystal: soft inside, crisp edges, so a face is never broken up
    for c,k in((2,1.),(1,1.035),(0,1.075)):                                     # dispersion
        mx,my=(z.astype(F) for z in look(A,k));a=cv2.remap(A[...,c],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        b=cv2.remap(B[...,c],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);a=a*(1-sf)+sf*cv2.remap(Ab[...,c],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);b=b*(1-sf)+sf*cv2.remap(Bb[...,c],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);out[...,c]=a*(1-m)+b*m
    lin=(out/255)**2.2
    q=nx*.8-ny*.6+(p-.5)*2.6*(1+.35*fr)                                        # studio softboxes sliding over the facets
    env=np.exp(-((q-.32)/.13)**2)*.75+np.exp(-((q+.55)/.2)**2)*.34+np.exp(-((q-1.0)/.08)**2)*.5
    env*=np.where(tb>0,.45,1);dk=1-.30*g*sm(.1,.9,(.5-(nx*.6-ny*.8))*.9)*(1-tb)
    lin=lin*dk[...,None]*(1-(env*g)[...,None]*.55)+(env*g)[...,None]*np.array([1.,.93,.86],F)*1.05
    # shadows: each stone drops one down-right on whatever lies behind it, and its own lower facets fall into shade
    q4=cv2.resize(g.astype(F),(480,270),interpolation=cv2.INTER_AREA);M=F([[1,0,9],[0,1,12]])
    sh=sum(k*cv2.warpAffine(cv2.GaussianBlur(q4,(0,0),q),M,(480,270),borderMode=cv2.BORDER_REPLICATE) for q,k in((5,.55),(13,.45)))
    drop=np.clip(cv2.resize(sh,(w,h),interpolation=cv2.INTER_CUBIC)-g,0,1)*2.1
    own=g*np.clip((x-cx)/190*.5+(y-cy)/270*.9,0,1)*r**1.5*.5
    lin*=((1-np.clip(drop,0,.72))*(1-own))[...,None]
    lin+=(e*g*(.45+.75*np.clip(env*1.6,0,1)))[...,None]*np.array([1.,.96,.92],F)*.85
    lin=lin.astype(F);o=np.clip(lin,0,1)**(1/2.2)*255
    gl=cv2.GaussianBlur(cv2.resize(np.clip(lin-.8,0,1)*g[...,None],(480,270),interpolation=cv2.INTER_AREA),(0,0),7)
    o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)+cv2.resize(gl,(W,H))*150
    return np.clip(o,0,255).astype(np.uint8)
def job(a):return wipe(*a)
ez=lambda t:float(t-.05*np.sin(2*np.pi*t))
if __name__=="__main__":
    if sys.argv[1]=="test":
        A,B=(cv2.resize(cv2.imread(f),(W,H)) for f in sys.argv[2:4]);T=[.12,.25,.38,.5,.62,.75,.88,.96]
        with Pool(4) as P:R=P.map(job,[(A,B,ez(t)) for t in T])
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack([cv2.resize(r,(960,540),interpolation=3) for r in R[k:k+2]]) for k in(0,2,4,6)]));cv2.imwrite(sys.argv[4]+".full.png",R[3])
    else:
        rd=lambda f:subprocess.Popen(["ffmpeg","-v","error","-i",f,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE).stdout
        a,b=rd(sys.argv[2]),rd(sys.argv[3]);n=W*H*3
        o=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i",sys.argv[3],"-map","0:v","-map","1:a","-c:a","copy","-c:v","libx264","-preset","slow","-crf","17","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-movflags","+faststart",sys.argv[4]],stdin=subprocess.PIPE)
        def gen():
            f=0
            while True:
                x,y=a.read(n),b.read(n)
                if len(x)<n or len(y)<n:return
                yield f/30,x,y;f+=1
        with Pool(4) as P:
            q=[]
            def flush():
                for z in P.map(job,q,1):o.stdin.write(z.tobytes())
                q.clear()
            for t,x,y in gen():
                k=next((c for c in WIN if c[0]<=t<c[0]+c[1]),None)
                if k:
                    q.append(tuple(np.frombuffer(v,np.uint8).reshape(H,W,3) for v in(x,y))+(ez((t-k[0])/k[1]),))
                    if len(q)==8:flush()
                else:flush();o.stdin.write(x if any(c[0]-.2<t<c[0] for c in WIN) else y)
            flush()
        o.stdin.close();o.wait()
