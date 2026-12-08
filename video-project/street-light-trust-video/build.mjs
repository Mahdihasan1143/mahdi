// Street light compilation video, simple premium frosted-glass style (4:5).
//   node build.mjs <footageDir> <workDir> <out.mp4>
// footageDir must hold: vlog.mp4 vlog.json ntv.mp4 ntv.json rtv.mp4 rtv.json
// (*.json = ElevenLabs Scribe transcripts with word timings)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const here = path.dirname(fileURLToPath(import.meta.url));
const fontDir = path.join(here, '..', 'ifada-tvc-60', 'fonts');
const LOGO = 'data:image/png;base64,' + fs.readFileSync(path.join(here, 'assets', 'ifada-logo.png')).toString('base64');
const [src, work, outFile] = process.argv.slice(2);
fs.mkdirSync(work, { recursive: true });

const W = 1080, H = 1350;
const VX = 60, VY = 236, VS = 960;           // video window
const BLUE = '#0A66D1', PURPLE = '#6A4BA0', INK = '#10182B';
const GRAD = `linear-gradient(90deg, ${BLUE}, ${PURPLE})`;

const CREDIT = { vlog: 'হিলফুল ফুযুল সংগঠন, পোড়াকান্দি', ntv: 'NTV Online', rtv: 'RTV News' };
const CROP = { vlog: 'crop=720:720:0:0', ntv: 'crop=1080:1080:0:0', rtv: 'crop=1380:1380:40:392' };

// [source, in, out, chapter]: seconds in the source file
const SEGMENTS = [
  ['vlog', 1.05, 5.75, '১৬টা ল্যাম্পপোস্ট'],
  ['ntv', 92.4, 107.3, 'কেন দরকার?'],
  ['rtv', 48.4, 58.2, 'অন্ধকারের কষ্ট'],
  ['vlog', 5.7, 12.2, 'কাজের দল'],
  ['vlog', 68.6, 80.5, 'টিম ভাগ করে কাজ'],
  ['vlog', 149.0, 157.1, 'প্রথম পোল'],
  ['vlog', 174.7, 184.4, 'খুঁটি বসানো'],
  ['vlog', 280.8, 302.5, 'খরচের হিসাব'],
  ['rtv', 59.2, 64.0, 'উপকার'],
  ['vlog', 325.4, 328.85, null, 'end'],
];

const FIX = [
  [/Lamp ?Post/g, 'ল্যাম্পপোস্ট'], [/Hill Fulphul/g, 'হিলফুল ফুযুল'], [/Solar Panel/g, 'সোলার প্যানেল'],
  [/Solar Light/g, 'সোলার লাইট'], [/Light/g, 'লাইট'], [/Solar/g, 'সোলার'], [/Total/g, 'টোটাল'],
  [/Van/g, 'ভ্যান'], [/Video/g, 'ভিডিও'], [/Ready/g, 'রেডি'], [/Adjust/g, 'অ্যাডজাস্ট'],
  [/ডাঁড়াই/g, 'ঢালাই'], [/সদস্যের বরাবর/g, 'সদস্যের প্রায়'],
];
const fix = s => FIX.reduce((a, [re, r]) => a.replace(re, r), s);
const bn = n => String(n).replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]);

const words = {};
for (const k of ['vlog', 'ntv', 'rtv'])
  words[k] = JSON.parse(fs.readFileSync(path.join(src, k + '.json'))).words.filter(w => w.type === 'word');

function cues(srcKey, a, b) {
  const ws = words[srcKey].filter(w => w.start >= a - 0.05 && w.end <= b + 0.3);
  const out = []; let cur = [];
  const flush = () => { if (cur.length) out.push({ t: fix(cur.map(w => w.text).join(' ')), s: cur[0].start - a, e: cur.at(-1).end - a + 0.15 }); cur = []; };
  for (const w of ws) {
    cur.push(w);
    const len = fix(cur.map(x => x.text).join(' ')).length;
    if (len > 38 || (/[।?!,]$/.test(w.text) && len > 14)) flush();
  }
  flush();
  for (let i = 0; i < out.length - 1; i++) {   // never two captions at once
    if (out[i + 1].s - out[i].e < 0.7) out[i].e = out[i + 1].s;
    out[i].e = Math.min(out[i].e, out[i + 1].s);
  }
  return out;
}

