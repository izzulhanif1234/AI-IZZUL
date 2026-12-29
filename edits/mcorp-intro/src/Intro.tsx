import {AbsoluteFill, Audio, Easing, Freeze, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import masa from './masa.json';

const G = masa.garis2;
const isi = {width: 1920, height: 1080} as const;
const Klip: React.FC<{src: string; pudar?: number}> = ({src, pudar}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: pudar ? interpolate(f, [0, pudar], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)}) : 1}}><OffthreadVideo muted src={staticFile(src)} style={isi} /></AbsoluteFill>;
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
const B = masa.buku;
// kabus awan lembut yang menutup pertukaran babak
const Kabus: React.FC<{puncak: number; warna: string; lebar?: number}> = ({puncak, warna, lebar = 9}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{backgroundColor: warna, opacity: interpolate(f, [puncak - lebar - 3, puncak - 1, puncak + 1, puncak + lebar + 5], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)})}} />;
};
// studio putih terbuka ikut segi tiga logo ke bangunan sebenar
const BukaDron = () => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, 26], [0, 4.4], {extrapolateRight: 'clamp', easing: Easing.bezier(0.6, 0, 0.3, 1)});
  return <AbsoluteFill style={{clipPath: f > 26 ? undefined : segi(k)}}><OffthreadVideo muted src={staticFile('drone.mp4')} startFrom={178 - (G.kad[0] - B.dron)} style={isi} /></AbsoluteFill>;
};
export const Intro = () => (
  <AbsoluteFill style={{backgroundColor: '#f3f6fa'}}>
    <Sequence name="Buku pop-up Melaka" durationInFrames={263}><Klip src="A.mp4" /></Sequence>
    <Sequence name="Tembus awan" from={B.B} durationInFrames={67}><Klip src="B.mp4" pudar={8} /></Sequence>
    <Sequence name="Menara bercantum" from={B.C} durationInFrames={151}><Klip src="C.mp4" pudar={8} /></Sequence>
    <Sequence name="Projek dan nombor" from={B.D} durationInFrames={355}><Klip src="D.mp4" pudar={7} /></Sequence>
    <Kabus puncak={257} warna="#eef3f8" />
    <Kabus puncak={312} warna="#f3f6fb" />
    <Sequence name="Dron MCORP" from={B.dron} durationInFrames={G.kad[0] + 32 - B.dron}><BukaDron /></Sequence>
    <Sequence durationInFrames={G.kad[0]}><Bijian /></Sequence>
    <Sequence name="Buka ke Pencapaian Utama" from={G.kad[0]}><Buka /></Sequence>
    <Audio src={staticFile('bunyi.wav')} />
  </AbsoluteFill>
);
export const PENUTUP = {E1: 0, E2: 112, E3: 236, total: 497};
export const Penutup = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#f1e4da'}}>
      <Sequence name="Menara senja" durationInFrames={125}><Klip src="E1.mp4" pudar={12} /></Sequence>
      <Sequence name="Melaka dari awan" from={PENUTUP.E2} durationInFrames={135}><Klip src="E2.mp4" pudar={10} /></Sequence>
      <Kabus puncak={118} warna="#f0e2d8" lebar={11} />
      <Sequence name="Buku ditutup" from={PENUTUP.E3}><Klip src="E3.mp4" pudar={11} /></Sequence>
      <Bijian />
      <AbsoluteFill style={{backgroundColor: '#000', opacity: interpolate(f, [PENUTUP.total - 16, PENUTUP.total - 2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} />
      <Audio src={staticFile('bunyi_penutup.wav')} />
    </AbsoluteFill>
  );
};
