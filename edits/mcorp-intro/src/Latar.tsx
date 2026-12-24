import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import lakaran from './lakaran.json';
import masa from './masa.json';
export const R = '#d8101c', R2 = '#b50713', N = '#0b1f6b', N2 = '#12309c', W = '#f3f4f6';
const S = masa.scenes, B = masa.beats;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const expo = Easing.bezier(0.16, 1, 0.3, 1);
const Svg: React.FC<{bg: string; children: React.ReactNode}> = ({bg, children}) => (
  <AbsoluteFill style={{backgroundColor: bg}}><svg width={1920} height={1080} viewBox="0 0 1920 1080">{children}</svg></AbsoluteFill>
);
const Bars: React.FC<{y: number; step: number; h: number; c: string; n?: number}> = ({y, step, h, c, n = 9}) => (
  <>{Array.from({length: n}, (_, i) => <rect key={i} x={-900} y={y + i * step} width={3900} height={h} fill={c} />)}</>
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
const Taip = () => {
  const f = useCurrentFrame();
  return (
    <Svg bg={R}>
      <g transform="rotate(-18 960 540)"><Bars y={-760 + f * 7} step={250} h={120} c={R2} n={10} /></g>
      <text x={interpolate(f, [0, 27], [1900, 760], {...clamp, easing: expo}) - f * 5} y={800} textAnchor="middle" fontFamily="Mont" fontSize={640} fill="#fff">MCORP</text>
    </Svg>
  );
};
const Jalur: React.FC<{sh: number}> = ({sh}) => (
  <g transform="rotate(-61.5 960 540)">
    <rect x={-1500} y={-520 + sh} width={5000} height={250} fill={R} /><rect x={-1500} y={-240 + sh} width={5000} height={60} fill={N} />
    <rect x={-1500} y={1100 - sh} width={5000} height={330} fill={N} /><rect x={-1500} y={1010 - sh} width={5000} height={60} fill={R} />
  </g>
);
const Sinar = () => { const f = useCurrentFrame(); return <Svg bg={W}><Jalur sh={interpolate(f, [0, 28], [420, -30], {...clamp, easing: expo})} /></Svg>; };
const Kipas = () => { const f = useCurrentFrame(); return <Svg bg={W}><Jalur sh={-60 + f * 1.1} /></Svg>; };

// tepi kaca: formula yang sama dalam blender/babak.py
export const tepi = (f: number, cuts: number[]) => 1500 * 2 ** ((-10 * f) / 13) + cuts.reduce((a, c) => a + (f >= c ? 150 * 2 ** ((-8 * (f - c)) / 10) : 0), 0) - f * 0.9;
const Orang = () => {
  const f = useCurrentFrame();
  const cuts = [B[11] - B[10], B[12] - B[10]];
  const off = tepi(f, cuts);
  const n = f < cuts[0] ? 0 : f < cuts[1] ? 1 : 2;
  const z = 1.1 - 0.0022 * (f - [0, ...cuts][n]) * 2;
  const st: React.CSSProperties = {width: 1500, height: 1080, objectFit: 'cover', scale: String(z)};
  return (
    <AbsoluteFill>
      <Svg bg={R}><g transform="rotate(-7 960 540)"><Bars y={-130 + f * 2} step={132} h={62} c={R2} n={11} /></g></Svg>
      <AbsoluteFill style={{clipPath: `polygon(${1070 + off}px -150px, 3600px -150px, 3600px 1250px, ${300 + off}px 1250px)`}}>
        <div style={{position: 'absolute', left: 420, top: 0, width: 1500, height: 1080, overflow: 'hidden', backgroundColor: '#111'}}>
          {n === 0 ? <Img src={staticFile('mhh_pecah2.jpg')} style={st} /> : n === 1 ? <Img src={staticFile('gtp_ribbon.jpg')} style={{...st, objectPosition: '50% 60%'}} /> : <Sequence from={cuts[1]} layout="none"><OffthreadVideo muted startFrom={20} src={staticFile('tvet.mp4')} style={st} /></Sequence>}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const Cincin = () => {
  const f = useCurrentFrame();
  return (
    <Svg bg={N}>
      <g transform="rotate(-61.5 960 540)"><Bars y={-1100 + f * 2.4} step={340} h={150} c={N2} n={10} /></g>
      <text x={1250 - f * 6.5} y={730} textAnchor="middle" fontFamily="Mont" fontSize={520} fill="#fff">MELAKA</text>
    </Svg>
  );
};
const Logo = () => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 20], [1500, 700], {...clamp, easing: expo}) - f * 0.8;
  const red = interpolate(f, [56, 68], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  return <Svg bg={W}><g transform="rotate(-61.5 1720 540)"><rect x={-600} y={y} width={5000} height={250} fill={N} /><rect x={-600} y={y + 265} width={5000} height={46} fill={R} /></g>
    {red > 0 ? <polygon points={[[0, -310], [302, 308], [-302, 308]].map(([a, b]) => `${960 + a * red * 7},${560 + b * red * 7}`).join(' ')} fill={R} /> : null}</Svg>;
};
export const bukaan = (f: number, d: number) => 0.2 * Math.exp(3.7 * Math.pow(Math.min(1, f / d), 1.3));
const Pintu = () => {
  const f = useCurrentFrame(), d = S.pintu[1] - S.pintu[0];
  const g = bukaan(f, d), k = Math.min(1, 0.12 + 0.5 * g);
  const pt = (a: number, b: number) => `${960 + a * g}px ${560 + b * g}px`;
  return (
    <AbsoluteFill>
      <Svg bg={R}><g transform="rotate(-7 960 540)"><Bars y={-130 - f * 2} step={132} h={62} c={R2} n={13} /></g></Svg>
      <AbsoluteFill style={{clipPath: `polygon(${pt(0, -310)}, ${pt(302, 308)}, ${pt(-302, 308)})`}}>
        <OffthreadVideo muted src={staticFile('drone.mp4')} style={{width: 1920, height: 1080, scale: String(k)}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const Latar = () => (
  <AbsoluteFill>
    {([['lakaran', Lakaran], ['taip', Taip], ['sinar', Sinar], ['orang', Orang], ['kipas', Kipas], ['cincin', Cincin], ['logo', Logo], ['pintu', Pintu]] as const).map(([k, C]) => (
      <Sequence key={k} name={k} from={S[k][0]} durationInFrames={S[k][1] - S[k][0]}><C /></Sequence>
    ))}
  </AbsoluteFill>
);
