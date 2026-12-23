import React from 'react';
import {AbsoluteFill, Easing, Html5Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Lidar} from './Lidar';
import {Cahaya, Laluan} from './Cahaya';
import masa from './beat.json';
// ---------------------------------------------------------------- susunan cerita (panjang babak dalam beat lagu)
type Babak = {id: string; beat: number; teks?: string; masuk?: 'zum' | 'larut' | 'kilat'};
export const INTRO: Babak[] = [
  {id: 'pembuka', beat: 7}, {id: 'buka', beat: 4, masuk: 'kilat'}, {id: 'peta', beat: 6, teks: 'Setiap negeri ada ceritanya', masuk: 'larut'}, {id: 'selam', beat: 4, teks: 'Ini cerita Melaka'},
  {id: 'warisan', beat: 6, teks: 'Berakar pada warisan'}, {id: 'bandar', beat: 7, teks: 'Membesar bersama rakyatnya'}, {id: 'mcorp', beat: 6, teks: 'Hari ini, bab baharu dibina'},
  {id: 'imbas', beat: 5, masuk: 'larut'}, {id: 'porch', beat: 4}, {id: 'enam', beat: 10},
];
export const ENDING: Babak[] = [{id: 'kembali', beat: 9, teks: 'Setiap pencapaian,\nkembali kepada Melaka'}, {id: 'malam', beat: 7, teks: 'Satu negeri, satu hala tuju'}, {id: 'lampu', beat: 5}, {id: 'logo', beat: 99, masuk: 'larut'}];
export type Nama = 'intro' | 'ending';
const FPS = 30, SUSUN = {intro: INTRO, ending: ENDING}, TINDIH = 8;
export const jadual = (n: Nama) => { const b = masa[n], akhir = b[b.length-1]; let i = 0; return SUSUN[n].map((x) => { const a = i === 0 ? 0 : b[i]; i = Math.min(i+x.beat, b.length-1); const z = i >= b.length-1 ? akhir : b[i]; return {...x, mula: Math.round(a*FPS), n: Math.round(z*FPS)-Math.round(a*FPS), beats: b.filter((q) => q >= a-.01 && q < z-.01).map((q) => (q-a)*FPS)}; }); };
export const panjang = (n: Nama) => { const j = jadual(n), z = j[j.length-1]; return z.mula+z.n; };
// ---------------------------------------------------------------- alat
type P = {n: number; beats: number[]};
const jepit = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const, halus = Easing.bezier(.45, 0, .2, 1), pantul = Easing.out(Easing.back(1.5));
const FON = `@font-face{font-family:M;src:url(${staticFile('Montserrat-latin.woff2')});font-weight:100 900}`;
const penuh: React.CSSProperties = {position: 'absolute', inset: 0, width: 1920, height: 1080};
const Tolak: React.FC<{n: number; dari?: number; ke?: number; asal?: string; children: React.ReactNode}> = ({n, dari = 1, ke = 1.06, asal = '50% 50%', children}) => <AbsoluteFill style={{transformOrigin: asal, scale: String(interpolate(useCurrentFrame(), [0, n+TINDIH], [dari, ke], jepit))}}>{children}</AbsoluteFill>;
const G: React.FC<{f: string; style?: React.CSSProperties}> = ({f, style}) => <Img src={staticFile(f)} style={{...penuh, ...style}} />;
const Teks: React.FC<{s: string; n: number}> = ({s, n}) => { const t = useCurrentFrame();
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 84, textAlign: 'center', whiteSpace: 'pre-line', lineHeight: 1.22, fontFamily: 'M', fontWeight: 700, fontSize: 60, color: '#fff', textShadow: '0 2px 26px rgba(0,0,0,.85), 0 0 90px rgba(0,0,0,.7)',
    opacity: interpolate(t, [5, 18, n-9, n], [0, 1, 1, 0], jepit), filter: `blur(${interpolate(t, [5, 20, n-9, n], [14, 0, 0, 8], jepit)}px)`, letterSpacing: `${interpolate(t, [5, 24], [.05, .005], {...jepit, easing: Easing.out(Easing.cubic)})}em`}}>{s}</div>; };
