// 제작부: 우리만의 블록 캐릭터(머리에 동전 구멍이 있는 저금통 친구들)와 마을을 그린다.
// 시간 t만 주면 언제나 같은 그림이 나오므로 영상으로 이어 붙일 수 있다.
import * as THREE from 'three';

const W = 1080, H = 1920;
const out = document.getElementById('out'); out.width = W; out.height = H;
const ctx = out.getContext('2d');
const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
gl.setSize(W, H, false); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(38, W / H, 0.1, 200);
const SKY = new THREE.Color('#8fdcff'), DUSK = new THREE.Color('#5a3f9c');
scene.background = SKY.clone(); scene.fog = new THREE.Fog(SKY.clone(), 26, 60);
const hemi = new THREE.HemisphereLight('#ffffff', '#b9a58a', 2.1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff1cf', 2.6); sun.position.set(6, 13, 9); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13 }); scene.add(sun);

const mats = {};
const mat = c => mats[c] ??= new THREE.MeshLambertMaterial({ color: c });
function box(w, h, d, color, x = 0, y = 0, z = 0, parent) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof color === 'string' ? mat(color) : color);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent?.add(m); return m;
}

// ---- 마을
const town = new THREE.Group(); scene.add(town);
box(80, 1, 80, '#7ed068', 0, -0.5, 0, town); box(80, 0.06, 5, '#ece3d2', 0, 0.02, 0.6, town);
for (let i = -12; i < 13; i++) box(0.08, 0.02, 5, '#d8ccb6', i * 1.7, 0.06, 0.6, town);
function house(x, z, w, h, wall, roof, sign) {
  const g = new THREE.Group(); g.position.set(x, 0, z); town.add(g);
  box(w, h, 3, wall, 0, h / 2, 0, g); box(w + .5, .5, 3.5, roof, 0, h + .25, 0, g); box(w - .5, .4, 2.6, roof, 0, h + .7, 0, g);
  box(.95, 1.7, .1, '#5b3b2a', 0, .85, 1.53, g);
  for (const s of [-1, 1]) for (let y = 2.6; y < h - .3; y += 1.7) { box(1.1, 1, .1, '#fff', s * w / 4, y, 1.52, g); box(.86, .76, .1, '#7cc4ee', s * w / 4, y, 1.56, g); }
  if (sign) { box(w - .6, .3, 1.3, roof, 0, 2, 2, g).rotation.x = .2; }
}
house(-6.6, -6, 4.4, 4.2, '#fff3d6', '#f08a3c', 1); house(-1.6, -7, 4.2, 6.4, '#ffc9c0', '#d9331f'); house(3.4, -6.4, 4.4, 4.8, '#d3ecff', '#4b42a0', 1); house(8.6, -7, 4.6, 6.8, '#fff', '#2f9c86');
house(-12, -8, 4.6, 6, '#e7dcff', '#7d55c7');
function tree(x, z, s = 1) { box(.4 * s, 1.4 * s, .4 * s, '#8a5a35', x, .7 * s, z, town); box(1.7 * s, 1.3 * s, 1.7 * s, '#3f9c5a', x, 1.9 * s, z, town); box(1.1 * s, .8 * s, 1.1 * s, '#5bbf70', x, 2.9 * s, z, town); }
tree(-4.2, -3.6); tree(1, -4, .85); tree(6.2, -3.6, 1.1); tree(-9, -3.4, 1.2); tree(10.5, -3);
const clouds = [[-7, 13, -16], [4, 15, -20], [11, 11.5, -18]].map(([x, y, z]) => { const g = new THREE.Group(); g.position.set(x, y, z); const m = new THREE.MeshBasicMaterial({ color: '#fff', fog: false }); box(5, 1, 1.6, m, 0, 0, 0, g); box(2.6, 1, 1.6, m, .4, .9, 0, g); g.children.forEach(c => c.castShadow = false); scene.add(g); return g; });

