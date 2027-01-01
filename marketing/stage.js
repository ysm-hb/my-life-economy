// 제작부: 우리만의 블록 캐릭터(이마에 금색 동전 구멍이 있는 저금통 사람들)와 무대를 그린다.
// 시간 t만 주면 언제나 같은 그림이 나오므로 영상으로 이어 붙일 수 있다.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { LIGHT, filmFace, filmMonster, filmSky, hairdo, makeFilm, texturize } from './film.js';
import { cinemaText, makeCinema } from './cinema.js';
import { makeCards, makeSteps } from './cards.js';
import { makeSheet } from './sheet.js';
import { arm, flow, gait, joints, loosen, rest, shot } from './motion.js';

const W = 1080, H = 1920, INK = '#1b1941', GOLD = '#ffd338', RED = '#e0402c';
const out = document.getElementById('out'); out.width = W; out.height = H;
const ctx = out.getContext('2d');
const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
gl.setSize(W, H, false); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.setClearColor(0, 0);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, W / H, 0.1, 200);
const hemi = new THREE.HemisphereLight('#ffffff', '#c9a98c', 1.7); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff0cc', 2.7); sun.position.set(5, 13, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.normalBias = .03;
Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 13, bottom: -9 }); scene.add(sun);
const rim = new THREE.DirectionalLight('#9fd8ff', 1.1); rim.position.set(-7, 6, -6); scene.add(rim);

const mats = {}, geos = {}, outline = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
const mat = c => mats[c] ??= new THREE.MeshStandardMaterial({ color: c, roughness: .62, metalness: 0 });
function geo(w, h, d, r) { r = Math.min(r, w / 2.01, h / 2.01, d / 2.01); return geos[[w, h, d, r]] ??= tile(r > .004 ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d)); }
function tile(g) { // 무늬가 크기와 상관없이 고르게 깔리도록 실제 길이로 좌표를 매긴다
  const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const x = Math.abs(n.getX(i)), y = Math.abs(n.getY(i)), z = Math.abs(n.getZ(i)); x > y && x > z ? u.setXY(i, p.getZ(i), p.getY(i)) : y > z ? u.setXY(i, p.getX(i), p.getZ(i)) : u.setXY(i, p.getX(i), p.getY(i)); } return g;
}
function box(w, h, d, color, x = 0, y = 0, z = 0, parent, o = {}) {
  const m = new THREE.Mesh(geo(w, h, d, o.r ?? .05), typeof color === 'string' ? mat(color) : color);
  m.position.set(x, y, z); m.castShadow = o.cast ?? true; m.receiveShadow = true; parent?.add(m);
  if (o.line) { const l = new THREE.Mesh(geo(w + o.line, h + o.line, d + o.line, (o.r ?? .05) + o.line / 2), outline); m.add(l); }
  return m;
}
const L = { line: .055, r: .09 }; // 캐릭터용 외곽선

// ---- 무대: 필요한 것만 켠다
const sets = {}; const group = n => { const g = new THREE.Group(); scene.add(g); return sets[n] = g; };
function plant(x, z, p, s = 1) { box(.6 * s, .6 * s, .6 * s, '#e8794a', x, .3 * s, z, p); for (const [a, b, c, k] of [[0, 1.1, 0, .8], [-.25, 1.6, .1, .55], [.28, 1.75, -.1, .5]]) box(k * s, k * s, k * s, '#4fae66', x + a * s, b * s, z + c * s, p, { r: .15 }); }
{ // 마을
  const g = group('town'); box(90, 1, 90, '#86d873', 0, -.5, 0, g, { r: 0 }); box(90, .08, 5.6, '#f1e7d5', 0, .02, .8, g, { r: 0 });
  for (let i = -14; i < 15; i++) box(.06, .02, 5.6, '#ddceb4', i * 1.6, .07, .8, g, { r: 0, cast: false });
  const house = (x, z, w, h, wall, roof, awn) => {
    const o = new THREE.Group(); o.position.set(x, 0, z); g.add(o); box(w, h, 3, wall, 0, h / 2, 0, o, { r: .12 }); box(w + .5, .5, 3.5, roof, 0, h + .2, 0, o, { r: .16 }); box(w - .7, .5, 2.5, roof, 0, h + .62, 0, o, { r: .16 });
    box(1, 1.8, .14, '#6b4630', 0, .9, 1.5, o); box(.1, .1, .1, GOLD, .32, .9, 1.62, o);
    for (const s of [-1, 1]) for (let y = 2.8; y < h - .3; y += 1.6) { box(1.12, 1.02, .16, '#fff', s * w / 4, y, 1.5, o); box(.86, .76, .16, '#7ecbf2', s * w / 4, y, 1.55, o); box(1.2, .16, .34, roof, s * w / 4, y - .6, 1.6, o); }
    if (awn) for (let k = 0; k < 6; k++) { const a = box((w - .4) / 6, .1, 1.3, k % 2 ? '#fff' : roof, -w / 2 + .2 + (k + .5) * (w - .4) / 6, 2.15, 2, o); a.rotation.x = .32; }
  };
  house(-6.4, -6, 4.4, 4.2, '#fff1cf', '#f0893b', 1); house(-1.6, -7, 4.2, 6.2, '#ffc2b5', '#e0503c'); house(3.2, -6.3, 4.4, 4.6, '#cfe8ff', '#5a50b8', 1); house(8.3, -7, 4.6, 6.6, '#fdfaf2', '#36a58f'); house(-11.6, -8, 4.6, 5.8, '#e5d8ff', '#8a63d2');
  const tree = (x, z, s = 1) => { box(.36 * s, 1.5 * s, .36 * s, '#94623c', x, .7 * s, z, g); box(1.7 * s, 1.4 * s, 1.7 * s, '#43a45f', x, 1.9 * s, z, g, { r: .3 }); box(1.15 * s, 1 * s, 1.15 * s, '#63c678', x, 2.9 * s, z, g, { r: .25 }); };
  tree(-4, -3.4); tree(.9, -3.8, .8); tree(5.9, -3.4, 1.1); tree(-8.6, -3.2, 1.2); tree(10.4, -3);
  for (const x of [-2.9, 3.6]) { box(.14, 3.4, .14, '#3a3578', x, 1.7, -2.6, g); box(.5, .5, .5, '#fff3b8', x, 3.6, -2.6, g, { r: .12 }); }
}
function room(name, wall, floor, base) { const g = group(name); box(40, 1, 24, floor, 0, -.5, 2, g, { r: 0 }); box(40, 14, .5, wall, 0, 7, -5, g, { r: 0 }); box(40, .5, .2, base, 0, .25, -4.7, g, { r: 0 }); return g; }
function windowAt(x, y, g, w = 2.6, h = 2.6) { box(w + .3, h + .3, .2, '#fff', x, y, -4.7, g); box(w, h, .2, '#93dbff', x, y, -4.64, g, { r: .02 }); box(w * .5, h * .22, .1, '#fff', x - w * .1, y + h * .12, -4.55, g, { r: .2 }); box(.12, h, .22, '#fff', x, y, -4.6, g, { r: 0 }); }
{ // 회사
  const g = room('office', '#dfe7f7', '#c5b3a0', '#8f9cc4'); windowAt(-3.2, 4.8, g); windowAt(3.2, 4.8, g); for (let i = -9; i < 10; i++) box(.04, .02, 24, '#b5a28e', i * 1.5, .01, 2, g, { r: 0, cast: false });
  const desk = (x, z, s) => { box(2.8, .16, 1.3, '#f6efe2', x, 1.2, z, g); for (const k of [-1.2, 1.2]) box(.14, 1.2, 1.1, '#7d86a8', x + k, .6, z, g); box(1.2, .8, .1, '#2c2b4d', x, 1.85, z - .2, g); box(1.05, .64, .1, s, x, 1.86, z - .16, g, { r: .02 }); box(.2, .2, .2, '#7d86a8', x, 1.38, z - .2, g); box(.25, .3, .25, RED, x + .95, 1.42, z + .1, g); };
  desk(-3.6, -3, '#7fe0c3'); desk(0, -3.3, '#ffd77a'); desk(3.6, -3, '#a7c3ff'); plant(6, -3.6, g, 1.3); plant(-6.2, -3.6, g, 1.3); box(1.1, 1.1, .16, '#fff', 0, 6.4, -4.65, g, { r: .3 }); box(.08, .4, .06, INK, 0, 6.52, -4.52, g); box(.3, .08, .06, INK, .12, 6.4, -4.52, g);
}
{ // 집
  const g = room('home', '#ffe3c2', '#c98f5f', '#f7f0e4'); windowAt(2.9, 5, g, 2.4, 2.4); box(.5, 3.4, .2, '#ff9d7e', 1.3, 4.8, -4.45, g, { r: .1 }); box(.5, 3.4, .2, '#ff9d7e', 4.5, 4.8, -4.45, g, { r: .1 });
  box(9, .05, 6, '#fff6e6', 0, .03, 1, g, { r: .02 }); box(8, .06, 5, '#7cc7bb', 0, .04, 1, g, { r: .02 });
  box(4.4, .9, 1.5, '#4e8fd0', -1.4, .75, -3.2, g, { r: .22 }); box(4.4, 1.6, .5, '#4e8fd0', -1.4, 1.6, -3.9, g, { r: .22 }); for (const s of [-1, 1]) box(.55, 1.3, 1.5, '#3f7cba', -1.4 + s * 2.3, .95, -3.2, g, { r: .2 }); box(.9, .8, .3, GOLD, -2.7, 1.6, -3.3, g, { r: .14 });
  box(1.8, 1.4, .14, '#fff', -2.2, 5.2, -4.65, g); box(1.5, 1.1, .14, '#9fd98d', -2.2, 5.2, -4.6, g, { r: .02 }); box(.16, 3, .16, '#6b4630', 4.6, 1.5, -3.4, g); box(1.3, 1, 1.3, '#fff0b0', 4.6, 3.3, -3.4, g, { r: .2 }); plant(-6, -3.4, g, 1.4);
}
{ // 가게
  const g = room('market', '#d8f3dc', '#e9dcc4', '#5aa874'); const c = ['#e0402c', '#ffb52e', '#4b9be0', '#8a63d2', '#4fae66', '#ff8f70'];
  for (const y of [1.4, 3, 4.6]) { box(12, .16, 1.3, '#a9744a', 0, y - .4, -4, g); for (let i = 0; i < 13; i++) { const h = .55 + ((i * 7 + y * 3) % 5) * .12; box(.66, h, .7, c[(i + Math.round(y)) % 6], -5.4 + i * .9, y - .32 + h / 2, -3.9, g, { r: .1 }); } }
  for (const s of [-1, 1]) box(.2, 5.6, 1.3, '#a9744a', s * 6, 2.7, -4, g);
}
{ // 은행·관공서 창구
  const g = room('bank', '#e4defa', '#d6d2e6', '#5a50b8'); box(13, 2, 1.2, '#6a5fc9', 0, 1, -3.4, g, { r: .1 }); box(13.4, .2, 1.5, '#fff', 0, 2.05, -3.4, g); for (let i = -1; i < 2; i++) { box(2.3, .8, .16, INK, i * 4, 5.6, -4.6, g); box(1.9, .5, .16, '#ffe27a', i * 4, 5.6, -4.55, g, { r: .03 }); box(.12, 1.8, .8, '#bfe7ff', i * 4 + 2, 3, -3.4, g); } plant(-6.4, -2.6, g, 1.4); plant(6.4, -2.6, g, 1.4);
}

// ---- 공지판
const board = new THREE.Group(); scene.add(board);
for (const s of [-1, 1]) box(.26, 3, .26, '#94623c', s * 2.2, 1.5, 0, board, L); box(5.5, 3.2, .26, '#94623c', 0, 3.7, 0, board, L);
const bc = document.createElement('canvas'); bc.width = 1000; bc.height = 560; const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace; bt.anisotropy = 8;
const paper = new THREE.Mesh(new THREE.PlaneGeometry(5, 2.8), new THREE.MeshBasicMaterial({ map: bt })); paper.position.set(0, 3.7, .15); board.add(paper); let boardKey = '';
function writeBoard(rows) {
  if (boardKey === rows.join()) return; boardKey = rows.join();
  const c = bc.getContext('2d'); c.fillStyle = '#fffaf0'; c.fillRect(0, 0, 1000, 560); c.fillStyle = RED; c.fillRect(0, 0, 1000, 22); c.textAlign = 'center'; c.textBaseline = 'middle';
  rows.forEach((r, i) => { c.fillStyle = i === 1 ? RED : INK; let s = i === 1 ? 112 : 78; do c.font = `${s}px Jua`; while (c.measureText(r).width > 920 && (s -= 4)); c.fillText(r, 500, [130, 292, 452][i]); }); bt.needsUpdate = true;
}