const Bawah: React.FC<{k?: number}> = ({k = .6}) => <AbsoluteFill style={{background: `linear-gradient(transparent 64%, rgba(0,0,0,${k}))`}} />;
const lengkung = (n: number, a: number[][]): Laluan => (t) => { const u = t*FPS/n; return [0, 1].map((i) => interpolate(u, a.map((q) => q[0]), a.map((q) => q[i+1]), {...jepit, easing: Easing.inOut(Easing.sin)})) as [number, number]; };
const pusat = (p: Laluan, f: number, k = 1) => { const [x, y] = p(f/FPS); return [x/1920, 1-y/1080, k]; };
// enam kotak 3D (Blender) dalam satu gambar; setiap satu dipotong ikut kawasannya dan muncul ikut beat
const RUANG = [[0, 690, 960, 1080], [0, 350, 960, 690], [0, 0, 960, 350], [960, 0, 1920, 350], [960, 350, 1920, 690], [960, 690, 1920, 1080]], TENGAH = [[295, 880], [350, 545], [450, 185], [1570, 185], [1650, 545], [1690, 880]];
const Kotak: React.FC<{bila: (i: number) => number; gelap?: number}> = ({bila, gelap = 1}) => { const t = useCurrentFrame();
  return <>{RUANG.map(([a, b, c, d], i) => { const u = t-bila(i); if (u < 0) return null; return <AbsoluteFill key={i} style={{clipPath: u < 16 ? undefined : `inset(${b}px ${1920-c}px ${1080-d}px ${a}px)`}}><div style={{...penuh, transformOrigin: `${TENGAH[i][0]}px ${TENGAH[i][1]}px`, opacity: interpolate(u, [0, 5], [0, 1], jepit), scale: String(interpolate(u, [0, 15], [.55, 1], {...jepit, easing: pantul})), translate: `0px ${interpolate(u, [0, 15], [90, 0], {...jepit, easing: Easing.out(Easing.cubic)})}px`}}>
    <G f="k08.png" style={{clipPath: `inset(${b}px ${1920-c}px ${1080-d}px ${a}px)`, filter: gelap < 1 ? `brightness(${gelap})` : undefined}} /></div></AbsoluteFill>; })}</>; };
