// Dev tool: bundle once, render still frames for several timeline variants (look QA without rendering video).
// node tools/looksheet.mjs <jobs.json>   jobs = {"publicDir": "...", "jobs": [{"props": "path.json", "frames": [..], "out": "dir"}]}
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: cfg.publicDir});
const puppeteerInstance = await openBrowser('chrome', {chromiumOptions: {gl: 'angle'}});
for (const job of cfg.jobs) {
  const inputProps = JSON.parse(fs.readFileSync(job.props, 'utf8'));
  const composition = await selectComposition({serveUrl, id: 'Main', inputProps, puppeteerInstance});
  fs.mkdirSync(job.out, {recursive: true});
  for (const frame of job.frames) {
    const output = path.join(job.out, `f${String(frame).padStart(6, '0')}.jpg`);
    if (fs.existsSync(output) && !cfg.force) continue;
    await renderStill({composition, serveUrl, inputProps, frame, output, puppeteerInstance,
      imageFormat: 'jpeg', jpegQuality: 85, scale: 0.5, timeoutInMilliseconds: 120000});
  }
  console.log('done', job.out);
}
await puppeteerInstance.close({silent: true});