const counter = new THREE.Group(); scene.add(counter); box(5.4, 1.62, .9, '#c98652', 0, .81, 2.6, counter, { r: .1, line: .055 }); box(5.7, .18, 1.1, '#fff1cf', 0, 1.7, 2.6, counter, { r: .06, line: .045 }); box(.8, .5, .6, '#ff6b4a', 1.5, 2.02, 2.6, counter, { r: .1, line: .045 }); // 계산대
const riser = new THREE.Group(); scene.add(riser); box(6.4, 1.05, 1.5, '#f0893b', 0, .52, -1, riser, { ...{ line: .055 }, r: .1 }); box(6.5, .16, 1.6, '#fff1cf', 0, 1.0, -1, riser, { r: .06 });
// ---- 캐릭터
const faceTex = {};
function face(kind, eyes, mouth, brow) {
  const key = kind + eyes + mouth + brow; if (faceTex[key]) return faceTex[key];
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.scale(2, 2);
  const mon = kind === 'monster', ink = mon ? '#fff' : INK; g.fillStyle = g.strokeStyle = ink; g.lineWidth = 10; g.lineCap = 'round';
  const dot = (x, y, r, f) => { g.fillStyle = f; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
  for (const x of [74, 182]) {
    const s = Math.sign(128 - x);
    if (eyes === 'blink') { g.beginPath(); g.moveTo(x - 20, 112); g.quadraticCurveTo(x, 122, x + 20, 112); g.stroke(); }
    else if (eyes === 'happy') { g.beginPath(); g.arc(x, 122, 21, Math.PI * 1.08, -.08 * Math.PI); g.stroke(); }
    else if (eyes === 'wide') { dot(x, 108, 34, '#fff'); g.lineWidth = 6; g.beginPath(); g.arc(x, 108, 34, 0, 7); g.stroke(); dot(x, 108, 12, INK); dot(x + 4, 103, 4, '#fff'); g.lineWidth = 10; }
    else if (eyes === 'flat') { dot(x, 114, 17, ink); g.fillStyle = ink; g.fillRect(x - 26, 88, 52, 12); }
    else { g.fillStyle = ink; g.beginPath(); g.ellipse(x, 110, 19, 27, 0, 0, 7); g.fill(); dot(x + 7, 100, 8, mon ? RED : '#fff'); dot(x - 6, 121, 4, mon ? RED : '#fff'); }
    g.strokeStyle = ink; const y = { up: 50, sad: 62, mad: 62, flat: 66 }[brow] ?? 64, tilt = { mad: 13, sad: -12 }[brow] ?? -2;
    g.beginPath(); g.moveTo(x - 20 * s, y - tilt); g.lineTo(x + 20 * s, y + tilt); g.stroke();
  }
  if (!mon) { dot(38, 158, 19, '#ff8f7c66'); dot(218, 158, 19, '#ff8f7c66'); }
  const m = mon ? '#3d0a18' : '#8c2333'; g.fillStyle = m; g.strokeStyle = ink; g.beginPath();
  const teeth = () => { g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(80, 140, 96, mon ? 26 : 22); if (!mon) { g.fillStyle = '#ff8f7c'; g.beginPath(); g.arc(128, 214, 20, 0, 7); g.fill(); } g.restore(); };
  if (mouth === 1) { g.ellipse(128, 178, 22, 13, 0, 0, 7); g.fill(); }
  else if (mouth === 2) { g.ellipse(128, 182, 27, 30, 0, 0, 7); g.fill(); teeth(); }
  else if (mouth === 3) { g.arc(128, 158, 40, .08, Math.PI - .08); g.closePath(); g.fill(); teeth(); }
  else if (mouth === 4) { g.arc(128, 204, 24, Math.PI + .35, -.35); g.stroke(); }
  else if (mouth === 5) { g.moveTo(108, 180); g.lineTo(148, 176); g.stroke(); }
  else { g.arc(128, 158, 25, .35, Math.PI - .35); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return faceTex[key] = t;
}
function person(id, d) {
  const g = new THREE.Group(), p = { id, g }, body = p.body = new THREE.Group(); g.add(body);
  p.legs = [-1, 1].map(s => { const l = new THREE.Group(); l.position.set(s * .27, .66, 0); box(.46, .42, .5, d.legs, 0, -.13, 0, l, L); const shin = new THREE.Group(), foot = new THREE.Group(); shin.position.y = -.3; l.add(shin); box(.43, .36, .46, d.legs, 0, -.1, 0, shin, L); foot.position.y = -.24; shin.add(foot); box(.52, .2, .7, d.shoes ?? '#fff', 0, -.02, .08, foot, L); l.shin = shin; l.foot = foot; body.add(l); return l; }); p.shins = p.legs.map(l => l.shin); p.feet = p.legs.map(l => l.foot);
  box(1.12, .98, .7, d.body, 0, 1.1, 0, body, { ...L, r: .16 });
  p.arms = [-1, 1].map(s => { const a = new THREE.Group(); a.position.set(s * .72, 1.46, 0); box(.34, .46, .42, d.sleeve ?? d.body, 0, -.13, 0, a, { ...L, r: .13 }); const f = a.fore = new THREE.Group(), w = a.hand = new THREE.Group(); f.position.y = -.28; a.add(f); box(.33, .4, .4, d.sleeve ?? d.body, 0, -.1, 0, f, { ...L, r: .13 }); w.position.y = -.27; f.add(w); box(.32, .28, .36, d.skin, 0, -.11, 0, w, { ...L, r: .12 }); box(.13, .2, .15, d.skin, s * -.16, -.08, .13, w, { ...L, r: .05 }); body.add(a); return a; }); p.fore = p.arms.map(a => a.fore); p.hands = p.arms.map(a => a.hand); loosen(p);
  const h = p.head = new THREE.Group(); h.position.y = 1.58; body.add(h); const hair = d.hair;
  box(1.52, 1.34, 1.28, d.skin, 0, .68, 0, h, { ...L, r: .24 }); for (const s of [-1, 1]) box(.16, .34, .3, d.skin, s * .8, .6, .02, h, { ...L, r: .08 });
  p.face = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({ transparent: true })); p.face.position.set(0, .6, .662); h.add(p.face);
  const cap = () => { box(1.64, .46, 1.4, hair, 0, 1.34, -.02, h, { ...L, r: .17 }); box(1.62, 1, .34, hair, 0, .92, -.58, h, { ...L, r: .14 }); };
  const slot = (y, z) => { box(.62, .15, .06, INK, 0, y, z - .01, h, { r: .03 }); box(.5, .07, .07, GOLD, 0, y, z, h, { r: .02 }); };
  if (id === 'student') { cap(); box(1.72, .4, 1.5, d.accent, 0, 1.5, 0, h, { ...L, r: .18 }); box(1.4, .12, .7, d.accent, 0, 1.33, .95, h, { ...L, r: .05, cast: false }); slot(1.56, .77); box(1.02, 1, .45, '#ffb52e', 0, 1.12, -.56, body, { ...L, r: .16 }); for (const s of [-1, 1]) box(.16, .9, .08, '#ffb52e', s * .36, 1.14, .35, body); box(.5, .3, .06, '#fff', 0, 1, .37, body); }
  if (id === 'starter') { cap(); for (const s of [-1, 1]) box(.3, 1.35, .8, hair, s * .8, .62, -.24, h, { ...L, r: .13 }); box(.62, .3, .2, hair, -.42, 1.12, .62, h, { r: .1 }); box(.5, .26, .2, hair, .5, 1.15, .62, h, { r: .1 }); slot(1.42, .7); for (const s of [-1, 1]) { const c = box(.4, .24, .08, '#fff', s * .2, 1.48, .36, body); c.rotation.z = -s * .5; box(.05, .42, .05, INK, s * .1, 1.25, .37, body).rotation.z = s * .22; } box(.36, .46, .06, '#fff', 0, .96, .39, body, { ...L, r: .05, line: .035 }); box(.2, .16, .07, d.accent, 0, 1.03, .41, body); box(.24, .04, .07, INK, 0, .86, .41, body); }
  if (id === 'family') { cap(); box(.5, .3, .5, hair, -.35, 1.66, .2, h, { ...L, r: .13 }); box(.6, .34, .5, hair, .2, 1.7, .15, h, { ...L, r: .15 }); slot(1.42, .7); box(.76, .72, .4, '#fff', 0, 1.1, .46, body, { ...L, r: .15 }); const b = p.baby = new THREE.Group(); b.position.set(0, 1.42, .66); body.add(b); box(.56, .5, .46, '#ffe0c4', 0, .02, 0, b, { ...L, r: .15 }); box(.18, .16, .18, hair, 0, .32, 0, b, { r: .06 }); for (const s of [-1, 1]) box(.06, .1, .04, INK, s * .12, .04, .235, b, { r: .02 }); box(.14, .05, .04, RED, 0, -.1, .235, b, { r: .02 }); }
  if (id === 'midlife') { cap(); for (const s of [-1, 1]) box(.12, .5, .5, '#a9a9ba', s * .8, 1, -.05, h, { r: .05 }); slot(1.42, .7); const f = d.accent; for (const s of [-1, 1]) { for (const [w, hh, x, y] of [[.56, .07, 0, .25], [.56, .07, 0, -.25], [.07, .56, -.25, 0], [.07, .56, .25, 0]]) box(w, hh, .07, f, s * .29 + x, .64 + y, .72, h, { r: .03 }); } box(.12, .07, .07, f, 0, .68, .72, h); box(.34, .5, .06, '#fff', 0, 1.34, .35, body); box(.16, .6, .07, f, 0, 1.2, .38, body, { r: .04 }); for (const s of [-1, 1]) box(.2, .8, .07, '#3b338a', s * .3, 1.18, .36, body); }
  if (id === 'senior') { cap(); box(.66, .56, .6, hair, 0, 1.78, -.15, h, { ...L, r: .24 }); for (const [x, w] of [[-.45, .6], [.1, .55], [.56, .4]]) box(w, .3, .22, hair, x, 1.16, .6, h, { r: .12 }); slot(1.44, .7); box(1.2, .26, .82, GOLD, 0, 1.5, 0, body, { ...L, r: .12 }); box(.14, .14, .08, d.accent, 0, 1.2, .37, body, { r: .06 }); box(.14, .14, .08, d.accent, 0, .95, .37, body, { r: .06 }); p.cane = new THREE.Group(); p.cane.position.set(.86, 0, .46); g.add(p.cane); box(.11, 1.3, .11, '#94623c', 0, .65, 0, p.cane, { ...L, line: .035 }); box(.12, .12, .46, '#94623c', 0, 1.3, -.1, p.cane, { ...L, line: .035 }); }
  if (FILM) { if (!CIN) hairdo(id, h, mat(hair)); p.face.material = new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, roughness: .5, envMapIntensity: .6 }); }
  if (CIN) CIN.dress(p, d, h, body);
  scene.add(g); return p;
}
function monster(d) {
  const g = new THREE.Group(), p = { id: 'monster', g }, c = d.body; p.body = p.head = new THREE.Group(); g.add(p.head);
  const M = { line: .08, r: .28 }; box(2.8, 2.75, 2.2, c, 0, 1.78, 0, p.head, M); box(2.2, .5, .3, d.dark, 0, .75, 1.02, p.head, { r: .1 });
  for (const s of [-1, 1]) { const h = box(.46, .9, .46, GOLD, s * .95, 3.4, 0, p.head, { ...M, r: .15 }); h.rotation.z = -s * .35; }
  p.face = new THREE.Mesh(new THREE.PlaneGeometry(2.45, 2.45), new THREE.MeshBasicMaterial({ transparent: true })); p.face.position.set(0, 1.95, 1.13); p.head.add(p.face);
  if (FILM) p.face.material.color.setScalar(2.4);
  p.arms = [-1, 1].map(s => { const a = new THREE.Group(); a.position.set(s * 1.65, 2, 0); box(.56, 1.1, .6, c, 0, -.45, 0, a, { ...M, r: .18 }); box(.76, .56, .8, d.dark, 0, -1.1, 0, a, { ...M, r: .18 }); g.add(a); return a; });
  p.legs = [-1, 1].map(s => { const l = new THREE.Group(); l.position.set(s * .72, .45, 0); box(.82, .55, 1.05, d.dark, 0, -.18, .1, l, { ...M, r: .16 }); g.add(l); return l; });
  scene.add(g); return p;
}
// ---- 소품: 빚을 빌리면 따라오는 작은 동물들. 첫째(원금)만 귀가 금색이고 이름표가 있다
const pets = [...Array(28)].map((_, i) => {
  const g = new THREE.Group(), c = i ? ['#ff9fb8', '#ffb3a0', '#f7a3d8'][i % 3] : '#ff8fae'; box(1, .92, .86, c, 0, .56, 0, g, { r: .26, line: .05 }); for (const s of [-1, 1]) { const e = box(.24, .5, .2, i ? c : GOLD, s * .3, 1.14, 0, g, { r: .1, line: .045 }); e.rotation.z = -s * .22; box(.3, .18, .36, '#e0708f', s * .25, .09, .1, g, { r: .07, line: .04 }); } box(.22, .22, .22, '#fff', 0, .4, -.5, g, { r: .1 });
  g.face = new THREE.Mesh(new THREE.PlaneGeometry(.86, .86), new THREE.MeshBasicMaterial({ transparent: true })); g.face.position.set(0, .56, .445); g.add(g.face); scene.add(g);
  if (!i) { const tag = g.tag = new THREE.Group(); box(.62, .3, .06, '#fff1cf', 0, 0, 0, tag, { r: .05, line: .03 }); const tc = document.createElement('canvas'); tc.width = 256; tc.height = 128; const tt = new THREE.CanvasTexture(tc); tt.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(.56, .28), new THREE.MeshBasicMaterial({ map: tt, transparent: true })); m.position.z = .036; tag.add(m); tag.write = () => { const q = tc.getContext('2d'); q.clearRect(0, 0, 256, 128); q.font = '92px Jua'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillStyle = INK; q.fillText('원금', 128, 68); tt.needsUpdate = true; }; tag.position.set(0, .16, .5); g.add(tag); }
  return g;
});
function drawPets(line, t, dur, near) { // near: 인물을 크게 잡은 화면에서는 어깨 뒤에 놓는다
  const n = line.pets ?? 0, act = line.petact, many = n > 8, s = line.shot === 'pets' && !line.on.length ? 2.5 : many ? .95 : n > 2 ? .8 : 1.05;
  pets.forEach((g, i) => {
    if (!(g.visible = i < n)) return; let x, y = 0, z;
    if (many) { const col = i % 7, row = Math.floor(i / 7); x = (col - 3) * 1.02 + (row % 2) * .2; y = row ? (row - 1) * .98 : 0; z = row ? -1.9 : near ? -1 : 2.1; if (!row && Math.abs(col - 3) < 1) x += near ? 0 : .01; }
    else if (near) { x = (i % 2 ? 1 : -1) * (1.35 + (i >> 2) * .7); y = (i >> 1) % 2 * .85; z = -.6 - (i >> 2) * .6; }
    else { x = n === 1 ? (line.on.length === 1 ? 1.25 : 0) : (i - (n - 1) / 2) * Math.min(1.5, 4.9 / n); z = 2.3; }
    const fresh = act === 'pop' && i >= n / 2, k = fresh ? pop((t - .3 - (i - n / 2) * (many ? .05 : .16)) / .3) : 1, hop = Math.abs(Math.sin(t * 4.4 + i * 1.3)) * (many ? .06 : .16);
    if (act === 'leave') { const q = ease((t - .5) / (dur * 1.1)); x += q * 1.1; z -= q * 7; g.rotation.y = Math.PI * clamp((t - .2) / .35); } else g.rotation.y = Math.sin(t * 1.3 + i) * .16;
    g.position.set(x, y + hop, z); g.rotation.z = Math.sin(t * 4.4 + i * 1.3) * .05; g.scale.setScalar(Math.max(.001, k * s)); if (g.tag) g.tag.visible = !!line.tag;
    const blink = (t + i * .37) % 2.7 < .12; g.face.material.map = face('p', blink ? 'blink' : act === 'hungry' ? 'wide' : 'open', act === 'hungry' ? 2 : act === 'pop' && Math.floor(t * 6 + i) % 3 === 0 ? 1 : 0, act === 'hungry' ? 'sad' : 'up'); g.face.material.needsUpdate = true;
  }); if (line.tag) pets[0].tag.write();
}
// ---- 소품: 상자, 국밥상, 편지
const chest = new THREE.Group(); scene.add(chest); box(2.1, 1.1, 1.4, '#9a6238', 0, .55, 0, chest, L); for (const s of [-1, 1]) box(.2, 1.16, 1.46, '#6f7690', s * .75, .56, 0, chest); box(1.7, .1, 1, '#3b2415', 0, 1.08, 0, chest);
const lid = new THREE.Group(); lid.position.set(0, 1.12, -.7); chest.add(lid); box(2.16, .42, 1.46, '#b0713f', 0, .2, .7, lid, { ...L, r: .14 }); for (const s of [-1, 1]) box(.22, .46, 1.5, '#6f7690', s * .75, .2, .7, lid, { r: .1 }); const lock = box(.4, .46, .16, GOLD, 0, .02, 1.46, lid, { ...L, line: .04 }); box(.09, .18, .05, INK, 0, -.02, .1, lock);
const gold = new THREE.Group(); chest.add(gold); for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.24, .24, .09, 20), mat(i % 2 ? GOLD : '#ffb52e')); m.position.set((i % 4 - 1.5) * .36, 1.14 + (i % 3) * .07, (Math.floor(i / 4) - 1) * .28); m.rotation.set(.3 * (i % 3 - 1), 0, .25 * (i % 2)); gold.add(m); }
const glow = new THREE.PointLight('#ffd36b', 0, 9); glow.position.set(0, 1.9, .6); chest.add(glow);
const table = new THREE.Group(); scene.add(table); box(5.4, .22, 1.8, '#b0713f', 0, 1.05, 0, table, L); for (const x of [-2.3, 2.3]) box(.24, 1, 1.3, '#7d4f2c', x, .5, 0, table, L);
const cyl = (a, b, h, c, y, p) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, 28), mat(c)); m.position.y = y; m.castShadow = m.receiveShadow = true; p.add(m); return m; };
const bowls = [...Array(5)].map(() => { const g = new THREE.Group(); const o = new THREE.Mesh(new THREE.CylinderGeometry(.56, .4, .5, 28), outline); o.position.y = .26; g.add(o); cyl(.52, .36, .44, '#2f2c3f', .26, g); cyl(.46, .46, .04, '#e8b27a', .48, g); for (let i = 0; i < 5; i++) box(.13, .06, .13, i % 2 ? '#4fae66' : '#fff', Math.cos(i * 2.4) * .24, .53, Math.sin(i * 2.4) * .24, g, { r: .03 }); table.add(g); return g; });
const spoons = [...Array(5)].map((_, i) => { const g = new THREE.Group(); box(.07, 1, .05, '#dfe4f2', 0, .5, 0, g, { r: .02, line: .03 }); box(.22, .26, .06, '#dfe4f2', 0, 1.05, 0, g, { r: .08, line: .03 }); table.add(g); return g; });
const steam = [...Array(9)].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(.16, 10, 8), new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, depthWrite: false })); table.add(m); return m; });
const letter = new THREE.Group(); scene.add(letter); const sheet = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 5.2), new THREE.MeshBasicMaterial()); letter.add(sheet); const lc = document.createElement('canvas'); lc.width = 1100; lc.height = 1300; const lt = new THREE.CanvasTexture(lc); lt.colorSpace = THREE.SRGBColorSpace; lt.anisotropy = 8; sheet.material.map = lt;
function writeLetter(rows, k) { // 글씨가 써지듯 나타난다
  const c = lc.getContext('2d'); c.fillStyle = '#f8ecd0'; c.fillRect(0, 0, 1100, 1300); c.strokeStyle = '#d9c49a'; c.lineWidth = 3; for (let y = 330; y < 1200; y += 150) { c.beginPath(); c.moveTo(90, y); c.lineTo(1010, y); c.stroke(); } c.fillStyle = '#5b3b2a'; c.textBaseline = 'alphabetic'; let left = Math.floor(rows.join('').length * k);
  rows.forEach((r, i) => { const last = i === rows.length - 1; c.font = '92px Jua'; c.textAlign = last ? 'right' : 'left'; c.fillText(r.slice(0, Math.max(0, left)), last ? 1000 : 100, 310 + i * 150 + (last ? 150 : 0)); left -= r.length; }); lt.needsUpdate = true;
}
// ---- 소품: 돈자루, 어릴 적 사진, 노란 우산, 비
const walkers = [...Array(6)].map(() => { const g = new THREE.Group(), crate = new THREE.Group(), bag = new THREE.Group(); scene.add(g); g.add(crate, bag); box(1.15, .95, .95, '#b98046', 0, .78, 0, crate, { r: .08, line: .05 }); box(1.2, .16, 1, '#e8d2a4', 0, .8, 0, crate, { r: .04 }); box(.24, .98, 1, '#e8d2a4', 0, .78, 0, crate, { r: .04 }); box(1.1, 1, .95, '#c99f62', 0, .8, 0, bag, { r: .32, line: .05 }); box(.42, .32, .4, '#c99f62', 0, 1.42, 0, bag, { r: .12, line: .04 }); box(.52, .12, .5, '#7d4f2c', 0, 1.3, 0, bag, { r: .05 }); { const m = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, .08, 24), mat(GOLD)); m.rotation.x = Math.PI / 2; m.position.set(0, .8, .5); bag.add(m); } const legs = [-.28, .28].map(x => { const l = new THREE.Group(); l.position.set(x, .36, 0); g.add(l); box(.2, .36, .2, '#7d4f2c', 0, -.18, 0, l, { r: .06 }); box(.24, .13, .36, '#5c3a20', 0, -.38, .06, l, { r: .05 }); return l; }); return { g, crate, sack: bag, legs }; });
const sack = new THREE.Group(); scene.add(sack); box(1.9, 1.7, 1.5, '#c99f62', 0, .9, 0, sack, { r: .5, line: .07 }); box(.7, .5, .6, '#c99f62', 0, 1.95, 0, sack, { r: .18, line: .06 }); box(.86, .16, .76, '#7d4f2c', 0, 1.76, 0, sack, { r: .07 }); { const m = new THREE.Mesh(new THREE.CylinderGeometry(.42, .42, .1, 28), mat(GOLD)); m.rotation.x = Math.PI / 2; m.position.set(0, .95, .78); sack.add(m); box(.3, .1, .06, INK, 0, .95, .85, sack, { r: .02 }); }
const photos = [...Array(6)].map(() => { const c = document.createElement('canvas'); c.width = 300; c.height = 360; const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 1.5), new THREE.MeshBasicMaterial({ map: x, side: THREE.DoubleSide })); m.c = c; scene.add(m); return m; });
function printPhotos() { // 이마에 동전 구멍이 있는 꼬마 수빈
  photos.forEach((m, i) => { const g = m.c.getContext('2d'), d = cast.starter; g.fillStyle = '#fff'; g.fillRect(0, 0, 300, 360); g.fillStyle = ['#bfe7ff', '#ffe3a3', '#ffd0d8', '#d3f0c8'][i % 4]; g.fillRect(18, 18, 264, 270); g.fillStyle = d.body; g.beginPath(); g.roundRect(100, 232, 100, 56, 14); g.fill(); g.fillStyle = d.hair; g.beginPath(); g.roundRect(56, 52, 188, 176, 34); g.fill(); g.fillStyle = d.skin; g.beginPath(); g.roundRect(72, 88, 156, 146, 28); g.fill(); g.fillStyle = GOLD; g.fillRect(126, 66, 48, 9); g.drawImage(face('p', ['happy', 'open', 'blink', 'wide'][i % 4], [3, 2, 0, 1][i % 4], 'up').image, 78, 88, 144, 144); m.material.map.needsUpdate = true; });
}
const umbrella = new THREE.Group(), closed = new THREE.Group(), opened = new THREE.Group(); scene.add(umbrella); umbrella.add(closed, opened); box(.1, 1.5, .1, '#94623c', 0, .3, 0, closed, { r: .03, line: .035 }); box(.3, 1.05, .3, '#ffd23a', 0, .75, 0, closed, { r: .12, line: .045 }); box(.09, 2.9, .09, '#94623c', 0, .75, 0, opened, { r: .03, line: .035 });
for (const [r, h, m] of [[1.94, .98, outline], [1.86, .88, mat('#ffd23a')]]) { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 8), m); c.position.y = 2.35; c.castShadow = m !== outline; opened.add(c); }
// 삑삑이 신발과 발목에 묶는 줄
const shoe = new THREE.Group(); scene.add(shoe); box(.44, .36, .62, '#ffcf2e', 0, .02, .2, shoe, { r: .17, line: .04 }); box(.42, .66, .44, '#ffcf2e', 0, .17, -.2, shoe, { r: .1, line: .04 }); box(.3, .06, .3, '#5a3a18', 0, .5, -.2, shoe, { r: .03 }); box(.42, .09, .94, '#fff6e0', 0, -.17, .03, shoe, { r: .04, line: .03 }); for (const x of [-.225, .225]) box(.03, .16, .16, '#fff6e0', x, .2, -.2, shoe, { r: .01, line: .02 }); const shoe2 = shoe.clone(); scene.add(shoe2); const rope = box(.055, 1, .055, '#efe0b8', 0, 0, 0, scene, { r: 0 });
const note = new THREE.Group(); scene.add(note); note.position.set(-.4, .86, .5); box(.46, .56, .06, '#fff8e6', 0, 0, 0, note, { r: .03, line: .04 }); box(.12, .12, .05, RED, 0, .06, .05, note, { r: .05 });
const drops = [...Array(130)].map(() => { const m = new THREE.Mesh(new THREE.BoxGeometry(.035, .62, .035), new THREE.MeshBasicMaterial({ color: '#cfe6ff', transparent: true, opacity: .75 })); scene.add(m); return m; });
const wet = new THREE.Mesh(new THREE.RingGeometry(1.5, 16, 48), new THREE.MeshBasicMaterial({ color: '#1f2c57', transparent: true, opacity: .62, depthWrite: false })); wet.rotation.x = -Math.PI / 2; wet.position.set(0, .14, 1.6); scene.add(wet);
const torch = new THREE.SpotLight('#fff2b8', 0, 30, .3, .5, .6); scene.add(torch, torch.target);
// 떨어지는 동전과 색종이
const coins = [...Array(26)].map((_, i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, .07, 18), i % 2 ? mat(GOLD) : mat('#ffb52e')); m.castShadow = true; scene.add(m); return m; });
const papers = [...Array(44)].map((_, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.17, .26), new THREE.MeshBasicMaterial({ color: [GOLD, RED, '#4b9be0', '#4fae66', '#fff', '#b86ad0'][i % 6], side: THREE.DoubleSide })); scene.add(m); return m; });
const rnd = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5; return x - Math.floor(x); };

