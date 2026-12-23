import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Lidar} from './Lidar';
import {Cahaya, Laluan} from './Cahaya';
// ---------------------------------------------------------------- susunan cerita
type Babak = {id: string; saat: number; teks?: string};
export const INTRO: Babak[] = [
  {id: 'pembuka', saat: 3}, {id: 'buka', saat: 1.6}, {id: 'peta', saat: 2.4, teks: 'Setiap negeri ada ceritanya'}, {id: 'selam', saat: 1.6, teks: 'Ini cerita Melaka'},
  {id: 'warisan', saat: 2.4, teks: 'Berakar pada warisan'}, {id: 'bandar', saat: 3, teks: 'Membesar bersama rakyatnya'},
  {id: 'mcorp', saat: 2.4, teks: 'Hari ini, bab baharu dibina'}, {id: 'imbas', saat: 2.4}, {id: 'porch', saat: 2}, {id: 'kotak', saat: 1.8}, {id: 'enam', saat: 3},
];
export const ENDING: Babak[] = [{id: 'kembali', saat: 3.4, teks: 'Setiap pencapaian,\nkembali kepada Melaka'}, {id: 'malam', saat: 3.4, teks: 'Satu negeri, satu hala tuju'}, {id: 'lampu', saat: 3}, {id: 'logo', saat: 5}];
const FPS = 30; export const jumlah = (b: Babak[]) => Math.round(b.reduce((a, x) => a+x.saat, 0)*FPS);
// ---------------------------------------------------------------- alat
const jepit = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const, halus = Easing.bezier(.45, 0, .2, 1);
const FON = `@font-face{font-family:M;src:url(${staticFile('Montserrat-latin.woff2')});font-weight:100 900}`;
const Gambar: React.FC<{f: string; dari?: number; ke?: number; asal?: string; tapis?: string}> = ({f, dari = 1, ke = 1.05, asal = '50% 50%', tapis}) => {
  const t = useCurrentFrame(), {durationInFrames: n} = useVideoConfig();
  return <Img src={staticFile(f)} style={{position: 'absolute', width: 1920, height: 1080, transformOrigin: asal, filter: tapis, scale: String(interpolate(t, [0, n], [dari, ke], jepit))}} />;
};
const Teks: React.FC<{s: string}> = ({s}) => {
  const t = useCurrentFrame(), {durationInFrames: n} = useVideoConfig();
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 92, textAlign: 'center', whiteSpace: 'pre-line', lineHeight: 1.22, fontFamily: 'M', fontWeight: 700, fontSize: 60, color: '#fff', textShadow: '0 2px 26px rgba(0,0,0,.85), 0 0 90px rgba(0,0,0,.7)',
    opacity: interpolate(t, [2, 14, n-10, n], [0, 1, 1, 0], jepit), filter: `blur(${interpolate(t, [2, 16], [14, 0], jepit)}px)`, letterSpacing: `${interpolate(t, [2, 18], [.05, .005], {...jepit, easing: Easing.out(Easing.cubic)})}em`}}>{s}</div>;
};
const Bawah: React.FC<{k?: number}> = ({k = .6}) => <AbsoluteFill style={{background: `linear-gradient(transparent 66%, rgba(0,0,0,${k}))`}} />;
const lengkung = (a: number[][]): Laluan => (t) => [0, 1].map((i) => interpolate(t, a.map((q) => q[0]), a.map((q) => q[i+1]), {...jepit, easing: halus})) as [number, number];
const pusat = (p: Laluan, t: number, k = 1) => { const [x, y] = p(t); return [x/1920, 1-y/1080, k]; };
// kotak projek 3D (Blender) naik satu-satu
const Kotak: React.FC<{f: string; mula?: number}> = ({f, mula = 0}) => { const t = useCurrentFrame()-mula;
  return <Img src={staticFile(f)} style={{position: 'absolute', width: 1920, height: 1080, opacity: interpolate(t, [0, 6], [0, 1], jepit), transformOrigin: '50% 80%', scale: String(interpolate(t, [0, 16], [.86, 1], {...jepit, easing: Easing.out(Easing.back(1.4))}))}} />; };