const FONTS = `
@font-face{font-family:H;font-weight:500;src:url(file://${fontDir}/hind-siliguri-bengali-500-normal.woff2)}
@font-face{font-family:H;font-weight:700;src:url(file://${fontDir}/hind-siliguri-bengali-700-normal.woff2)}
@font-face{font-family:H;font-weight:500;src:url(file://${fontDir}/hind-siliguri-latin-500-normal.woff2)}
@font-face{font-family:H;font-weight:700;src:url(file://${fontDir}/hind-siliguri-latin-700-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;background:transparent;font-family:H,sans-serif;position:relative;overflow:hidden;color:${INK}}
.grad{background:${GRAD};-webkit-background-clip:text;background-clip:text;color:transparent}
/* frosted glass: over video the blur is added by ffmpeg (see glass masks); in-page it is backdrop-filter */
.glass{background:linear-gradient(135deg,rgba(255,255,255,.30),rgba(255,255,255,.12));border:1.5px solid rgba(255,255,255,.55);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.6),0 18px 40px rgba(10,20,60,.18);-webkit-backdrop-filter:blur(24px) saturate(150%);backdrop-filter:blur(24px) saturate(150%)}
.dark{background:linear-gradient(135deg,rgba(20,28,60,.42),rgba(20,28,60,.28));color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.25)}
.light{background:linear-gradient(135deg,rgba(255,255,255,.78),rgba(255,255,255,.62))}
.clear{background:linear-gradient(135deg,rgba(255,255,255,.20),rgba(255,255,255,.06));color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.45)}
.blob{position:absolute;border-radius:50%;filter:blur(70px)}
.dot{width:12px;height:12px;border-radius:50%;display:inline-block;flex-shrink:0}
/* mask render: glass shapes white, everything else gone */
body.mask{background:#000}
body.mask *{color:transparent!important;text-shadow:none!important;background:transparent!important;border-color:transparent!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
body.mask img,body.mask svg{visibility:hidden}
body.mask .glass{background:#fff!important}`;

const BG = `
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#F7F9FD 0%,#ECF1FA 100%)"></div>
<div class="blob" style="width:520px;height:520px;left:-180px;top:-140px;background:rgba(10,102,209,.22)"></div>
<div class="blob" style="width:560px;height:560px;right:-220px;bottom:-200px;background:rgba(106,75,160,.22)"></div>`;

const logoPill = top => `
<div style="position:absolute;left:0;right:0;top:${top}px;display:flex;justify-content:center">
  <div class="glass light" style="border-radius:999px;padding:9px 24px;display:flex;align-items:center"><img src="${LOGO}" style="height:42px;display:block"></div>
</div>`;

// static layer under the video: background, logo, headline, video frame
const baseHTML = `${BG}${logoPill(28)}
<div style="position:absolute;left:0;right:0;top:112px;text-align:center;font-size:58px;font-weight:700;line-height:1.3;letter-spacing:-.5px">
  কীভাবে লাগানো হলো, <span class="grad">কত খরচ?</span></div>
<div style="position:absolute;left:${VX - 6}px;top:${VY - 6}px;width:${VS + 12}px;height:${VS + 12}px;border-radius:42px;background:rgba(255,255,255,.7);border:1px solid rgba(255,255,255,.9);box-shadow:0 30px 70px rgba(20,40,110,.20)"></div>`;

const maskHTML = `<div style="position:absolute;inset:0;background:#000"></div><div style="position:absolute;left:0;top:0;width:${VS}px;height:${VS}px;border-radius:36px;background:#fff"></div>`;

const creditHTML = c => `
<div style="position:absolute;left:0;right:0;top:${VY + VS + 30}px;text-align:center;font-size:24px;font-weight:500;color:#6b7590;letter-spacing:.2px">ভিডিও সূত্র: ${c}</div>`;

const chapterHTML = (n, t) => `
<div style="position:absolute;left:${VX}px;width:${VS}px;top:${VY + 26}px;display:flex;justify-content:center">
<div class="glass dark" style="border-radius:999px;padding:6px 24px 6px 8px;display:flex;align-items:center;gap:12px">
  <span style="background:rgba(255,255,255,.92);color:${BLUE};text-shadow:none;font-weight:700;font-size:22px;border-radius:999px;padding:1px 12px">${bn(String(n).padStart(2, '0'))}</span>
  <span style="font-weight:700;font-size:28px">${t}</span>
</div></div>`;