// ---- 공지판
const board = new THREE.Group(); board.position.set(0, 0, -1.9); scene.add(board);
box(.25, 3, .25, '#8a5a35', -2.3, 1.5, 0, board); box(.25, 3, .25, '#8a5a35', 2.3, 1.5, 0, board); box(5.4, 3.1, .22, '#8a5a35', 0, 3.6, 0, board);
const bc = document.createElement('canvas'); bc.width = 1000; bc.height = 560; const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace;
const paper = new THREE.Mesh(new THREE.PlaneGeometry(5, 2.8), new THREE.MeshBasicMaterial({ map: bt })); paper.position.set(0, 3.6, .13); board.add(paper);
function writeBoard(rows) {
  const c = bc.getContext('2d'); c.fillStyle = '#fffaf0'; c.fillRect(0, 0, 1000, 560); c.textAlign = 'center'; c.textBaseline = 'middle';
  rows.forEach((r, i) => { c.fillStyle = i === 1 ? '#d9331f' : '#1b1941'; let s = i === 1 ? 104 : 76; do c.font = `${s}px Jua`; while (c.measureText(r).width > 920 && (s -= 4)); c.fillText(r, 500, [120, 285, 445][i]); }); bt.needsUpdate = true;
}

// ---- 캐릭터
const faceTex = {};
function face(kind, eyes, mouth) { // 눈: open/blink/wide/happy  입: 0 닫힘, 1 열림, 2 크게, 3 웃음, 4 시무룩
  const key = kind + eyes + mouth; if (faceTex[key]) return faceTex[key];
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const mon = kind === 'monster', ink = mon ? '#fff' : '#1b1941'; g.fillStyle = g.strokeStyle = ink; g.lineWidth = 11; g.lineCap = 'round';
  for (const x of [76, 180]) {
    if (eyes === 'blink') { g.fillRect(x - 20, 108, 40, 9); }
    else if (eyes === 'happy') { g.beginPath(); g.arc(x, 120, 20, Math.PI, 0); g.stroke(); }
    else if (eyes === 'wide') { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, 106, 33, 0, 7); g.fill(); g.lineWidth = 7; g.stroke(); g.fillStyle = '#1b1941'; g.beginPath(); g.arc(x, 106, 11, 0, 7); g.fill(); g.lineWidth = 11; g.fillStyle = ink; }
    else { g.beginPath(); g.ellipse(x, 108, 17, 25, 0, 0, 7); g.fill(); g.fillStyle = mon ? '#d9331f' : '#fff'; g.beginPath(); g.arc(x + 6, 99, 7, 0, 7); g.fill(); g.fillStyle = ink; }
    if (mon) { g.beginPath(); g.moveTo(x - 26 * Math.sign(128 - x), 52); g.lineTo(x + 26 * Math.sign(128 - x), 76); g.stroke(); }
  }
  if (!mon) { g.fillStyle = '#ff9d8a88'; for (const x of [44, 212]) { g.beginPath(); g.arc(x, 152, 17, 0, 7); g.fill(); } }
  g.fillStyle = mon ? '#fff' : '#8c2333'; g.beginPath();
  if (mouth === 1) g.ellipse(128, 180, 20, 14, 0, 0, 7), g.fill();
  else if (mouth === 2) g.ellipse(128, 182, 28, 30, 0, 0, 7), g.fill();
  else if (mouth === 3) g.arc(128, 160, 34, .15, Math.PI - .15), g.closePath(), g.fill();
  else if (mouth === 4) g.arc(128, 206, 24, Math.PI + .3, -.3), g.stroke();
  else g.arc(128, 160, 24, .3, Math.PI - .3), g.stroke();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return faceTex[key] = t;
}
function person(id, d) {
  const g = new THREE.Group(), p = { id, g };
  p.legs = [-1, 1].map(s => { const l = new THREE.Group(); l.position.set(s * .27, .62, 0); box(.44, .62, .5, d.legs, 0, -.3, 0, l); box(.48, .16, .62, '#fff', 0, -.54, .06, l); g.add(l); return l; });
  box(1.1, .95, .68, d.body, 0, 1.08, 0, g); box(1.12, .1, .7, d.legs, 0, .66, 0, g);
  p.arms = [-1, 1].map(s => { const a = new THREE.Group(); a.position.set(s * .7, 1.46, 0); box(.32, .6, .42, d.body, 0, -.22, 0, a); box(.3, .24, .38, d.skin, 0, -.63, 0, a); g.add(a); return a; });
  const h = p.head = new THREE.Group(); h.position.y = 1.56; g.add(h);
  box(1.5, 1.3, 1.25, d.skin, 0, .67, 0, h);
  box(1.6, .34, 1.35, d.hair, 0, 1.36, 0, h); box(1.6, .85, .2, d.hair, 0, .95, -.62, h);
  box(.62, .06, .15, '#15142b', 0, 1.54, 0, h); box(.6, .1, .04, '#ffd338', 0, 1.37, .685, h); // 동전 구멍
  for (const s of [-1, 1]) { box(.16, .5, .6, d.hair, s * .76, 1.02, -.15, h); }
  p.face = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({ transparent: true })); p.face.position.set(0, .6, .64); h.add(p.face);
  if (id === 'student') { box(.95, .95, .4, '#ffd338', 0, 1.1, -.52, g); box(1.7, .14, .7, '#d9331f', 0, 1.5, .5, h); box(1.62, .3, 1.38, '#d9331f', 0, 1.5, 0, h); box(.6, .1, .04, '#ffd338', 0, 1.62, .7, h); box(.62, .06, .15, '#15142b', 0, 1.67, 0, h); }
  if (id === 'starter') { for (const s of [-1, 1]) box(.2, 1.25, .75, d.hair, s * .8, .72, -.2, h); box(.5, .22, 1.3, d.hair, -.5, 1.28, .1, h); box(.08, .5, .04, '#ffd338', 0, 1.25, .36, g); box(.34, .42, .05, '#fff', 0, .98, .37, g); box(.2, .12, .06, '#d9331f', 0, 1.05, .38, g); const b = box(.45, .45, .45, d.hair, 0, 1.0, -.9, h); b.rotation.x = .4; }
  if (id === 'family') { box(.66, .6, .3, '#4b7bd6', 0, 1.05, .46, g); const b = p.baby = new THREE.Group(); b.position.set(0, 1.2, .72); g.add(b); box(.5, .44, .44, '#ffe0c4', 0, .1, 0, b); box(.2, .14, .2, '#6b3f22', 0, .38, 0, b); for (const s of [-1, 1]) box(.06, .09, .03, '#1b1941', s * .11, .12, .23, b); }
  if (id === 'midlife') { for (const s of [-1, 1]) { for (const [w, hh, x, y] of [[.5, .06, 0, .22], [.5, .06, 0, -.22], [.06, .5, -.23, 0], [.06, .5, .23, 0]]) box(w, hh, .06, '#d9331f', s * .27 + x, .71 + y, .7, h); } box(.1, .06, .06, '#d9331f', 0, .75, .7, h); box(.2, .6, .05, '#ffd338', 0, 1.15, .36, g); }
  if (id === 'senior') { box(.55, .5, .5, d.hair, 0, 1.7, -.1, h); box(.1, 1.3, .1, '#8a5a35', .74, .65, .42, g); box(.1, .1, .4, '#8a5a35', .74, 1.3, .3, g); box(1.2, .2, .78, '#ffd338', 0, 1.52, 0, g); }
  scene.add(g); return p;
}
function monster() {
  const g = new THREE.Group(), p = { id: 'monster', g }; const c = '#c42a4a';
  p.head = new THREE.Group(); g.add(p.head); box(2.7, 2.7, 2.2, c, 0, 1.75, 0, p.head);
  for (const s of [-1, 1]) { const h = box(.45, .8, .45, '#ffd338', s * .95, 3.4, 0, p.head); h.rotation.z = -s * .3; }
  p.face = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 2.4), new THREE.MeshBasicMaterial({ transparent: true })); p.face.position.set(0, 1.85, 1.12); p.head.add(p.face);
  p.arms = [-1, 1].map(s => { const a = new THREE.Group(); a.position.set(s * 1.6, 1.9, 0); box(.5, 1.1, .6, c, 0, -.45, 0, a); box(.62, .4, .7, '#8f1c37', 0, -1.05, 0, a); g.add(a); return a; });
  p.legs = [-1, 1].map(s => { const l = new THREE.Group(); l.position.set(s * .7, .45, 0); box(.75, .45, .95, '#8f1c37', 0, -.2, .1, l); g.add(l); return l; });
  scene.add(g); return p;
}

