// Street light compilation video, first version: original vlog voice, plus IFADA labels.
//   node build-original-voice.mjs <footageDir> <workDir> <out.mp4>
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
const [src, work, outFile] = process.argv.slice(2);
const LOGO = 'data:image/png;base64,' + fs.readFileSync(path.join(here, 'assets', 'ifada-logo.png')).toString('base64');
fs.mkdirSync(work, { recursive: true });

const W = 1080, H = 1350, TOP = 170, VID = 1080;
const TITLE = ['গ্রামে গ্রামে সোলার স্ট্রিট লাইট', 'কীভাবে লাগানো হলো, কত খরচ?'];
const CREDIT = {
  vlog: 'ভিডিও: হিলফুল ফুযুল সংগঠন, পোড়াকান্দি · লাইট ও প্যানেল: IFADA',
  ntv: 'ভিডিও: NTV Online',
  rtv: 'ভিডিও: RTV News',
};
// crop each source to a centred square (RTV: drop its own headline bar)
const CROP = { vlog: 'crop=720:720:0:0', ntv: 'crop=1080:1080:0:0', rtv: 'crop=1380:1380:40:392' };

// [source, in, out]: seconds in the source file
const SEGMENTS = [
  ['vlog', 1.05, 5.75],     // ১৬টা ল্যাম্পপোস্ট লাগিয়ে ফেললাম
  ['ntv', 92.4, 107.3],     // কেন: বিদ্যুৎ থাকে না, চুরি-ডাকাতি-মাদক
  ['rtv', 48.4, 58.2],      // ফজরের সময় অন্ধকার, বর্ষায় কঠিন
  ['vlog', 5.7, 12.2],      // ২০-২৫ জন, ৮ ঘণ্টা
  ['vlog', 68.6, 80.5],     // টিম ভাগ করে কাজ
  ['vlog', 149.0, 157.1],   // প্রথম ল্যাম্পপোস্ট দাঁড়াল
  ['vlog', 174.7, 184.4],   // খুঁটি বসানো ও ঢালাই
  ['vlog', 280.8, 302.5],   // খরচের হিসাব (রাতের আলো)
  ['rtv', 59.2, 64.0],      // মুসল্লিরা, এলাকাবাসী উপকৃত হবে
  ['vlog', 325.4, 328.85, 'end'],
];

const FIX = [
  [/Lamp ?Post/g, 'ল্যাম্পপোস্ট'], [/Hill Fulphul/g, 'হিলফুল ফুযুল'], [/Solar Panel/g, 'সোলার প্যানেল'],
  [/Solar Light/g, 'সোলার লাইট'], [/Light/g, 'লাইট'], [/Solar/g, 'সোলার'], [/Total/g, 'টোটাল'],
  [/Van/g, 'ভ্যান'], [/Video/g, 'ভিডিও'], [/Ready/g, 'রেডি'], [/Adjust/g, 'অ্যাডজাস্ট'],
  [/ডাঁড়াই/g, 'ঢালাই'], [/সদস্যের বরাবর/g, 'সদস্যের প্রায়'],
];
const fix = s => FIX.reduce((a, [re, r]) => a.replace(re, r), s);

const words = {};
for (const k of ['vlog', 'ntv', 'rtv'])
  words[k] = JSON.parse(fs.readFileSync(path.join(src, k + '.json'))).words.filter(w => w.type === 'word');

function cues(srcKey, a, b) {
  const ws = words[srcKey].filter(w => w.start >= a - 0.05 && w.end <= b + 0.3);
  const out = []; let cur = [];
  const flush = () => { if (cur.length) out.push({ t: fix(cur.map(w => w.text).join(' ')), s: cur[0].start - a, e: cur.at(-1).end - a }); cur = []; };
  for (const w of ws) {
    cur.push(w);
    const len = fix(cur.map(x => x.text).join(' ')).length;
    if (len > 40 || (/[।?!,]$/.test(w.text) && len > 14)) flush();
  }
  flush();
  for (let i = 0; i < out.length - 1; i++) if (out[i + 1].s - out[i].e < 0.7) out[i].e = out[i + 1].s;
  return out;
}

