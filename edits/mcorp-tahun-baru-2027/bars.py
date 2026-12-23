"""bars.py CLIPDIR OUTDIR : cuts the project films into the stacked panels of the three bars (b1/b2/b3.mp4)."""
import subprocess as sp,sys,os
C,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
# panel: (width, height, [(file, start, speed, seconds on screen, centre x, centre y, zoom)])
HH,MI,MA='halal2.mov','wa_mip.mp4','wa_maya.mp4'
# start times are picked between the films' own captions and transitions; crops keep their corner logos and subtitles out
# bar 1: only the National Investment Summit 2026 film (user's IMG_3496.MOV, saved as summit.mov)
NS='summit.mov'
B={1:(7.5,[[(506,268,[(NS,29.6,.8,2.6,.5,.55,1.12),(NS,41.2,.7,2.5,.6,.4,1.3),(NS,49.2,.8,2.4,.5,.5,1.15)])],
           [(250,188,[(NS,.3,.6,3.0,.58,.42,1.25),(NS,55.4,.7,4.5,.5,.5,1.2)]),(250,188,[(NS,49.4,.7,2.6,.5,.45,1.3),(NS,18.7,.7,2.4,.45,.6,1.15),(NS,45.0,.7,2.5,.6,.55,1.25)])]]),
   2:(5.9,[[(506,290,[(MI,91.6,.5,3,.4,.47,1.35),(MI,5.0,.5,2.9,.5,.55,1.35)])],
           [(506,226,[('g349.jpg',0,1,3,.66,.5,1.25),('g350.jpg',0,1,2.9,.55,.6,1.25)])],
           [(506,220,[(MA,97.0,.4,3,.5,.45,1.4),(MI,101.2,.5,2.9,.5,.42,1.4)])]]),
   3:(4.5,[[(506,354,[(MI,69.6,.6,2.3,.42,.5,1.35),(MI,109.0,.6,2.2,.42,.5,1.35)])],
           [(506,354,[(HH,68.05,.45,2.3,.4,.5,1.35),(HH,72.6,.5,2.2,.36,.42,1.5)])],
           [(506,358,[(MA,25.2,.6,2.3,.42,.5,1.35),(MA,125.0,.5,2.2,.42,.5,1.35)])]])}
G="eq=contrast=1.02:saturation=.94,colorbalance=bs=.03,gblur=1.1,fps=30,format=yuv420p,setsar=1"
def clip(a):
    (f,t,v,d,cx,cy,z),w,h,o=a;p=f'{C}/{f}'
    if f.endswith('jpg'):
        src=['-i',p]
        vf=f"crop='min(iw,ih*{w}/{h})/{z}':'min(ih,iw*{h}/{w})/{z}':'min(max(iw*{cx}-ow/2,0),iw-ow)':'min(max(ih*{cy}-oh/2,0),ih-oh)',scale={w*4}:{h*4},zoompan=z='1.0+0.06*on/{int(d*30)}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={int(d*30)}:s={w}x{h}:fps=30,{G}"
    else:
        vf=f"crop='min(iw,ih*{w}/{h})/{z}':'min(ih,iw*{h}/{w})/{z}':'min(max(iw*{cx}-ow/2,0),iw-ow)':'min(max(ih*{cy}-oh/2,0),ih-oh)',setpts=(PTS-STARTPTS)/{v},minterpolate=fps=30:mi_mode=blend,scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=1,{G}";src=['-ss',str(t),'-t',str(d*v+.1),'-i',p]
    return ['ffmpeg','-v','error','-y',*src,'-an','-vf',vf,'-frames:v',str(round(d*30)),'-c:v','libx264','-preset','veryfast','-crf','8',o]
jobs=[];n=0;plan={}
for b,(L,rows) in B.items():
    R=[]
    for row in rows:
        r=[]
        for w,h,cs in row:
            fs=[]
            for c in cs:
                o=f'{O}/c{n:02d}.mp4';n+=1;fs.append(o);jobs.append(clip((c,w,h,o)))
            r.append(fs)
        R.append(r)
    plan[b]=R
P=[sp.Popen(j) for j in jobs]
for p in P:assert p.wait()==0
for b,(L,rows) in B.items():
    i=[];f='';k=0;rl=[]
    for y,r in enumerate(plan[b]):
        pl=[]
        for x,fs in enumerate(r):
            for o in fs:i+=['-i',o]
            f+=''.join(f'[{k+q}:v]' for q in range(len(fs)))+f'concat=n={len(fs)}[p{y}{x}];';k+=len(fs);pl.append(f'p{y}{x}')
        h=rows[y][0][1]
        if len(pl)==2:f+=f'[{pl[0]}]pad=iw+6:ih:0:0:0xdfe5ff[q{y}];[q{y}][{pl[1]}]hstack[r{y}];'
        else:f+=f'[{pl[0]}]null[r{y}];'
        f+=f'[r{y}]pad=506:ih{"+6" if y<len(plan[b])-1 else ""}:0:0:0xdfe5ff[s{y}];'
    H={1:462,2:748,3:1078}[b];f+=''.join(f'[s{y}]' for y in range(len(plan[b])))+f'vstack=inputs={len(plan[b])},scale=506:{H},setsar=1[v]'
    sp.run(['ffmpeg','-v','error','-y',*i,'-filter_complex',f,'-map','[v]','-c:v','libx264','-preset','medium','-crf','12','-g','15','-pix_fmt','yuv420p',f'{O}/b{b}.mp4'],check=True)
