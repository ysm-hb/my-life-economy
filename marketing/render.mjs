// 제작부: node render.mjs episodes/001-lunch-tax.json [--stills | --art | --part=1/4 | --join]
// --part는 넷 중 한 구간만 그리고(여러 컴퓨터가 나눠 그릴 때), --join은 그 구간들을 소리와 합친다.
// out/<id>/timing.json이 있으면 목소리 길이에 맞추고, 없으면 글자 수로 길이를 어림한다.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const root = import.meta.dirname, file = process.argv[2], stills = process.argv.includes('--stills'), JOBS = 4;
const ep = JSON.parse(fs.readFileSync(file)), cast = JSON.parse(fs.readFileSync(path.join(root, 'cast.json'))), FPS = ep.look === 'film' ? 24 : 30; // 영화 화면은 영화처럼 1초 24장
cast.siteOpen = JSON.parse(fs.readFileSync(path.join(root, 'site.json'))).open; // 사이트가 열리면 site.json을 true로
const dir = path.join(root, 'out', ep.id); fs.mkdirSync(dir, { recursive: true });
const saved = path.join(dir, 'timing.json');
let timing;
if (fs.existsSync(saved)) timing = JSON.parse(fs.readFileSync(saved));
else { let start = 0; timing = [...ep.lines, ep.end].map((l, i, a) => { const dur = Math.max(1.6, l.text.length * .115 + .5) + (i === a.length - 1 ? 1.6 : 0), row = { start, dur, lead: .12, voice: dur - .5 }; start += dur; return row; }); }
const total = timing.at(-1).start + timing.at(-1).dur, frames = Math.round(total * FPS);

const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0]))); if (!f.startsWith(root) || !fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
server.listen(0, '127.0.0.1'); await once(server, 'listening');
const slice = process.argv.find(a => a.startsWith('--part='))?.slice(7).split('/').map(Number), join = process.argv.includes('--join');
const browser = join ? null : await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
async function open() {
  const page = await browser.newPage(); page.on('pageerror', e => { console.error(e); process.exitCode = 1; });
  await page.goto(`http://127.0.0.1:${server.address().port}/stage.html`); await page.waitForFunction('window.ready');
  await page.evaluate(([a, b, c]) => window.setup(a, b, c), [ep, cast, timing]); return page;
}
const shot = async (page, t) => Buffer.from((await page.evaluate(x => window.frame(x), t)).split(',')[1], 'base64');

const cover = async page => fs.writeFileSync(path.join(dir, `${ep.id}.jpg`), Buffer.from((await page.evaluate(() => window.cover())).split(',')[1], 'base64'));

if (process.argv.includes('--art')) { // 채널 그림
  const page = await open(), art = path.join(root, 'art'); fs.mkdirSync(art, { recursive: true });
  for (const [kind, name] of [['profile', 'profile.png'], ['banner', 'youtube-banner.jpg']]) fs.writeFileSync(path.join(art, name), Buffer.from((await page.evaluate(k => window.art(k), kind)).split(',')[1], 'base64'));
} else if (stills) {
  const page = await open(); let i = 0; await cover(page);
  for (const { start, dur } of timing) fs.writeFileSync(path.join(dir, `still-${String(i++).padStart(2, '0')}.jpg`), await shot(page, start + dur * .62));
} else {
  // 네 구간을 동시에 그린 뒤 이어 붙인다.
  const [mine, all] = slice ?? [1, 1], pieces = all * JOBS;
  const parts = join ? fs.readdirSync(dir).filter(f => /^part\d+\.mp4$/.test(f)).sort().map(f => path.join(dir, f)) : await Promise.all([...Array(JOBS).keys()].map(async k => {
    const j = (mine - 1) * JOBS + k, page = await open(); if (!j) await cover(page); const part = path.join(dir, `part${String(j).padStart(2, '0')}.mp4`), from = Math.floor(frames * j / pieces), to = Math.floor(frames * (j + 1) / pieces);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', part], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = once(ff, 'close');
    for (let n = from; n < to; n++) if (!ff.stdin.write(await shot(page, n / FPS))) await once(ff.stdin, 'drain');
    ff.stdin.end(); if ((await done)[0]) throw new Error('ffmpeg 실패'); return part;
  }));
  if (!slice) {
  const list = path.join(dir, 'parts.txt'); fs.writeFileSync(list, parts.map(p => `file '${p}'`).join('\n'));
  const audio = path.join(dir, 'sound.wav'), has = fs.existsSync(audio);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, ...(has ? ['-i', audio, '-c:a', 'aac', '-b:a', '256k', '-shortest'] : []), '-c:v', 'copy', '-movflags', '+faststart', path.join(dir, `${ep.id}.mp4`)], { stdio: 'inherit' });
  if ((await once(ff, 'close'))[0]) throw new Error('ffmpeg 실패');
  parts.forEach(p => fs.rmSync(p)); fs.rmSync(list); console.log(`${ep.id}.mp4 ${total.toFixed(1)}초`);
  }
}
await browser?.close(); server.close();