const FONTS = `
@font-face{font-family:H;font-weight:500;src:url(file://${fontDir}/hind-siliguri-bengali-500-normal.woff2)}
@font-face{font-family:H;font-weight:700;src:url(file://${fontDir}/hind-siliguri-bengali-700-normal.woff2)}
@font-face{font-family:H;font-weight:500;src:url(file://${fontDir}/hind-siliguri-latin-500-normal.woff2)}
@font-face{font-family:H;font-weight:700;src:url(file://${fontDir}/hind-siliguri-latin-700-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;background:transparent;font-family:H,sans-serif;position:relative;overflow:hidden}`;

const frameHTML = credit => `
<div style="position:absolute;left:0;top:0;width:${W}px;height:${TOP}px;background:#0B3D91;display:flex;flex-direction:column;justify-content:center;padding:0 44px;border-bottom:8px solid #FFC107">
  <div style="color:#fff;font-weight:700;font-size:54px;line-height:1.15">${TITLE[0]}</div>
  <div style="color:#FFC107;font-weight:700;font-size:44px;line-height:1.2">${TITLE[1]}</div>
  <div style="position:absolute;right:36px;top:50%;transform:translateY(-50%);background:#fff;border-radius:18px;padding:12px 18px;box-shadow:0 4px 14px rgba(0,0,0,.25)"><img src="${LOGO}" style="height:64px;display:block"></div>
</div>
<div style="position:absolute;left:0;top:${TOP + VID}px;width:${W}px;height:${H - TOP - VID}px;background:#0B3D91;display:flex;align-items:center;padding:0 44px">
  <div style="color:#dfe7ff;font-weight:500;font-size:32px">${credit}</div>
</div>`;

const subHTML = t => `
<div style="position:absolute;left:50px;right:50px;bottom:${H - TOP - VID + 40}px;text-align:center">
  <span style="display:inline;background:rgba(0,0,0,.72);color:#fff;font-weight:700;font-size:50px;line-height:1.45;padding:4px 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone">${t}</span>
</div>`;

const badgeHTML = `
<div style="position:absolute;left:40px;top:${TOP + 36}px;display:flex;align-items:center;gap:16px;background:rgba(255,255,255,.95);border-radius:20px;padding:12px 24px 12px 14px;box-shadow:0 8px 26px rgba(0,0,0,.3)">
  <img src="${LOGO}" style="height:52px;display:block">
  <div style="width:3px;height:46px;background:#0B3D91;border-radius:2px"></div>
  <div style="color:#0B3D91;font-weight:700;font-size:36px">লাইট ও সোলার প্যানেল</div>
</div>`;

const COST = [
  ['লাইট + সোলার প্যানেল (IFADA)', '৮,৬৪০'],
  ['পাইপ (খুঁটি)', '২,৬০৬'],
  ['ইট, বালু, সিমেন্ট ও গাড়িভাড়া', '২,২৭৪'],
];
const costHTML = (n, total) => `
<div style="position:absolute;left:70px;right:70px;top:${TOP + 60}px;background:rgba(255,255,255,.96);border-radius:22px;padding:30px 40px;box-shadow:0 10px 40px rgba(0,0,0,.35)">
  <div style="color:#0B3D91;font-weight:700;font-size:42px;margin-bottom:12px">প্রতিটা লাইটের খরচ</div>
  ${COST.slice(0, n).map(([k, v]) => `<div style="display:flex;justify-content:space-between;font-size:38px;font-weight:500;color:#1F2937;padding:8px 0;border-top:2px solid #e6eaf1"><span>${k}</span><span style="font-weight:700">৳ ${v}</span></div>`).join('')}
  ${total ? `<div style="display:flex;justify-content:space-between;font-size:46px;font-weight:700;color:#fff;background:#0B3D91;margin:14px -16px 0;padding:10px 16px;border-radius:12px"><span>মোট</span><span style="color:#FFC107">৳ ১৩,৫২০</span></div>` : ''}
  <div style="font-size:24px;color:#5b6472;margin-top:12px">হিসাব: হিলফুল ফুযুল সংগঠন, পোড়াকান্দি (তাদের ভিডিও থেকে)</div>
</div>`;

