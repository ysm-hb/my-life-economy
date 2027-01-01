// 연기팀: 관절(팔꿈치, 무릎, 손목, 발목)과 걸음. 모든 값은 시간으로만 정해져 어느 컴퓨터가 그려도 같다.
const LEG = .66, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); }, settle = x => x <= 0 ? 0 : 1 - Math.exp(-x * 12) * Math.cos(x * 15);
// 관절 값: elbow(굽힘), fork(팔꿈치가 옆으로 꺾임), knee(굽힘), duck(웅크린 깊이). null이면 팔 각도에 맞춰 저절로 정한다
export const loosen = p => { p.elbow = [null, null]; p.fork = [0, 0]; p.knee = [0, 0]; p.duck = 0; p.air = 0; };
export const arm = (p, k, x, z, elbow = null, fork = 0) => { p.arms[k].rotation.set(x, 0, (k ? 1 : -1) * z); if (p.elbow) { p.elbow[k] = elbow; p.fork[k] = fork; } };
export const arms = (p, x, z, elbow = null, fork = 0) => { arm(p, 0, x, z, elbow, fork); arm(p, 1, x, z, elbow, fork); };
// 걸음: 땅을 딛는 발은 곧고 앞으로 나가는 발은 무릎이 접힌다. 몸은 딛는 다리 높이를 따라 오르내린다
export function gait(p, phase, { step = .55, lift = .9, swing = .45, bend = .4, lean = .05, hop = 0, force = 1, hands = true } = {}) {
  const a = phase, S = step * force; let low = 1;
  p.legs.forEach((l, k) => { const q = a + k * Math.PI, x = -Math.sin(q) * S; l.rotation.x = x; p.knee[k] = (.08 + Math.max(0, Math.cos(q)) ** 1.3 * lift) * force; if (Math.cos(q) <= 0) low = Math.cos(x); });
  p.body.position.y -= LEG * (1 - low); p.g.position.y += Math.abs(Math.cos(a)) ** 1.5 * hop * force; p.air = hop * force;
  p.body.rotation.y += Math.sin(a) * .2 * swing * force; p.head.rotation.y -= Math.sin(a) * .14 * swing * force; p.body.rotation.z += Math.cos(a) * .035 * force; p.body.rotation.x += lean * force; p.head.rotation.x -= lean * .5 * force + Math.cos(a * 2) * .02;
  if (hands) p.arms.forEach((r, k) => { const s = Math.sin(a + k * Math.PI); r.rotation.set(s * swing * force, 0, (k ? 1 : -1) * .12); p.elbow[k] = bend + Math.max(0, -s) * bend * .5; });
}
// 간 거리에 맞춰 발을 옮긴다(발이 미끄러지지 않게). far(t)는 t초까지 간 거리
export function stride(p, far, t, style = {}) {
  const len = LEG * 4 * Math.sin(style.step ?? .55) * (style.reach ?? 1), v = (far(t) - far(Math.max(0, t - .06))) / .06, force = smooth(v / .45); gait(p, far(t) / len * Math.PI * 2 + .6, { ...style, force: Math.max(.001, force) }); return force;
}
// 가만히 서 있을 때: 무게를 한 발씩 옮기고 숨을 쉰다
export function rest(p, t, i) { const s = Math.sin(t * 1.15 + i * 2.1), b = Math.sin(t * 2.3 + i); p.body.position.x += s * .035; p.body.rotation.z += s * .022; p.head.rotation.z -= s * .03; p.head.rotation.x += Math.sin(t * .8 + i * 1.3) * .025; p.knee[s > 0 ? 0 : 1] = Math.abs(s) * .22; p.arms.forEach((a, k) => { a.rotation.z += (k ? 1 : -1) * b * .02; }); }

const spots = p => [...p.arms, ...p.legs, p.head, p.body].map(o => o.rotation);
const read = p => [...spots(p).flatMap(r => [r.x, r.y, r.z]), ...p.fork, ...p.knee, ...p.elbow.map((e, k) => e ?? auto(p, k)), p.duck, p.air, p.body.position.y, p.g.position.y];
const auto = (p, k) => { const r = p.arms[k].rotation, up = clamp(Math.abs(r.z) / 1.4), fwd = clamp(-r.x / 1.5); return .2 + .45 * fwd * (1 - up); };
function write(p, v) { let n = 0; spots(p).forEach(r => { r.set(v[n], v[n + 1], v[n + 2]); n += 3; }); p.fork = [v[n], v[n + 1]]; p.knee = [v[n + 2], v[n + 3]]; p.elbow = [v[n + 4], v[n + 5]]; p.duck = v[n + 6]; p.air = v[n + 7]; p.body.position.y = v[n + 8]; p.g.position.y = v[n + 9]; }
export const shot = read, blend = (p, from, k) => { const now = read(p); write(p, now.map((b, j) => mix(from[j], b, k))); };
// 몸은 뚝 바뀌지 않는다: 바로 앞 몇 순간을 섞고, 손과 팔뚝은 팔보다 한 박자 늦게 따라온다
export function flow(p, pose, t, before) {
  const back = [.11, .075, .038].map(d => { if (t - d < 0) return null; pose(t - d); return read(p); }); pose(t); const now = read(p), seen = [[back[0], .12], [back[1], .2], [back[2], .3], [now, .38]].filter(x => x[0]), sum = seen.reduce((a, x) => a + x[1], 0);
  const v = now.map((_, j) => seen.reduce((a, [s, w]) => a + s[j] * w, 0) / sum); write(p, before && t < .5 ? v.map((b, j) => mix(before[j], b, settle(t))) : v);
  p.drag = [0, 1].map(k => back[0] ? clamp(back[0][k * 3] - now[k * 3], -.6, .6) : 0);
}
// 마지막 손질: 팔꿈치, 무릎을 실제 뼈에 옮기고 발바닥을 땅에 붙인다
export function joints(p) {
  if (!p.fore || p.done) return; p.done = true;
  p.fore.forEach((f, k) => { const a = p.arms[k], self = p.elbow[k] === null, e = p.stiff ? 0 : self ? auto(p, k) : p.elbow[k], d = (p.drag?.[k] ?? 0) * (p.stiff ? 0 : 1); if (self && !p.stiff) a.rotation.x += e * .45; f.rotation.set(-e + d * .5, 0, (k ? 1 : -1) * p.fork[k]); p.hands[k].rotation.set(d * .7 - e * .12, 0, 0); });
  if (p.duck) { const th = Math.acos(clamp(1 - p.duck / LEG, .2, 1)); p.body.position.y -= p.duck; p.legs.forEach((l, k) => { l.rotation.x -= th; p.knee[k] += th * 2; }); }
  p.legs.forEach((l, k) => { if (!p.kneel) { l.rotation.x -= p.body.rotation.x; l.rotation.z -= p.body.rotation.z + p.body.position.x / LEG * .9; } p.shins[k].rotation.x = p.knee[k]; p.feet[k].rotation.x = p.kneel ? .9 : clamp(-(l.rotation.x + p.knee[k] + p.body.rotation.x) * (p.air ? .55 : .9), -.6, .7); });
}