let ep, cast, actors, timing;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => 1 - (1 - clamp(x)) ** 3;
const pop = x => { x = clamp(x); return x === 0 ? 0 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2; };

window.setup = async (episode, castData, times) => {
  ep = episode; cast = castData; timing = times;
  const all = JSON.stringify([ep, cast]) + '내 생에 경제 링크는 프로필에서 AI로 만든 이야기 출처 공공누리 제1유형 →';
  await document.fonts.load('60px Jua', all);
  actors = {}; for (const id of ['student', 'starter', 'family', 'midlife', 'senior']) actors[id] = person(id, cast[id]); actors.monster = monster();
  const b = ep.lines.find(l => l.board); if (b) writeBoard(b.board);
};

function pose(p, line, t, dur, speaking, i) {
  const { g, arms, legs, head } = p, w = t * 5 + i * 1.7, mon = p.id === 'monster';
  g.position.y = 0; g.rotation.set(0, 0, 0); g.scale.setScalar(1); head.rotation.set(0, 0, 0);
  arms.forEach((a, k) => a.rotation.set(Math.sin(w + k * 3) * .08, 0, (k ? 1 : -1) * .08)); legs.forEach(l => l.rotation.set(0, 0, 0));
  head.rotation.z = Math.sin(w * .6) * .03; g.scale.y = 1 + Math.sin(w) * .012;
  let eyes = (t + i * .9) % 2.7 < .12 ? 'blink' : 'open', mouth = 0;
  const act = line.act;
  if (speaking) { head.rotation.x = Math.sin(t * 13) * .06; arms[1].rotation.x = -.9 + Math.sin(t * 8) * .35; }
  if (mon) {
    if (act === 'drop') { const k = clamp(t / .45); g.position.y = 12 * (1 - k * k); if (k === 1) { const s = Math.exp(-(t - .45) * 7) * Math.cos((t - .45) * 22) * .25; g.scale.set(1 + s, 1 - s, 1 + s); } }
    arms.forEach((a, k) => a.rotation.set(-.4 + Math.sin(t * 6 + k) * .3, 0, (k ? 1 : -1) * .35)); mouth = 3;
    if (act === 'loom') { g.scale.setScalar(1 + ease(t / dur) * .12); g.rotation.x = .08; }
  } else {
    if (act === 'shock' || (act === 'drop' && line.on.includes('monster') && t > .4)) { eyes = 'wide'; mouth = 2; g.position.y = Math.abs(Math.sin(clamp((t - (act === 'drop' ? .45 : 0)) / .4) * Math.PI)) * .6; arms.forEach((a, k) => a.rotation.set(0, 0, (k ? 1 : -1) * 2.5)); g.position.x += Math.sin(t * 60) * .02; }
    if (act === 'loom') { eyes = 'wide'; mouth = 4; g.rotation.x = -.12; g.position.x += Math.sin(t * 50) * .025; }
    if (act === 'jump' && speaking) { g.position.y = Math.abs(Math.sin(t * 6)) * .8; arms.forEach((a, k) => a.rotation.set(0, 0, (k ? 1 : -1) * (2.6 + Math.sin(t * 12) * .2))); eyes = 'happy'; mouth = 3; }
    if (act === 'shake' && speaking) { head.rotation.y = Math.sin(t * 7) * .35 * Math.exp(-t * .8); arms[1].rotation.set(-1.3, 0, Math.sin(t * 7) * .4); }
    if (act === 'shake' && !speaking) { eyes = 'open'; mouth = 4; }
    if (act === 'think' && speaking) { arms[1].rotation.set(-2.1, 0, -.35); head.rotation.z = .12; }
    if (act === 'shrug' && speaking) { arms.forEach((a, k) => a.rotation.set(-.5, 0, (k ? 1 : -1) * (1 + Math.sin(t * 5) * .15))); head.rotation.z = .15; }
    if (act === 'nod' && speaking) head.rotation.x = Math.sin(t * 6) * .12;
    if (act === 'run') { legs.forEach((l, k) => l.rotation.x = Math.sin(t * 17 + k * Math.PI) * .9); arms.forEach((a, k) => a.rotation.x = Math.sin(t * 17 + k * Math.PI + Math.PI) * 1.1); g.position.y = Math.abs(Math.sin(t * 17)) * .13; }
    if (act === 'look') g.rotation.y = Math.PI + (i ? -.35 : .35);
    if (act === 'wave') { arms[1].rotation.set(0, 0, 2.6 + Math.sin(t * 9 + i) * .35); eyes = 'happy'; mouth = 3; g.position.y = Math.abs(Math.sin(t * 5 + i)) * .18; }
  }
  if (speaking && !['jump', 'shock'].includes(act)) mouth = Math.floor(t * 9) % 3;
  else if (speaking) mouth = Math.floor(t * 9) % 2 ? 2 : 3;
  p.face.material.map = face(mon ? 'monster' : 'p', mon && eyes !== 'blink' ? 'open' : eyes, mouth); p.face.material.needsUpdate = true;
  if (p.baby) p.baby.rotation.z = Math.sin(t * 4) * .12;
}