const Kilau: React.FC<{a: number; b: number}> = ({a, b}) => { const x = interpolate(useCurrentFrame(), [a, b], [-40, 140], jepit); return <AbsoluteFill style={{mixBlendMode: 'soft-light', background: `linear-gradient(105deg, transparent ${x-16}%, rgba(255,240,205,.85) ${x}%, transparent ${x+16}%)`}} />; };
// ---------------------------------------------------------------- babak
const ISI: Record<string, React.FC<P>> = {
  pembuka: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, 856, 1010], [.62, 842, 330], [1, 838, 120]]);
    return <><Tolak n={n} dari={1.02} ke={1.32} asal="49.5% 38%"><G f="k00.jpg" style={{filter: `brightness(${interpolate(t, [0, 14, n*.55, n*.68, n], [0, .42, .62, 1.12, 1.2], jepit)})`}} /><Cahaya p={p} besar={interpolate(t, [0, 12, n*.6, n*.68], [0, .5, .6, 1.05], jepit)} ekor={.8} /></Tolak></>; },
  buka: ({n}) => { const f = Math.min(61, Math.floor(useCurrentFrame()/(n+TINDIH)*62)); return <G f={`buka/f${String(f).padStart(2, '0')}.jpg`} />; },
  peta: ({n}) => { const p = lengkung(n, [[0, 960, 1150], [.45, 520, 420], [1, 830, 560]]); return <><Tolak n={n} ke={1.16} asal="44% 40%"><G f="k02.jpg" /><Kilau a={6} b={n*.7} /></Tolak><Bawah k={.78} /><Cahaya p={p} besar={.7} /></>; },
  selam: ({n}) => { const p = lengkung(n, [[0, 500, 300], [1, 860, 560]]); return <><Tolak n={n} dari={1.02} ke={1.5} asal="45% 52%"><G f="k03.jpg" /></Tolak><Bawah /><Cahaya p={p} besar={.8} /></>; },
  warisan: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, 300, 700], [.45, 1010, 300], [1, 1990, 180]]); return <><Tolak n={n} ke={1.07} asal="40% 55%"><Lidar n="b8" terang={.34} h={interpolate(t, [0, 20], [0, 1], jepit)} g={interpolate(t, [n*.28, n*.82], [0, 1], {...jepit, easing: halus})} c={pusat(p, t, .8)} /></Tolak><Bawah /><Cahaya p={p} besar={.7} /></>; },
  bandar: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, -40, 620], [.45, 1230, 330], [1, 1990, 150]]); return <><Tolak n={n} ke={1.08} asal="66% 62%"><Lidar n="b6" terang={.05} h={interpolate(t, [0, 22], [0, 1], jepit)} g={interpolate(t, [n*.30, n*.80], [0, 1], {...jepit, easing: halus})} c={pusat(p, t)} /></Tolak><Bawah /><Cahaya p={p} besar={.7} /></>; },
  mcorp: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, -40, 560], [.4, 1180, 420], [.7, 760, 200], [1, 0, 60]]); return <><Tolak n={n} ke={1.05} asal="50% 45%"><Lidar n="d0318" h={interpolate(t, [0, n*.55], [0, 1], jepit)} c={pusat(p, t)} /></Tolak><Bawah /><Cahaya p={p} besar={.9} /></>; },
  imbas: ({n}) => { const t = useCurrentFrame(); return <Tolak n={n} dari={1.05} ke={1.1} asal="50% 45%"><Lidar n="d0318" g={interpolate(t, [0, n*.62], [.03, 1], {...jepit, easing: Easing.inOut(Easing.quad)})} /></Tolak>; },
  porch: ({n}) => { const t = useCurrentFrame(); return <Tolak n={n} ke={1.09} asal="47% 72%"><Lidar n="d0325" g={interpolate(t, [2, n*.62], [.05, 1], {...jepit, easing: halus})} /></Tolak>; },
  enam: ({n, beats}) => <Tolak n={n} ke={1.035} asal="50% 60%"><G f="d0318.png" /><Kotak bila={(i) => beats[Math.min(i+1, beats.length-1)]-2} /></Tolak>,
  kembali: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, 295, 880], [.12, 350, 545], [.24, 450, 185], [.42, 1570, 185], [.54, 1650, 545], [.66, 1690, 880], [.86, 945, 740], [1, 945, 60]]); return <><Tolak n={n} dari={1.035} ke={1}><Lidar n="d0318" h={interpolate(t, [0, 14], [.55, 1], jepit)} c={pusat(p, t)} /><Kotak bila={() => -99} gelap={.92} /></Tolak><Bawah k={.75} /><Cahaya p={p} besar={.9} /></>; },
  malam: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, 960, 1120], [.35, 1230, 640], [1, 960, 190]]); return <><Tolak n={n} dari={1.1} ke={1} asal="55% 60%"><G f="b7.jpg" style={{filter: `brightness(${interpolate(t, [0, n*.5], [.55, 1.08], jepit)})`}} /></Tolak><Bawah /><Cahaya p={p} besar={.8} /></>; },
  lampu: ({n}) => { const t = useCurrentFrame(), p = lengkung(n, [[0, 960, -40], [.4, 960, 440], [1, 960, 440]]); return <><Tolak n={n} dari={1.2} ke={1.02} asal="50% 42%"><G f="k09.jpg" style={{filter: `brightness(${interpolate(t, [0, n*.35, n*.5], [.45, .55, 1.12], jepit)})`}} /></Tolak><AbsoluteFill style={{opacity: interpolate(t, [n*.4, n*.6], [1, 0], jepit)}}><Cahaya p={p} besar={.9} /></AbsoluteFill></>; },
  logo: ({n}) => { const t = useCurrentFrame(), p: Laluan = (q) => { const u = Math.min(1, q*FPS/30), e = 1-(1-u)**2, r = 620*(1-e), a = -2.4+u*4.2; return [955+Math.cos(a)*r, 200+Math.sin(a)*r*.62]; };
    return <><Tolak n={n} dari={1.1} ke={1} asal="50% 32%"><G f="k10.jpg" style={{filter: `brightness(${interpolate(t, [0, 27, 33, 60], [.30, .42, 1.28, 1], jepit)})`}} /><Kilau a={40} b={92} /><Kilau a={118} b={165} /><AbsoluteFill style={{opacity: interpolate(t, [30, 48], [1, 0], jepit)}}><Cahaya p={p} besar={interpolate(t, [0, 26, 31], [.9, 1, 1.9], jepit)} ekor={1.2} /></AbsoluteFill></Tolak></>; },
};
const Lapis: React.FC<{b: ReturnType<typeof jadual>[number]; akhir: boolean; mula: boolean}> = ({b, akhir, mula}) => { const t = useCurrentFrame(), I = ISI[b.id], m = b.masuk ?? 'zum', z = m === 'larut' ? 0 : 1, a = mula ? 1 : interpolate(t, [0, TINDIH], [0, 1], jepit), k = akhir ? 0 : interpolate(t, [b.n-3, b.n+TINDIH], [0, 1], jepit);
  return <AbsoluteFill style={{isolation: 'isolate', opacity: a, scale: String(1+z*(1-a)*.16+k*.05), filter: (mula ? 0 : z*(1-a)) > .001 ? `blur(${z*(1-a)*16}px)` : undefined}}><AbsoluteFill style={{background: '#000'}} /><I n={b.n} beats={b.beats} />{b.teks ? <Teks s={b.teks} n={b.n} /> : null}
    {m === 'kilat' ? <AbsoluteFill style={{background: 'radial-gradient(circle at 45% 45%, #fff6df, #ffb45a 45%, #7a2c08)', opacity: interpolate(t, [0, 4, 16], [1, .8, 0], jepit)}} /> : null}</AbsoluteFill>; };
export const Film: React.FC<{nama: Nama; muzik?: boolean}> = ({nama, muzik = true}) => { const j = jadual(nama), N = panjang(nama), t = useCurrentFrame();
  return <AbsoluteFill style={{background: '#000'}}><style>{FON}</style>{j.map((b, i) => <Sequence key={b.id} name={b.id} from={b.mula} durationInFrames={b.n+(i < j.length-1 ? TINDIH : 0)}><Lapis b={b} akhir={i === j.length-1} mula={i === 0} /></Sequence>)}
    <AbsoluteFill style={{background: '#000', opacity: interpolate(t, nama === 'intro' ? [N-7, N-1] : [N-24, N-4], [0, 1], jepit)}} />{muzik ? <Html5Audio src={staticFile(`m_${nama}.wav`)} /> : null}</AbsoluteFill>; };
