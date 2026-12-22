"""Original score (General MIDI, FluidR3 soundfont) + SFX + cleaned speech -> hf/assets/audio/mix.wav
usage: build_audio.py SOURCE.mp4 WORKDIR"""
import sys, subprocess, random, numpy as np, soundfile as sf, mido
from pathlib import Path
SRC, W = sys.argv[1], Path(sys.argv[2]); W.mkdir(exist_ok=True, parents=True)
HERE = Path(__file__).parent; SFX = HERE.parent / "mcorp-ulasan/hf/assets/sfx"
SR, TOTAL, OFF = 48000, 62.0, 4.25          # film time = source time + OFF
HIT1, HIT2 = 2.4, 57.0; BAR = (HIT2 - HIT1) / 23; BPM = 240 / BAR   # 23 bars between the two big hits
random.seed(7)
T0 = HIT1 - BAR                               # bar 0 starts here (~0.03 s)
mid = mido.MidiFile(ticks_per_beat=480); ev = []
def note(ch, p, bar, beat, dur, vel):
    a = int((bar * 4 + beat) * 480) + random.randint(0, 6); ev.append((a, 1, ch, p, max(1, min(127, int(vel + random.uniform(-4, 4)))))); ev.append((a + int(dur * 480) - 10, 0, ch, p, 0))
PROG = {0: 0, 1: 48, 2: 46, 3: 45, 4: 60, 5: 47, 6: 9, 7: 43, 8: 61, 10: 73}
PAN = {0: 58, 1: 64, 2: 84, 3: 44, 4: 50, 5: 64, 6: 90, 7: 70, 8: 76, 9: 64, 10: 40}
D = dict(D=(38, [62, 66, 69]), A=(33, [61, 64, 69]), Bm=(35, [62, 66, 71]), G=(31, [62, 67, 71]), Em=(40, [64, 67, 71]), As=(33, [62, 64, 69]))
seq = ["A"] + ["D", "A", "Bm", "G", "D", "A", "G", "A", "Bm", "G", "D", "A", "G", "D", "Em", "As", "D", "A", "Bm", "G", "Em", "G", "A"] + ["D", "G", "D"]
MEL = {1: [(0, 1.5, 74), (1.5, .5, 73), (2, 1, 74), (3, 1, 78)], 2: [(0, 3, 76), (3, 1, 73)],
       13: [(0, 2, 71), (2, 2, 74)], 14: [(0, 2, 78), (2, 2, 76)], 15: [(0, 2, 79), (2, 2, 78)], 16: [(0, 4, 76)],
       21: [(0, 2, 79), (2, 2, 78)], 22: [(0, 2, 74), (2, 2, 79)], 23: [(0, 2, 76), (2, 1, 78), (3, 1, 79)],
       24: [(0, 1.5, 81), (1.5, .5, 78), (2, 2, 81)], 25: [(0, 2, 83), (2, 2, 81)], 26: [(0, 4, 78)]}
for b, c in enumerate(seq):
    root, tri = D[c]; big = b in (1, 2) or b >= 24; build = b in (0, 22, 23)
    lvl = 100 if big else 60 if build else 46 + (6 if 13 <= b <= 16 else 0)
    for p in tri: note(1, p, b, 0, 4, lvl); note(1, p - 12, b, 0, 4, lvl - 10)
    note(7, root + 0, b, 0, 4, lvl); 
    if big: note(7, root + 12, b, 0, 4, 85)
    if b > 0 and b < 26:                      # piano arpeggio, eighths
        for i, p in enumerate([tri[0], tri[1], tri[2], tri[0] + 12, tri[2], tri[1], tri[2], tri[1]]): note(0, p, b, i * .5, .9, (78 if big else 52) + (8 if i == 0 else 0))
        note(0, root + 12, b, 0, 3.8, 70 if big else 50)
    if 9 <= b <= 16 or 19 <= b <= 23:         # pizzicato pulse
        for i in range(8): note(3, tri[i % 3] - (12 if i % 2 == 0 else 0), b, i * .5, .3, 56 + (10 if i % 4 == 0 else 0))
    if 13 <= b <= 16 or b >= 22 and b < 26 or b in (1, 2):   # kompang-style hand drum pattern (congas/taiko tom)
        for x, n, v in [(0, 64, 74), (.75, 62, 52), (1.5, 63, 62), (2, 64, 70), (2.5, 62, 50), (3, 63, 60), (3.5, 63, 66)]: note(9, n, b, x, .3, v + (16 if big else 0))
    if b in (0, 23):                          # timpani roll + snare swell into the hits
        for i in range(32): note(5, 45, b, i / 8, .2, 30 + i * 2.4)
        for i in range(16): note(9, 38, b, 2 + i / 8, .1, 18 + i * 3.5)
    if b in (1, 24): note(5, 38, b, 0, 2, 118); note(9, 49, b, 0, 3, 104); note(9, 35, b, 0, 1, 118)
    if b in (2, 25): note(5, 45, b, 0, 2, 96)
    if b == 26: note(5, 38, b, 0, 3, 110); note(9, 49, b, 0, 3, 80)
    if b in (3, 7, 11, 17, 21, 24, 26):       # harp run at section starts
        for i, p in enumerate([tri[0] - 12, tri[1] - 12, tri[2] - 12, tri[0], tri[1], tri[2], tri[0] + 12, tri[1] + 12]): note(2, p, b, i * .125, 1.5, 66 + i * 2)
    for x, d, p in MEL.get(b, []):
        if big: note(4, p - 12, b, x, d, 98); note(8, p, b, x, d, 78); note(1, p + 12 if p < 76 else p, b, x, d, 88)
        else: note(10, p, b, x, d, 58)
    if b in (1, 2, 24, 25, 26) or 17 <= b <= 20:
        for i in (0, 1.5, 3): note(6, tri[int(i) % 3] + 24, b, i, .5, 62 if big else 44)
tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=int(60e6 / BPM)))
for ch, pr in PROG.items(): tr.append(mido.Message("program_change", channel=ch, program=pr))
for ch, pn in PAN.items(): tr.append(mido.Message("control_change", channel=ch, control=10, value=pn)); tr.append(mido.Message("control_change", channel=ch, control=91, value=75))
t = 0
for a, on, ch, p, v in sorted(ev): tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=p, velocity=v, time=a - t)); t = a
mid.save(W / "score.mid")
subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.6", "-F", W / "score.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", W / "score.mid"], check=True)
N = int(TOTAL * SR); ax = np.arange(N) / SR
def put(buf, x, at, g=1.0):
    i = int(at * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i); buf[i:i + n] += x[:n] * g
def load(p, *af):
    o = W / "tmp.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vn", "-ac", "2", "-ar", str(SR), *(["-af", ",".join(af)] if af else []), str(o)], check=True); return sf.read(o)[0]
# speech
sp = np.zeros((N, 2)); v = load(SRC, "highpass=f=85", "afftdn=nr=12:nf=-48", "equalizer=f=260:t=q:w=1:g=-2", "equalizer=f=3400:t=q:w=1.2:g=2.5", "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=160", "loudnorm=I=-16:TP=-2:LRA=7")
a, b = 1.60, 51.45; v = v[int(a * SR):int(b * SR)]; f = int(.05 * SR); v[:f] *= np.linspace(0, 1, f)[:, None]; v[-4 * f:] *= np.linspace(1, 0, 4 * f)[:, None]
put(sp, v, a + OFF)
# music, ducked under the speech
m = sf.read(W / "score.wav")[0]; mu = np.zeros((N, 2)); put(mu, m, T0); mu /= np.abs(mu).max()
g = np.interp(ax, [0, 5.1, 5.9, 9.7, 10.0, 10.3, 50.9, 51.3, 55.3, 56.1, 59.6, 61.9], [.62, .62, .42, .42, .5, .42, .42, .42, .34, .7, .66, 0]); mu *= g[:, None]
# sfx
fx = np.zeros((N, 2)); rng = np.random.default_rng(3)
def boom(at, g, pan):                          # synthesised firework: thump + crackle tail
    n = int(1.8 * SR); tt = np.arange(n) / SR
    th = np.sin(2 * np.pi * (48 * tt + 30 * (1 - np.exp(-tt * 18)) / 18)) * np.exp(-tt * 7)
    ns = np.convolve(rng.normal(size=n), np.ones(24) / 24, "same") * np.exp(-tt * 9) * 2.2
    cr = np.zeros(n)
    for k in rng.uniform(.25, 1.5, 70): i = int(k * SR); L = min(260, n - i); cr[i:i + L] += rng.normal(size=L) * np.exp(-np.arange(L) / 45) * np.exp(-k * 1.6) * .3
    x = th * .8 + ns + cr; put(fx, np.stack([x * (1 - pan), x * (1 + pan)], 1) * .5, at, g)
for f_, at, g_ in [("riser", .0, .22), ("whoosh-cinematic", 1.35, .4), ("impact-bass-2", 2.38, .6), ("sparkle", 2.6, .3), ("whoosh", 5.2, .5), ("whoosh-short", 7.0, .25), ("whoosh", 11.25, .28), ("sparkle", 16.3, .16),
                   ("whoosh-short", 19.1, .25), ("pop", 22.05, .22), ("pop", 23.8, .22), ("pop", 25.6, .22), ("whoosh-short", 31.6, .25), ("pop", 36.4, .22), ("pop", 38.0, .22), ("pop", 39.45, .22), ("chime", 42.4, .16),
                   ("whoosh", 43.7, .28), ("ping", 46.7, .14), ("ping", 47.85, .14), ("ping", 49.05, .14), ("whoosh-short", 51.0, .25), ("pop", 52.3, .4), ("sparkle", 52.35, .25), ("whoosh", 55.65, .5), ("impact-bass-1", 57.0, .45), ("sparkle", 57.2, .3)]:
    put(fx, load(SFX / f"{f_}.mp3"), at, g_)
for at, g_, p in [(2.4, .5, 0), (2.95, .32, -.5), (3.35, .3, .5), (3.95, .26, -.3), (4.45, .24, .4)]: boom(at, g_, p)
mix = sp + mu + fx; mix = np.tanh(mix * 1.02) if np.abs(mix).max() > 1 else mix
sf.write(W / "raw.wav", mix, SR); out = HERE / "hf/assets/audio/mix.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "raw.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
for nme, x, r in (("speech", sp, slice(int(20 * SR), int(50 * SR))), ("music under speech", mu, slice(int(20 * SR), int(50 * SR))), ("intro", mix, slice(0, 5 * SR))): print(nme, "rms dB", round(20 * np.log10(np.sqrt((x[r] ** 2).mean())), 1))
