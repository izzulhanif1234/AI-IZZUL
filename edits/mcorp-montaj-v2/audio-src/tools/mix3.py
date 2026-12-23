import numpy as np, soundfile as sf, sys, subprocess
from scipy.signal import iirpeak, lfilter, butter, sosfilt
S=sys.argv[1]; SR=48000; N=int(3861/30*SR)
bt=np.load(f'{S}/song_beats.npy'); song,_=sf.read(f'{S}/song/song48.wav',dtype='float32')
# --- music edit with 120ms equal-power crossfades
segs=[(0.0,bt[15]),(bt[287],bt[527]),(bt[531],len(song)/SR)]; X=int(0.12*SR); h=X//2
t=np.linspace(0,np.pi/2,X)[:,None]
out=song[:int(segs[0][1]*SR)+h].copy()
for a,b in segs[1:]:
  ia=int(a*SR); nxt=song[ia-h:int(b*SR)+h]
  out=np.concatenate([out[:-X], out[-X:]*np.cos(t)+nxt[:X]*np.sin(t), nxt[X:]])
mus=out[:N]
# --- VO
vo,_=sf.read(f'{S}/vo/uvo_track_proc.wav',dtype='float32'); vo=vo[:N]
if vo.ndim==1: vo=np.stack([vo,vo],1)
hh=int(0.02*SR); e=np.sqrt(np.convolve(vo[:,0]**2,np.ones(hh)/hh,'same')); act=e>10**(-38/20)
vo*=10**(-17/20)/np.sqrt(np.mean(vo[act,0]**2))
# constant low bed: music stays at the ducked level for the whole VO span (no swells between phrases);
# only after the last VO line does it rise gently into the end card
idx=np.where(e>10**(-26/20))[0]; last=idx[-1]/SR
env=np.ones(N,np.float32)
r0=int((last+0.6)*SR); r1=int((last+2.0)*SR)
env[r0:r1]=np.cos(np.linspace(0,np.pi/2,r1-r0))**2*0.6+0.4; env[r1:]=0.4
print('last VO at %.2fs'%last)
mus*=10**(-16/20)/np.sqrt(np.mean(mus**2))
# mid-range carve on music under VO (-5dB around 2.5kHz)
sos=butter(2,[1200,4500],btype='bandpass',fs=SR,output='sos'); band=sosfilt(sos,mus,axis=0)
carved=mus-band*(1-10**(-5/20))
gm=(1-env)*1.0+env*0.22
musf=(mus*(1-env)[:,None]+carved*env[:,None])*gm[:,None]
mix=musf+vo
# ending: 2s fade over the end card, tied to song's natural tail
f0=int(126.7*SR); fade=np.ones(N); fade[f0:]=np.cos(np.linspace(0,np.pi/2,N-f0))**2
mix*=fade[:,None]
sf.write(f'{S}/vo/mix_user_raw.wav',mix.astype(np.float32),SR); sf.write(f'{S}/vo/vo_user_only.wav',(vo*fade[:,None]).astype(np.float32),SR)
print('peak',np.abs(mix).max())
