import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const [,, out, ...frames] = process.argv;
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), onProgress: () => {}});
const composition = await selectComposition({serveUrl, id: 'Montaj'});
console.log('duration', composition.durationInFrames);
for (const f of frames) {
  await renderStill({composition, serveUrl, output: `${out}/f${String(f).padStart(4,'0')}.jpg`, frame: Number(f), imageFormat: 'jpeg', scale: 0.5});
  console.log('ok', f);
}