let ep, cast, actors, timing, FILM = null, CIN = null, TXT = null; // CIN: 클리셰 극장의 무대
const faceOf = (p, eyes, mouth, brow) => p.id === 'monster' ? (FILM ? filmMonster : (...a) => face('monster', ...a))(eyes, mouth, brow) : FILM ? filmFace(p.id, eyes, mouth, brow) : face('p', eyes, mouth, brow);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => 1 - (1 - clamp(x)) ** 3;
const pop = x => { x = clamp(x); return x === 0 ? 0 : 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };

const lamps = [], blades = [];
function dress() { // 촬영용 무대: 풀잎, 가로등 불빛, 줄전구, 먼 언덕
  const g = sets.town, blade = new THREE.ConeGeometry(.045, .62, 3); blade.translate(0, .31, 0); const N = 5200, m = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ roughness: .8 }), N), o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < N; i++) { const front = i % 3 > 0, z = front ? 3.75 + rnd(i) ** 1.4 * 7 : -2.1 - rnd(i) * 1.6; o.position.set((rnd(i + .5) - .5) * (front ? 17 : 26), 0, z); o.rotation.set((rnd(i + 2) - .5) * .7, rnd(i + 3) * 6, (rnd(i + 4) - .5) * .7); o.scale.setScalar(.45 + rnd(i + 5) * .75); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.setHSL(.24 + rnd(i + 6) * .06, .42, .2 + rnd(i + 7) * .16)); } m.receiveShadow = true; g.add(m); blades.push(m);
  for (const [x, z, s, h] of [[-20, -34, 15, '#5c7f58'], [2, -40, 20, '#6b8c74'], [24, -36, 16, '#587a5c']]) { const hill = new THREE.Mesh(new THREE.SphereGeometry(s, 24, 14), new THREE.MeshStandardMaterial({ color: h, roughness: 1 })); hill.scale.y = .42; hill.position.set(x, -1, z); g.add(hill); }
  for (let i = 0; i < 22; i++) { const k = i / 21, b = box(.16, .2, .16, '#ffe9b0', -11 + k * 22, 5.4 - Math.sin(k * Math.PI * 3 % Math.PI) * .8, -3.2, g, { r: .07, cast: false }); lamps.push(b); }
  for (const x of [-2.9, 3.6]) { const l = new THREE.PointLight('#ffb866', 0, 11, 1.6); l.position.set(x, 3.4, -1.9); g.add(l); blades.push(l); }
}
const heart = new THREE.Vector3();
function shootFilm(line, mood, t, place) { // 영화 화면으로 찍는다: 빛을 맞추고, 말하는 사람에게 초점을 맞춘다
  const L = LIGHT[mood], dark = mood === 'night' || mood === 'evil', inside = place !== 'town'; hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2] * (inside ? 1.3 : 1); sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; sun.position.set(...L.sun[2]); rim.color.set(L.rim[0]); rim.intensity = L.rim[1]; rim.position.set(...L.rim[2]); scene.environmentIntensity = L.env;
  blades.forEach(b => { if (b.isLight) b.intensity = dark ? 13 : mood === 'sunset' ? 9 : 0; }); for (const [c, day, night] of [['#ffe9b0', .6, 3], ['#fff3b8', .15, 3], ['#7ecbf2', 0, .85]]) { const m = mats[c]; if (!m) continue; m.emissive.set(c === '#7ecbf2' ? '#ff9f45' : '#ffc872'); m.emissiveIntensity = dark ? night : mood === 'sunset' ? night * .4 : day; if (c === '#7ecbf2') m.color.set(dark ? '#5a3a20' : '#6b9db8'); }
  scene.background = filmSky(mood, t, inside); scene.fog ??= new THREE.Fog('#fff', 20, 75); scene.fog.color.set({ day: '#c9dfe8', evil: '#4a2140', night: '#1c2c55', sunset: '#e7a17a', flashback: '#f0dcb0', dread: '#16282f', hall: '#17120c', cellar: '#0a1113', chase: '#1c0a0a' }[mood]); if (CIN) { scene.fog.near = mood === 'dread' ? 12 : 14; scene.fog.far = mood === 'dread' ? 46 : 40; }
  const hero = actors[line.focus ?? (actors[line.who]?.g.visible ? line.who : line.on.find(x => actors[x]?.g.visible))]; let focus = cam.position.length(); if (hero) { hero.g.updateWorldMatrix(true, true); hero.face.getWorldPosition(heart); focus = cam.position.distanceTo(heart); }
  Object.values(actors).forEach(joints); const tight = ['ecu', 'react', 'over', 'close'].includes(line.shot); FILM.render(mood, line.depth ?? focus, line.range ?? (tight ? 3.2 : 9), line.bokeh ?? (line.shot === 'giant' ? 1 : tight ? 4.5 : 2.4));
}

