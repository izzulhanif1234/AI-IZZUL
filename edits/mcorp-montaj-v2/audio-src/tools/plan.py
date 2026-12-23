import numpy as np, librosa, sys
bt=np.load(sys.argv[2])
y,sr=librosa.load(sys.argv[1],sr=22050,mono=True)
rms=librosa.feature.rms(y=y,hop_length=2205)[0]
for K in (268,272,276,280):
  for vj in (6.0,10.0):
    i=np.argmin(abs(bt-vj)); off=bt[i+K]-bt[i]
    print(f'K={K} junction video {bt[i]:.2f}->song {bt[i+K]:.2f} off={off:.2f} drop@video {213.32-off:.2f} songend@video {258.41-off:.2f} videoend(128.7)@song {128.7+off:.2f}')
print('rms 246-258.4 per .25s:'); r=librosa.feature.rms(y=y,hop_length=551)[0]
print(np.round(r[int(246*40):][::10],3))