function look(px, py, pz, tx, ty, tz, shake = 0, t = 0) { cam.position.set(px + Math.sin(t * 71) * shake, py + Math.cos(t * 83) * shake, pz); cam.lookAt(tx, ty, tz); }

function drawStage(line, idx, t, dur) {
  Object.values(actors).forEach(a => a.g.visible = false); board.visible = line.shot === 'board';
  const on = line.on, dusk = on.includes('monster') ? 1 : 0; const f = line.act === 'drop' ? ease((t - .1) / .4) * dusk : dusk;
  scene.background.lerpColors(SKY, DUSK, f); scene.fog.color.copy(scene.background); hemi.intensity = 2.1 - f * .9; sun.intensity = 2.6 - f * .9;
  clouds.forEach((c, k) => c.position.x = [-7, 4, 11][k] + (idx * 2 + t) * .12);
  const place = (id, x, z, ry = 0) => { const a = actors[id]; a.g.visible = true; const i = on.indexOf(id); a.g.position.x = 0; pose(a, line, t, dur, line.who === id, i < 0 ? 0 : i); a.g.position.x += x; a.g.position.z = z; a.g.rotation.y += ry; };
  const push = ease(t / dur), drift = (t / dur - .5);
  if (line.shot === 'wide') { on.forEach((id, i) => place(id, [-1.7, -.95, 0, .95, 1.7][i] * 1.18, [2.2, -.6, 1.9, -.6, 2.2][i])); look(drift * 1.2, 3.9, 19.5 - push * 1.6, 0, 2.35, 0); }
  else if (line.shot === 'monster') { place('monster', .75, -3, -.1); actors.monster.g.scale.multiplyScalar(1.32); place('starter', -1.35, 2.1, line.act === 'drop' ? .15 : .55); actors.starter.g.scale.multiplyScalar(.8); const hit = line.act === 'drop' && t > .45 ? Math.exp(-(t - .45) * 6) * .35 : 0; look(-.2 + drift * .5, 2.5, 13.4 - push * .9, .1, 2.35, 0, hit, t); }
  else if (line.shot === 'board') { place(on[0], -1.15, 2.2); place(on[1], 1.15, 2.2); on.forEach(id => actors[id].g.scale.multiplyScalar(.72)); look(drift * .8, 2.9, 14.4 - push * 1.6, 0, 2.6, 0); }
  else if (line.shot === 'pair') { place(on[0], -1.0, .8, .22); place(on[1], 1.0, .5, -.22); look(drift * .4, 2.2, 11.2 - push * .5, 0, 1.95, 0); }
  else { place(on[0], line.act === 'run' ? -2.6 + 3.4 * (t / dur) : 0, 1.2, line.act === 'run' ? .7 : 0); on.slice(1).forEach(id => id === 'monster' ? place(id, 2.2, -4) : place(id, 1.75, -1.1, -.4)); look(drift * .5, 2.1, 8.4 - push * .8, .1, 1.95, 0); }
}