async function setupCinema() {
  CIN = makeCinema({ scene, box, mat, cam, GOLD, INK }); TXT = cinemaText(ctx, W, H); Object.assign(sets, CIN.sets); FILM = makeFilm(gl, scene, cam, W, H); outline.visible = false; Object.keys(CIN.sets).forEach(k => MOODS[k] = { ...MOODS.night }); for (const k of ['dread', 'chase']) MOODS[k] = { ...MOODS.night };
  Object.values(cast).forEach(p => p.body && [p.body, p.legs, p.sleeve ?? p.body, p.accent, p.hair, p.skin].forEach(mat)); const words = JSON.stringify([ep, cast]) + 'AI로 만든 이야기와 목소리예요지하실시외버스 승차권안개골 별장편도 1명0123456789.'; await Promise.all(['800 60px "Nanum Myeongjo"', '500 60px "Noto Sans KR"', '700 60px "Noto Sans KR"'].map(f => document.fonts.load(f, words)));
  actors = {}; for (const id of Object.keys(cast)) if (cast[id].body) actors[id] = person(id, cast[id]); CIN.plate(ep.lang); texturize(mats, cast);
  if (ep.photo) { drawStage({ ...ep.photo, on: Object.keys(ep.photo.blocks), who: '', shot: 'set' }, 0, 1, 2, 0, 3); const { canvas: c, texture } = CIN.photo, g = c.getContext('2d'); g.fillStyle = '#e9dfc6'; g.fillRect(0, 0, 1000, 760); g.filter = 'sepia(.75) contrast(.92) brightness(1.25)'; const h = 620 / 920 * W; g.drawImage(gl.domElement, 0, ep.photo.top ?? 620, W, h, 40, 34, 920, 620); g.filter = 'none'; g.fillStyle = '#4b2c20'; g.font = '800 62px "Nanum Myeongjo"'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillText(ep.photo.date, 940, 706); texture.needsUpdate = true; ctx.clearRect(0, 0, W, H); }
}
window.setup = async (episode, castData, times) => {
  ep = episode; cast = castData; if (ep.villain) cast.monster.name = ep.villain; for (const [id, name] of Object.entries(ep.names ?? {})) cast[id].name = name; if (ep.villain_color) [cast.monster.body, cast.monster.dark] = ep.villain_color; timing = times;
  await document.fonts.load('60px Jua', JSON.stringify([ep, cast]) + '블록 마을에 숨은 돈 이야기 내 생에 경제 더 많은 정보는 링크는 프로필에서 매일 새 이야기가 올라와요 AI로 만든 이야기예요. 영상이에요 매일 뉴스 단어 하나씩 오늘의 · 중요한 결정 전에는 꼭 확인하세요. 출처 발표 (공공누리 제1유형) 원금 눈에는 실제로는 →0123456789');
  if (ep.channel === 'cinema') return setupCinema();
  if (ep.look === 'film') { FILM = makeFilm(gl, scene, cam, W, H); outline.visible = false; Object.values(cast).forEach(p => p?.body && [p.body, p.legs, p.sleeve ?? p.body, p.accent, p.hair, p.skin].forEach(c => c && mat(c))); await document.fonts.load('60px "Black Han Sans"', JSON.stringify([ep, cast]) + '내 생에 경제 다음 편에 계속 0123456789'); dress(); }
  actors = {}; for (const id of ['student', 'starter', 'family', 'midlife', 'senior']) actors[id] = person(id, cast[id]); actors.monster = monster(cast.monster); if (ep.lines.some(l => l.photos)) printPhotos(); if (FILM) texturize(mats, cast);
};

// 연기팀: 아무도 굳어 있지 않게 한다. 말에 힘이 들어가는 순간(beats) 몸이 먼저 웅크렸다 펴지고, 손짓은 툭 바뀐 뒤 머문다.
let NOW = null, BEFORE = null;
const HANDS = [[-.3, .28, 1.25, -.3, .28, 1.2], [-.7, .3, 1.35, -.1, .14, .5], [-.35, -.3, 1.6, -.1, .16, .35], [-.15, .16, .55, -.6, .28, 1.4], [-.2, .2, .9, -.2, .22, .95]], spring = x => x <= 0 ? 0 : 1 - Math.exp(-x * 11) * Math.cos(x * 19);
function alive(p, line, t, i, speaker, talking) {
  const { g, body, arms, head } = p, mon = p.id === 'monster', beats = (NOW?.beats ?? []).map(b => b + (NOW?.lead ?? 0)), n = beats.filter(b => b <= t).length, last = n ? t - beats[n - 1] : 9, next = n < beats.length ? beats[n] - t : 9, acts = line.act;
  if (speaker && talking) {
    const hit = Math.exp(-last * 9) * Math.cos(last * 24), wind = next < .1 ? (1 - next / .1) : 0; body.scale.y *= 1 + hit * .055 - wind * .04; body.scale.x *= 1 - hit * .03 + wind * .025; head.rotation.x += hit * -.09 + wind * .06; head.rotation.z += (n % 2 ? 1 : -1) * .05 * spring(last);
    if (['idle', 'talk'].includes(acts) && !mon) { const a = HANDS[(n + i) % HANDS.length], b = HANDS[(n + i + 4) % HANDS.length], k = spring(last), m = j => b[j] + (a[j] - b[j]) * k; arm(p, 1, m(0), m(1), m(2)); arm(p, 0, m(3), m(4), m(5)); p.duck += Math.max(0, hit) * .035; body.rotation.y += (n % 2 ? 1 : -1) * .07 * k; head.rotation.y -= (n % 2 ? 1 : -1) * .04 * k; }
  } else if (!mon) { const nod = Math.sin(clamp((t - (NOW ? NOW.lead + NOW.voice * .6 : 1)) / .3) * Math.PI); if (!speaker && !['stun', 'shock', 'run'].includes(acts)) head.rotation.x += nod * .09; head.rotation.y += Math.sin(t * .9 + i * 2) * .05; }
  if (['jump', 'point', 'shock', 'stun'].includes(acts) && speaker && t < .5) { const k = t < .09 ? -t / .09 * .1 : .1 * Math.exp(-(t - .09) * 9) * Math.cos((t - .09) * 26); g.scale.y *= 1 + k; g.scale.x *= 1 - k * .5; g.scale.z *= 1 - k * .5; }
}
// 연기: 대사마다 정한 동작(act)과 듣는 사람의 반응
function pose(p, line, t, dur, i, voiceEnd) {
  p.done = p.kneel = false; if (!p.fore) return act0(p, line, t, dur, i, voiceEnd); let from = null; const was = NOW && BEFORE?.line !== line && BEFORE;
  if (t < .5 && was && was.line.on?.includes(p.id) && !CIN) { const now = NOW; NOW = was.time; act0(p, was.line, was.time.dur - .02, was.time.dur, Math.max(0, was.line.on.indexOf(p.id)), was.time.lead + was.time.voice); from = shot(p); NOW = now; }
  flow(p, x => act0(p, line, x, dur, i, voiceEnd), t, from);
}
function act0(p, line, t, dur, i, voiceEnd) {
  const { g, body, arms, legs, head } = p, mon = p.id === 'monster', w = t * 4.6 + i * 1.7, act = line.act, speaker = line.who === p.id, me = speaker || (act === 'run' && line.who === 'narrator' && i === 0), talking = speaker && t > .1 && t < voiceEnd;
  g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.setScalar(1); if (!mon) { head.position.y = 1.58; arms.forEach(a => a.position.y = 1.46); } body.rotation.set(0, 0, 0); body.position.set(0, 0, 0); head.rotation.set(0, 0, 0); if (!mon) head.scale.setScalar(1);
  arms.forEach((a, k) => a.rotation.set(Math.sin(w + k * 3) * .08, 0, (k ? 1 : -1) * .1)); legs.forEach(l => l.rotation.set(0, 0, 0)); const br = Math.sin(w) * .014; body.scale.set(1 - br, 1 + br, 1 - br);
  if (!mon) { loosen(p); if (!['run', 'jump'].includes(act)) rest(p, t, i); }
  let eyes = (t + i * .9 + .5) % 2.9 < .11 ? 'blink' : 'open', mouth = 0, brow = 'flat';
  const both = (x, z, e = null, f = 0) => arms.forEach((a, k) => mon ? a.rotation.set(x, 0, (k ? 1 : -1) * z) : arm(p, k, x, z, e, f));
  if (mon) {
    mouth = FILM ? 0 : 3; brow = 'mad'; arms.forEach((a, k) => a.rotation.set(-.45 + Math.sin(t * 5 + k) * .25, 0, (k ? 1 : -1) * .4));
    if (act === 'drop') { const k = clamp(t / .42); g.position.y = 13 * (1 - k * k); if (k === 1) { const s = Math.exp(-(t - .42) * 6) * Math.cos((t - .42) * 20) * .3; g.scale.set(1 + s, 1 - s, 1 + s); } }
    if (act === 'loom') { g.scale.setScalar(1 + ease(t / dur) * .14); g.rotation.x = .1; } if (act === 'cry') { mouth = 4; brow = 'sad'; g.scale.setScalar(1 - ease(t / dur) * .35); }
  } else if (me) {
    if (act === 'shock') { eyes = 'wide'; brow = 'up'; const up = Math.sin(clamp((t - .07) / .33) * Math.PI); g.position.y = up * .6; p.duck = Math.max(0, 1 - Math.abs(t - .04) / .07) * .2 + Math.exp(-Math.max(0, t - .42) * 9) * (t > .4 ? .18 : 0); p.knee = [up * .9, up * .6]; both(0, 1.75 + Math.sin(t * 30) * .05, .2, .65); body.position.x = Math.sin(t * 55) * .02; }
    if (act === 'jump') { const j = Math.abs(Math.sin(t * 6)); g.position.y = j * .9; body.scale.y *= .95 + j * .07; p.duck = clamp(.3 - j) * .75; p.knee = [clamp(j - .3) * 1.5, clamp(j - .3) * 1.1]; both(0, 1.5 + j * .6, .2, .5 + Math.sin(t * 12) * .2); eyes = 'happy'; brow = 'up'; }
    if (act === 'shake') { head.rotation.y = Math.sin(t * 8) * .38 * Math.exp(-t * .7); arm(p, 1, -.75, .15, .95, Math.sin(t * 8) * .5); body.rotation.y = Math.sin(t * 8 - .5) * .07 * Math.exp(-t * .7); eyes = 'flat'; }
    if (act === 'think') { arm(p, 1, -.75, -.42, 1.3); arm(p, 0, -.5, -.5, 1.15); head.rotation.z = .1 + Math.sin(t * 1.3) * .03; body.rotation.z += .03; head.rotation.x = -.06; brow = 'up'; }
    if (act === 'shrug') { const s = Math.sin(clamp(t / .7) * Math.PI); both(-.3, .5 + s * .15, 1.3, .35); arms.forEach(a => a.position.y = 1.46 + s * .09); head.rotation.z = .14; head.position.y = 1.58 - s * .05; brow = 'sad'; }
    if (act === 'nod') { head.rotation.x = Math.sin(t * 6) * .13; arm(p, 0, -.45, .15, 1.25 + Math.sin(t * 6) * .2); body.rotation.x = .03 + Math.sin(t * 6) * .025; eyes = 'happy'; }
    if (act === 'point') { const w = clamp(t / .16), jab = Math.sin(t * 9) * .1; arm(p, 1, w < 1 ? .35 : -1.5 + jab, .2, w < 1 ? 1.6 : .08 - jab); arm(p, 0, .15, .2, .9); body.rotation.y = w < 1 ? .18 : -.16; body.rotation.x = .05; brow = 'up'; head.rotation.x = Math.sin(t * 9) * .05; }
    if (act === 'run') { gait(p, t * 14.5, { step: .85, lift: 1.5, swing: 1, bend: 1.35, lean: .17, hop: .12 }); }
    if (['idle', 'talk'].includes(act)) { arm(p, 1, -.35 + Math.sin(t * 3) * .1, .2, 1.1); head.rotation.x = Math.sin(t * 5) * .03; }
  } else if (act !== 'wave') { // 듣는 사람
    const scared = line.calm !== p.id && line.on.includes('monster') && (act !== 'drop' || t > .4);
    if (scared) { eyes = 'wide'; brow = 'sad'; mouth = act === 'drop' ? 2 : 4; body.rotation.x = -.12; body.position.x = Math.sin(t * 46) * .022; if (act === 'drop') { const up = Math.sin(clamp((t - .42) / .35) * Math.PI); g.position.y = up * .6; p.knee = [up, up * .7]; both(0, 1.7, .2, .6); } else { both(-.6, -.2, 1.25); p.knee = [.25, .25].map((v, k) => v + Math.sin(t * 40 + k * 2) * .07); p.duck = .05; } }
    else if (act === 'shake') { eyes = 'open'; brow = 'sad'; mouth = t > .5 ? 4 : 0; } else if (act === 'jump') { eyes = 'flat'; mouth = 5; } else head.rotation.y = (i ? -1 : 1) * .12;
  }
  if (!mon && line.who && !me && act !== 'wave') body.rotation.x += .035; // 듣는 쪽으로 살짝 기운다
  if (act === 'look') { g.rotation.y = Math.PI + (i ? -.3 : .3); head.rotation.x = -.12; }
  if (act === 'wave') { arm(p, 1, 0, 1.95, .1, .55 + Math.sin(t * 9 + i) * .5); arm(p, 0, -.1, .2, .5); eyes = 'happy'; mouth = 3; brow = 'up'; const b = Math.sin(t * 4.5 + i * .8); g.position.y = Math.max(0, b) * .14; p.duck = Math.max(0, -b) * .07; }
  const hush = muteStart(line, voiceEnd); if (line.mute?.who === p.id && t > hush && t < hush + 1) { mouth = [2, 1, 2, 0][Math.floor((t - hush) * 9) % 4]; eyes = act === 'warm' ? 'happy' : 'open'; brow = act === 'warm' ? 'mad' : 'sad'; }
  else if (talking && FILM && NOW?.mouth && !mon) mouth = +(NOW.mouth[Math.floor((t - NOW.lead) * 24)] ?? 0);
  else if (talking && FILM && NOW?.mouth) mouth = { 0: 0, 1: 1, 2: 3, 6: 6, 7: 7 }[NOW.mouth[Math.floor((t - NOW.lead) * 24)] ?? 0];
  else if (talking) { const m = Math.floor(t * 10 + i); mouth = [1, 2, mon || eyes === 'happy' ? 3 : 1, 2, 0][m % 5]; }
  else if (me && !mon) mouth = act === 'shock' ? 2 : ['jump', 'nod', 'run', 'point'].includes(act) ? 3 : 0;
  if (!mon && act === 'sad') { eyes = me ? 'blink' : 'open'; brow = 'sad'; if (!talking || mouth === 0) mouth = 4; head.rotation.x = .17 + Math.sin(t * 1.4) * .02; body.rotation.x = .09; both(-.08, .04, .15); }
  if (!mon && act === 'stun') { eyes = 'wide'; brow = 'up'; if (!talking) mouth = 1; both(-.15, .16, .7); body.rotation.x = -.05; } // 숨이 멎은 얼굴
  if (!mon && ['night', 'evil'].includes(line.mood) && mouth === 0 && !talking && eyes !== 'happy') mouth = 5; // 심각한 밤에는 웃지 않는다
  if (!mon && act === 'run' && !speaker && ['night', 'evil'].includes(line.mood)) { eyes = 'wide'; brow = 'sad'; mouth = 4; } // 급하게 뛰는 얼굴
  if (!mon && act === 'warm') { eyes = 'happy'; if (!talking) mouth = 0; head.rotation.z = Math.sin(t * 1.6 + i) * .06; if (mon) arms[1].rotation.set(-1.2, 0, -.35); else arm(p, 1, -.5, -.38, 1.55); }
  if (mon && line.shot === 'giant') { if (!FILM) mouth = 3; both(-.3, .5); }
  p.face.material.map = faceOf(p, eyes, mouth, brow); p.face.material.needsUpdate = true;
  if (talking && mouth === 0 && !mon && (act === 'stun' || ['night', 'evil'].includes(line.mood))) mouth = 5;
  if (line.crier === p.id) { eyes = 'blink'; brow = 'sad'; mouth = Math.sin(t * 9) > 0 ? 2 : 4; head.rotation.x = .1; body.position.x = Math.sin(t * 24) * .015; }
  p.look = [eyes, mouth, brow]; p.face.material.map = faceOf(p, eyes, mouth, brow);
  if (line.away === p.id) { g.rotation.y = i ? 1.25 : -1.25; head.rotation.x = .1; }
  if (FILM) alive(p, line, t, i, speaker, talking);
  if (p.baby) { p.baby.rotation.z = Math.sin(t * 3.7) * .14; p.baby.position.y = 1.42 + Math.abs(Math.sin(t * 3.7)) * .05; }
}
const tear = new THREE.Mesh(new THREE.SphereGeometry(.07, 14, 12), new THREE.MeshBasicMaterial({ color: '#8fdcff' })); tear.scale.set(1, 1.35, .6); tear.add(new THREE.Mesh(new THREE.SphereGeometry(.088, 14, 12), new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }))); scene.add(tear);
const drip = new THREE.Mesh(new THREE.CapsuleGeometry(.017, .34, 4, 10), new THREE.MeshPhysicalMaterial({ color: '#e6f6ff', roughness: .05, metalness: 0, transparent: true, opacity: .8, emissive: '#9fd4ff', emissiveIntensity: .3 })), drip2 = drip.clone(); drip.scale.z = drip2.scale.z = .4; scene.add(drip, drip2);
function look(px, py, pz, tx, ty, tz, shake = 0, t = 0) { cam.position.set(px + Math.sin(t * 71) * shake, py + Math.cos(t * 83) * shake, pz); cam.lookAt(tx, ty, tz); }

