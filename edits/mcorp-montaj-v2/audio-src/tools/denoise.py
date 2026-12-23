# Langkah denoise VO (dijalankan inline semasa sesi asal). Guna: python3 denoise.py <S>
# Input: <S>/uservo_raw.wav  (ffmpeg -i uservo/vo.mp4 -ac 1 -ar 48000 uservo_raw.wav)
# Output: <S>/uservo_dn.wav
import sys, soundfile as sf, noisereduce as nr
S=sys.argv[1]
y,sr=sf.read(f'{S}/uservo_raw.wav'); y=y.astype('float32')
d=nr.reduce_noise(y=y,sr=sr,y_noise=y[int(0.7*sr):int(4.8*sr)],stationary=True,prop_decrease=0.72,n_fft=2048,time_mask_smooth_ms=64,freq_mask_smooth_hz=500)
sf.write(f'{S}/uservo_dn.wav',d,sr)
