import {AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import masa from './masa.json';
const [D0] = masa.scenes.dron, P0 = masa.scenes.pintu[0];
const Dron = () => {
  const f = useCurrentFrame();
  return <OffthreadVideo muted src={staticFile('drone.mp4')} startFrom={D0 - P0} style={{width: 1920, height: 1080, scale: String(interpolate(f, [0, 20], [1.05, 1], {extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1)}))}} />;
};
export const Intro = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Sequence name="Kaca (Blender)" durationInFrames={D0}><OffthreadVideo muted src={staticFile('kaca.mp4')} style={{width: 1920, height: 1080}} /></Sequence>
      <Sequence name="Dron MCORP" from={D0}><Dron /></Sequence>
      <AbsoluteFill style={{backgroundImage: `url(${staticFile('bijian.png')})`, backgroundPosition: `${(f * 137) % 512}px ${(f * 211) % 512}px`, mixBlendMode: 'overlay', opacity: 0.16}} />
      <Audio src={staticFile('bunyi.wav')} />
    </AbsoluteFill>
  );
};