// 조명팀: 장면의 분위기
const MOODS = {
  day: { sky: ['#4bb8f5', '#d8f5ff'], hemi: ['#ffffff', 1.7], sun: ['#fff0cc', 2.7], rim: ['#9fd8ff', 1.1], edge: '#1b194138' },
  evil: { sky: ['#2a1a5e', '#c05a7e'], hemi: ['#dccfff', 1.25], sun: ['#ffd9dc', 1.9], rim: ['#ff5577', 2.6], edge: '#1a0530aa', stars: 1 },
  night: { sky: ['#0b1238', '#3b4d9a'], hemi: ['#a5b6ff', 1.15], sun: ['#b9c8ff', 1.25], rim: ['#7fb0ff', 2.4], edge: '#050820cc', stars: 1 },
  sunset: { sky: ['#ff8a5c', '#ffe0a0'], hemi: ['#ffd9b8', 1.25], sun: ['#ffb066', 3], rim: ['#ff7a9a', 1.8], edge: '#5a1b3a77' },
  flashback: { sky: ['#e7c88f', '#fff3d2'], hemi: ['#ffe9c4', 1.15], sun: ['#ffe2a8', 1.7], rim: ['#fff', .8], edge: '#5b3b1a99' },
};
function sky(mood, t, inside) {
  const g = ctx.createLinearGradient(0, 0, 0, H * .7); const dark = mood.stars, [a, b] = mood.sky; g.addColorStop(0, a); g.addColorStop(1, b); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); if (inside) return;
  ctx.fillStyle = dark ? '#ffffff22' : '#ffffffdd'; [[140, 210, 1], [760, 130, 1.2], [520, 420, .8]].forEach(([x, y, s], k) => { const q = (x + t * (9 + k * 4)) % (W + 400) - 200; ctx.beginPath(); ctx.roundRect(q, y, 240 * s, 62 * s, 31 * s); ctx.roundRect(q + 50 * s, y - 44 * s, 130 * s, 90 * s, 40 * s); ctx.fill(); });
  if (dark) { ctx.fillStyle = '#fff'; for (let i = 0; i < 40; i++) { ctx.globalAlpha = .3 + .5 * Math.abs(Math.sin(t * 2 + i)); ctx.fillRect(rnd(i) * W, rnd(i + 90) * 700, 5, 5); } ctx.globalAlpha = 1; }
}
function rays(t) { ctx.save(); ctx.translate(W / 2, H * .5); ctx.rotate(t * .12); for (let i = 0; i < 18; i++) { ctx.fillStyle = i % 2 ? '#ffd338' : '#ffc21a'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 1500, i * Math.PI / 9, (i + 1) * Math.PI / 9); ctx.fill(); } ctx.restore(); }