const subHTML = t => `
<div style="position:absolute;left:90px;right:90px;top:${VY + VS - 230}px;height:200px;display:flex;align-items:flex-end;justify-content:center">
  <div class="glass dark" style="border-radius:24px;padding:14px 30px 16px;text-align:center;font-size:42px;font-weight:700;line-height:1.4;max-width:880px">${t}</div>
</div>`;

const COST = [
  ['লাইট + সোলার প্যানেল', '৮,৬৪০', BLUE],
  ['পাইপ (খুঁটি)', '২,৬০৬', PURPLE],
  ['ইট, বালু, সিমেন্ট ও গাড়িভাড়া', '২,২৭৪', '#F5A300'],
];
const costHTML = (n, total) => `
<div class="glass clear" style="position:absolute;left:${VX + 80}px;right:${W - VX - VS + 80}px;top:${VY + 120}px;border-radius:30px;padding:26px 34px 24px">
  <div style="font-size:24px;font-weight:600;opacity:.85;letter-spacing:.3px">প্রতিটা লাইটের খরচ</div>
  ${COST.slice(0, n).map(([k, v, c]) => `<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:31px;font-weight:500;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.22)">
    <span style="display:flex;align-items:center;gap:14px"><span class="dot" style="background:${c}"></span>${k}</span><span style="font-weight:700">৳ ${v}</span></div>`).join('')}
  ${total ? `<div style="display:flex;align-items:flex-end;justify-content:space-between;margin-top:12px">
      <span style="font-size:26px;font-weight:600;opacity:.85;padding-bottom:12px">মোট</span>
      <span style="font-size:76px;font-weight:700;line-height:1.1;color:#FFD54A">৳১৩,৫২০</span>
    </div>` : ''}
  <div style="font-size:18px;opacity:.75;margin-top:10px">সূত্র: হিলফুল ফুযুল সংগঠন, পোড়াকান্দি</div>
</div>`;

const endHTML = `
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#F7F9FD 0%,#ECF1FA 100%)"></div>
<div class="blob" style="width:620px;height:620px;left:-120px;top:260px;background:rgba(10,102,209,.45)"></div>
<div class="blob" style="width:600px;height:600px;right:-140px;top:560px;background:rgba(106,75,160,.42)"></div>
<div class="blob" style="width:300px;height:300px;left:420px;top:180px;background:rgba(255,193,7,.30)"></div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
  <div class="glass" style="background:linear-gradient(135deg,rgba(255,255,255,.55),rgba(255,255,255,.30));border-radius:44px;padding:64px 70px 60px;width:900px;display:flex;flex-direction:column;align-items:center">
    <img src="${LOGO}" style="width:470px;display:block">
    <div style="width:80px;height:2px;background:rgba(16,24,43,.15);margin:46px 0 40px"></div>
    <div style="font-size:42px;font-weight:500;color:#3b4660">আপনার গ্রামের রাস্তাও</div>
    <div class="grad" style="font-size:76px;font-weight:700;line-height:1.25">আলোকিত করতে চান?</div>
    <div style="margin-top:44px;background:${GRAD};color:#fff;border-radius:999px;padding:16px 46px;font-size:44px;font-weight:700;box-shadow:0 18px 40px rgba(60,60,170,.32);display:flex;align-items:center;gap:16px">
      <svg width="36" height="36" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>
      ০১৯৫৮ ১৪৮১০০</div>
  </div>
  <div style="position:absolute;bottom:56px;left:0;right:0;font-size:21px;color:#5b6472;line-height:1.6">এই ভিডিওর দৃশ্যগুলো বিভিন্ন গ্রামের নিজস্ব উদ্যোগের।<br>সূত্র: হিলফুল ফুযুল সংগঠন · NTV Online · RTV News</div>
</div>`;

// ---- render overlays (each glass overlay also gets a mask: where the video behind is blurred)
const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
async function png(body, file, { size, mask } = {}) {
  if (size) await page.setViewportSize(size);
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${FONTS}</style></head><body class="${mask ? 'mask' : ''}">${body}</body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: file, omitBackground: !mask });
  if (size) await page.setViewportSize({ width: W, height: H });
  return file;
}
const BASE = await png(baseHTML, `${work}/base.png`);
const VMASK = await png(maskHTML, `${work}/vmask.png`, { size: { width: VS, height: VS } });
async function layer(html, name, s, e, anim, glass = true) {
  return { png: await png(html, `${work}/${name}.png`), mask: glass ? await png(html, `${work}/${name}_m.png`, { mask: true }) : null, s, e, anim };
}

