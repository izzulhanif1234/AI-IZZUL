import json, numpy as np, soundfile as sf, subprocess, sys, os
S=sys.argv[1]; SR=48000; N=int(3861/30*SR)
y,_=sf.read(f'{S}/uservo_dn.wav'); y=y.astype('float32')
B=json.load(open(f'{S}/uvo_chunks/bounds.json'))
G=[('hook',[0],1.5,6.6),('title',[1],7.2,10.2),('aset',[2],10.6,19.1),('faix',[3,4,5,6],19.0,33.7),
   ('mip',[7,8,13],33.9,46.6),('mhh',[14,15,16,17],46.7,57.2),('gtp',[18,19,20],57.5,67.1),
   ('maya',[21,22],67.4,76.2),('geo',[23,24],76.6,86.0),('div',[25],86.5,90.3),('t1',[26],90.5,96.5),
   ('t2',[27,28],96.6,101.9),('t3',[29],102.1,107.4),('t4',[30],107.6,112.9),('t5',[31,32],113.0,119.3),('tutup',[33],119.5,124.0)]
LEAD={3:0.02,23:0.02,26:0.015}
def span(a_k,b_k):
  # continuous original audio from chunk a_k start to chunk b_k end (keeps natural pauses/decay)
  a=B[a_k][0]; b=B[b_k][1]
  lo=B[a_k-1][1] if a_k>0 else 0; hi=B[b_k+1][0] if b_k+1<len(B) else len(y)/SR
  a=max(a-LEAD.get(a_k,0.06),(lo+a)/2); b=min(b+0.35,hi-0.05)
  s=y[int(a*SR):int(b*SR)].copy(); fi=int(0.012*SR); fo=int(0.12*SR)
  s[:fi]*=np.linspace(0,1,fi); s[-fo:]*=np.linspace(1,0,fo)**2; return s
def groups(ks):
  runs=[[ks[0]]]
  for k in ks[1:]:
    if k==runs[-1][-1]+1 and B[k][0]-B[k-1][1]<0.7: runs[-1].append(k)
    else: runs.append([k])
  return runs
track=np.zeros(N,np.float32); report=[]
for name,ks,at,end in G:
  parts=[]
  R=groups(ks)
  for i,r in enumerate(R):
    sp=span(r[0],r[-1])
    if parts:  # overlap previous tail with 0.15s crossfade-ish gap
      ov=int(0.12*SR); prev=parts[-1]; parts[-1]=prev[:-ov]; sp=np.concatenate([prev[-ov:]+sp[:ov],sp[ov:]]) if len(sp)>ov else sp
    parts.append(sp)
  seg=np.concatenate(parts); L=len(seg)/SR; W=end-at; tempo=1.0
  if L-0.3>W:
    tempo=(L-0.3)/W
    tmp=f'{S}/vo/_t.wav'; sf.write(tmp,seg,SR)
    seg=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',tmp,'-af',f'atempo={tempo:.4f}','-f','f32le','-ac','1','-ar',str(SR),'-']),np.float32)
  h=int(0.02*SR); e=np.sqrt(np.convolve(seg**2,np.ones(h)/h,'same')); act=e>10**(-40/20)
  seg=seg*(10**(-20/20)/np.sqrt(np.mean(seg[act]**2)))
  i=int(at*SR); track[i:i+len(seg)]+=seg[:N-i]
  report.append(f'{name:6s} {at:6.1f}s  {L:5.2f}s / {W:5.2f}s  tempo {tempo:.3f}')
print('\n'.join(report))
# room tone bed from the denoised silent intro, looped with crossfades
rt=y[int(0.8*SR):int(4.7*SR)].copy(); xf=int(0.3*SR); bed=np.zeros(N,np.float32); pos=0; w=np.linspace(0,1,xf)
while pos<N:
  c=rt.copy(); c[:xf]*=w; c[-xf:]*=w[::-1]; L=min(len(c),N-pos); bed[pos:pos+L]+=c[:L]; pos+=len(c)-xf
gain=10**(-20/20)/np.sqrt(np.mean(np.concatenate([g for g in [track[track!=0]]])**2)) if False else 1.0
track=track+bed*0.9
sf.write(f'{S}/vo/uvo_track_raw.wav',track,SR)