// 이 마을의 규칙을 몸에 보이게 하는 장치. size: {"midlife": [1, .8]}처럼 작아지거나 커진다. heads: {"student": ["0원", "3만"]}처럼 머리 위에 글자가 뜬다.
const CHANGE = .45;
function sizeOf(line, id, t, dur) { const s = line.size?.[id] ?? 1; if (!Array.isArray(s)) return s; const k = clamp((t / dur - CHANGE) / .16); return s[0] + (s[1] - s[0]) * (1 - (1 - k) ** 3) + Math.sin(k * Math.PI * 3) * .05 * (1 - k) * (k > 0); }
// 소리 없는 거짓말: mute {"who","text"}는 입만 움직이고 글자가 부서져 떨어진다. reveal은 수빈 눈에 안 보이던 사람이 드러나는 순간이다. (sound.py와 같은 때)
const muteStart = (line, voiceEnd) => line.who === 'narrator' ? .9 : voiceEnd + .12;
const revealAt = (line, dur, voiceEnd) => line.view ? dur * CHANGE : voiceEnd + .2;
function drawMute(line, t, voiceEnd) {
  const q = t - muteStart(line, voiceEnd); if (q < 0) return; const text = line.mute.text, y = line.shot === 'close' || line.shot === 'pair' ? 360 : 640, size = 190; center(); ctx.font = `${size}px Jua`; const full = ctx.measureText(text).width, zoom = Math.min(1, 900 / full); let x = W / 2 - full * zoom / 2;
  if (q < 1.1) { const k = pop(q / .2); ctx.save(); ctx.translate(W / 2, y - 175); ctx.scale(k, k); pill(-62, -52, 124, 104, 30, INK, '#fff'); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(-34, -13); ctx.lineTo(-18, -13); ctx.lineTo(4, -31); ctx.lineTo(4, 31); ctx.lineTo(-18, 13); ctx.lineTo(-34, 13); ctx.fill(); ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.strokeStyle = RED; ctx.beginPath(); ctx.moveTo(17, -14); ctx.lineTo(41, 14); ctx.moveTo(41, -14); ctx.lineTo(17, 14); ctx.stroke(); ctx.restore(); }
  [...text].forEach((ch, i) => { ctx.font = `${size * zoom}px Jua`; const w = ctx.measureText(ch).width, f = Math.max(0, q - .75 - i * .09), floor = 1215 - y, fall = Math.min(floor, 2300 * f * f), landed = fall >= floor; ctx.save(); ctx.translate(x + w / 2, y + fall); ctx.rotate((rnd(i + 3) - .5) * 1.7 * Math.min(1, f * 2)); const k = pop((q - i * .04) / .2); ctx.scale(k, k); ctx.globalAlpha = landed ? .92 : 1; outlined(ch, 0, 0, '#b9bccb', 24); if (ch.trim() && !/[.,!?…]/.test(ch) && q > .4) { ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-w * .12, -size * .42 * zoom); ctx.lineTo(w * .1, -size * .12 * zoom); ctx.lineTo(-w * .1, size * .1 * zoom); ctx.lineTo(w * .08, size * .4 * zoom); ctx.stroke(); } ctx.restore(); x += w; });
}
function drawView(line, idx, t, dur, voiceEnd) { // 누구의 눈으로 보는 화면인지 늘 알려 준다
  const turned = line.reveal && t >= revealAt(line, dur, voiceEnd), hers = line.view || (line.reveal && !turned);
  if (hers) { ctx.fillStyle = FILM ? '#2f5fc01c' : '#3f6fd02e'; ctx.fillRect(0, 0, W, H); const g = ctx.createRadialGradient(W / 2, H * .45, H * .24, W / 2, H * .45, H * .62); g.addColorStop(0, '#0000'); g.addColorStop(1, FILM ? '#0d1c46aa' : '#16306ee6'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
  if (turned && !line.view) { const f = 1 - clamp((t - revealAt(line, dur, voiceEnd)) / .25); if (f > 0) { ctx.globalAlpha = f; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; } }
  const label = hers ? `${cast[line.viewer ?? ep.viewer ?? 'starter'].name.slice(1)} 눈에는` : '실제로는'; center(); if (FILM) { ctx.font = '50px "Black Han Sans"'; ctx.lineWidth = 11; ctx.strokeStyle = '#000b'; ctx.strokeText(`— ${label} —`, W / 2, 170); ctx.fillStyle = hers ? '#a9c8ff' : '#ffd98a'; ctx.fillText(`— ${label} —`, W / 2, 170); return; } ctx.font = '60px Jua'; const w = ctx.measureText(label).width + 84; const up = idx ? 0 : -66; pill(W / 2 - w / 2, 96 + up, w, 104, 52, hers ? '#2f56b0' : GOLD, '#fff'); ctx.fillStyle = hers ? '#fff' : INK; ctx.fillText(label, W / 2, 150 + up);
}
function props(line, idx, t, dur, voiceEnd) {
  const s = line.sack; sack.visible = !!s; if (s) { const v = Array.isArray(s.size) ? s.size[0] + (s.size[1] - s.size[0]) * ease((t / dur - CHANGE) / .2) : s.size; sack.scale.setScalar(v); const m = actors.monster.g; if (s.at === 'monster') { sack.position.set(m.position.x - .9 * m.scale.x, m.position.y + 1.7 * m.scale.x, m.position.z - 1.5 * m.scale.x - v * .4); sack.rotation.set(-.12, 0, .16); } else { sack.position.set(line.shot === 'close' ? 1.7 : 0, 0, line.shot === 'close' ? -.9 : -1.7); sack.rotation.set(0, -.2, 0); } }
  walkers.forEach((w, k) => { // 걸어가는 물건: walk {what: box|sack, n: 몇 개, from, to: 가로 자리, z}
    const q = line.walk; w.g.visible = !!q && k < (q.n ?? 1); if (!w.g.visible) return;
    const sk = q.what === 'sack', u = Math.min(1, Math.max(0, t / dur - k * .05)), a = q.from ?? 0, b = q.to ?? a, go = a !== b, side = Math.sign(b - a) || 1, st = t * 11 + k * 1.7;
    w.crate.visible = !sk; w.sack.visible = sk; const gap = (q.n ?? 1) > 1 ? (k - ((q.n - 1) / 2)) * 1.25 : 0;
    w.g.position.set(a + (b - a) * u + gap, go ? .16 + Math.abs(Math.sin(st)) * .13 : .16, (q.z ?? 2.3) + (k % 2) * .5); w.g.rotation.set(0, go ? side * .95 : -.25, go ? Math.sin(st) * .11 : 0); w.g.scale.setScalar(q.size ?? .85);
    w.legs.forEach((l, n) => l.rotation.x = go ? Math.sin(st + n * Math.PI) * .75 : 0);
  });
  if (line.box) { chest.visible = true; gold.visible = false; glow.intensity = 0; lid.rotation.x = 0; chest.scale.setScalar(line.shot === 'monster' ? .52 : .62); chest.position.set(line.shot === 'monster' ? -.35 : 0, 0, line.shot === 'monster' ? 2.5 : 2.1); chest.rotation.y = -.15; } else chest.scale.setScalar(1);
  photos.forEach((m, i) => { m.visible = !!line.photos; const k = ease((t - .45 - i * .13) / .9); m.position.set((i % 3 - 1) * 1.12 * k, 1.1 + k * (i < 3 ? 1.3 : 2.6) + Math.sin(t * 1.6 + i) * .06, 1.4 + k * .5); m.rotation.set(0, (1 - k) * 5, (rnd(i + 2) - .5) * .4); m.scale.setScalar(Math.max(.001, k * .8)); });
  const u = line.umbrella, a = u && actors[u.who]; umbrella.visible = !!a && a.g.visible && !(u.gone && t > dur * CHANGE);
  if (umbrella.visible) { const right = u.who === line.on[0] ? 1 : -1; /* 두 사람 사이에 든다 */ opened.visible = !!u.open; closed.visible = !u.open; umbrella.position.set(a.g.position.x + right * (u.open ? .78 : .86), a.g.position.y + (u.open ? 1.75 : 1.15), a.g.position.z + .55); umbrella.rotation.set(0, 0, u.open ? 0 : -.25 * right); arm(a, right > 0 ? 1 : 0, -.35, .12, 1.15); }
  [shoe, shoe2].forEach((o, k) => { const id = [line.shoe].flat()[k], h = id && actors[id]; o.visible = !!h && h.g.visible; if (!o.visible) return; const z = h.g.scale.x, side = id === line.on[0] ? 1 : -1; arm(h, side > 0 ? 1 : 0, -.4, -.05, 1); o.position.set(h.g.position.x + side * .72 * z, h.g.position.y + 1.05 * z, h.g.position.z + .88 * z); o.rotation.set(.12, -1.15 * side, 0); const q = Math.max(0, ...(line.cue ?? []).filter(c => /squeak|puff/.test(c[0])).map(c => { const d = t - c[1] * dur; return d > 0 && d < .24 ? Math.sin(d / .24 * Math.PI) : 0; })); o.scale.set(1 + q * .15, 1 - q * .4, 1 + q * .1); });
  rope.visible = !!line.rope; if (line.rope) { const [a, b] = line.rope.map(id => actors[id].g.position), dx = b.x - a.x - .45 * Math.sign(b.x - a.x), y0 = a.y + 1.0, dy = b.y + .25 - y0, z = Math.max(a.z, b.z) + .4; rope.position.set(a.x + .45 * Math.sign(b.x - a.x) + dx / 2, y0 + dy / 2, z); rope.scale.y = Math.hypot(dx, dy); rope.rotation.z = Math.atan2(-dx, dy); }
  const dry = line.shot === 'dry'; wet.visible = dry; drops.forEach((d, i) => { d.visible = !!line.rain; if (!line.rain) return; const q = (t * (1.25 + rnd(i) * .5) + rnd(i + 40)) % 1, x = (rnd(i + 9) - .5) * 11, z = (rnd(i + 20) - .5) * 11 + 1; d.position.set(x, 8.6 - q * 8.6, z); if ((dry && Math.hypot(x, z - 1.6) < 1.75) || (u?.open && umbrella.visible && Math.hypot(x - umbrella.position.x, z - umbrella.position.z) < 1.95 && d.position.y < 4.2)) d.visible = false; });
  if (line.lurk) { const a = actors[line.lurk]; a.g.visible = true; pose(a, { act: 'idle', on: [], who: '' }, t, dur, 1, 0); a.g.position.set(line.act === 'run' ? -1.35 : 1.7, 0, -4.6); a.g.rotation.y = line.act === 'run' ? .3 : -.3; } // 멀리서 지켜보는 사람
  note.visible = !!line.note; if (note.visible) { const inShoe = [line.shoe].flat().includes(line.note) && shoe.visible, b = inShoe ? shoe : actors[line.note].body; if (note.parent !== b) b.add(note); note.scale.setScalar(Math.max(.001, pop((t - .5) / .3)) * (inShoe ? .85 : 1)); inShoe ? note.position.set(0, .66, -.2) : note.position.set(-.4, .86, .5); note.rotation.set(0, inShoe ? 1.1 : 0, .16 + Math.sin(t * 3) * .04); }
  if (line.floatspoon) { const sp = spoons[0], k = ease((t - .35) / .8); sp.visible = true; sp.position.set(1, 1.5 + k * .85 + Math.sin(t * 5) * .05, .1); sp.rotation.z = -.5 + Math.sin(t * 3) * .15; sp.scale.setScalar(1); }
}
const spot = new THREE.Vector3();
function drawHeads(line, t, dur) {
  for (const [id, value] of Object.entries(line.heads ?? {})) {
    const a = actors[id]; if (!a?.g.visible) continue;
    a.head.getWorldPosition(spot); const s = a.g.scale.y, reach = cam.position.distanceTo(spot); spot.y += (id === 'senior' ? 2.45 : 2.2) * s; spot.project(cam);
    const both = Array.isArray(value), turn = t / dur - CHANGE, text = both ? value[turn > 0 ? 1 : 0] : value, k = both && turn > 0 ? 1 + .5 * Math.exp(-turn * dur * 6) : pop((t - .1) / .25), z = clamp(10.5 / reach, .55, 1.15) * k;
    if (z <= 0) continue; ctx.save(); ctx.font = FILM ? '88px "Black Han Sans"' : '92px Jua'; const half = (ctx.measureText(text).width / 2 + 45) * z; ctx.translate(Math.min(W - half, Math.max(half, (spot.x + 1) / 2 * W)), Math.max(ep.badge ? 330 : line.view || line.reveal ? 260 : 120, (1 - spot.y) / 2 * H + Math.sin(t * 2.4) * 6)); ctx.scale(z, z); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = '92px Jua'; const w = Math.max(170, ctx.measureText(text).width + 80), zero = /^0/.test(text);
    if (FILM) { ctx.font = '88px "Black Han Sans"'; ctx.lineJoin = 'round'; ctx.lineWidth = 18; ctx.strokeStyle = '#2a1408e6'; ctx.shadowColor = zero ? '#0000' : '#ffb83d'; ctx.shadowBlur = 34; ctx.strokeText(text, 0, 5); ctx.shadowBlur = 0; ctx.fillStyle = zero ? '#cfd2de' : '#ffd766'; ctx.fillText(text, 0, 5); ctx.restore(); continue; }
    pill(-w / 2, -66, w, 132, 44, zero ? '#5a5a72' : GOLD, '#fff'); ctx.fillStyle = zero ? '#fff' : INK; ctx.fillText(text, 0, 5); ctx.restore();
  }
}
function drawCinema(line, t, dur, voiceEnd, global) {
  [...walkers.map(w => w.g), chest, table, letter, riser, board, counter, sack, umbrella, shoe, shoe2, rope, note, wet, tear, drip, drip2, ...photos, ...pets, ...drops, ...coins, ...papers].forEach(g => g.visible = false); torch.intensity = 0; Object.entries(sets).forEach(([k, g]) => g.visible = k === line.set && !line.photo);
  CIN.stage({ line, t, dur, voiceEnd, global, actors, pose }); const h = line.hand ?? .012; cam.position.x += (Math.sin(global * 1.7) + Math.sin(global * 2.9 + 1)) * h; cam.position.y += (Math.sin(global * 2.1 + 2) + Math.sin(global * 3.7)) * h * .7;
  shootFilm(line, line.mood, global, line.set === 'villa' ? 'town' : line.set); ctx.drawImage(gl.domElement, 0, 0); lightShafts(line, MOODS[line.mood], line.set !== 'villa', global);
  if (line.flash !== undefined) { const q = t / dur - line.flash; if (q >= 0 && q < .09) { ctx.globalAlpha = .75 * (1 - q / .09); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; } }
  if (line.black) { const [a, b] = line.black, f = t / dur; if (f >= a && f < b) { ctx.fillStyle = '#030405'; ctx.fillRect(0, 0, W, H); } }
}
function drawStage(line, idx, t, dur, voiceEnd, global, lift = 0) {
  if (CIN) return drawCinema(line, t, dur, voiceEnd, global);
  stairs.hide(); chest.visible = table.visible = letter.visible = riser.visible = false; torch.intensity = 0; Object.values(actors).forEach(a => a.g.visible = false); board.visible = line.shot === 'board'; if (line.board) writeBoard(line.board);
  const place = line.set ?? 'town', on = line.on, evil = on.includes('monster') && (line.act !== 'drop' || t > .12), inside = place !== 'town' && !line.sky, burst = line.shot === 'burst';
  Object.entries(sets).forEach(([k, g]) => g.visible = k === place && !burst && !line.sky);
  const mood = MOODS[line.shot === 'search' ? 'night' : line.mood ?? (evil ? 'evil' : 'day')]; [[hemi, 'hemi'], [sun, 'sun'], [rim, 'rim']].forEach(([l, k]) => { l.color.set(mood[k][0]); l.intensity = mood[k][1]; });
  if (!FILM) burst ? rays(t) : sky(mood, global, inside);
  const put = (id, x, z, ry = 0, s = 1) => { const a = actors[id], i = Math.max(0, on.indexOf(id)); a.g.visible = !(line.ghost?.includes(id) || (line.reveal === id && t < revealAt(line, dur, voiceEnd))); pose(a, line, t, dur, i, voiceEnd); a.g.position.x += x; a.g.position.z = z; a.g.rotation.y += ry; a.g.scale.multiplyScalar(s * sizeOf(line, id, t, dur)); if (a.baby) a.baby.visible = !line.nobaby; if (line.rise?.[id] !== undefined || line.sky) { const h = line.rise?.[id] ?? 0, k = ease((t / dur - .15) / .6); a.g.position.y += (Array.isArray(h) ? h[0] + (h[1] - h[0]) * k : h) + Math.sin(global * 1.7 + i) * .07; a.legs?.forEach((l, n) => { l.rotation.x = -.15 + Math.sin(global * 2.3 + n * 2.4) * .28; if (a.knee) a.knee[n] = .5 + Math.sin(global * 2.3 + n * 2.4 - .9) * .35; }); a.air = 1; } if (line.kneel === id) { const k = ease((t - .2) / .8); a.kneel = true; a.duck = 0; a.legs.forEach((l, n) => { l.rotation.x = -.12 * k; a.knee[n] = 1.62 * k; }); a.body.rotation.x += .1 * k; a.g.position.y = -.26 * k; } };
  const small = Math.min(1, ...on.map(id => sizeOf(line, id, t, dur))), low = (1 - small) * .75; // 작아진 인물이 자막에 가리지 않게 카메라를 낮춘다
  const push = ease((line.ct ?? t) / (line.cdur ?? dur)), drift = (line.ct ?? t) / (line.cdur ?? dur) - .5, side = idx % 2 ? 1 : -1;
  if (line.shot === 'chest') { chest.visible = true; chest.position.set(0, 0, .6); chest.rotation.y = -.28 + drift * .3; const open = line.open ? ease((t - .25) / .6) : 0; lid.rotation.x = -open * 1.9; gold.visible = !!line.open && !line.empty; glow.intensity = line.empty ? 0 : open * (line.mood === 'flashback' ? 7 : 12) + (line.open ? 0 : 5 + Math.sin(t * 4) * 2); on.forEach((id, i) => put(id, i ? 1.5 : -1.5, -1.5, i ? -.3 : .3, .95)); look(drift * 1.6, 3.6 - push * .5, (on.length ? 15.6 : 12.6) - push * 2.2, 0, on.length ? 2 : 1.2, 0); }
  else if (line.shot === 'pets') { const n = on.length; on.forEach((id, i) => put(id, n === 1 ? (line.pets === 1 ? -.7 : 0) : (i - (n - 1) / 2) * 2, .3, n === 1 ? .1 : (i ? -.2 : .2), 1)); n ? look(drift * 1.2 * side, 3.1, 14.2 - push * 1.5, 0, 2.05, 0) : look(drift * 1.4, line.tag ? 1.6 : 2.6, (line.tag ? 14.5 : 13) - push * 2.4, 0, line.tag ? .35 : 1.7, 2); }
  else if (line.shot === 'ecu' || line.shot === 'react') { const big = line.shot === 'ecu', me = line.focus ?? (on.includes(line.who) ? line.who : on[0]), a = (line.angle ?? side * .3) + drift * .1; put(me, 0, 0, 0); const mon = me === 'monster', y = mon ? 2.1 : 2.22 * actors[me].g.scale.y + actors[me].g.position.y, d = (big ? 3.7 : 6.1) * (mon ? 1.75 : 1) * (1 - push * .07); look(Math.sin(a) * d, y + (line.tilt ?? (big ? .1 : .25)), Math.cos(a) * d, 0, y - (big ? .22 : .5) - (mon ? (big ? .75 : .55) : FILM ? .12 : 0), 0); }
  else if (line.shot === 'over') { const me = on.includes(line.who) ? line.who : on[0], other = on.find(x => x !== me); put(me, -.55 * side, -.6, .12 * side); if (other) put(other, 1.25 * side, 3.3, Math.PI - .25 * side); look(1.05 * side + drift * .4, 2.75, 9.4 - push * .6, -.35 * side, 1.95, 0); }
  else if (line.shot === 'study') { const n = on.length, d = (n > 2 ? 11.6 : 9.8) - push * .5; on.forEach((id, i) => { const k = i - (n - 1) / 2; put(id, k * (n > 2 ? 1.42 : 1.75), id === line.who ? .5 : 0, -k * .2); }); look(drift * .5 * side, 3, d, 0, n > 2 ? 2.45 : n === 1 ? 2.15 : 2.68, 0); }
  else if (line.shot === 'sheet') { const n = on.length; on.forEach((id, i) => { const k = i - (n - 1) / 2; put(id, k * 1.9 - .25, 0, -k * .2); }); look(Math.sin(global * .5) * .35, 4.6, 12.6, 0, 5.15, 0); }
  else if (line.shot === 'steps') { const [x, y] = stairs.place(line, BEFORE?.line, t); put(on[0], x, .1, 0, .8); actors[on[0]].g.position.y += y; look(drift * 1.2, 3, 19.4 - push * .8, 0, 1.95, 0); }
  else if (line.shot === 'aerial') { on.forEach((id, i) => put(id, (i - (on.length - 1) / 2) * 1.5, 1.2, 0)); look(drift * 3 + 5, 11 - push * 1.6, 17 - push * 2, 0, 1.2, -1.5); }
  else if (line.shot === 'floor') { on.forEach((id, i) => put(id, (i - (on.length - 1) / 2) * 1.9, i ? -.4 : .8, 0)); look(-1.6 * side + drift * .8, .5, 9.6 - push * .9, .2 * side, 2.5, 0); }
  else if (line.shot === 'back') { on.forEach((id, i) => put(id, (i - (on.length - 1) / 2) * 1.5, 2.2, Math.PI)); look(drift * .8, 2.3, 11.8 + push * 1.6, 0, 2.7, -3); }
  else if (line.shot === 'dry') { look(drift * .8, 7.4 - push * .6, 14 - push * 2.4, 0, .4, 1.6); }
  else if (line.shot === 'letter') { letter.visible = true; letter.position.set(0, 3.1, 1.5); letter.rotation.set(-.06, drift * .14, -.04 + drift * .03); writeLetter(line.letter, clamp((t - .2) / (dur * .72))); look(0, 3.1, 14.4 - push * 1.2, 0, 2.45, 0); }
  else if (line.shot === 'giant') { put('monster', 0, -17, 0, 4.6); actors.monster.g.position.y = -15 + ease(t / (dur * .7)) * 14.5; on.filter(x => x !== 'monster').forEach((id, i, a) => { put(id, (i - (a.length - 1) / 2) * 1.6, 2.4, Math.PI, .72); }); look(drift * .8, 1.1, 14.6 - push * .8, 0, 4.4, -4, t < dur * .7 ? .05 : 0, t); }
  else if (line.shot === 'table') { const n = line.bowls ?? 1, feast = !!line.spoons; table.visible = true; table.position.set(0, 0, 2.6); bowls.forEach((b, i) => { b.visible = i < n; const k = n > 1 ? pop((t - .15 - i * .16) / .25) : 1; b.scale.setScalar(Math.max(.001, k * (n > 1 ? .8 : feast ? 1.05 : 1.45))); b.position.set((i - (n - 1) / 2) * .98 + (line.slide ? -1 + 1.9 * ease((t - .9) / 1.3) : 0), 1.16, 0); }); spoons.forEach((s, i) => { s.visible = feast; const a = pop((t - .3 - i * .22) / .25); s.position.set((i - 2) * .17, 1.55 + (1 - a) * 1.6, .05); s.rotation.z = -(i - 2) * .3; s.scale.setScalar(Math.max(.001, clamp(a) * .72)); }); steam.forEach((s, i) => { const q = (t * .5 + i / 9) % 1; s.position.set((i % 3 - 1) * .35 * (n > 1 ? 4 : 1) + Math.sin(q * 5 + i) * .12 + (line.slide ? bowls[0].position.x : 0), 1.9 + q * 1.5, 0); s.material.opacity = (FILM ? .035 : .32) * (1 - q); s.scale.setScalar((FILM ? 1.1 : .7) + q); });
    const many = on.length > 3; on.forEach((id, i) => { const k = i - (on.length - 1) / 2, back = many && i % 2; put(id, k * (many ? (back ? 1.3 : 1.12) : on.length === 3 ? 1.5 : 1.95), back ? -.9 : .7, -k * .1); if (back) actors[id].g.position.y += 1.25; else if (many) actors[id].g.position.y += .35; }); look(drift * 1.1 * side, many ? 5.2 : 3.3, (many ? 20 : 14.6) - push * 1.6, 0, many ? 2.5 : 2.2, 0); }
  else if (line.shot === 'search') { on.forEach((id, i) => { put(id, (i ? 1.15 : -1.15) + Math.sin(t * 1.4 + i) * .35, i ? .2 : 1.2, Math.sin(t * 1.4 + i * 2) * .7, .95); arm(actors[id], 1, -.9, .05, .6); }); torch.intensity = (FILM ? .22 : 1) * 48; torch.position.set(Math.sin(t * 1.4) * .4, 3.2, 6.5); torch.target.position.set(Math.sin(t * 1.9) * 2.6, 2 + Math.cos(t * 1.3) * .6, -2); look(drift * 1.6 * side, 2.6, 13.2 - push * 1.3, 0, 2.1, 0); }
  else if (line.shot === 'wide') { const n = on.length; on.forEach((id, i) => { const k = i - (n - 1) / 2, back = i % 2; put(id, k * (n > 3 ? (back ? 1.3 : 1.12) : 1.9), n > 3 && back ? -1 : 1.7, -k * .06); if (n > 3 && back) actors[id].g.position.y += 1.05; }); if (n > 3) riser.visible = true; look(drift * 1 * side, 3.7, 20.4 - push * 1.6, 0, 2.6, 0); }
  else if (line.shot === 'monster') { const hero = on.find(x => x !== 'monster'); put('monster', .85, -1.3, -.14, 1.2); if (hero) put(hero, -1.35, 2.1, line.act === 'drop' ? .2 : .5, .8); const hit = line.act === 'drop' && t > .42 ? Math.exp(-(t - .42) * 5) * .4 : 0; look(-.7 + drift * .6, 1.75, 13.2 - push * 1.1, .12, 2.45, 0, hit, t); }
  else if (line.shot === 'board') { board.position.set(0, 0, -1.6); on.slice(0, 2).forEach((id, i) => put(id, i ? 1.2 : -1.2, 2.3, 0, .74)); look(drift * .9 * side, 2.6, 16.4 - push * 1.4, 0, 2.7, 0); }
  else if (line.shot === 'pair') { on.slice(0, 2).forEach((id, i) => put(id, i ? 1.02 : -1.02, id === line.who ? 1 : .3, i ? -.28 : .28)); look(drift * .7 * side, 2.1 - low, 11.4 - push * .8, 0, 2 - low * 1.5, 0); }
  else { const me = on.includes(line.who) ? line.who : on[0], run = line.act === 'run'; put(me, run ? -2.8 + 3.4 * ease(t / dur * 1.2) : 0, 1.2, run ? .75 * (1 - ease(t / dur)) : side * .12); on.filter(x => x !== me).forEach(id => id === 'monster' ? put(id, 2, -3.4, -.3) : put(id, 1.8 * side, -1.2, -.45 * side)); const q = line.counter ? 1 : .4 + .6 * sizeOf(line, me, t, dur); look(drift * .7 * side, (1.95 + lift + (line.counter ? 1.7 : 0)) * q, (9.4 - push * 1.1 + lift) * q + 1.2 * (1 - q), 0, (2.02 + lift * .55) * q * q - (FILM && me === 'monster' && !line.poster ? .75 : 0), 0); }
  const rain = line.fx === 'coins' || (line.act === 'jump'), conf = line.fx === 'confetti' || line.act === 'wave';
  coins.forEach((c, i) => { c.visible = rain; const q = (t * (.55 + rnd(i) * .4) + rnd(i + 40)) % 1; c.position.set((rnd(i + 9) - .5) * 7, 8 - q * 9, (rnd(i + 20) - .5) * 5 - .5); c.rotation.set(t * 5 + i, i, t * 4); });
  papers.forEach((c, i) => { c.visible = conf; const q = (t * (.2 + rnd(i) * .2) + rnd(i + 70)) % 1; c.position.set((rnd(i + 5) - .5) * 9 + Math.sin(t * 2 + i) * .4, 9 - q * 10, (rnd(i + 33) - .5) * 5); c.rotation.set(t * 4 + i, t * 3 + i, i); });
  const weeper = line.crier ?? line.who; tear.visible = !!(line.tear || line.crier) && t > .5; if (tear.visible) { const h = actors[weeper].head; if (tear.parent !== h) h.add(tear); const q = clamp((t - .5) / Math.max(1, dur - .8)); tear.position.set(.3, .5 - q * q * .3, .7); if (FILM) { tear.visible = false; [drip, drip2].forEach((d, k) => { if (d.parent !== h) h.add(d); const e = clamp(q * 1.6 - k * .35); d.visible = e > 0; d.scale.y = .25 + e * .85; d.position.set(k ? -.3 : .3, .47 - e * .16, .668); }); } } else drip.visible = drip2.visible = false;
  counter.visible = !!line.counter;
  drawPets(line, t, dur, line.shot !== 'pets');
  props(line, idx, t, dur, voiceEnd);
  // 촬영감독: 기본 움직임 위에 얹는 카메라 연출
  if (line.cam === 'low') { cam.position.y = Math.max(.7, cam.position.y - 1.4); cam.lookAt(0, 2.5, 0); }
  if (line.cam === 'pull') { cam.position.z += push * 3.4; }
  if (line.cam === 'crane') { cam.position.y += 4.5 * (1 - push); cam.lookAt(0, 2.2, 0); }
  if (line.cam === 'creep') { cam.position.z -= 2.2 * (t / dur) ** 1.5; cam.position.y += .25; cam.lookAt(0, 2.25, 0); }
  if (line.zoom || cam.zoom !== 1) { cam.zoom = line.zoom ?? 1; cam.updateProjectionMatrix(); }
  if (FILM) { const h = line.hand ?? (line.mood === 'evil' ? .022 : .009), q = global; cam.position.x += (Math.sin(q * 1.7) + Math.sin(q * 2.9 + 1)) * h; cam.position.y += (Math.sin(q * 2.1 + 2) + Math.sin(q * 3.7)) * h * .7; shootFilm(line, line.shot === 'search' ? 'night' : line.mood ?? (evil ? 'evil' : 'day'), global, place); } else gl.render(scene, cam);
  const z = FILM ? 1 : 1 + (line.fade || line.mood === 'flashback' ? 0 : .1) * Math.exp(-t * 13); ctx.save(); if (line.mood === 'flashback' && !FILM) ctx.filter = 'sepia(.62) saturate(.85) brightness(.97)'; ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.drawImage(gl.domElement, -W / 2, -H / 2); ctx.restore(); // 컷이 바뀔 때 살짝 당긴다
  if (FILM) lightShafts(line, mood, inside, global); else {
  const v = ctx.createRadialGradient(W / 2, H * .46, H * .33, W / 2, H * .5, H * .68); v.addColorStop(0, '#0000'); v.addColorStop(1, mood.edge); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H); }
  if (line.mood === 'flashback') { ctx.fillStyle = '#fff'; for (let i = 0; i < 26; i++) { const n = i + Math.floor(t * 12) * 31; ctx.globalAlpha = .25; ctx.fillRect(rnd(n) * W, rnd(n + 5) * H, 3, 3 + rnd(n + 9) * 22); } ctx.globalAlpha = 1; }
  if (line.mood === 'sunset' || line.shot === 'chest') { for (let i = 0; i < 22; i++) { ctx.globalAlpha = .25 + .3 * Math.sin(t * 2 + i * 1.7); ctx.fillStyle = '#ffe9a8'; ctx.beginPath(); ctx.arc((rnd(i + 3) * W + Math.sin(t + i) * 30), (rnd(i + 60) * H - t * 40 * (1 + rnd(i)) + H * 2) % H, 4 + rnd(i + 8) * 6, 0, 7); ctx.fill(); } ctx.globalAlpha = 1; }
  if (line.fade && t < .4) { ctx.globalAlpha = 1 - t / .4; ctx.fillStyle = line.fade === 'white' ? '#fff' : '#05060f'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
  if (line.view || line.reveal) drawView(line, idx, t, dur, voiceEnd);
  if (line.heads) drawHeads(line, t, dur);
  if (line.card) cards.draw(line, BEFORE?.line, t);
  if (line.shot === 'steps') stairs.labels(line, BEFORE?.line, ep.steps, ep.steps_note, t);
  if (line.mute) drawMute(line, t, voiceEnd);
  if (line.act === 'drop' && t > .4 && t < .5) { ctx.fillStyle = '#ffffff99'; ctx.fillRect(0, 0, W, H); }
}

// ---- 경제뉴스 공부: 신문 쪽지와 금리 계단
const cards = makeCards(ctx, W), stairs = makeSteps({ THREE, scene, box, cam, ctx, W, H });
const SHEET = makeSheet(ctx, W);
const SHEETS = (t, done) => { const l = ep.lines[0], all = timing.at(-1).start + timing.at(-1).dur, punch = timing[1].start, i = t < punch ? 0 : 1, now = i ? ep.end : l, time = timing[i] ?? timing[0]; drawStage({ ...l, ...now, on: l.on, set: l.set, mood: l.mood, shot: 'sheet' }, 0, done ? .8 : t - time.start, time.dur, time.lead + time.voice, t); SHEET(ep.sheet, t, punch + .1, done); };
const BADGE = t => ep.badge && cards.badge(ep.badge, (t - 2.5) / .3);

// ---- 빛줄기와 떠다니는 먼지
function lightShafts(line, mood, inside, t) {
  const name = Object.keys(MOODS).find(k => MOODS[k] === mood), k = { day: .16, sunset: .26, flashback: .22, night: .07, evil: .05 }[name] ?? .035; ctx.save(); ctx.globalCompositeOperation = 'screen'; const col = { night: '150,190,255', evil: '255,90,110', dread: '150,200,215', cellar: '150,190,200' }[name] ?? '255,224,160';
  for (let i = 0; i < 4; i++) { const x = W * (.55 + i * .17) + Math.sin(t * .4 + i) * 24, w = 70 + rnd(i) * 130, g = ctx.createLinearGradient(x, 0, x - 520, H * .75); g.addColorStop(0, `rgba(${col},${k * (.6 + .4 * Math.sin(t * .7 + i * 2))})`); g.addColorStop(1, `rgba(${col},0)`); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, -20); ctx.lineTo(x + w, -20); ctx.lineTo(x + w - 760, H * .8); ctx.lineTo(x - 940, H * .8); ctx.fill(); }
  for (let i = 0; i < 34; i++) { const x = (rnd(i + 3) * W + Math.sin(t * .5 + i) * 46 + t * 12) % W, y = (rnd(i + 60) * H - t * 22 * (.4 + rnd(i)) + H * 3) % H, r = 2 + rnd(i + 8) * 5; ctx.globalAlpha = .22 + .3 * Math.sin(t * 1.4 + i * 1.7); ctx.fillStyle = `rgb(${col})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } ctx.restore();
}
// ---- 편집실: 한 대사 안에서도 컷을 나눈다. 대본에 cuts가 없으면 편집기가 고른다.
const NOCUT = ['reveal', 'mute', 'photos', 'slide', 'spoons', 'letter', 'silent'];
const plans = {}; function cutPlan(line, idx, dur) {
  if (plans[idx]) return plans[idx]; if (CIN) return plans[idx] = line.cuts ?? [{ at: 0 }]; if (line.cuts) return plans[idx] = line.cuts; const n = Math.max(1, Math.round(dur / (line.quiet ? 2 : 1.35))), who = line.on.includes(line.who) ? line.who : null, others = line.on.filter(x => x !== line.who); if (n === 1) return plans[idx] = [{ at: 0 }];
  if (line.shot === 'letter' || line.card || line.shot === 'steps') return plans[idx] = [{ at: 0 }]; // 읽는 동안에는 컷을 나누지 않는다
  if (NOCUT.some(k => line[k]) || Object.values({ ...line.heads, ...line.size }).some(Array.isArray) || ['chest', 'table', 'search', 'dry', 'pets'].includes(line.shot)) return plans[idx] = [{ at: 0 }, { at: .55, zoom: 1.22 }];
  const pool = [], lens = [...Array(n)].map((_, i) => i === n - 1 ? 1.7 : [1.15, .65, .9, .6][(i + idx) % 4]), sum = lens.reduce((a, b) => a + b); let acc = 0; const ats = lens.map(l => { const a = acc / sum; acc += l; return +a.toFixed(3); }); if (who) pool.push({ shot: 'ecu' }); if (others.length) pool.push({ shot: 'react', focus: others[0] }); if (who && others.length) pool.push({ shot: 'over' }); if (who) pool.push({ shot: 'react', focus: who, angle: idx % 2 ? .55 : -.55 }); if (!pool.length) pool.push({ zoom: 1.3 });
  return plans[idx] = [...Array(n)].map((_, i) => ({ at: ats[i], ...(i ? pool[(i - 1 + idx) % pool.length] : {}) }));
}
// ---- 자막
function fit(text, size, max) { do ctx.font = `${size}px Jua`; while (ctx.measureText(text).width > max && (size -= 2) > 20); return size; }
function split(text, max) { const rows = ['']; for (const w of text.split(' ')) { const n = rows.at(-1) ? rows.at(-1) + ' ' + w : w; if (ctx.measureText(n).width > max && rows.at(-1)) rows.push(w); else rows[rows.length - 1] = n; } return rows; }
function wrap(text, size, max) { ctx.font = `${size}px Jua`; let rows = split(text, max); const n = rows.length; if (n > 1) for (let m = max - 20; m > 200; m -= 20) { const next = split(text, m); if (next.length > n) break; rows = next; } return rows; }
function outlined(text, x, y, fill, lw = 20) { ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.strokeText(text, x, y); ctx.fillStyle = fill; ctx.fillText(text, x, y); }
function pill(x, y, w, h, r, fill, edge) { ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); if (edge) { ctx.lineWidth = 9; ctx.strokeStyle = edge; ctx.stroke(); } }
const center = () => { ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; };

function captions(line, t, idx, time) {
  center();
  if (idx === 0) title(ep.lines[0].shot === 'chest' ? 330 : 300, 1 + .06 * Math.exp(-t * 6));
  if (line.big) { const k = pop((t - .35) / .28); if (k > 0) { const s = fit(line.big, 92, 850), w = ctx.measureText(line.big).width + 90; ctx.save(); ctx.translate(W / 2, 350); ctx.rotate(-.03 + Math.sin(t * 3) * .006); ctx.scale(k, k); pill(-w / 2 + 8, -s * .82 + 12, w, s * 1.68, 30, INK); pill(-w / 2, -s * .82, w, s * 1.68, 30, RED, '#fff'); ctx.fillStyle = '#fff'; ctx.fillText(line.big, 0, 5); ctx.restore(); } }
  if (line.silent) return;
  const who = cast[line.who], rows = wrap(line.text, 80, 850), top = 1450 - (rows.length - 1) * 100;
  if (who.name) { const label = who.stage ? `${who.name} · ${who.stage}` : who.name; ctx.font = '42px Jua'; const w = ctx.measureText(label).width + 56; pill(W / 2 - w / 2, top - 126, w, 70, 35, line.who === 'monster' ? RED : who.tag ?? who.body, '#fff'); ctx.fillStyle = '#fff'; ctx.fillText(label, W / 2, top - 89); }
  // 말하는 만큼 단어가 차례로 노랗게 켜진다
  const total = line.text.replaceAll(' ', '').length, said = clamp((t - time.lead + .06) / Math.max(.3, time.voice)) * total; let count = 0;
  ctx.font = '80px Jua'; rows.forEach((r, i) => { ctx.textAlign = 'left'; const y = top + i * 100; let x = W / 2 - ctx.measureText(r).width / 2; for (const word of r.split(' ')) { const live = said >= count && said < count + word.length && said < total, past = said >= count; count += word.length; const ww = ctx.measureText(word).width; ctx.save(); ctx.translate(x + ww / 2, y); if (live) ctx.scale(1.08, 1.08); ctx.textAlign = 'center'; outlined(word, 0, 0, past ? '#ffe04a' : '#fff'); ctx.restore(); x += ww + ctx.measureText(' ').width; } }); center();
  if (line.small) { ctx.font = '32px Jua'; outlined(line.small, W / 2, 1536, '#fff', 9); }
}
// 영화 자막: 한 번에 한 마디씩, 말하는 사람의 색으로
const TINT = { narrator: '#ffffff', student: '#ffc46b', starter: '#9ff0cf', family: '#ffd76e', midlife: '#c9c2ff', senior: '#f3b8e6', monster: '#ff8d84' };
const chunks = {}; function phrases(text) { if (chunks[text]) return chunks[text]; const out = ['']; for (const w of text.split(' ')) { const n = out.at(-1) ? out.at(-1) + ' ' + w : w; if (out.at(-1) && (n.replaceAll(' ', '').length > 9 || /[.,!?…]$/.test(out.at(-1)))) out.push(w); else out[out.length - 1] = n; } return chunks[text] = out; }
function filmCaptions(line, t, idx, time) {
  center(); const F = '"Black Han Sans"', write = (text, x, y, size, fill) => { do ctx.font = `${size}px ${F}`; while (ctx.measureText(text).width > 960 && (size -= 2)); ctx.lineJoin = 'round'; ctx.lineWidth = size * .2; ctx.strokeStyle = '#000000cc'; ctx.shadowColor = '#000a'; ctx.shadowBlur = 22; ctx.strokeText(text, x, y); ctx.shadowBlur = 0; ctx.fillStyle = fill; ctx.fillText(text, x, y); };
  if (idx === 0 && t < 2.4) { const a = clamp((2.4 - t) / .4); ctx.globalAlpha = a; ctx.fillStyle = '#fff'; write(ep.title, W / 2, 300, 104, '#ffe3a0'); ctx.globalAlpha = 1; } if (line.silent) return;
  const list = phrases(line.text), all = line.text.replaceAll(' ', '').length, said = clamp((t - time.lead + .08) / Math.max(.3, time.voice)) * all; let count = 0, k = 0, from = 0; for (; k < list.length - 1; k++) { const n = list[k].replaceAll(' ', '').length; if (said < count + n) break; count += n; } from = time.lead - .08 + count / all * time.voice; const a = pop((t - Math.max(0, from)) / .14), z = k ? .9 + .1 * a : a; if (z <= 0) return;
  const first = line.who !== 'narrator' && ep.lines.findIndex(l => l.who === line.who) === idx; ctx.save(); ctx.translate(W / 2, 1405); if (first) write(cast[line.who].name, 0, -104, 46, '#ffffffcc'); ctx.scale(z, z); write(list[k].replace(/[.,]$/, ''), 0, 0, 98, TINT[line.who] ?? '#fff'); ctx.restore();
}
function title(y, k = 1) { center(); const rows = wrap(ep.title, 128, 940); ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k); ctx.rotate(-.02); rows.forEach((r, i) => { ctx.font = '128px Jua'; ctx.lineJoin = 'round'; ctx.lineWidth = 46; ctx.strokeStyle = '#fff'; ctx.strokeText(r, 0, i * 142); }); rows.forEach((r, i) => outlined(r, 0, i * 142, GOLD, 30)); ctx.restore(); }

function endCard(t, dur, global) {
  drawStage({ who: '', act: 'wave', on: ['student', 'midlife', 'starter', 'family', 'senior'], shot: 'wide' }, 20, t, dur, 0, global);
  const k = pop(t / .32); ctx.save(); ctx.translate(W / 2, 440); ctx.scale(k, k); pill(-442, -198, 900, 430, 56, INK); pill(-450, -210, 900, 430, 56, '#fff', INK); center();
  ctx.font = '52px Jua'; ctx.fillStyle = INK; ctx.fillText('더 많은 정보는', 0, -138); ctx.font = '146px Jua'; ctx.fillStyle = RED; ctx.fillText('내 생에 경제', 0, -16); const b = 1 + Math.max(0, Math.sin(t * 7)) * .05; ctx.scale(b, b); const call = cast.siteOpen ? '링크는 프로필에서' : ep.format === 'study' ? '매일 뉴스 단어 공부' : '매일 새 이야기가 올라와요'; ctx.font = '52px Jua'; const cw = ctx.measureText(call).width + 90; pill(-cw / 2, 88, cw, 92, 46, GOLD); ctx.fillStyle = INK; ctx.fillText(call, 0, 136); ctx.restore();
  if (FILM && t < .75) { ctx.globalAlpha = clamp((.75 - t) / .5); ctx.fillStyle = '#05060f'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; } // 여운이 가신 뒤에 안내가 떠오른다
  center(); ctx.font = '32px Jua'; outlined(ep.source ? `출처: ${ep.source.org} ${ep.source.date.replaceAll('-', '.')} 발표 (${ep.source.license})` : ep.disclaimer, W / 2, 1470, '#fff', 9); outlined(ep.format === 'study' ? 'AI로 만든 영상이에요. 중요한 결정 전에는 꼭 확인하세요.' : 'AI로 만든 이야기예요. 중요한 결정 전에는 꼭 확인하세요.', W / 2, 1520, '#fff', 9);
}
window.draw = t => {
  let i = timing.findIndex(x => t < x.start + x.dur); if (i < 0) i = timing.length - 1; const time = timing[i], local = t - time.start; NOW = time; BEFORE = i && ep.lines[i - 1] ? { line: ep.lines[i - 1], time: timing[i - 1] } : null;
  if (ep.format === 'sheet') return SHEETS(t);
  if (i >= ep.lines.length) return CIN ? TXT.end(ep, local) : endCard(local, time.dur, t);
  let line = ep.lines[i], n = 0; if (FILM) { const plan = cutPlan(line, i, time.dur); while (n + 1 < plan.length && local >= plan[n + 1].at * time.dur) n++; const { at, ...cut } = plan[n]; line = { ...line, ...cut, ct: local - at * time.dur, cdur: ((plan[n + 1]?.at ?? 1) - at) * time.dur }; }
  drawStage(line, i + n, local, time.dur, time.lead + time.voice, t); if (CIN) return TXT.captions(ep.lines[i], local, time, time.dur, ep.lang); FILM ? filmCaptions(ep.lines[i], local, i, time) : captions(ep.lines[i], local, i, time);
  BADGE(t);
  if (FILM && i === ep.lines.length - 1) { // 마지막 장면은 천천히 어두워지고, 이어지는 이야기면 다음 편을 알린다
    const left = time.dur - local, show = ep.next ? 1.3 : .1, k = clamp((show + .5 - left) / .5); ctx.globalAlpha = k; ctx.fillStyle = '#05060f'; ctx.fillRect(0, 0, W, H);
    if (ep.next) { center(); ctx.globalAlpha = clamp((show - left) / .35); ctx.font = '92px "Black Han Sans"'; ctx.fillStyle = '#ffe3a0'; ctx.fillText(ep.next, W / 2, H * .45); } ctx.globalAlpha = 1;
  }
};
window.cutList = () => ep.lines.flatMap((line, i) => { const time = timing[i], plan = FILM ? cutPlan(line, i, time.dur) : [{ at: 0 }]; return plan.map((c, n) => ({ line: i, who: line.who, text: n ? '' : line.text, shot: c.shot ?? line.shot, set: line.set, mood: line.mood, start: time.start + c.at * time.dur, dur: ((plan[n + 1]?.at ?? 1) - c.at) * time.dur })); });
window.cover = () => { // 유튜브 썸네일과 인스타 표지. 인스타 프로필에서는 가운데 정사각형만 보인다.
  const hero = ep.cover?.who ?? 'starter'; drawStage({ who: hero, act: ep.cover?.act ?? 'shock', on: [hero], shot: 'burst', pets: ep.cover?.pets }, 1, .5, 3, 9, 0, 1.55); title(400); center(); ctx.font = '64px Jua'; const w = ctx.measureText('내 생에 경제').width + 80; pill(W / 2 - w / 2, 1330, w, 104, 52, INK, '#fff'); ctx.fillStyle = GOLD; ctx.fillText('내 생에 경제', W / 2, 1384); return out.toDataURL('image/jpeg', .93);
};
// 배급팀: 표지 후보. 주인공의 놀란 얼굴, 악역의 눈, 우는 얼굴을 뽑아 고르게 한다
window.covers = () => {
  if (ep.format === 'sheet') return ['shock', 'point', 'think'].map(act => { ctx.clearRect(0, 0, W, H); const l = ep.lines[0]; NOW = timing[0]; drawStage({ ...l, act, shot: 'sheet' }, 0, .6, 3, 9, .6); SHEET(ep.sheet, 99, 0, true); return out.toDataURL('image/jpeg', .93); });
  if (CIN) return ep.covers.map(c => { ctx.clearRect(0, 0, W, H); drawStage({ ...c, on: Object.keys(c.blocks), shot: 'set' }, 0, 1, 2, c.voice ?? 0, 40); TXT.captions({ head: ep.poster, silent: true }, 1, { lead: 0, voice: 1 }, 9, ep.lang); return out.toDataURL('image/jpeg', .93); });
  const hero = ep.cover?.who ?? 'starter', looks = ep.format === 'study' ? [{ who: 'midlife', act: 'point', on: ['midlife'], shot: 'close', set: 'bank', mood: 'day' }, { who: 'starter', act: 'stun', on: ['starter'], shot: 'close', set: 'bank', mood: 'day' }] : [{ who: 'monster', act: 'loom', on: ['monster'], shot: 'close', set: 'town', mood: 'evil', poster: true }, { who: hero, act: 'sad', on: [hero], shot: 'close', set: 'town', mood: 'night', tear: true }];
  return [window.cover(), ...looks.map(line => { ctx.clearRect(0, 0, W, H); drawStage(line, 1, .6, 3, 0, 40); title(330); return out.toDataURL('image/jpeg', .93); })];
};
window.art = kind => { // 채널 프로필 사진(원으로 잘림)과 배너(휴대전화에서는 가운데 1546x423만 보임)
  const banner = kind === 'banner', w = banner ? 2560 : 1024, h = banner ? 1440 : 1024; out.width = w; out.height = h; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); sun.shadow.camera.left = -18; sun.shadow.camera.updateProjectionMatrix();
  drawStage({ who: '', act: 'warm', on: ['starter'], shot: 'burst' }, 0, 1, 3, 9, 0); Object.values(actors).forEach(a => a.g.visible = false);
  const line = { who: '', act: 'warm', on: banner ? ['student', 'midlife', 'starter', 'family', 'senior'] : ['student', 'senior'] };
  const stand = (id, x, y, z, ry, i) => { const a = actors[id]; pose(a, line, 1, 3, i, 0); a.g.visible = true; a.g.position.set(x, y, z); a.g.rotation.y = ry; joints(a); };
  hemi.color.set('#fff1e0'); hemi.intensity = 1.6; sun.color.set('#ffd9a0'); sun.intensity = 2.6; rim.color.set('#ff9a7a'); rim.intensity = 1.6; ctx.clearRect(0, 0, w, h);
  if (banner) {
    sets.town.visible = riser.visible = true; line.on.forEach((id, i) => { const k = i - 2, back = i % 2; stand(id, k * (back ? 1.3 : 1.12), back ? 1.05 : 0, back ? -1 : 1.2, -k * .06, i); });
    look(-3.5, 3.3, 21.5, -3.5, 2.35, 0); const g = ctx.createLinearGradient(0, 0, 0, h * .75); g.addColorStop(0, '#ff9a6b'); g.addColorStop(1, '#ffe7b3'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); gl.render(scene, cam); ctx.drawImage(gl.domElement, 0, 0);
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; const words = (text, y, size, fill) => { ctx.font = `${size}px Jua`; ctx.lineWidth = size * .24; ctx.strokeStyle = INK; ctx.strokeText(text, 540, y); ctx.fillStyle = fill; ctx.fillText(text, 540, y); };
    words('내 생에 경제', 680, 144, GOLD); words('블록 마을에 숨은 돈 이야기', 812, 58, '#fff');
  } else {
    stand('senior', .98, .12, 0, -.16, 1); stand('student', -.86, -.22, .25, .16, 0); actors.senior.head.rotation.z = .1; actors.student.head.rotation.z = -.1;
    look(.06, 2.5, 7, .06, 2.32, 0); ctx.fillStyle = '#ffc93a'; ctx.fillRect(0, 0, w, h); ctx.fillStyle = '#ffd960'; ctx.beginPath(); ctx.arc(w / 2, h / 2, w * .42, 0, 7); ctx.fill(); gl.render(scene, cam); ctx.drawImage(gl.domElement, 0, 0);
  }
  return out.toDataURL(banner ? 'image/jpeg' : 'image/png', .93);
};
window.frame = t => { window.draw(t); return out.toDataURL('image/jpeg', .93); };
window.ready = true;