// ---- 자막
function fit(text, size, max) { do ctx.font = `${size}px Jua`; while (ctx.measureText(text).width > max && (size -= 2) > 20); return size; }
function wrap(text, size, max) { // 줄 수를 정한 뒤 폭을 줄여 두 줄 길이를 비슷하게 맞춘다
  let rows = split(text, size, max); const n = rows.length; if (n > 1) for (let m = max - 20; m > 200; m -= 20) { const next = split(text, size, m); if (next.length > n) break; rows = next; } return rows; }
function split(text, size, max) { ctx.font = `${size}px Jua`; const rows = ['']; for (const w of text.split(' ')) { const n = rows.at(-1) ? rows.at(-1) + ' ' + w : w; if (ctx.measureText(n).width > max && rows.at(-1)) rows.push(w); else rows[rows.length - 1] = n; } return rows; }
function outlined(text, x, y, fill, stroke = '#1b1941', lw = 18) { ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.strokeText(text, x, y); ctx.fillStyle = fill; ctx.fillText(text, x, y); }
function pill(x, y, w, h, r, fill) { ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); }

function captions(line, t, idx) {
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (idx === 0) { const k = pop(t / .3 + .5); ctx.save(); ctx.translate(W / 2, 330); ctx.scale(k, k); const rows = wrap(ep.title, 118, 900); rows.forEach((r, i) => { ctx.font = '118px Jua'; outlined(r, 0, i * 132, '#ffd338', '#1b1941', 28); }); ctx.restore(); }
  if (line.big) { const k = pop((t - .5) / .3); if (k > 0) { const s = fit(line.big, 84, 860); const w = ctx.measureText(line.big).width + 80; ctx.save(); ctx.translate(W / 2, 370); ctx.rotate(-.025); ctx.scale(k, k); pill(-w / 2, -s * .85, w, s * 1.7, 26, '#d9331f'); ctx.fillStyle = '#fff'; ctx.fillText(line.big, 0, 4); ctx.restore(); } }
  const who = cast[line.who], rows = wrap(line.text, 74, 860), top = 1390 - (rows.length - 1) * 46;
  if (who.name) { const label = who.stage ? `${who.name} · ${who.stage}` : who.name; ctx.font = '42px Jua'; const w = ctx.measureText(label).width + 52; pill(W / 2 - w / 2, top - 116, w, 66, 33, line.who === 'monster' ? '#c42a4a' : '#1b1941'); ctx.fillStyle = '#fff'; ctx.fillText(label, W / 2, top - 81); }
  ctx.font = '74px Jua'; rows.forEach((r, i) => outlined(r, W / 2, top + i * 92, who.name ? '#fff' : '#ffe27a'));
  if (ep.note && line.on.includes('monster')) { ctx.font = '30px Jua'; outlined(ep.note, W / 2, 1530, '#fff', '#1b1941', 8); }
}

