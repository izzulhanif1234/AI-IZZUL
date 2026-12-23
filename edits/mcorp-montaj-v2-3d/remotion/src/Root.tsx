import React from 'react';
import {Composition} from 'remotion';
import {Film, panjang} from './Film';
export const Root: React.FC = () => (
  <>
    <Composition id="Intro" component={Film} defaultProps={{nama: 'intro' as const}} durationInFrames={panjang('intro')} fps={30} width={1920} height={1080} />
    <Composition id="Ending" component={Film} defaultProps={{nama: 'ending' as const}} durationInFrames={panjang('ending')} fps={30} width={1920} height={1080} />
  </>
);
