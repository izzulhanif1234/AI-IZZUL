import sys,subprocess,numpy as np,cv2,onnxruntime as ort
cv2.setNumThreads(1);a,b,k=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3];matte=(3.9,14.2)   # proxy seconds needing an alpha layer
W,H=2560,1440;o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession("rvm.onnx",o,providers=["CPUExecutionProvider"])
pre=min(a,.4);r=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{a-pre:.3f}","-t",f"{b-a+pre:.3f}","-i","proj/assets/video/speech.mp4","-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","lut3d=v2/look.cube,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","14","-g","15","-threads","1",f"v2/p{k}.mp4"],stdin=subprocess.PIPE)
al=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s","1280x720","-r","30","-i","-","-c:v","ffv1",f"v2/a{k}.mkv"],stdin=subprocess.PIPE)
rec=[np.zeros([1,1,1,1],np.float32)]*4;ds=np.array([.4],np.float32);i=0;sk=round(pre*30)
bw,bh=960,540;ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)).astype(np.float32);ker/=ker.sum()
yy=np.linspace(0,1,H,dtype=np.float32)[:,None];t=np.clip((.86-yy)/.2,0,1)
while True:
    raw=r.stdout.read(W*H*3)
    if len(raw)<W*H*3:break
    f=np.frombuffer(raw,np.uint8).reshape(H,W,3);x=cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
    _,p,*rec=s.run(None,{"src":x,"r1i":rec[0],"r2i":rec[1],"r3i":rec[2],"r4i":rec[3],"downsample_ratio":ds});i+=1
    if i<=sk:continue
    A=np.clip(p[0,0],0,1);sm=(cv2.resize(f,(bw,bh),interpolation=cv2.INTER_AREA).astype(np.float32)/255)**2.2
    m=1-cv2.dilate(cv2.resize(A,(bw,bh)),np.ones((5,5)));n=cv2.filter2D(sm*m[...,None],-1,ker);d=cv2.filter2D(m,-1,ker)[...,None]
    bg=np.where(d>.01,np.clip(n/np.maximum(d,.01),0,1),sm)**(1/2.2)*255*.95
    bg=cv2.resize(bg,(W,H),interpolation=cv2.INTER_LINEAR);mix=np.maximum(cv2.resize(A,(W,H)),1-t)[...,None].astype(np.float32)
    w.stdin.write((bg+(f-bg)*mix).astype(np.uint8).tobytes());al.stdin.write((A*255).astype(np.uint8).tobytes())
for q in(w,al):q.stdin.close();q.wait()
print(k,i-sk)
