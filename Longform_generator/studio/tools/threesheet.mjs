// Dev tool: bundle once, one shared GPU browser, stills of 3D preview compositions (Three16 / Three9).
// node tools/threesheet.mjs <jobs.json>   jobs = {"out": "dir", "scale": 0.5, "jobs": [{"id": "Three16", "props": {...}, "frames": [..], "name": "x"}]}
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const puppeteerInstance = await openBrowser('chrome', {chromiumOptions: {gl: 'angle'}});
fs.mkdirSync(cfg.out, {recursive: true});
for (const job of cfg.jobs) {
  const inputProps = job.props;
  const composition = await selectComposition({serveUrl, id: job.id, inputProps, puppeteerInstance});
  for (const frame of job.frames) {
    const output = path.join(cfg.out, `${job.name}_${job.id}_f${String(frame).padStart(4, '0')}.jpg`);
    const t0 = Date.now();
    await renderStill({composition, serveUrl, inputProps, frame, output, puppeteerInstance,
      imageFormat: 'jpeg', jpegQuality: 85, scale: cfg.scale ?? 0.5, timeoutInMilliseconds: 120000});
    console.log(output, `${((Date.now() - t0) / 1000).toFixed(1)}s`);
  }
}
await puppeteerInstance.close({silent: true});
