import numpy as np, soundfile as sf, sys
S=sys.argv[1]; SR=48000; N=int(3861/30*SR)
mus,_=sf.read(f'{S}/vo/music_edit.wav',dtype='float32'); mus=mus[:N]
vo,_=sf.read(f'{S}/vo/uvo_track_proc.wav',dtype='float32'); vo=vo[:N]
if vo.ndim==1: vo=np.stack([vo,vo],1)
h=int(0.02*SR); e=np.sqrt(np.convolve(vo[:,0]**2,np.ones(h)/h,'same')); act=e>10**(-42/20)
voR=np.sqrt(np.mean(vo[act,0]**2)); vo*=10**(-17/20)/voR
# duck: hold activity 0.35s, then smooth
k=int(0.35*SR); a=np.convolve(act.astype(np.float32),np.ones(k),'same')>0
duck=np.convolve(a.astype(np.float32),np.ones(int(0.25*SR))/int(0.25*SR),'same').clip(0,1)
musR=np.sqrt(np.mean(mus**2)); mus=mus*(10**(-16/20)/musR)
g=(1-duck)*1.0+duck*0.30
mix=mus*g[:,None]+vo
f0=int(3841/30*SR); fade=np.ones(N); fade[f0:]=np.linspace(1,0,N-f0)**1.5
mix*=fade[:,None]
sf.write(f'{S}/vo/mix_user_raw.wav',mix,SR); sf.write(f'{S}/vo/vo_user_only.wav',vo*fade[:,None],SR)
print('peak',np.abs(mix).max())
