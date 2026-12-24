import {AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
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
const Bijian = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{backgroundImage: `url(${staticFile('bijian.png')})`, backgroundPosition: `${(f * 137) % 512}px ${(f * 211) % 512}px`, mixBlendMode: 'overlay', opacity: 0.1}} />;
};
export const Intro = () => (
  <AbsoluteFill style={{backgroundColor: '#f3f6fa'}}>
    <Sequence name="Garisan, galeri, logo" durationInFrames={G.gerbang[0] + TAPIS}><Tolak tamat={G.gerbang[0]}><Klip src="jalan.mp4" /></Tolak></Sequence>
    <Sequence name="Pintu segi tiga" from={G.gerbang[0]} durationInFrames={PINTU}><Klip src="gerbang.mp4" pudar={TAPIS} /></Sequence>
    <Sequence name="Dron MCORP" from={G.dron[0]}><Dron /></Sequence>
    <Bijian />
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
