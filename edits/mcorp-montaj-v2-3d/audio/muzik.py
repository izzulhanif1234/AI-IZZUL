"""Muzik sahaja (lagu montaj), tiada kesan bunyi.  muzik.py WORK -> m_intro.wav, m_ending.wav, beat.json"""
import sys,os,json,subprocess,numpy as np
from scipy.io import wavfile
W=sys.argv[1]; M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../mcorp-montaj-v2'); SR=48000
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{M}/audio-src/song/song.mp3','-ar','48000','-ac','2','-c:a','pcm_f32le',f'{W}/song48.wav'],check=True)
song=wavfile.read(f'{W}/song48.wav')[1]; bt=np.load(f'{M}/audio-src/song_beats.npy'); n=lambda s:int(round(s*SR)); NB,ND=59,40    # beat intro, beat drop
i0=460-ND; t0=bt[i0]; D=bt[i0+NB]-t0; x=song[n(t0):n(t0)+n(D)].copy(); t=np.arange(len(x))/SR; x*=np.interp(t,[0,3,12,bt[460]-t0-.02,bt[460]-t0,D-.35,D],[.0,.45,.72,.86,1,1,0])[:,None]
pos=len(song)/SR-5.5; k=int(np.argmin(np.abs(bt-pos))); s=bt[k-24]+(pos-bt[k]); y=song[n(s):].copy(); E=len(y)/SR; t=np.arange(len(y))/SR; y*=np.interp(t,[0,.25,E-.95,E-.15],[0,.9,1,0])[:,None]
rel=lambda a,b:[round(float(v-a),3) for v in b]
for nm,q in(('m_intro',x),('m_ending',y)): q*=.80/np.abs(q).max(); wavfile.write(f'{W}/{nm}.wav',SR,(q*32767).astype('<i2')); print(nm,round(len(q)/SR,3),'rms',round(20*np.log10(np.sqrt((q**2).mean())),1))
b=[v for v in bt if v>=s-.05]; json.dump({'intro':rel(t0,bt[i0:i0+NB+1]),'ending':rel(s,b)+[round(E,3)]},open(f'{W}/beat.json','w')); print(rel(s,b)[:40],len(b),E)
