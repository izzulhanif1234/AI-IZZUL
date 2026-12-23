import numpy as np, soundfile as sf, json, sys
S=sys.argv[1]; LD=sys.argv[2] if len(sys.argv)>2 else 'lines'; SR=48000; DUR=3861/30
bt=np.load(f'{S}/song_beats.npy')
song,_=sf.read(f'{S}/song/song48.wav',dtype='float32')
# --- music edit: [0,bt15] + [bt287,bt527] + [bt531,end]
cuts=[(0.0,bt[15]),(bt[287],bt[527]),(bt[531],len(song)/SR)]
X=int(0.04*SR)  # 40ms equal-power crossfade around each cut
out=song[int(cuts[0][0]*SR):int(cuts[0][1]*SR)].copy()
for a,b in cuts[1:]:
  seg=song[int(a*SR)-X//2:int(b*SR)]
  t=np.linspace(0,np.pi/2,X)[:,None]
  head=out[-X//2:]; ext=song[int(len(out)):0] # placeholder
  # overlap: last X/2 of out + X/2 beyond original cut point of previous segment
  prev_tail=out[-X//2:]
  out=out[:-X//2]
  over=np.concatenate([prev_tail, np.zeros((X-X//2,2),np.float32)])  # simple: tail then silence
  over=over*np.cos(t)+seg[:X]*np.sin(t)
  out=np.concatenate([out,over,seg[X:]])
n=int(DUR*SR); out=out[:n]
if len(out)<n: out=np.concatenate([out,np.zeros((n-len(out),2),np.float32)])
print('edited music', len(out)/SR, 's')
# --- VO
lines=json.load(open(f'{S}/vo/script.json'))
vo=np.zeros_like(out); duck=np.zeros(n,np.float32)
for L in lines:
  v,_=sf.read(f'{S}/vo/{LD}/{L["id"]}.wav',dtype='float32')
  rms=np.sqrt(np.mean(v**2)); v=v*(0.12/rms)   # level-match lines
  i=int(L['at']*SR); vo[i:i+len(v)]+=v[:n-i]
  duck[max(0,i-int(0.25*SR)):min(n,i+len(v)+int(0.35*SR))]=1
# smooth duck envelope (attack/release ~0.3s)
k=int(0.3*SR); ker=np.ones(k)/k
duck=np.convolve(duck,ker,'same').clip(0,1)
mg=1.0*(1-duck)+0.28*duck          # ~ -11 dB under VO
mus=out*mg[:,None]*0.85
# final fade synced with fade-to-black (frames 3841-3861)
f0=int(3841/30*SR); fade=np.ones(n); fade[f0:]=np.linspace(1,0,n-f0)**1.5
mix=(mus+vo)*fade[:,None]; vo_only=vo*fade[:,None]
sf.write(f'{S}/vo/mix_raw.wav',mix,SR); sf.write(f'{S}/vo/vo_raw.wav',vo_only,SR); sf.write(f'{S}/vo/music_edit.wav',out*fade[:,None],SR)
print('peak mix',np.abs(mix).max())
