import {Config} from '@remotion/cli/config';
Config.setChromiumOpenGlRenderer('swangle');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
if (process.env.CHROME) { Config.setBrowserExecutable(process.env.CHROME); Config.setChromeMode('chrome-for-testing'); }
