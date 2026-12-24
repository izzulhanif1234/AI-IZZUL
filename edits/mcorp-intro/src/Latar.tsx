import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import lakaran from './lakaran.json';
import masa from './masa.json';
const W = '#f3f6fa';
const S = masa.scenes;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const Svg: React.FC<{bg: string; children: React.ReactNode}> = ({bg, children}) => (
  <AbsoluteFill style={{backgroundColor: bg}}><svg width={1920} height={1080} viewBox="0 0 1920 1080">{children}</svg></AbsoluteFill>
);
const Lakaran = () => {
  const f = useCurrentFrame();
  return (
    <Svg bg="#f4f1ea">
      <filter id="p"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves={5} seed={4} /><feColorMatrix values="0 0 0 0 .45 0 0 0 0 .42 0 0 0 0 .36 0 0 0 .32 -.08" /></filter>
      <rect width={1920} height={1080} filter="url(#p)" opacity={0.55} />
      {Array.from({length: 30}, (_, i) => <path key={i} d={`M${i * 70},0V1080M0,${i * 70}H1920`} stroke="#9fb4d8" opacity={0.35} />)}
      {lakaran.map((s, i) => {
        const p = interpolate(f, [s.t0, s.t1], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
        return p > 0 ? <path key={i} pathLength={1} strokeDasharray="1 2" strokeDashoffset={1 - p} d={`M${s.A} Q${s.M} ${s.B}`} stroke={s.c} strokeWidth={s.w} opacity={s.o} fill="none" strokeLinecap="round" /> : null;
      })}
    </Svg>
  );
};
// satu projek pada satu masa; bilah kaca menyapu masuk projek seterusnya
const PROJEK = [
  ['faix_arch.mp4', 'FAIX'], ['mip_train.mp4', 'Melaka Inland Port'], ['mhh_pecah2.jpg', 'Melaka Halal Hub 2.0'], ['gtp_ribbon.jpg', 'German Technology Park'],
  ['maya_aerial.mp4', 'Maya Resort, Umbai'], ['geo_boat.mp4', 'Geopark'], ['tvet.mp4', 'TVET MCORP'],
] as const;
// formula yang sama dalam blender/babak.py
export const sapu = (t: number) => { const u = Math.max(0, Math.min(1, t / 13)); return 2300 - 3600 * (u < 0.5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2); };
const Klip: React.FC<{src: string; nama: string}> = ({src, nama}) => {
  const f = useCurrentFrame();
  const st: React.CSSProperties = {width: 1920, height: 1080, objectFit: 'cover', scale: String(1.09 - f * 0.0018)};
  return (
    <AbsoluteFill>
      {src.endsWith('.mp4') ? <OffthreadVideo muted src={staticFile(src)} style={st} /> : <Img src={staticFile(src)} style={st} />}
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(5,12,45,.62), rgba(5,12,45,0) 30%)'}} />
      <div style={{position: 'absolute', left: 96, bottom: 84, color: '#fff', fontFamily: 'Mont', fontSize: 60}}>{nama}</div>
    </AbsoluteFill>
  );
};
const Projek = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#f4f1ea'}}>
      {[...PROJEK, null].map((p, i) => {
        const t0 = masa.sapu[i], off = sapu(f - t0);
        return (
          <Sequence key={i} from={t0} durationInFrames={i < 7 ? masa.sapu[i + 1] - t0 + 14 : 20}>
            <AbsoluteFill style={{clipPath: `polygon(${1070 + off}px -150px, 6000px -150px, 6000px 1250px, ${300 + off}px 1250px)`}}>
              {p ? <Klip src={p[0]} nama={p[1]} /> : <AbsoluteFill style={{backgroundColor: W}} />}
            </AbsoluteFill>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
const Logo = () => <AbsoluteFill style={{backgroundColor: W}} />;
export const bukaan = (f: number, d: number) => 0.8 * Math.exp(2.375 * Math.pow(Math.min(1, f / d), 1.3));
const Pintu = () => {
  const f = useCurrentFrame(), d = S.pintu[1] - S.pintu[0];
  const g = bukaan(f, d), k = Math.min(1, 0.12 + 0.5 * g);
  const pt = (a: number, b: number) => `${960 + a * g}px ${560 + b * g}px`;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{backgroundColor: W}} />
      <AbsoluteFill style={{clipPath: `polygon(${pt(0, -310)}, ${pt(302, 308)}, ${pt(-302, 308)})`}}>
        <OffthreadVideo muted src={staticFile('drone.mp4')} style={{width: 1920, height: 1080, scale: String(k)}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const Latar = () => (
  <AbsoluteFill>
    {([['lakaran', Lakaran], ['projek', Projek], ['logo', Logo], ['pintu', Pintu]] as const).map(([k, C]) => (
      <Sequence key={k} name={k} from={S[k][0]} durationInFrames={S[k][1] - S[k][0]}><C /></Sequence>
    ))}
  </AbsoluteFill>
);