const segFiles = [];
const ONLY = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;   // rebuild only these segments
for (const [i, [k, a, b, chapter, kind]] of SEGMENTS.entries()) {
  if (ONLY && !ONLY.includes(i)) { segFiles.push(`${work}/seg${String(i).padStart(2, '0')}.mp4`); continue; }
  const dur = +(b - a).toFixed(3);
  const endHold = kind === 'end' ? 2.5 : 0;
  const T = dur + endHold;
  const L = [];
  if (kind === 'end') {
    L.push(await layer(endHTML, 'end', 0, 999, 'fade', false));
  } else {
    L.push(await layer(creditHTML(CREDIT[k]), `cr${i}`, 0, 999, null, false));
    for (const [j, c] of cues(k, a, b).entries())
      L.push(await layer(subHTML(c.t), `s${i}_${j}`, Math.max(0, c.s), Math.min(dur, c.e), j === 0 ? 'fade' : null));
  }
  if (k === 'vlog' && a > 280 && a < 290) {   // cost card, rows appear as they are spoken
    const rows = [[286.4, 1, false], [291.1, 2, false], [294.3, 3, false], [300.4, 3, true]];
    for (const [ri, [t, n, tot]] of rows.entries())
      L.push(await layer(costHTML(n, tot), `c${ri}`, t - a, ri < 3 ? rows[ri + 1][0] - a : 999, ri === 0 ? 'fade' : null));
  }

  const loop = f => ['-loop', '1', '-framerate', '30', '-t', String(T), '-i', f];
  const inputs = ['-ss', String(a), '-t', String(dur), '-i', path.join(src, k + '.mp4'), ...loop(BASE), ...loop(VMASK)];
  let n = 3;
  for (const l of L) { l.pi = n++; inputs.push(...loop(l.png)); if (l.mask) { l.mi = n++; inputs.push(...loop(l.mask)); } }

  let fc = `[0:v]${CROP[k]},scale=${VS}:${VS},setsar=1,fps=30` +
    (endHold ? `,tpad=stop_mode=clone:stop_duration=${endHold}` : '') + ',format=rgba[vid]' +
    `;[2:v]format=gray[m];[vid][m]alphamerge[vm]` +
    `;[1:v]format=rgba[b];[b][vm]overlay=${VX}:${VY}:shortest=1,format=rgba[f0]`;
  const glassN = L.filter(l => l.mask).length;
  if (glassN) fc += `;[f0]split=2[v0][fb];[fb]boxblur=12:2,eq=saturation=1.15${glassN > 1 ? `,split=${glassN}` : ''}${L.filter(l => l.mask).map((_, g) => `[bl${g}]`).join('')}`;
  else fc += `;[f0]null[v0]`;
  let v = 0, g = 0;
  for (const l of L) {
    const S = l.s.toFixed(2), E = Math.min(l.e, T).toFixed(2), en = `enable='between(t,${S},${E})'`;
    const fade = l.anim ? `,fade=t=in:st=${S}:d=0.35:alpha=1` : '';
    if (l.mask) {
      fc += `;[${l.mi}:v]format=gray[gm${g}];[bl${g}][gm${g}]alphamerge${fade}[gb${g}];[v${v}][gb${g}]overlay=0:0:${en}[v${v + 1}]`;
      v++; g++;
    }
    fc += `;[${l.pi}:v]format=rgba${fade}[o${v}];[v${v}][o${v}]overlay=0:0:${en}[v${v + 1}]`;
    v++;
  }
  fc += `;[v${v}]fade=t=in:st=0:d=0.15,fade=t=out:st=${(T - 0.15).toFixed(2)}:d=0.15,format=yuv420p[vo]`;
  fc += `;[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,` +
    `afade=t=in:d=0.08,apad,atrim=0:${T.toFixed(3)},afade=t=out:st=${(T - 0.25).toFixed(2)}:d=0.25[ao]`;
  const seg = `${work}/seg${String(i).padStart(2, '0')}.mp4`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...inputs, '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]',
    '-t', String(T), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-r', '30',
    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', seg]);
  segFiles.push(seg);
  console.log('segment', i, k, T.toFixed(1) + 's');
}
await browser.close();

fs.writeFileSync(`${work}/list.txt`, segFiles.map(f => `file '${f}'`).join('\n'));
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${work}/list.txt`, '-c', 'copy', '-movflags', '+faststart', outFile]);
console.log('wrote', outFile);
