"""python gubah.py WORK intro|ending : muzik orkestra ASLI (bukan lagu MCORP), G major, ikut rentak video.
Kord akhir intro (D) selesai ke G tepat pada ketukan montaj saat 10.36. Perlu fluidsynth + MuseScore_General (MIT)."""
import os, sys, json, subprocess, wave, numpy as np, pretty_midi as pm
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve, butter, sosfilt
S, X = sys.argv[1:3]; SR = 48000; J = json.load(open(S+'/pl/beat.json')); SF = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'; R = np.random.default_rng(7)
if X == 'intro':
    B = J['intro']; SP = B[40]-B[32]; g = lambda n: B[n] if n <= 40 else B[n-8]+SP if n <= 48 else B[n-16]+2*SP if n <= 56 else B[n-24]+3*SP; T = [g(n) for n in range(73)]; AKHIR = 33.197; EKOR = 3.2
else: T = list(J['ending']); AKHIR = 16.595; EKOR = 0.
while len(T) < 90: T.append(T[-1]+(T[-1]-T[-9])/8)
def b(n): i = int(np.floor(n)); return T[i]+(T[i+1]-T[i])*(n-i)
KIT = {}                                    # nama: [program, pan, gema, aras]
def alat(n, prog, pan, gema, aras, kit=False): p = pm.Instrument(prog, is_drum=kit); KIT[n] = [p, pan, gema, aras]; return p
for a in [('biola', 48, -.35, .30, .95), ('biola2', 49, .10, .38, .85), ('cello', 48, .35, .28, .95), ('bass', 43, .25, .18, 1.0), ('tremolo', 44, -.15, .4, .6), ('spik', 48, -.25, .22, .80), ('pizz', 45, .2, .3, .7), ('horn', 60, -.30, .42, 1.05), ('trombon', 57, .35, .34, .75), ('trompet', 56, .15, .38, .62), ('tuba', 58, .3, .25, .7), ('koir', 52, 0, .5, .85), ('harp', 46, -.45, .42, .8), ('seruling', 73, .2, .5, .85), ('piano', 0, .0, .4, .7), ('glock', 9, .4, .5, .40), ('timpani', 47, .1, .35, .95), ('taiko', 116, 0, .30, .95)]: alat(*a)
alat('kit', 48, 0, .4, .75, True); alat('tangan', 0, .3, .25, .55, True)
def n(al, pit, a, z, v, lari=.006):
    for p in np.atleast_1d(pit): KIT[al][0].notes.append(pm.Note(int(np.clip(v+R.integers(-3, 4), 1, 127)), int(p), max(0, b(a)+R.normal(0, lari)), max(.05, b(z))))
def exp(al, *t):                            # ekspresi CC11: (rentak, nilai)
    x = [b(q[0]) for q in t]; y = [q[1] for q in t]; [KIT[al][0].control_changes.append(pm.ControlChange(11, int(np.interp(s, x, y)), float(s))) for s in np.arange(0, b(80) if X == 'intro' else b(38), .04)]
N0 = {'C': 0, 'D': 2, 'E': 4, 'F#': 6, 'G': 7, 'A': 9, 'B': 11}; K = {'G': (7, 11, 2), 'Em': (4, 7, 11), 'C': (0, 4, 7), 'D': (2, 6, 9), 'Am': (9, 0, 4), 'Dsus': (2, 7, 9), 'Cmaj9': (0, 4, 7, 11, 2), 'Gadd': (7, 9, 11, 2), 'Bm': (11, 2, 6), 'D/F#': (6, 9, 2)}
AK = {'D/F#': 6}
def suara(k, lo, hi): return [p for p in range(lo, hi+1) if p % 12 in K[k]]
def akar(k, o): return 12*o+AK.get(k, K[k][0])
def alas(P, vs, al=('biola2', 'cello'), lo=(62, 48), hi=(79, 62)):
    for (a, z, k), v in zip(P, vs):
        for q, l, h in zip(al, lo, hi): n(q, suara(k, l, h)[:4], a, z+.12, v)
        n('bass', akar(k, 3), a, z+.05, v+4)
