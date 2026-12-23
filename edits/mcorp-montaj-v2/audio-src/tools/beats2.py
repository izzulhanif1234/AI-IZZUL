import numpy as np, librosa, sys
y, sr = librosa.load(sys.argv[1], sr=22050, mono=True)
bt=np.load(sys.argv[2])
oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=512); ot=librosa.times_like(oenv,sr=sr,hop_length=512)
d=np.diff(bt); print('median period',np.median(d),'std',d.std())
# bass energy (<150Hz) per beat to find downbeats/kicks
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512)); f=librosa.fft_frequencies(sr=sr,n_fft=2048)
bass=S[f<150].sum(0)
def at(t): i=np.searchsorted(ot,t); return oenv[i], bass[i]
for lo,hi in [(0,12),(70,90),(198,216),(244,259)]:
  print('---',lo,hi)
  for i,b in enumerate(bt):
    if lo<=b<hi: o,ba=at(b); print(f'{i:3d} {b:7.2f} on={o:5.1f} bass={ba:7.1f}')
