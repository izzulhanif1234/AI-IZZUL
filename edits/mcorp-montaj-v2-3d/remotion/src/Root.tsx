import React from 'react';
import {Composition} from 'remotion';
import {Film, INTRO, ENDING, jumlah} from './Film';
export const Root: React.FC = () => (
  <>
    <Composition id="Intro" component={Film} defaultProps={{babak: INTRO}} durationInFrames={jumlah(INTRO)} fps={30} width={1920} height={1080} />
    <Composition id="Ending" component={Film} defaultProps={{babak: ENDING}} durationInFrames={jumlah(ENDING)} fps={30} width={1920} height={1080} />
  </>
);