def osti(P, vs, bah=2, al='spik', o=55, aks=14):                  # tali spiccato berdenyut
    for (a, z, k), v in zip(P, vs):
        s = suara(k, o, o+19); pola = [0, 2, 1, 2, 3, 2, 1, 2]
        for i in range(int(round((z-a)*bah))): t = a+i/bah; n(al, s[pola[i % 8] % len(s)], t, t+.62/bah, v+(aks if i % bah == 0 else 0), .003); n('cello', akar(k, 3)+(12 if i % 4 == 2 else 0), t, t+.55/bah, v-6, .003)
def brass(P, vs):
    for (a, z, k), v in zip(P, vs): n('trombon', suara(k, 48, 62)[:3], a, z, v); n('tuba', akar(k, 2)+12, a, z, v); n('horn', suara(k, 55, 67)[:3], a, z, v-6)
def lagu(M, al, v, tr=0):
    for a, d, p in M:
        for q in al: n(q, p+tr, a, a+d*.98, v, .004)
def gulung(a, z, v0, v1, al='timpani', p=43, laju=12):
    c = int((b(z)-b(a))*laju); [KIT[al][0].notes.append(pm.Note(int(v0+(v1-v0)*(i/c)**1.6), p, b(a)+(b(z)-b(a))*i/c, b(a)+(b(z)-b(a))*i/c+.25)) for i in range(c)]
def simbal(a, z, v): gulung(a, z, 6, v, 'kit', 59, 16)
def hentak(t, v=112, s=True, p=43): n('taiko', [41, 48], t, t+1.5, v, .001); n('kit', 36, t, t+1, v, .001); n('timpani', p, t, t+1.5, v-4, .001); s and n('kit', [57], t, t+4, v-18, .001)
def dram(a, z, v, pola=((0, 1), (.75, .55), (1.5, .8), (2, .7), (2.5, .5), (3, .9), (3.5, .6))):
    t = a
    while t < z-.01: [n('taiko', 45 if w > .75 else 52, t+q, t+q+.6, v*w, .004) for q, w in pola if t+q < z-.01]; t += 4
def kompang(a, z, v):                       # rebana/kompang: warna Melayu, halus
    for i in range(int((z-a)*4)): w = [1, 0, .5, .7, 0, .6, .85, .4][i % 8]; w and n('tangan', 64 if w > .8 else 63 if w > .55 else 62, a+i/4, a+i/4+.2, v*w, .004)
