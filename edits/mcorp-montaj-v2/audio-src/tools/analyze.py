import sys, numpy as np, librosa, librosa.display, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
y, sr = librosa.load(sys.argv[1], sr=22050, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
bt = librosa.frames_to_time(beats, sr=sr)
print('tempo', tempo, 'nbeats', len(bt), 'first beats', np.round(bt[:8],2))
# downbeat guess: strongest of 4 phases by onset
oenv = librosa.onset.onset_strength(y=y, sr=sr)
ph=[oenv[beats[i::4]].mean() for i in range(4)]; print('phase strength', np.round(ph,2))
rms = librosa.feature.rms(y=y, hop_length=2205)[0]  # 0.1s
t = np.arange(len(rms))*0.1
# vocal-ish band energy (300-3400Hz) of harmonic part
yh = librosa.effects.harmonic(y)
S_ = np.abs(librosa.stft(yh, hop_length=2205, n_fft=4096))
f = librosa.fft_frequencies(sr=sr, n_fft=4096)
band = S_[(f>300)&(f<3400)].mean(0)
# per 2s summary
for s in range(0, int(t[-1]), 4):
    m = (t>=s)&(t<s+4)
    print(f'{s:4d}s rms={rms[m].mean():.3f} band={band[:len(rms)][m].mean():.3f}')
fig, ax = plt.subplots(2,1,figsize=(26,7))
ax[0].plot(t, rms); ax[0].set_xticks(np.arange(0,t[-1],5)); ax[0].grid(True)
for b in bt[::4]: ax[0].axvline(b, color='r', alpha=0.15)
D = librosa.amplitude_to_db(np.abs(librosa.stft(y, hop_length=1024)), ref=np.max)
librosa.display.specshow(D, sr=sr, hop_length=1024, x_axis='time', y_axis='log', ax=ax[1]); ax[1].set_xticks(np.arange(0,t[-1],5))
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=60)
np.save(sys.argv[3], bt)