// ---------------------------------------------------------------- babak
const ISI: Record<string, React.FC> = {
  pembuka: () => { const p = lengkung([[0, 846, 1010], [2, 838, 350], [3, 838, 300]]); return <><Gambar f="k00.jpg" ke={1.1} asal="48% 40%" /><Cahaya p={p} besar={.8} ekor={.8} /></>; },
  buka: () => <Gambar f="k01.jpg" ke={1.06} />,
  peta: () => <><Gambar f="k02.jpg" ke={1.12} asal="50% 35%" /><Bawah k={.75} /></>,
  selam: () => { const p = lengkung([[0, 1300, 200], [1.6, 700, 560]]); return <><Gambar f="k03.jpg" ke={1.25} asal="45% 45%" /><Bawah /><Cahaya p={p} besar={.7} /></>; },
  warisan: () => { const t = useCurrentFrame()/FPS, p = lengkung([[0, 300, 260], [1.2, 1050, 330], [2.4, 1900, 200]]); return <><Lidar n="b8" terang={.36} g={interpolate(t, [.2, 1.9], [.1, 1], jepit)} c={pusat(p, t, .8)} /><Bawah /></>; },
  bandar: () => { const t = useCurrentFrame()/FPS, p = lengkung([[0, 100, 640], [1.5, 1330, 300], [3, 1880, 180]]); return <><Lidar n="b6" g={interpolate(t, [.3, 2.4], [0, 1], jepit)} c={pusat(p, t)} /><Bawah /><Cahaya p={p} besar={.7} /></>; },
  mcorp: () => { const t = useCurrentFrame()/FPS, p = lengkung([[0, 60, 420], [1.2, 1330, 300], [2.4, 1000, 60]]); return <><Lidar n="d0318" c={pusat(p, t)} /><Bawah /><Cahaya p={p} besar={.9} /></>; },
  imbas: () => { const t = useCurrentFrame()/FPS; return <Lidar n="d0318" g={interpolate(t, [.1, 2.2], [0, 1], jepit)} />; },
  porch: () => { const t = useCurrentFrame()/FPS, p = lengkung([[0, 1800, 120], [1, 900, 470], [2, 900, 500]]); return <><Lidar n="d0325" g={interpolate(t, [.3, 1.7], [0, 1], jepit)} c={pusat(p, t, .8)} /></>; },
  kotak: () => <><Gambar f="d0318.png" ke={1} /><Kotak f="k07.png" mula={3} /></>,
  enam: () => <><Gambar f="d0318.png" ke={1} /><Kotak f="k08.png" /></>,
  kembali: () => { const t = useCurrentFrame()/FPS, p = lengkung([[0, 200, 300], [1.7, 930, 130], [3.4, 960, 690]]); return <><Lidar n="d0318" c={pusat(p, t)} /><Kotak f="k08.png" /><Bawah k={.75} /><Cahaya p={p} besar={.9} /></>; },
  malam: () => { const p = lengkung([[0, 900, 1000], [3.4, 960, 170]]); return <><Gambar f="b7.jpg" /><Bawah /><Cahaya p={p} besar={.8} /></>; },
  lampu: () => <Gambar f="k09.jpg" dari={1.12} ke={1} asal="50% 40%" />,
  logo: () => <Gambar f="k10.jpg" ke={1.03} />,
};
export const Film: React.FC<{babak: Babak[]}> = ({babak}) => { let mula = 0;
  return <AbsoluteFill style={{background: '#000'}}><style>{FON}</style>{babak.map((b) => { const n = Math.round(b.saat*FPS), I = ISI[b.id], m = mula; mula += n; return <Sequence key={b.id} name={b.id} from={m} durationInFrames={n}><I />{b.teks ? <Teks s={b.teks} /> : null}</Sequence>; })}</AbsoluteFill>; };
