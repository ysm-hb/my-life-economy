// 도표팀: 경제뉴스 공부 영상의 신문 쪽지와 금리 계단. 한 번 나온 쪽지는 사라지지 않고, 말하는 만큼만 한 줄씩 늘어난다.
const PAPER = '#fffaf0', INK = '#1b1941', RED = '#d8341f', MARK = '#ffe04a', GREY = '#8a8598', HEAD = '"Black Han Sans"', BODY = 'Jua';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => 1 - (1 - clamp(x)) ** 3;
const pop = x => { x = clamp(x); return x === 0 ? 0 : 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
export const shown = card => card.n ?? card.rows?.length ?? 1;
const same = (a, b) => !!a && !!b && a.kind === b.kind && (a.word ?? a.head) === (b.word ?? b.head);
export const FIRST = .2, GAP = .45; // 새 줄이 나오는 때. 효과음(foley.py)도 이 값을 쓴다

export function makeCards(ctx, W) {
  const fit = (text, font, size, max) => { do ctx.font = `${size}px ${font}`; while (ctx.measureText(text).width > max && (size -= 2) > 24); return size; };
  const write = (text, x, y, font, size, fill, max = 800, align = 'center') => { ctx.textAlign = align; ctx.textBaseline = 'middle'; size = fit(text, font, size, max); ctx.fillStyle = fill; ctx.fillText(text, x, y); return size; };
  const round = (x, y, w, h, r, fill) => { ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); };
  // 형광펜: 왼쪽에서 오른쪽으로 그어진다
  const marker = (x, y, w, h, k) => { ctx.save(); ctx.globalAlpha = .85; ctx.fillStyle = MARK; ctx.beginPath(); ctx.moveTo(x, y + 6); ctx.lineTo(x + w * k, y); ctx.lineTo(x + w * k + 8, y + h - 5); ctx.lineTo(x - 6, y + h); ctx.fill(); ctx.restore(); };
  const sheet = (h, tag) => { ctx.save(); ctx.shadowColor = '#0008'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16; round(-460, 0, 920, h, 26, PAPER); ctx.restore(); ctx.fillStyle = INK; ctx.fillRect(-420, 84, 840, 4); ctx.fillRect(-420, 93, 840, 1.5); write(tag, -420, 50, BODY, 42, RED, 560, 'left'); write('내 생에 경제', 420, 50, BODY, 34, GREY, 300, 'right'); };
  const KINDS = {
    term(c, at) { const h = 318 + c.rows.reduce((a, _, i) => a + ease(at(i) / .3), 0) * 88; sheet(h, c.tag ?? '오늘의 단어'); const size = fit(c.word, HEAD, 150, 800), w = ctx.measureText(c.word).width; marker(-w / 2 - 14, 206, w + 28, 66, ease((at(-1) - .15) / .45)); write(c.word, 0, 196, HEAD, size, INK); c.rows.forEach((r, i) => { const k = ease(at(i) / .3); ctx.globalAlpha = k; write(r, 0, 348 + i * 84 + (1 - k) * 18, BODY, 66, INK, 840); ctx.globalAlpha = 1; }); },
    flow(c, at) { const h = 130 + c.rows.length * 158; sheet(h, c.head); c.rows.forEach((r, i) => { const k = pop(at(i) / .3), y = 180 + i * 158; if (k <= 0) return; if (i) { ctx.fillStyle = RED; ctx.beginPath(); const d = y - 98 + Math.sin(at(i) * 6) * 3; ctx.moveTo(-26, d); ctx.lineTo(26, d); ctx.lineTo(0, d + 32); ctx.fill(); } ctx.save(); ctx.translate(0, y); ctx.scale(k, k); round(-400, -54, 800, 108, 24, i === c.rows.length - 1 ? MARK : '#e9e4f5'); write(r, 0, 4, HEAD, 64, INK, 740); ctx.restore(); }); },
    case(c, at) { sheet(c.rows ? 560 : 470, c.head); write(c.ask, 0, 158, BODY, 58, INK, 840); const k = pop((at(-1) - .25) / .35); if (k > 0) { ctx.save(); ctx.translate(0, 290); ctx.scale(k, k); fit(c.big, HEAD, 150, 800); const w = ctx.measureText(c.big).width; marker(-w / 2 - 14, 14, w + 28, 62, 1); write(c.big, 0, 0, HEAD, 150, RED, 800); ctx.restore(); } write(c.note, 0, 415, BODY, 40, GREY, 840); },
    check(c, at) { sheet(130 + c.rows.length * 132, c.head); c.rows.forEach((r, i) => { const t = at(i), k = ease(t / .25), y = 170 + i * 132; ctx.save(); ctx.globalAlpha = .28 + .72 * k; ctx.lineWidth = 7; ctx.strokeStyle = INK; ctx.beginPath(); ctx.roundRect(-410, y - 36, 72, 72, 14); ctx.stroke(); const q = ease((t - .2) / .3); if (q > 0) { ctx.strokeStyle = RED; ctx.lineWidth = 15; ctx.lineCap = ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(-396, y - 2); ctx.lineTo(-396 + 24 * clamp(q * 2), y - 2 + 24 * clamp(q * 2)); if (q > .5) ctx.lineTo(-372 + 52 * (q * 2 - 1), y + 22 - 66 * (q * 2 - 1)); ctx.stroke(); } write(t > 0 ? r : '· · ·', -305, y + 2, BODY, 64, INK, 720, 'left'); ctx.restore(); }); },
    answer(c, at) { const h = (c.stamp ? 200 : 150) + c.rows.length * 108; sheet(h, c.head); c.rows.forEach((r, i) => { const k = ease(at(i) / .35); ctx.globalAlpha = k; fit(r, HEAD, 76, 840); const w = ctx.measureText(r).width; if (c.mark?.includes(i)) marker(-w / 2 - 10, 176 + i * 108, w + 20, 40, k); write(r, 0, 172 + i * 108, HEAD, 76, INK, 840); ctx.globalAlpha = 1; }); if (c.stamp) { const k = clamp((at(c.rows.length) - .3) / .16); if (k > 0) { ctx.save(); ctx.translate(310, h - 6); ctx.rotate(-.2); ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); ctx.globalAlpha = k; ctx.strokeStyle = RED; ctx.lineWidth = 11; ctx.beginPath(); ctx.roundRect(-118, -62, 236, 124, 22); ctx.fillStyle = PAPER; ctx.fill(); ctx.stroke(); write(c.stamp, 0, 4, HEAD, 82, RED, 220); ctx.restore(); } } },
  };
  return {
    badge(text, k) { if (k <= 0) return; ctx.save(); ctx.globalAlpha = clamp(k); ctx.font = `38px ${BODY}`; const w = ctx.measureText(text).width + 52; round(W / 2 - w / 2, 168, w, 62, 31, '#1b1941dd'); write(text, W / 2, 201, BODY, 38, '#ffe3a0', 800); ctx.restore(); },
    draw(line, before, t) {
      const c = line.card, was = same(c, before?.card) ? shown(before.card) : 0, n = shown(c), stay = was > 0, k = stay ? 1 : pop((t - .05) / .32); if (k <= 0) return;
      // at(i): i번째 줄이 나온 뒤 흐른 시간. 앞 대사에서 이미 나온 줄은 그대로 둔다
      const at = i => i < 0 ? (stay ? 99 : t - .05) : i < was ? 99 : i < n ? t - FIRST - (i - was) * GAP : i === c.rows?.length ? t - FIRST - (i - was) * GAP : -1;
      ctx.save(); ctx.translate(W / 2, 262 + (1 - k) * -60); ctx.rotate((c.kind === 'answer' ? .012 : -.014) + Math.sin(t * .9) * .003); ctx.scale(.9 + .1 * k, .9 + .1 * k); ctx.globalAlpha = clamp(k * 1.5); KINDS[c.kind](c, at); ctx.restore();
    },
  };
}

