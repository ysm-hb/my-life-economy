// 미술·촬영부: 영화 같은 화면(재질, 머릿결, 눈동자, 빛 번짐, 심도, 색보정)을 맡는다.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer, ShaderPass, RenderPass, EffectPass, BloomEffect, DepthOfFieldEffect, ToneMappingEffect, ToneMappingMode, HueSaturationEffect, BrightnessContrastEffect, VignetteEffect } from 'postprocessing';
import { N8AOPostPass } from 'n8ao';

const rnd = n => { const x = Math.sin(n * 91.7 + 3.1) * 43758.5; return x - Math.floor(x); };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, color) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (color) t.colorSpace = THREE.SRGBColorSpace; return t; };

// ---- 재질: 회색 무늬를 색 위에 곱한다
const paint = {
  cloth: () => { const [c, g] = canvas(256, 256); g.fillStyle = '#e9e9e9'; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const v = 226 + ((x + y) % 2) * 14 + rnd(x * 71 + y) * 12; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x * 4, y * 4, 3.4, 3.4); } return c; },
  wood: () => { const [c, g] = canvas(512, 512); g.fillStyle = '#ddd'; g.fillRect(0, 0, 512, 512); for (let p = 0; p < 4; p++) { const v = 200 + rnd(p) * 50; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(p * 128, 0, 125, 512); for (let i = 0; i < 46; i++) { g.strokeStyle = `rgba(60,40,30,${.05 + rnd(p * 99 + i) * .16})`; g.lineWidth = 1 + rnd(i) * 2.5; const x = p * 128 + rnd(p * 7 + i) * 124; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 7, 170, x - 7, 340, x, 512); g.stroke(); } g.fillStyle = '#3a2a22'; g.fillRect(p * 128 + 125, 0, 3, 512); } return c; },
  plaster: () => { const [c, g] = canvas(512, 512); g.fillStyle = '#ececec'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 900; i++) { const d = rnd(i) > .5; g.fillStyle = d ? 'rgba(255,255,255,.10)' : 'rgba(90,70,60,.055)'; g.beginPath(); g.ellipse(rnd(i + 5) * 512, rnd(i + 9) * 512, 8 + rnd(i + 2) * 44, 5 + rnd(i + 3) * 18, rnd(i) * 3, 0, 7); g.fill(); } return c; },
  brick: () => { const [c, g] = canvas(512, 512); g.fillStyle = '#9a9088'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 16; y++) for (let x = -1; x < 8; x++) { const v = 196 + rnd(x * 13 + y * 57) * 58; g.fillStyle = `rgb(${v},${v - 6},${v - 10})`; g.fillRect(x * 64 + (y % 2) * 32 + 2, y * 32 + 2, 60, 28); } return c; },
  stone: () => { const [c, g] = canvas(512, 512); g.fillStyle = '#8f877e'; g.fillRect(0, 0, 512, 512); for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) { const v = 190 + rnd(x * 31 + y * 17) * 60; g.fillStyle = `rgb(${v},${v - 3},${v - 9})`; g.beginPath(); g.roundRect(x * 102 + 3 + (y % 2) * 9, y * 102 + 3, 94, 95, 15); g.fill(); } for (let i = 0; i < 1300; i++) { g.fillStyle = `rgba(50,40,40,${rnd(i) * .13})`; g.fillRect(rnd(i + 1) * 512, rnd(i + 2) * 512, 3, 3); } return c; },
  hair: () => { const [c, g] = canvas(256, 256); g.fillStyle = '#d2d2d2'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 240; i++) { const v = rnd(i) > .45 ? 255 : 90; g.strokeStyle = `rgba(${v},${v},${v},.12)`; g.lineWidth = 1 + rnd(i + 4) * 3; const x = rnd(i + 8) * 256; g.beginPath(); g.moveTo(x, 0); g.quadraticCurveTo(x + 9, 128, x, 256); g.stroke(); } return c; },
  grass: () => { const [c, g] = canvas(512, 512); g.fillStyle = '#b9b9a4'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 5200; i++) { const v = 120 + rnd(i) * 135; g.strokeStyle = `rgba(${v},${v},${v * .72},.5)`; const x = rnd(i + 3) * 512, y = rnd(i + 6) * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd(i + 1) * 8 - 4, y - 11); g.stroke(); } return c; },
};
const made = {}; const get = k => made[k] ??= [tex(paint[k](), true), tex(paint[k]())];
export const USE = { // 색 → 재질 (repeat는 1칸 크기의 역수)
  wood: [.32, ['#94623c', '#9a6238', '#b0713f', '#c98f5f', '#7d4f2c', '#a9744a', '#6b4630', '#c98652', '#c5b3a0', '#7d86a8']],
  brick: [.3, ['#ffc2b5', '#fff1cf', '#e5d8ff']], plaster: [.22, ['#cfe8ff', '#fdfaf2', '#dfe7f7', '#ffe3c2', '#d8f3dc', '#e4defa', '#e9dcc4', '#d6d2e6']],
  stone: [.3, ['#f1e7d5']], grass: [.22, ['#86d873', '#4fae66', '#43a45f', '#63c678']], cloth: [2.2, []], hair: [1, []],
};
const DEEP = { '#86d873': '#6f9f4b', '#4fae66': '#3f8a4d', '#43a45f': '#3b7f45', '#63c678': '#5b9f50', '#f1e7d5': '#b9a68a', '#ffc2b5': '#c98672', '#fff1cf': '#dcc090', '#cfe8ff': '#9fb6c8', '#fdfaf2': '#d9cfbc', '#e5d8ff': '#a89ac0', '#f0893b': '#b5602c', '#e0503c': '#a03a2c', '#5a50b8': '#4a4390', '#36a58f': '#2f7a6c', '#8a63d2': '#694d9d', '#ddceb4': '#8d7c65', '#dfe7f7': '#a9b3c9', '#ffe3c2': '#d3a77c', '#d8f3dc': '#9fb79c', '#e4defa': '#aaa3c6', '#c98f5f': '#94623c' };
export function texturize(mats, cast) {
  const cloth = new Set(), hair = new Set(), skin = new Set(); for (const p of Object.values(cast)) { if (p?.body) cloth.add(p.body), cloth.add(p.legs), cloth.add(p.sleeve), cloth.add(p.accent); if (p?.hair) hair.add(p.hair); if (p?.skin) skin.add(p.skin); }
  for (const [c, m] of Object.entries(mats)) {
    let kind = Object.keys(USE).find(k => USE[k][1].includes(c)); if (cloth.has(c)) kind = 'cloth'; if (hair.has(c)) kind = 'hair';
    if (DEEP[c]) m.color.set(DEEP[c]);
    if (skin.has(c)) { m.roughness = .5; m.envMapIntensity = .7; m.needsUpdate = true; continue; }
    if (kind) { const [map, bump] = get(kind), s = USE[kind][0]; m.map = map.clone(); m.map.repeat.set(s, s); m.bumpMap = bump.clone(); m.bumpMap.repeat.set(s, s); m.bumpScale = { cloth: .35, hair: .6, wood: 3, brick: 5, stone: 5, grass: 3, plaster: 1.5 }[kind]; m.roughness = { hair: .5, wood: .55, stone: .7 }[kind] ?? .85; }
    if (c === '#ffd338') { m.metalness = .85; m.roughness = .28; } if (c === '#fff') m.color.set('#ece6da');
    m.needsUpdate = true;
  }
}
// ---- 머리카락 뭉치: 끝이 뾰족한 가닥을 겹친다
const lock = (() => { const g = new THREE.ConeGeometry(.5, 1, 7, 5); g.translate(0, -.5, 0); g.rotateX(Math.PI); g.translate(0, -1, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = -p.getY(i); p.setZ(i, p.getZ(i) * .55 + Math.sin(y * 1.9) * .16); } g.computeVertexNormals(); return g; })();
export function strands(head, m, list) { for (const [x, y, z, w, len, rz = 0, rx = 0, ry = 0] of list) { const s = new THREE.Mesh(lock, m); s.scale.set(w, len, w); s.position.set(x, y, z); s.rotation.set(rx, ry, rz, 'YXZ'); s.castShadow = s.receiveShadow = true; head.add(s); } }
export function hairdo(id, head, m) {
  const L = [], fringe = (n, y, len, w, part = 0) => { for (let i = 0; i < n; i++) { const k = i / (n - 1) - .5; L.push([k * 1.5, y - Math.abs(k) * .06, .62 + rnd(i) * .06, w, len * (1 + rnd(i + 3) * .35) * (1 + Math.abs(k - part) * .5), (k - part) * .5, -.06 - rnd(i) * .06, k * .5]); } }, crown = (n, len, lift) => { for (let i = 0; i < n; i++) { const a = i / n * 6.283, r = .34 + rnd(i) * .3; if (Math.sin(a) > -.1) continue; L.push([Math.cos(a) * r, 1.6 + rnd(i + 2) * .08, Math.sin(a) * r * .8 - .1, .62, len * (.8 + rnd(i + 7) * .4), Math.cos(a) * lift, -Math.sin(a) * lift, 0]); } }, back = (n, y, len) => { for (let i = 0; i < n; i++) { const k = i / (n - 1) - .5; L.push([k * 1.5, y, -.72, .46, len * (1 + rnd(i) * .2), k * .15, .08, 0]); } };
  if (id === 'starter') { fringe(9, 1.3, .4, .36, -.18); back(7, 1.35, 1.55); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) L.push([s * .82, 1.36, .42 - i * .26, .36, 1.28 + rnd(i) * .3, s * -.03, -.04, s * .6]); crown(10, .62, .95); }
  if (id === 'student') { fringe(7, 1.3, .42, .34, .1); back(6, 1.2, .8); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) L.push([s * .8, 1.2, .4 - i * .3, .32, .62, 0, 0, s * .7]); }
  if (id === 'family') { fringe(8, 1.3, .36, .38, .3); crown(12, .75, 1.15); back(6, 1.3, .8); }
  if (id === 'midlife') { fringe(8, 1.3, .22, .38, -.35); crown(9, .6, 1.4); back(6, 1.3, .7); }
  if (id === 'senior') { fringe(8, 1.3, .24, .36, 0); back(6, 1.2, .7); crown(8, .5, 1.5); }
  strands(head, m, L);
}
export const TRAITS = {}; // 클리셰 극장 배우의 눈 색, 나이, 성별
// ---- 얼굴: 홍채·눈꺼풀·속눈썹이 있는 눈
const IRIS = { student: '#7a4a22', starter: '#8a4f1f', family: '#3f6b52', midlife: '#5a4334', senior: '#6a6f8a' }, faces = {};
export function filmFace(id, eyes, mouth, brow) {
  const key = id + eyes + mouth + brow; if (faces[key]) return faces[key];
  const [c, g] = canvas(768, 768), ink = '#2a1a1e', X = TRAITS[id] ?? {}, woman = X.woman ?? (id === 'starter' || id === 'senior'), aged = X.old ?? ['midlife', 'senior'].includes(id); g.scale(3, 3); g.lineCap = g.lineJoin = 'round';
  for (const x of [70, 186]) {
    const s = Math.sign(128 - x), y = 118; // s: 바깥쪽이 -s
    if (eyes === 'void') { const v = g.createRadialGradient(x, y, 6, x, y, 40); v.addColorStop(0, '#000'); v.addColorStop(.75, '#050308'); v.addColorStop(1, '#05030800'); g.fillStyle = v; g.beginPath(); g.ellipse(x, y, 38, 44, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y + 2, 4.5, 0, 7); g.fill(); }
    else if (eyes === 'dizzy') { g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); for (let a = 0; a < 15; a += .25) g.lineTo(x + Math.cos(a) * a * 1.7, y + Math.sin(a) * a * 1.7); g.stroke(); }
    else if (eyes === 'blink' || eyes === 'happy') { g.strokeStyle = ink; g.lineWidth = 6; g.beginPath(); eyes === 'blink' ? g.moveTo(x - 25, y + 4) : g.moveTo(x - 24, y + 9); g.quadraticCurveTo(x, eyes === 'blink' ? y + 17 : y - 21, x + (eyes === 'blink' ? 25 : 24), y + (eyes === 'blink' ? 4 : 9)); g.stroke(); if (woman && eyes === 'blink') for (const k of [0, 1, 2]) { g.lineWidth = 3; g.beginPath(); g.moveTo(x - s * (16 + k * 4), y + 9 - k * 2); g.lineTo(x - s * (22 + k * 5), y + 17 - k * 3); g.stroke(); } }
    else {
      const w = eyes === 'wide' ? 30 : 27, top = { wide: 30, flat: 9 }[eyes] ?? 23, bot = eyes === 'wide' ? 27 : 22, shape = () => { g.beginPath(); g.moveTo(x - w, y + 3); g.bezierCurveTo(x - w * .7, y - top * 1.25, x + w * .7, y - top * 1.25, x + w, y + 3); g.bezierCurveTo(x + w * .7, y + bot * 1.2, x - w * .7, y + bot * 1.2, x - w, y + 3); };
      g.save(); shape(); g.fillStyle = '#fbf7f2'; g.fill(); g.clip(); const r = eyes === 'wide' ? 16 : 21, iy = y + 1, gr = g.createLinearGradient(0, iy - r, 0, iy + r); gr.addColorStop(0, '#1b0f0c'); gr.addColorStop(.45, X.iris ?? IRIS[id]); gr.addColorStop(1, '#e0a464'); g.fillStyle = gr; g.beginPath(); g.ellipse(x, iy, r * .92, r, 0, 0, 7); g.fill(); g.lineWidth = 3; g.strokeStyle = '#1b0f0c'; g.stroke(); g.fillStyle = '#120a0a'; g.beginPath(); g.arc(x, iy, r * .46, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x + 7, iy - 9, 6, 7, .3, 0, 7); g.fill(); g.globalAlpha = .75; g.beginPath(); g.arc(x - 7, iy + 9, 3.4, 0, 7); g.fill(); g.globalAlpha = 1; const sh = g.createLinearGradient(0, y - top, 0, y + 2); sh.addColorStop(0, '#2a1a1e88'); sh.addColorStop(1, '#2a1a1e00'); g.fillStyle = sh; g.fillRect(x - w, y - 40, w * 2, 44); g.restore();
      g.strokeStyle = ink; g.lineWidth = 6.5; g.beginPath(); g.moveTo(x - w, y + 3); g.bezierCurveTo(x - w * .7, y - top * 1.25, x + w * .7, y - top * 1.25, x + w, y + 3); g.stroke(); g.lineWidth = 1.8; g.globalAlpha = .55; g.beginPath(); g.moveTo(x - w * .6, y + bot * .86); g.quadraticCurveTo(x, y + bot * 1.08, x + w * .6, y + bot * .86); g.stroke(); g.beginPath(); g.moveTo(x - w * .85, y - top * .8 - 5); g.quadraticCurveTo(x, y - top * 1.25 - 7, x + w * .85, y - top * .8 - 5); g.stroke(); g.globalAlpha = 1;
      if (woman) for (const k of [0, 1, 2]) { g.lineWidth = 3.4; g.beginPath(); g.moveTo(x - s * (w - k * 6), y + 2 - k * 7); g.lineTo(x - s * (w + 8 - k * 5), y - 5 - k * 8); g.stroke(); }
    }
    const by = { up: 64, sad: 76, mad: 80, flat: 76 }[brow] ?? 76, tilt = { mad: 10, sad: -11 }[brow] ?? -2; g.strokeStyle = id === 'senior' || X.old ? '#9a958f' : ink; g.lineWidth = X.old ? 13 : woman ? 6 : 8.5; g.beginPath(); g.moveTo(x - 25 * s, by - tilt + 4); g.quadraticCurveTo(x - 2 * s, by - 6, x + 23 * s, by + tilt); g.stroke();
    if (X.pale) { const u = g.createRadialGradient(x, y + 22, 4, x, y + 22, 36); u.addColorStop(0, '#4a5f7a66'); u.addColorStop(1, '#4a5f7a00'); g.fillStyle = u; g.globalCompositeOperation = 'destination-over'; g.fillRect(x - 40, y - 16, 80, 78); g.globalCompositeOperation = 'source-over'; } if (aged) { g.strokeStyle = '#8a4a3a66'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(x - s * 6, y + 34); g.quadraticCurveTo(x + s * 12, y + 36, x + s * 22, y + 27); g.stroke(); }
    const ck = g.createRadialGradient(x - s * 12, 162, 2, x - s * 12, 162, 27); ck.addColorStop(0, X.pale ? '#7f8fc455' : woman ? '#f0705f77' : '#e8705f44'); ck.addColorStop(1, '#f0705f00'); g.fillStyle = ck; g.fillRect(x - 50, 130, 100, 64);
  }
  g.strokeStyle = '#9a5a4899'; g.lineWidth = 3; g.beginPath(); g.moveTo(125, 158); g.quadraticCurveTo(129, 162, 133, 158); g.stroke();
  g.strokeStyle = '#6b2a2c'; g.lineWidth = 5; const lips = (w, h) => { g.beginPath(); g.moveTo(128 - w, 188); g.quadraticCurveTo(128, 180, 128 + w, 188); g.bezierCurveTo(128 + w * .9, 188 + h * 1.3, 128 - w * .9, 188 + h * 1.3, 128 - w, 188); }, open = (w, h) => { lips(w, h); g.save(); g.fillStyle = '#5b1620'; g.fill(); g.clip(); g.fillStyle = '#fff8f0'; g.fillRect(128 - w, 180, w * 2, 11); g.fillStyle = '#d9606a'; g.beginPath(); g.ellipse(128, 188 + h, w * .7, h * .38, 0, 0, 7); g.fill(); g.restore(); lips(w, h); g.lineWidth = 4; g.stroke(); };
  if (mouth === 1) open(17, 14); else if (mouth === 2) open(22, 28); else if (mouth === 3) open(33, 26); else if (mouth === 7) open(27, 12); else if (mouth === 8) open(33, 44); else if (mouth === 9) { const my = 176; g.fillStyle = '#120308'; g.beginPath(); g.moveTo(52, my - 26); g.quadraticCurveTo(128, my + 26, 204, my - 26); g.quadraticCurveTo(128, my + 74, 52, my - 26); g.fill(); g.save(); g.clip(); g.fillStyle = '#f4efe2'; for (let i = 0; i < 15; i++) { const tx = 56 + i * 10.4, k = 1 - ((tx + 5 - 128) / 78) ** 2; g.beginPath(); g.roundRect(tx, my - 26 + k * 24, 9.4, 13 + k * 7, 3); g.fill(); } g.restore(); }
  else if (mouth === 6) { g.beginPath(); g.ellipse(128, 194, 12, 15, 0, 0, 7); g.fillStyle = '#5b1620'; g.fill(); g.lineWidth = 6; g.stroke(); }
  else { g.beginPath(); if (mouth === 4) { g.moveTo(108, 199); g.quadraticCurveTo(128, 183, 148, 199); } else if (mouth === 5) { g.moveTo(112, 193); g.lineTo(144, 192); } else { g.moveTo(109, 189); g.quadraticCurveTo(128, 203, 147, 189); } g.stroke(); }
  const t = tex(c, true); t.anisotropy = 8; return faces[key] = t;
}
// 악역: 어둠 속에서 타는 눈과 톱니 입
export function filmMonster(eyes, mouth, brow) {
  const key = 'mon' + eyes + mouth + brow; if (faces[key]) return faces[key]; const [c, g] = canvas(512, 512); g.scale(2, 2); const sad = brow === 'sad';
  for (const x of [74, 182]) { const s = Math.sign(128 - x); g.save(); g.beginPath(); if (sad) { g.arc(x, 112, 26, 0, 7); } else { g.moveTo(x - 40 * s, 84); g.lineTo(x + 38 * s, 116); g.quadraticCurveTo(x, 146, x - 32 * s, 122); g.closePath(); } const e = g.createRadialGradient(x, 114, 3, x, 114, 42); e.addColorStop(0, '#fff3c0'); e.addColorStop(.35, '#ff9a2e'); e.addColorStop(1, '#e01818'); g.fillStyle = e; if (eyes === 'blink') { g.scale(1, .16); g.translate(0, 590); } g.fill(); g.clip(); g.fillStyle = '#160206'; g.beginPath(); g.ellipse(x, 114, 5, 24, 0, 0, 7); g.fill(); g.restore(); }
  const h = { 0: 11, 1: 22, 2: 34, 3: 50, 4: 10, 5: 8, 6: 40, 7: 17 }[mouth] ?? 26, w = { 1: 66, 2: 70, 6: 46 }[mouth] ?? 74; g.beginPath(); g.moveTo(128 - w, 172 - (sad ? -14 : 8)); g.quadraticCurveTo(128, sad ? 160 : 192, 128 + w, 172 - (sad ? -14 : 8)); g.quadraticCurveTo(128, 176 + h * 1.6, 128 - w, 172 - (sad ? -14 : 8)); const m = g.createLinearGradient(0, 170, 0, 176 + h); m.addColorStop(0, '#2a0206'); m.addColorStop(1, '#ff5a1f'); g.fillStyle = m; g.save(); g.fill(); g.clip(); g.fillStyle = '#fff0d8'; for (let i = -5; i < 6; i++) { const x = 128 + i * 15; g.beginPath(); g.moveTo(x - 8, 160); g.lineTo(x + 8, 160); g.lineTo(x, 190 - Math.abs(i)); g.fill(); } g.restore();
  return faces[key] = tex(c, true);
}
// ---- 하늘: 구름과 해·달이 있는 그림
const [sc, sg] = canvas(540, 960); const skyTex = tex(sc, true); skyTex.wrapS = skyTex.wrapT = THREE.ClampToEdgeWrapping;
export const SKY = {};
export function filmSky(name, t, inside) {
  const P = { ...SKY, day: ['#2f7fc4', '#a9d6ef', '#fff6e0'], evil: ['#140a26', '#4d2148', '#a8434e'], night: ['#060b1f', '#16264f', '#3d5a8f'], sunset: ['#4a4a86', '#e58a63', '#ffd694'], flashback: ['#c9a46a', '#ecd2a0', '#fff0cf'] }[name], g = sg.createLinearGradient(0, 0, 0, 700); P.forEach((c, i) => g.addColorStop(i / 2, c)); sg.globalAlpha = 1; sg.fillStyle = g; sg.fillRect(0, 0, 540, 960); if (!inside) {
    const dark = ['night', 'evil', 'dread'].includes(name);
    if (dark) { sg.fillStyle = '#fff'; for (let i = 0; i < 90; i++) { sg.globalAlpha = .25 + .6 * Math.abs(Math.sin(t * 1.5 + i)); sg.fillRect(rnd(i) * 540, rnd(i + 90) * 420, 1.8, 1.8); } sg.globalAlpha = 1; }
    if (name === 'night' || name === 'dread') { const m = sg.createRadialGradient(410, 130, 26, 410, 130, 190); m.addColorStop(0, '#dfe9ff88'); m.addColorStop(1, '#dfe9ff00'); sg.fillStyle = m; sg.fillRect(0, 0, 540, 400); sg.fillStyle = '#f7f8ff'; sg.beginPath(); sg.arc(410, 130, 32, 0, 7); sg.fill(); }
    if (name === 'sunset' || name === 'day') { const [x, y] = name === 'day' ? [450, 90] : [140, 430], m = sg.createRadialGradient(x, y, 8, x, y, 300); m.addColorStop(0, '#fffbe6'); m.addColorStop(.15, '#ffeebb99'); m.addColorStop(1, '#ffdca000'); sg.fillStyle = m; sg.fillRect(0, 0, 540, 960); }
    const lit = { day: '255,255,255', evil: '150,60,80', night: '90,115,175', sunset: '255,176,140', flashback: '255,250,235', dread: '70,110,125', chase: '130,60,60' }[name] ?? '60,70,80';
    for (let k = 0; k < 7; k++) { const cx = (rnd(k + 1) * 800 + t * (4 + k)) % 800 - 130, cy = 90 + rnd(k + 4) * 380, s = .6 + rnd(k + 8) * .9; for (let i = 0; i < 11; i++) { const x = cx + (rnd(k * 20 + i) - .5) * 210 * s, y = cy + (rnd(k * 30 + i) - .5) * 38 * s, r = (24 + rnd(k * 9 + i) * 44) * s, q = sg.createRadialGradient(x, y - r * .2, 0, x, y, r); q.addColorStop(0, `rgba(${lit},.36)`); q.addColorStop(1, `rgba(${lit},0)`); sg.fillStyle = q; sg.fillRect(x - r, y - r, r * 2, r * 2); } }
  }
  skyTex.needsUpdate = true; return skyTex;
}
// ---- 조명과 색보정
export const LIGHT = { // sun: 색, 세기, 위치 / grade: 채도, 대비, 밝기
  day: { hemi: ['#cfe4ff', '#a98c62', .75], sun: ['#ffdca6', 3.0, [6, 10, 7]], rim: ['#fff0d0', 2.2, [-6, 7, -7]], env: .32, grade: [.08, .1, .0] },
  evil: { hemi: ['#7d6fc9', '#2a1a28', .45], sun: ['#ffc4a8', 1.9, [7, 5, 6]], rim: ['#ff3f58', 4, [-6, 6, -6]], env: .22, grade: [.05, .16, -.01] },
  night: { hemi: ['#5f86e6', '#1a2444', .55], sun: ['#ffd3a0', .85, [5, 4, 8]], rim: ['#7fb4ff', 6, [-5, 9, -6]], env: .13, grade: [-.02, .15, .0] },
  sunset: { hemi: ['#ffc6a8', '#7a4a4a', .65], sun: ['#ff9a4d', 4.2, [8, 4, 5]], rim: ['#ffc27a', 5, [-6, 5, -7]], env: .25, grade: [.1, .13, .0] },
  flashback: { hemi: ['#fff0d0', '#a98a5a', .9], sun: ['#ffe0a0', 3, [5, 9, 6]], rim: ['#fff', 3, [-6, 7, -6]], env: .35, grade: [-.42, .02, .05] },
};
// 계산이 깨진 점(NaN)이 하나라도 있으면 흐림 효과가 온 화면으로 번져 한순간 검게 깜빡인다. 번지기 전에 옆 점의 색으로 메운다.
const guard = () => new ShaderPass(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { inputBuffer: { value: null } }, vertexShader: 'void main() { gl_Position = vec4(position.xy, 1., 1.); }', fragmentShader: `uniform highp sampler2D inputBuffer;
  bool bad(vec4 c) { uvec4 b = floatBitsToUint(c) & uvec4(0x7f800000u); return any(equal(b, uvec4(0x7f800000u))); }
  void main() { ivec2 p = ivec2(gl_FragCoord.xy); vec4 c = texelFetch(inputBuffer, p, 0); for (int i = 1; i < 9 && bad(c); i++) { c = texelFetch(inputBuffer, p + ivec2(i * 2, 0), 0); if (bad(c)) c = texelFetch(inputBuffer, p + ivec2(0, i * 2), 0); } gl_FragColor = bad(c) ? vec4(0., 0., 0., 1.) : c; }` }), 'inputBuffer');
