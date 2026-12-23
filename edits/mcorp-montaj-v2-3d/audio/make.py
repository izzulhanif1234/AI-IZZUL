"""Sound for the 3D intro and ending, from the montage's own song + synthesised effects.
make.py WORKDIR -> intro.wav (21.4 s), tail.wav (ending), full.wav (intro + montage mix + new ending)"""
import sys, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
W = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); M = f'{H}/../../mcorp-montaj-v2'; SR = 48000; rng = np.random.default_rng(3)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{M}/audio-src/song/song.mp3', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', f'{W}/song48.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{M}/public/audio/mix.wav', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', f'{W}/mix48.wav'], check=True)
song = wavfile.read(f'{W}/song48.wav')[1]; mix = wavfile.read(f'{W}/mix48.wav')[1]; bt = np.load(f'{M}/audio-src/song_beats.npy'); n = lambda s: int(round(s*SR)); T = lambda s: np.arange(n(s))/SR; db = lambda x: 10**(x/20)
flt = lambda x, f, k: sosfilt(butter(2, f, btype=k, fs=SR, output='sos'), x, axis=0)
ir = rng.normal(size=(n(3.2), 2))*np.exp(-T(3.2)*2.1)[:, None]; ir = flt(ir, 5200, 'low'); ir /= np.sqrt((ir**2).sum(0))
rev = lambda x, w=.5: np.pad(x, ((0, n(3.2)), (0, 0)))+w*np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)+n(3.2)] if len(x)+n(3.2) <= len(x)+len(ir)-1 else np.pad(fftconvolve(x[:, c], ir[:, c]), (0, 1)) for c in (0, 1)], 1)
st = lambda x, p=0: np.stack([x*np.cos((p+1)*np.pi/4), x*np.sin((p+1)*np.pi/4)], 1)*1.414
def sweepnoise(d, f0, f1, shape):                                    # band-passed noise whose centre glides
    N = n(d); x = rng.normal(size=N); out = np.zeros(N); k = 1024; w = np.hanning(2*k)
    for i in range(0, N-2*k, k): f = f0*(f1/f0)**(i/N); s = np.fft.rfft(x[i:i+2*k]*w); q = np.fft.rfftfreq(2*k, 1/SR)+1; out[i:i+2*k] += np.fft.irfft(s*np.exp(-(np.log(q/f)/.55)**2))
    return out/(np.abs(out).max()+1e-9)*shape(np.linspace(0, 1, N))
whoosh = lambda d=1., f0=300, f1=3500: sweepnoise(d, f0, f1, lambda u: np.sin(np.pi*u**1.6)**2)
def boom(d=2.6): t = T(d); return np.sin(2*np.pi*(38*t+34*(1-np.exp(-t*9))/9*1.6))*np.exp(-t*1.9)+.35*flt(rng.normal(size=len(t)), 900, 'low')*np.exp(-t*16)
def riser(d): t = T(d); u = t/d; return sweepnoise(d, 250, 7000, lambda u: u**2.4)*.8+.25*np.sin(2*np.pi*np.cumsum(110*2**(u*2))/SR)*u**3
def chime(f, d=2.4): t = T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, a, k in ((1, 1, 2.2), (2.01, .5, 3.4), (3.02, .28, 5), (5.4, .12, 8)))*np.minimum(1, t*300)
def put(b, x, s, g=1, p=0):
    x = st(x, p) if x.ndim == 1 else x; i = n(s); j = max(0, -i); i = max(0, i); e = min(len(b), i+len(x)-j); b[i:e] += x[j:j+e-i]*g
def chroma(a, z):                                                    # strongest pitch classes, so the synths sit in the song's key
    x = song[n(a):n(z)].mean(1); s = np.abs(np.fft.rfft(x*np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), 1/SR); k = (f > 60) & (f < 1500); c = np.zeros(12); np.add.at(c, np.round(12*np.log2(f[k]/440)).astype(int) % 12, s[k]**2); return c