const endHTML = `
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,61,145,.92),rgba(6,30,75,.96));display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 70px">
  <div style="color:#fff;font-weight:700;font-size:62px;line-height:1.3">আপনার গ্রামের রাস্তাও<br>আলোকিত করতে চান?</div>
  <div style="width:140px;height:8px;background:#FFC107;margin:44px 0;border-radius:4px"></div>
  <div style="color:#dfe7ff;font-weight:500;font-size:40px;line-height:1.4">সোলার স্ট্রিট লাইট, প্যানেল ও ব্যাটারি</div>
  <div style="background:#fff;border-radius:28px;padding:26px 44px;margin-top:40px"><img src="${LOGO}" style="height:130px;display:block"></div>
  <div style="color:#fff;font-weight:700;font-size:54px;margin-top:20px">কল করুন: ০১৯৫৮ ১৪৮১০০</div>
  <div style="color:#aab8d8;font-weight:500;font-size:26px;margin-top:70px;line-height:1.5">পোড়াকান্দির লাইট ও প্যানেল: IFADA<br>সূত্র: হিলফুল ফুযুল সংগঠন · NTV Online · RTV News</div>
</div>`;

// ---- render overlays
const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
async function png(body, file) {
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${FONTS}</style></head><body>${body}</body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: file, omitBackground: true });
  return file;
}

const segFiles = [];
for (const [i, [k, a, b, kind]] of SEGMENTS.entries()) {
  const dur = +(b - a).toFixed(3);
  const ovl = [];               // [png, start, end]
  ovl.push([await png(frameHTML(CREDIT[k]), `${work}/f${i}.png`), 0, 999]);
  if (kind === 'end') {
    ovl.push([await png(endHTML, `${work}/end.png`), 0, 999]);
  } else {
    for (const [j, c] of cues(k, a, b).entries())
      ovl.push([await png(subHTML(c.t), `${work}/s${i}_${j}.png`), Math.max(0, c.s), Math.min(dur, c.e + 0.15)]);
  }
  if (k === 'vlog' && (i === 0 || i === 5))     // IFADA badge on the opening shot and the first pole
    ovl.push([await png(badgeHTML, `${work}/b${i}.png`), 0.3, Math.min(dur, 5)]);
  if (k === 'vlog' && a > 280 && a < 290) {   // cost card, rows appear as they are spoken
    const rows = [[286.4, 1, false], [291.1, 2, false], [294.3, 3, false], [300.4, 3, true]];
    for (const [ri, [t, n, tot]] of rows.entries())
      ovl.push([await png(costHTML(n, tot), `${work}/c${ri}.png`), t - a, ri < 3 ? rows[ri + 1][0] - a : 999]);
  }

  const endHold = kind === 'end' ? 2.5 : 0;
  const inputs = ['-ss', String(a), '-t', String(dur), '-i', path.join(src, k + '.mp4')];
  for (const [f] of ovl) inputs.push('-i', f);
  let fc = `[0:v]${CROP[k]},scale=${VID}:${VID},setsar=1,fps=30,pad=${W}:${H}:0:${TOP}:color=black` +
    (endHold ? `,tpad=stop_mode=clone:stop_duration=${endHold}` : '') + '[v0]';
  ovl.forEach(([, s, e], j) => {
    fc += `;[v${j}][${j + 1}:v]overlay=0:0:enable='between(t,${s.toFixed(2)},${e.toFixed(2)})'[v${j + 1}]`;
  });
  const T = dur + endHold;
  fc += `;[v${ovl.length}]fade=t=in:st=0:d=0.12,fade=t=out:st=${(T - 0.12).toFixed(2)}:d=0.12,format=yuv420p[vo]`;
  fc += `;[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,` +
    `afade=t=in:d=0.08,apad,atrim=0:${T.toFixed(3)},afade=t=out:st=${(T - 0.25).toFixed(2)}:d=0.25[ao]`;
  const seg = `${work}/seg${String(i).padStart(2, '0')}.mp4`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...inputs, '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', seg]);
  segFiles.push(seg);
  console.log('segment', i, k, T.toFixed(1) + 's');
}
await browser.close();

fs.writeFileSync(`${work}/list.txt`, segFiles.map(f => `file '${f}'`).join('\n'));
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${work}/list.txt`, '-c', 'copy', '-movflags', '+faststart', outFile]);
console.log('wrote', outFile);