export function makeFilm(gl, scene, cam, W, H) {
  scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), .04).texture;
  const comp = new EffectComposer(gl, { frameBufferType: THREE.HalfFloatType, multisampling: 0 }); comp.setSize(W, H, false); comp.addPass(new RenderPass(scene, cam)); comp.addPass(guard());
  const ao = new N8AOPostPass(scene, cam, W, H); Object.assign(ao.configuration, { aoRadius: 1.1, distanceFalloff: .8, intensity: 3.2, halfRes: true, aoSamples: 8, denoiseSamples: 4, denoiseRadius: 10, gammaCorrection: false }); ao.configuration.color.set('#1a0c16'); comp.addPass(ao);
  const dof = new DepthOfFieldEffect(cam, { focusDistance: 9, focusRange: 5, bokehScale: 4, resolutionScale: .4 }), bloom = new BloomEffect({ intensity: .75, luminanceThreshold: .86, luminanceSmoothing: .25, mipmapBlur: true, radius: .72 }), hue = new HueSaturationEffect({ saturation: 0 }), bc = new BrightnessContrastEffect({}), tone = new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC }), vig = new VignetteEffect({ darkness: .5, offset: .28 });
  comp.addPass(new EffectPass(cam, dof)); comp.addPass(new EffectPass(cam, bloom, tone, hue, bc, vig));
  return { comp, ao, dof, bloom, render(mood, focus, range, blur) { const g = LIGHT[mood].grade; hue.saturation = g[0]; bc.contrast = g[1]; bc.brightness = g[2]; dof.cocMaterial.focusDistance = focus; dof.cocMaterial.focusRange = range; dof.bokehScale = blur; comp.render(1 / 30); } };
}