def petik(P, v, o=55, bah=2, al='harp'):
    for a, z, k in P:
        s = suara(k, o, o+31); m = int((z-a)*bah)
        for i in range(m): n(al, s[(i if (i//len(s)) % 2 == 0 else -i-1) % len(s)], a+i/bah, a+i/bah+1.6, v, .005)
def gliss(a, z, k, v, lo=50, hi=91): s = suara(k, lo, hi); [n('harp', p, a+(z-a)*i/len(s), z+1.5, v+i*2, .001) for i, p in enumerate(s)]
if X == 'intro':
    P0 = [(0, 4, 'Gadd'), (4, 8, 'Em')]; P1 = [(8, 12, 'C'), (12, 14, 'Dsus'), (14, 16, 'D')]; P2 = [(16, 20, 'G'), (20, 22, 'D/F#'), (22, 24, 'Em')]; P3 = [(24, 28, 'Cmaj9')]
    P4 = [(28, 32, 'G'), (32, 36, 'Em')]; P5 = [(36, 40, 'C'), (40, 42, 'Am'), (42, 44, 'D')]; P6 = [(44, 48, 'C')]; P7 = [(48, 50, 'G'), (50, 52, 'D/F#'), (52, 54, 'Em'), (54, 56, 'C')]; P8 = [(56, 58, 'Am'), (58, 60, 'D')]; P9 = [(60, 62, 'G'), (62, 64, 'Em'), (64, 66, 'C'), (66, 70, 'G')]; P10 = [(70, 72, 'C'), (72, 73.9, 'Dsus')]
    alas(P0+P1+P2+P3+P4+P5+P6+P7+P8+P9+P10, [52, 58, 66, 74, 80, 92, 92, 88, 62, 84, 84, 88, 90, 96, 80, 88, 88, 88, 90, 92, 96, 104, 100, 98, 92, 64, 56])
    # kapal di Selat: seruling + harp
    petik(P0, 50); lagu([(1, 1.5, 74), (2.5, .5, 76), (3, 1.5, 79), (4.5, .25, 78), (4.75, 1.25, 76), (6, .5, 74), (6.5, 1.5, 71)], ['seruling'], 78); n('kit', 57, 0, 4, 34)
    osti(P1, [44, 56, 66]); lagu([(8, 1.5, 64), (9.5, .5, 67), (10, 2, 72), (12, 1, 69), (13, 1, 67), (14, 2, 66)], ['horn'], 70); dram(8, 14, 52); gulung(13.5, 16, 24, 100, p=38); simbal(13, 16, 86); gliss(15.2, 16, 'D', 50)
    # Taming Sari
    TM = [(16, 1.5, 67), (17.5, .5, 69), (18, 2, 71), (20, 1.5, 74), (21.5, .5, 73-1), (22, 2, 71)]
    hentak(16, 122); lagu(TM, ['horn', 'trompet'], 100); lagu(TM, ['biola'], 88, 12); osti(P2, [82, 82, 78], 4); brass(P2, [92, 88, 78]); dram(16, 22, 96); simbal(21, 23.8, 60)
    # langit + awan: semua ringan
    gliss(22.6, 24.2, 'Em', 44, 55, 95); n('koir', suara('Cmaj9', 60, 76)[:4], 23.6, 28.1, 74); n('tremolo', [79, 83], 24, 28, 50); petik(P3, 46, 67, 2, 'glock'); petik(P3, 48, 60, 4); gulung(26, 28, 18, 96, p=38); simbal(25.6, 28, 84); lagu([(26, 1, 66), (27, 1, 69)], ['horn'], 74)
    # peta MITC: tema penuh, hangat
    T4 = [(28, 1, 62), (29, 1, 67), (30, 1.5, 71), (31.5, .5, 69), (32, 1, 71), (33, 1, 67), (34, 2, 64), (36, 1, 64), (37, 1, 67), (38, 1.5, 72), (39.5, .5, 71), (40, 1, 69), (41, 1, 72), (42, 2, 74)]
    hentak(28, 112, p=43); lagu(T4, ['horn'], 96); lagu(T4, ['biola'], 84, 12); osti(P4, [66, 70]); osti(P5, [78, 84, 90], 4); brass(P5, [80, 88, 104]); kompang(28, 40, 66); dram(32, 40, 78); gulung(34.5, 36, 20, 84, p=43); hentak(36, 104, p=48)
    gulung(40, 42, 30, 108, p=45); simbal(39.6, 42, 96); hentak(42, 124, p=38); lagu([(40, 1, 69), (41, 1, 72), (42, 2, 74)], ['trompet'], 96)      # logo lengkap
    osti(P6, [70], 4); lagu([(44, 1, 76), (45, 1, 74), (46, 1, 72), (47, 1, 74)], ['biola'], 82, 12); lagu([(44, 2, 64), (46, 2, 67)], ['horn'], 78); gulung(46.4, 48, 20, 92, p=43); simbal(46, 48, 70)
    # projek naik satu demi satu
    [(hentak(48+i, 100+3*i, i in (0, 4), [43, 43, 42, 42, 40][i]), n('glock', [79+[0, 4, 7-12+12, 2, 9][i]], 48+i, 50+i, 70), n('harp', suara(['G', 'G', 'D', 'D', 'Em'][i], 55+2*i, 86), 48+i, 50+i, 62)) for i in range(5)]
    T7 = [(48, 1.5, 71), (49.5, .5, 74), (50, 2, 69), (52, 1.5, 67), (53.5, .5, 71), (54, 1, 64), (55, 1, 67)]; lagu(T7, ['horn'], 92); lagu(T7, ['biola'], 86, 12); osti(P7, [74, 74, 78, 82], 4); brass(P7, [70, 70, 76, 80]); kompang(48, 56, 62); dram(52, 56, 80)
    # 2 0 2 6
    for i, (p, m) in enumerate([(69, 45), (72, 45), (74, 38), (78, 38)]): hentak(56+i, 106+4*i, i == 0, m); n('trompet', p, 56+i, 57+i, 98+4*i); n('horn', p-12, 56+i, 57+i, 98+4*i); n('biola', [p, p+12], 56+i, 57+i, 92+4*i)
    osti(P8, [88, 96], 4); brass(P8, [84, 96]); gulung(58, 60, 40, 118, p=38); simbal(57.4, 60, 108); gliss(59.2, 60, 'D', 56)
    T9 = [(60, 1.5, 79), (61.5, .5, 78), (62, 1.5, 76), (63.5, .5, 74), (64, 1, 72), (65, 1, 76), (66, 4, 74)]
    hentak(60, 127); lagu(T9, ['trompet'], 104); lagu(T9, ['horn'], 104, -12); lagu(T9, ['biola'], 100); lagu(T9[:-1], ['biola'], 88, 12); osti(P9[:3], [92, 92, 88], 4); brass(P9, [108, 102, 100, 92]); n('koir', suara('G', 62, 79)[:4], 60, 62, 90); n('koir', suara('Em', 62, 79)[:4], 62, 64, 88); n('koir', suara('C', 62, 79)[:4], 64, 66, 88); n('koir', suara('G', 62, 79)[:4], 66, 70, 80); dram(60, 65.9, 100); gulung(64.6, 66, 40, 104, p=43); simbal(64.2, 66, 92)
    hentak(66, 116); n('piano', [43, 55, 62, 67, 71, 74], 66, 70, 84); petik([(66, 70, 'G'), (70, 72, 'C'), (72, 73.5, 'Dsus')], 50, 62); osti([(68, 70, 'G'), (70, 72, 'C'), (72, 74, 'Dsus')], [44, 42, 40], 2)      # kad tajuk: selesai lembut, denyut kekal supaya bersambung ke montaj
    n('horn', [62, 67], 70, 72, 58); n('horn', [62, 69], 72, 74, 60); n('seruling', 79, 70, 71, 58); n('seruling', 81, 71, 73.9, 60); n('koir', [67, 72, 76], 70, 72, 56); n('koir', [67, 69, 74], 72, 74, 56); gulung(72.4, 74, 8, 44, p=38)
    n('bass', 43, 74, 76.5, 62); n('biola2', [67, 71, 74], 74, 77, 50); n('cello', [50, 55], 74, 77, 50); n('harp', [55, 62, 67, 71, 74, 79], 74, 78, 56)
    exp('koir', (0, 90), (23.5, 40), (26, 110), (30, 100), (60, 115), (74, 80)); exp('biola2', (0, 40), (4, 80), (8, 85), (14, 100), (16, 115), (24, 85), (28, 110), (66, 118), (70, 96), (78, 60)); exp('cello', (0, 60), (4, 90), (16, 112), (24, 95), (28, 112), (66, 118), (70, 100), (78, 60))
else:
    P0 = [(0, 3, 'Gadd'), (3, 6, 'D')]; P1 = [(6, 9, 'G'), (9, 11, 'Em'), (11, 13, 'C')]; P2 = [(13, 16, 'Dsus')]; P3 = [(16, 18, 'G'), (18, 20, 'D/F#'), (20, 22, 'Em'), (22, 24, 'C')]; P4 = [(24, 26, 'Am'), (26, 28, 'D')]; P5 = [(28, 34.2, 'G')]
    alas(P0+P1+P2+P3+P4+P5, [60, 76, 90, 86, 84, 60, 96, 94, 94, 96, 96, 104, 104]); petik(P0, 56, 55, 4); n('koir', suara('Gadd', 60, 74)[:4], 0, 3, 74); n('koir', suara('D', 60, 74)[:4], 3, 6, 80)
    lagu([(0, 1, 62), (1, 1, 67), (2, 1, 71), (3, 1, 69), (4, 2, 74)], ['horn'], 76); osti([(2, 3, 'G'), (3, 6, 'D')], [52, 66], 4); gulung(4, 6, 24, 106, p=38); simbal(3.6, 6, 92); gliss(5.2, 6, 'D', 54)
    TA = [(6, 1.5, 67), (7.5, .5, 69), (8, 1, 71), (9, 1.5, 74), (10.5, .5, 72), (11, 1, 71), (12, 1, 67)]; hentak(6, 116); lagu(TA, ['horn', 'trompet'], 92); lagu(TA, ['biola'], 86, 12); osti(P1, [80, 80, 72], 4); brass(P1, [88, 82, 72]); dram(6, 12, 88)
    n('koir', [62, 67, 69, 74], 12.6, 16, 74); n('tremolo', [79, 81], 13, 16, 52); petik(P2, 48, 62, 4); petik(P2, 42, 74, 2, 'glock'); gulung(14.2, 16, 20, 110, p=38); simbal(13.8, 16, 100)
    TB = [(16, 1.5, 79), (17.5, .5, 78), (18, 1, 74), (19, 1, 69), (20, 1.5, 71), (21.5, .5, 74), (22, 1, 72), (23, 1, 76)]; hentak(16, 124); lagu(TB, ['trompet'], 100); lagu(TB, ['horn'], 102, -12); lagu(TB, ['biola'], 98); osti(P3, [90]*4, 4); brass(P3, [104, 98, 98, 100]); dram(16, 24, 100); kompang(18, 24, 60)
    for i, (p, m) in enumerate([(69, 45), (72, 45), (74, 38), (78, 38)]): hentak(24+i, 104+5*i, i == 0, m); n('trompet', p, 24+i, 25+i, 96+4*i); n('horn', p-12, 24+i, 25+i, 98+4*i); n('biola', [p, p+12], 24+i, 25+i, 92+4*i)
    osti(P4, [88, 98], 4); brass(P4, [90, 104]); gulung(26, 28, 40, 120, p=38); simbal(25.4, 28, 110); gliss(27.2, 28, 'D', 58)
    hentak(28, 127); n('trompet', [67, 71, 79], 28, 32, 104); n('horn', [55, 62, 67, 71], 28, 33, 104); n('biola', [79, 83, 86, 91], 28, 33.6, 100); n('koir', suara('G', 62, 79)[:5], 28, 34, 98); brass(P5, [104]); n('piano', [31, 43, 55, 62, 67, 71, 74], 28, 34, 100); n('glock', [91, 95], 28, 32, 60); osti([(29, 31, 'G')], [70], 4); petik([(30, 33, 'G')], 50, 62, 2); gulung(28, 29.5, 70, 40, p=43)
def main(k):
    p, pan, gm, ar = KIT[k]; m = pm.PrettyMIDI(resolution=960); m.instruments.append(p); f = f'{S}/mz/{X}_{k}'; m.write(f+'.baru'); sama = os.path.exists(f+'.wav') and os.path.exists(f+'.mid') and open(f+'.mid', 'rb').read() == open(f+'.baru', 'rb').read(); os.replace(f+'.baru', f+'.mid'); sama or subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.55', '-R', '0', '-C', '0', '-r', str(SR), '-T', 'wav', '-F', f+'.wav', SF, f+'.mid'], check=True, capture_output=True)
    w = wave.open(f+'.wav'); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, 2)/32768.; L = int((AKHIR+EKOR+.5)*SR); a = np.pad(a, ((0, max(0, L-len(a))), (0, 0)))[:L].copy(); return k, a
with ThreadPoolExecutor(2) as ex: ST = dict(ex.map(main, KIT))
ARAS = dict(biola=-25, biola2=-27, cello=-25.5, bass=-27, tremolo=-34, spik=-28, pizz=-30, horn=-26, trombon=-30, trompet=-29.5, tuba=-31, koir=-29, harp=-29, seruling=-27, piano=-28, glock=-36, timpani=-26, taiko=-22.5, kit=-27, tangan=-34)       # dB semasa berbunyi
def aktif(a): e = np.sqrt((a[:len(a)//2400*2400]**2).reshape(-1, 4800).mean(1)); m = e > e.max()*.06; return np.sqrt((e[m]**2).mean()) if e.max() > 0 else 0
for k, a in ST.items(): v = aktif(a); KIT[k][3] = 10**(ARAS[k]/20)/v if v else 0
L = len(ST['biola']); kering = np.zeros((L, 2)); basah = np.zeros((L, 2))
for k, a in ST.items(): _, pan, gm, ar = KIT[k]; q = (pan+1)*np.pi/4; a = a*ar*np.array([np.cos(q), np.sin(q)])*1.414; kering += a*(1-gm*.35); basah += a*gm
n_ = int(3.0*SR); t = np.arange(n_)/SR; ir = R.normal(0, 1, (n_, 2)); hi = sosfilt(butter(2, 2600, 'lp', fs=SR, output='sos'), ir, axis=0); lo = sosfilt(butter(2, 900, 'lp', fs=SR, output='sos'), ir, axis=0); ir = hi*np.exp(-t/.33)[:, None]+lo*np.exp(-t/.62)[:, None]*1.1; ir = np.vstack([np.zeros((int(.022*SR), 2)), ir*np.minimum(1, t/.012)[:, None]]); ir /= np.sqrt((ir**2).sum(0)); basah = sosfilt(butter(2, 160, 'hp', fs=SR, output='sos'), basah, axis=0); g = np.stack([fftconvolve(basah[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
x = kering+.62*g; x = sosfilt(butter(2, 32, 'hp', fs=SR, output='sos'), x, axis=0); x = x+.18*sosfilt(butter(1, 5200, 'hp', fs=SR, output='sos'), x, axis=0); 
DIN = [(0, -4.5), (6, -3.5), (8, -4.5), (13, -3), (15.6, -1), (16, 1), (22, 0), (24, -6), (27, -4), (28, -1.5), (34, -2), (36, 0), (41, -1), (42, 1.5), (43.5, 0), (44.5, -4), (47, -2.5), (48, -2), (55, -1.5), (56, -1), (59.8, .5), (60, 2), (65, 1.5), (66, .5), (69, -1.5), (70, -4), (73.5, -5), (74, -6), (80, -12)] if X == 'intro' else [(0, -6), (4, -4), (5.8, -1), (6, .5), (12, -1), (13, -7), (15, -4.5), (15.9, -1), (16, 1), (24, .5), (27.8, 1), (28, 2.5), (32, 1), (36, 0)]
s = np.arange(L)/SR; x *= 10**(np.interp(s, [b(q[0]) for q in DIN], [q[1] for q in DIN])/20)[:, None]; x /= np.sqrt((x**2).mean())/.13; x = np.where(np.abs(x) < .5, x, np.sign(x)*(.5+.42*np.tanh((np.abs(x)-.5)/.42)))
tt = np.arange(L)/SR; hj = AKHIR+EKOR; x *= np.interp(tt, [0, .03, hj-(2.4 if X == 'intro' else 1.1), hj-.05, hj+1], [0, 1, 1, 0, 0])[:, None]; x = x[:int(hj*SR)]
import scipy.io.wavfile as W; W.write(f'{S}/mz/{X}_mentah.wav', SR, x.astype(np.float32))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/mz/{X}_mentah.wav', '-af', 'alimiter=limit=.84:attack=4:release=90:level=0', '-ar', str(SR), '-c:a', 'pcm_s16le', f'{S}/mz/{X}.wav'], check=True); print(X, len(x)/SR)
rm = {k: round(20*np.log10(np.sqrt((a**2).mean())*KIT[k][3]+1e-9)) for k, a in ST.items()}; print(rm)
