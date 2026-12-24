import {loadFont} from '@remotion/fonts';
import {Composition, staticFile} from 'remotion';
import {Intro, Penutup, PENUTUP} from './Intro';
import {Latar} from './Latar';
import masa from './masa.json';
loadFont({family: 'Mont', url: staticFile('mont.ttf')});
export const Root = () => (
  <>
    {/* Latar = grafik rata di belakang kaca; dirender sebagai jujukan JPEG untuk Blender */}
    <Composition id="Latar" component={Latar} durationInFrames={masa.scenes.dron[0]} fps={30} width={1920} height={1080} />
    <Composition id="Intro" component={Intro} durationInFrames={masa.garis2.dron[1]} fps={30} width={1920} height={1080} />
    <Composition id="Penutup" component={Penutup} durationInFrames={PENUTUP.total} fps={30} width={1920} height={1080} />
  </>
);
