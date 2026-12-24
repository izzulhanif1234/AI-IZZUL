import {AbsoluteFill, Audio, Easing, Freeze, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import masa from './masa.json';

const G = masa.garis2;
const PINTU = 95; // bingkai pintu sebelum bangunan memenuhi skrin
const TAPIS = 14; // pertukaran logo -> pintu
const isi = {width: 1920, height: 1080} as const;
const Klip: React.FC<{src: string; pudar?: number}> = ({src, pudar}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: pudar ? interpolate(f, [0, pudar], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)}) : 1}}><OffthreadVideo muted src={staticFile(src)} style={isi} /></AbsoluteFill>;
};
// menolak ke arah segi tiga logo pada hujung babak supaya bersambung dengan pintu
const Tolak: React.FC<{tamat: number; children: React.ReactNode}> = ({tamat, children}) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [tamat - 30, tamat + TAPIS], [1, 1.1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  return <AbsoluteFill style={{scale: String(s)}}>{children}</AbsoluteFill>;
};
const Dron = () => {
  const f = useCurrentFrame();
  return <OffthreadVideo muted src={staticFile('drone.mp4')} startFrom={PINTU} style={{...isi, scale: String(interpolate(f, [0, 20], [1.05, 1], {extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1)}))}} />;
};
// segi tiga logo terbuka dari bangunan ke kad "Pencapaian Utama" (Draf 6, bingkai 185-295)
const SEGI = [[1170, 107], [1567, 981], [478, 1312]].map(([x, y]) => [x - 1137.7, y - 787]);
const segi = (k: number) => `polygon(${SEGI.map(([x, y]) => `${940 + x * k}px ${425 + y * k}px`).join(',')})`;
const tunggu = G.kad[1] - G.kad[0]; // kad beku sementara pintu mula terbuka, kemudian ikut rentak
const Kad = () => <OffthreadVideo muted src={staticFile('pencapaian.mp4')} style={isi} />;
const Buka = () => {
  const f = useCurrentFrame();
  const k = (lewat: number) => interpolate(f - lewat, [0, 24], [0, 4.4], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.6, 0, 0.25, 1)});
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{clipPath: segi(k(0)), backgroundColor: '#0b1238'}} />
      <AbsoluteFill style={{clipPath: segi(k(1.2)), backgroundColor: '#ee1c25'}} />
      <AbsoluteFill style={{clipPath: segi(k(2.2)), backgroundColor: '#fff'}} />
      <AbsoluteFill style={{clipPath: segi(k(2.8))}}>
        {f < tunggu ? <Freeze frame={0}><Kad /></Freeze> : <Sequence from={tunggu} layout="none"><Kad /></Sequence>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const Bijian = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{backgroundImage: `url(${staticFile('bijian.png')})`, backgroundPosition: `${(f * 137) % 512}px ${(f * 211) % 512}px`, mixBlendMode: 'overlay', opacity: 0.1}} />;
};
export const Intro = () => (
  <AbsoluteFill style={{backgroundColor: '#f3f6fa'}}>
    <Sequence name="Garisan, galeri, logo" durationInFrames={G.gerbang[0] + TAPIS}><Tolak tamat={G.gerbang[0]}><Klip src="jalan.mp4" /></Tolak></Sequence>
    <Sequence name="Pintu segi tiga" from={G.gerbang[0]} durationInFrames={PINTU}><Klip src="gerbang.mp4" pudar={TAPIS} /></Sequence>
    <Sequence name="Dron MCORP" from={G.dron[0]} durationInFrames={G.kad[0] + 32 - G.dron[0]}><Dron /></Sequence>
    <Sequence durationInFrames={G.kad[0]}><Bijian /></Sequence>
    <Sequence name="Buka ke Pencapaian Utama" from={G.kad[0]}><Buka /></Sequence>
    <Audio src={staticFile('bunyi.wav')} />
  </AbsoluteFill>
);
export const PENUTUP = {himpun: 141, dron: 236, tamat: 326, total: 497};
export const Penutup = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#f3f6fa'}}>
      <Sequence name="Bingkai berkumpul" durationInFrames={PENUTUP.himpun + TAPIS}><Klip src="himpun.mp4" pudar={10} /></Sequence>
      <Sequence name="Pintu segi tiga" from={PENUTUP.himpun} durationInFrames={PINTU}><Klip src="gerbang.mp4" pudar={TAPIS} /></Sequence>
      <Sequence name="Dron MCORP" from={PENUTUP.dron} durationInFrames={PENUTUP.tamat + 16 - PENUTUP.dron}><Dron /></Sequence>
      <Sequence name="Logo rasmi" from={PENUTUP.tamat}><Klip src="tamat.mp4" pudar={14} /></Sequence>
      <Bijian />
      <AbsoluteFill style={{backgroundColor: '#fff', opacity: interpolate(f, [PENUTUP.total - 14, PENUTUP.total - 1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} />
      <Audio src={staticFile('bunyi_penutup.wav')} />
    </AbsoluteFill>
  );
};
