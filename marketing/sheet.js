// 한 장 표: 10초 안팎의 짧은 공부 영상. 첫 순간부터 질문과 줄 이름이 다 보이고, 값만 차례로 채워진다. 끝과 처음이 이어져 다시 봐도 자연스럽다.
const PAPER = '#fffaf0', INK = '#1b1941', RED = '#d8341f', MARK = '#ffe04a', GREY = '#77718c', HEAD = '"Black Han Sans"', BODY = 'Jua';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => 1 - (1 - clamp(x)) ** 3;
const pop = x => { x = clamp(x); return x === 0 ? 0 : 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
export const START = .9; // 첫 값이 나오는 때. 효과음(foley.py)도 이 값들을 쓴다
export const gapOf = n => Math.min(.42, 3.4 / n);

export function makeSheet(ctx, W) {
  const X = 44, WIDE = W - 88, LEFT = X + 44, RIGHT = X + WIDE - 92; // 오른쪽은 앱의 단추가 덮으므로 비워 둔다
  const write = (text, x, y, font, size, fill, max, align = 'left') => { do ctx.font = `${size}px ${font}`; while (ctx.measureText(text).width > max && (size -= 2) > 24); ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillStyle = fill; ctx.fillText(text, x, y); return ctx.measureText(text).width; };
  const box = (x, y, w, h, r, fill) => { ctx.fillStyle = fill; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); };
  return (s, t, punchAt, done = false) => {
    const n = s.rows.length, top = 540, rowH = Math.min(106, 700 / n), head = 74, foot = 206, h = head + n * rowH + foot, gap = gapOf(n), last = START + (n - 1) * gap, wait = s.guess && !done && t < punchAt && t > last; // guess: 강조할 줄의 값을 답할 때까지 숨긴다
    ctx.save(); const shade = ctx.createLinearGradient(0, 0, 0, 560); shade.addColorStop(0, '#0d0b2aee'); shade.addColorStop(1, '#0d0b2a00'); ctx.fillStyle = shade; ctx.fillRect(0, 0, W, 560);
    ctx.lineJoin = 'round'; s.title.forEach((line, i) => { const y = 312 + i * 134 /* 프로필 목록에서는 위아래 240씩 잘린다 */; let size = 124; do ctx.font = `${size}px ${HEAD}`; while (ctx.measureText(line).width > 980 && (size -= 2)); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineWidth = 26; ctx.strokeStyle = INK; ctx.strokeText(line, W / 2, y); ctx.fillStyle = i ? MARK : '#fff'; ctx.fillText(line, W / 2, y); });
    if (s.no) { const tag = `내 돈 계산표 ${s.no}`; ctx.font = `46px ${BODY}`; const w = ctx.measureText(tag).width + 56; box(W / 2 - w / 2, 150, w, 72, 36, MARK); write(tag, W / 2, 188, BODY, 46, INK, 600, 'center'); }
    ctx.save(); ctx.shadowColor = '#0009'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 14; box(X, top, WIDE, h, 30, PAPER); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.roundRect(X, top, WIDE, h, 30); ctx.clip(); ctx.fillStyle = INK; ctx.fillRect(X, top, WIDE, head); write(s.cols[0], LEFT, top + head / 2 + 2, BODY, 42, '#cfcbe8', 400); write(s.cols[1], RIGHT, top + head / 2 + 2, BODY, 42, '#cfcbe8', 430, 'right');
    s.rows.forEach(([label, value], i) => {
      const y = top + head + i * rowH, mid = y + rowH / 2 + 2, hot = i === s.hot, age = done ? 99 : hot && s.guess ? t - punchAt : t - START - i * gap, k = pop(age / .24), glow = hot ? ease((t - last - .25) / .3) : 0, size = Math.min(70, rowH * .68);
      if (i % 2) { ctx.fillStyle = '#f1ebfa'; ctx.fillRect(X, y, WIDE, rowH); } if (glow > 0) { ctx.fillStyle = MARK; ctx.fillRect(X, y, WIDE * glow, rowH); }
      if (age > 0 && age < .35) { ctx.fillStyle = `rgba(255,224,74,${.5 * (1 - age / .35)})`; ctx.fillRect(X, y, WIDE, rowH); }
      write(label, LEFT, mid, BODY, size, INK, 420);
      if (k > 0) { ctx.save(); ctx.translate(RIGHT, mid); ctx.scale(.7 + .3 * k, .7 + .3 * k); write(value, 0, 0, HEAD, size + 4, hot ? RED : INK, 460, 'right'); ctx.restore(); } else write('?', RIGHT, mid, HEAD, hot && wait ? size + 16 + 8 * Math.sin(t * 9) : size, hot && wait ? RED : '#c9c2dc', 100, 'right');
    });
    const fy = top + head + n * rowH; ctx.fillStyle = INK; ctx.fillRect(X, fy, WIDE, 4); const q = done ? 1 : ease((t - punchAt) / .3); if (q > 0) { ctx.globalAlpha = q; write(s.punch, LEFT, fy + 62 + (1 - q) * 14, HEAD, 60, RED, RIGHT - LEFT + 50); ctx.globalAlpha = 1; } write(s.note, LEFT, fy + 126, BODY, 33, GREY, RIGHT - LEFT + 50); write('AI로 만든 영상이에요. 중요한 결정 전에는 꼭 확인하세요.', LEFT, fy + 168, BODY, 28, GREY, RIGHT - LEFT + 50); ctx.restore(); ctx.restore();
    return top + h;
  };
}
