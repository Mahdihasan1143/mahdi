// Render the TVC canvas to video frames.
//   node render.mjs snap <outDir> 3,10,20      -> PNG stills at those seconds
//   node render.mjs video <out.mp4> [fps]      -> silent H.264 video (1920x1080)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const here = path.dirname(fileURLToPath(import.meta.url));
const [mode, out, arg] = process.argv.slice(2);

const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
page.on('pageerror', e => { console.error('PAGE ERROR', e); process.exit(1); });
await page.goto('file://' + path.join(here, 'index.html'));
await page.evaluate(() => window.ready);

const grab = t => page.evaluate(async t => {
  window.render(t);
  const c = document.getElementById('c');
  const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.95));
  const buf = new Uint8Array(await blob.arrayBuffer());
  let s = ''; for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return btoa(s);
}, t);

if (mode === 'snap') {
  fs.mkdirSync(out, { recursive: true });
  for (const t of arg.split(',').map(Number)) {
    fs.writeFileSync(path.join(out, `t${t.toFixed(2)}.jpg`), Buffer.from(await grab(t), 'base64'));
  }
} else {
  const fps = Number(arg || 30), total = Math.round(60 * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < total; f++) {
    const ok = ff.stdin.write(Buffer.from(await grab(f / fps), 'base64'));
    if (!ok) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) process.stdout.write(`frame ${f}/${total}\n`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
}
await browser.close();