c = chroma(206, 213.3)+chroma(213.3, 221); key = max(((sum(c[(r+i) % 12] for i in sc)+.4*c[r], r, m) for r in range(12) for m, sc in (('maj', (0, 2, 4, 5, 7, 9, 11)), ('min', (0, 2, 3, 5, 7, 8, 10)))), key=lambda q: q[0]); r, md = key[1], key[2]; root = 55*2**(r/12); th = 4 if md == 'maj' else 3; print('key', 'A A# B C C# D D# E F F# G G#'.split()[r], md)
def pad(d, notes):
    t = T(d); o = np.zeros((len(t), 2))
    for i, m in enumerate(notes):
        for q in (-1, 1): f = root*2**(m/12)*(1+q*.0016); o[:, (q+1)//2] += sum(np.sin(2*np.pi*f*h*t+i+h)/h**1.7 for h in range(1, 7))*(1+.25*np.sin(2*np.pi*.13*t+i))
    return flt(o/len(notes), 1800, 'low')
RMS = lambda x: np.sqrt(np.mean(x**2))
# ---------------- intro ----------------
D, DROP = 21.4, 14.0; b = np.zeros((n(D+3.2), 2)); drop = bt[460]; off = drop-DROP                       # beat 460 = the song's drop
p = pad(9.5, (0, 7, 12, 12+th, 19)); u = np.linspace(0, 1, len(p))[:, None]; b[:len(p)] += p*np.minimum(1, u*4)*np.minimum(1, (1-u)*3)*.13
t = T(8); sea = flt(rng.normal(size=(len(t), 2)), (200, 1600), 'band')*(.5+.5*np.sin(2*np.pi*t/3.7-1))[:, None]**2; e = np.minimum(1, t*1.5)*np.clip((6.2-t)/2.6, 0, 1); b[:len(t)] += sea*e[:, None]*.10
fx = np.zeros((n(D), 2))
for i, k in enumerate((12+th, 19, 24, 24+th)): put(fx, chime(root*2**(k/12)*2), 1.95+i*.21, .10, -.4+i*.25)                          # the light wakes
put(fx, boom(), .15, .35); put(fx, whoosh(1.5, 200, 3000), 3.0, .42, .2); put(fx, boom(1.6), 3.65, .4)
for s, pn in ((5.2, -.6), (6.35, .6), (7.75, -.6), (9.0, .6), (10.1, -.4)): put(fx, whoosh(.8, 500, 2400), s-.35, .15, pn)          # along the river
for q in rng.uniform(0, 2.4, 26): put(fx, chime(root*2**(rng.choice((24, 24+th, 31, 36))/12)*2, .7), 11.1+q, .022, rng.uniform(-.8, .8))     # points assembling
put(fx, riser(2.9), DROP-2.9, .30); put(fx, boom(3.2), DROP, .85)
for i in range(6): put(fx, whoosh(.55, 700, 5000), DROP+.1+i*.13, .13, -.8+i*.32)
put(fx, whoosh(1.1, 300, 4500), 15.35, .34)
for i in range(6): put(fx, whoosh(.7, 900, 3800), 15.85+(i+.75)*.924, .17, .75 if i % 2 else -.75)
put(fx, riser(1.1), D-1.1, .30); b[:n(D)] += 0; r1 = rev(fx, .35); b[:len(r1)] += r1[:len(b)]
a0 = 5.6; m = song[n(a0+off):n(D+off)+n(.4)].copy(); g = np.interp(np.arange(len(m))/SR+a0, [a0, 7.6, 13.9, 14.0, D-.25, D+.05], [0, .75, .95, 1, 1, 0]); b[n(a0):n(a0)+len(m)] += m*g[:, None]*.92
# ---------------- ending ----------------
CUT = 123.2; pos = len(song)/SR-(128.7-CUT); k = int(np.argmin(np.abs(bt-pos))); shift = bt[k]-bt[k-24]; END = 128.7-CUT+shift; print('song at cut', round(pos, 2), 'beat err', round(bt[k]-pos, 3), 'ending length', round(END, 2))
last = pos-shift; tail = np.zeros((n(END)+n(3.2), 2)); m = song[n(last):n(last)+n(END)]; ref = RMS(mix[n(124.2):n(126.4)])/RMS(song[n(pos+1):n(pos+3.2)]); print('mix gain', round(ref, 3)); HIT = 5.55
g = np.interp(np.arange(len(m))/SR, [0, 1.2, HIT-.05, HIT, END-.95, END-.15], [.5, .72, .85, 1, 1, 0]); tail[:len(m)] += m*g[:, None]*max(ref, .75)
fe = np.zeros((n(END), 2))
for i in range(7): put(fe, whoosh(.75, 400, 3600), 1.75+i*.462+.1, .15, (-.8+i*.27)); put(fe, chime(root*2**((0, th, 7, 12, 12+th, 19, 24)[i]/12)*4, 1.6), 1.75+i*.462+.9, .085, (-.8+i*.27)*.4)
put(fe, riser(1.3), HIT-1.3, .24); put(fe, boom(3.2), HIT, .8); put(fe, whoosh(2.6, 200, 2600), 5.8, .30); put(fe, whoosh(1.2, 300, 3000), 10.4, .2)
for i, q in enumerate((0, 7, 12, 12+th, 19)): put(fe, chime(root*2**(q/12)*2, 3.4), 11.15+i*.05, .10, -.4+i*.2)
put(fe, boom(2.6), 11.1, .45); r2 = rev(fe, .4); L = min(len(r2), len(tail)); tail[:L] += r2[:L]; tail = tail[:n(END)]; tail[-n(.35):] *= np.linspace(1, 0, n(.35))[:, None]
# ---------------- join ----------------
def limit(x, c=.82):
    a = np.abs(x).max(1); w = n(.004); e = np.maximum.reduceat(a, np.arange(0, len(a), w)); e = np.maximum(e, np.maximum(np.r_[e[1:], 0], np.r_[0, e[:-1]])); g = np.minimum(1, c/np.maximum(e, 1e-6))
    for i in range(1, len(g)): g[i] = min(g[i], g[i-1]+.012)
    return x*np.interp(np.arange(len(x)), np.arange(len(g))*w+w/2, g)[:, None]
b = limit(b*.80); body = mix[:n(CUT)]; X = n(.12); q = np.linspace(0, np.pi/2, X)[:, None]; full = np.zeros((n(D)+n(CUT)+n(END), 2)); full[:len(b)] += b; full[n(D):n(D)+n(CUT)] += body; J = n(D)+n(CUT); tail = limit(tail*.86)
full[J:J+X] += mix[n(CUT):n(CUT)+X]*np.cos(q); tail[:X] *= np.sin(q); full[J:J+len(tail)] += tail; full = limit(full, .84)
for nme, x in (('intro', b), ('tail', tail), ('full', full)): wavfile.write(f'{W}/{nme}.wav', SR, (x*32767).astype('<i2')); print(nme, round(len(x)/SR, 3), 's rms', round(20*np.log10(RMS(x)), 1), 'peak', round(np.abs(x).max(), 2))