function endCard(t, dur) {
  const line = { who: '', act: 'wave', on: ['student', 'starter', 'family', 'midlife', 'senior'], shot: 'wide' };
  drawStage(line, 20, t, dur); gl.render(scene, cam); ctx.drawImage(gl.domElement, 0, 0);
  const k = pop(t / .35); ctx.save(); ctx.translate(W / 2, 470); ctx.scale(k, k); pill(-450, -210, 900, 420, 48, '#1b1941'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '50px Jua'; ctx.fillStyle = '#fff'; ctx.fillText('더 많은 정보는', 0, -138); ctx.font = '138px Jua'; ctx.fillStyle = '#ffd338'; ctx.fillText('내 생에 경제', 0, -18); ctx.font = '52px Jua'; ctx.fillStyle = '#fff'; ctx.fillText('링크는 프로필에서', 0, 122); ctx.restore();
  ctx.textAlign = 'center'; ctx.font = '32px Jua';
  outlined(`출처: ${ep.source.org} ${ep.source.date.replaceAll('-', '.')} 발표 (${ep.source.license})`, W / 2, 1450, '#fff', '#1b1941', 9); outlined('AI로 만든 이야기예요. 중요한 결정 전에는 원문을 확인하세요.', W / 2, 1500, '#fff', '#1b1941', 9);
}

window.draw = (t) => {
  let i = timing.findIndex(x => t < x.start + x.dur); if (i < 0) i = timing.length - 1;
  const { start, dur } = timing[i], local = t - start;
  if (i >= ep.lines.length) return endCard(local, dur);
  drawStage(ep.lines[i], i, local, dur); gl.render(scene, cam); ctx.drawImage(gl.domElement, 0, 0); captions(ep.lines[i], local, i);
};
window.frame = (t) => { window.draw(t); return out.toDataURL('image/jpeg', .92); };
window.ready = true;
