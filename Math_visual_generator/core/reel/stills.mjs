// Render several Remotion stills from ONE bundle (`remotion still` rebundles on every call, ~45 s each).
//   node stills.mjs <three_dir> <comp> <props.json> <out_dir> <frame> [<frame> ...]
// Writes <out_dir>/<frame>.png for each frame. Called by core/reel/render.py (peek mode).
import {createRequire} from 'node:module';
import path from 'node:path';
import fs from 'node:fs';

const [threeDir, comp, propsFile, outDir, ...frames] = process.argv.slice(2);
const require = createRequire(path.join(path.resolve(threeDir), 'package.json'));
const {bundle} = require('@remotion/bundler');
const {selectComposition, renderStill} = require('@remotion/renderer');

const inputProps = JSON.parse(fs.readFileSync(propsFile, 'utf8'));
const serveUrl = await bundle({entryPoint: path.join(path.resolve(threeDir), 'src/index.ts'), publicDir: path.join(path.resolve(threeDir), 'public')});
const composition = await selectComposition({serveUrl, id: comp, inputProps, timeoutInMilliseconds: 120000});
fs.mkdirSync(outDir, {recursive: true});
for (const f of frames) {
  const output = path.join(outDir, `${f}.png`);
  await renderStill({composition, serveUrl, output, frame: Number(f), inputProps, timeoutInMilliseconds: 120000, overwrite: true});
  console.log(output);
}