// 금리 계단: 칸 높이는 모두 같다 (한 칸 = 같은 폭의 변화). 인물은 새 칸이 솟을 때마다 밀려 올라간다
export function makeSteps({ THREE, scene, box, cam, ctx, W, H }) {
  const g = new THREE.Group(), bars = [], WIDE = 1.38, UP = .78, BASE = .95; scene.add(g); g.visible = false;
  for (let i = 0; i < 4; i++) { const b = new THREE.Group(); box(WIDE - .08, 1, 1.7, ['#8fc9bd', '#f2c14e', '#ee8f45', '#d8452f'][i], 0, .5, 0, b, { r: .05 }); b.position.set((i - 1.5) * WIDE, 0, 0); g.add(b); bars.push(b); }
  const v = new THREE.Vector3(), tall = i => BASE + i * UP, when = (i, was) => .25 + (i - was) * .75;
  return {
    hide() { g.visible = false; },
    place(line, before, t) { // 인물이 설 자리 [x, y]
      const to = line.steps, was = before?.steps ?? 0, rise = i => i < was ? 1 : i < to ? pop((t - when(i, was)) / .35) : 0; g.visible = true; bars.forEach((b, i) => { const k = rise(i); b.visible = k > 0; b.scale.y = Math.max(.01, tall(i) * k); });
      let x = bars[Math.max(0, was - 1)].position.x, y = was ? tall(was - 1) : 0; for (let i = was; i < to; i++) { const k = clamp((t - when(i, was)) / .4); if (k <= 0) break; const px = bars[i].position.x; y = (i ? tall(i - 1) : 0) * (1 - ease(k)) + tall(i) * ease(k) + Math.sin(k * Math.PI) * .7; x = i ? px - WIDE * (1 - ease(k)) : px; } return [x, y];
    },
    labels(line, before, rows, note, t) {
      const was = before?.steps ?? 0; ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      rows.slice(0, line.steps).forEach(([value, date], i) => { const k = i < was ? 1 : pop((t - when(i, was) - .15) / .3); if (k <= 0) return; v.set(bars[i].position.x, tall(i) - .3, .9).project(cam); ctx.save(); ctx.translate((v.x + 1) / 2 * W, (1 - v.y) / 2 * H); ctx.scale(k, k); ctx.font = `72px ${HEAD}`; ctx.lineWidth = 14; ctx.strokeStyle = INK; ctx.strokeText(value, 0, 0); ctx.fillStyle = '#fff'; ctx.fillText(value, 0, 0); ctx.font = `36px ${BODY}`; ctx.lineWidth = 9; ctx.strokeText(date, 0, 58); ctx.fillText(date, 0, 58); ctx.restore(); });
      ctx.font = `34px ${BODY}`; ctx.lineWidth = 9; ctx.strokeStyle = '#000b'; ctx.strokeText(note, W / 2, 272); ctx.fillStyle = '#fff'; ctx.fillText(note, W / 2, 272); ctx.restore();
    },
  };
}
