{
const STAGES = [
  ['student', '학생', '용돈, 학자금'], ['starter', '사회초년생', '첫 월급, 전월세'], ['family', '결혼·육아', '내 집, 양육비'],
  ['midlife', '중장년', '교육비, 노후 준비'], ['senior', '은퇴·노년', '연금, 의료비'],
];
const LEVEL = { high: '영향이 커요', mid: '영향이 있어요', low: '직접 영향은 작아요' };
const KIND = { ox: 'O, X 퀴즈', choice: '용어·원리 퀴즈', scenario: '생활 상황 퀴즈' };
const $ = id => document.getElementById(id);
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem('saengae.' + k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem('saengae.' + k, JSON.stringify(v)); } catch { /* 저장이 막혀도 화면은 동작한다 */ } },
};
// 불러온 글은 모두 textContent로만 넣는다.
const el = (tag, props = {}, ...kids) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids.filter(k => k != null));
  return node;
};
const safeUrl = u => (/^https?:\/\//.test(u) ? u : '#');
const longDate = d => { const [y, m, n] = d.split('-').map(Number); return `${y}년 ${m}월 ${n}일`; };
const kstToday = () => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Seoul' }).format(new Date());

let stage = store.get('stage', 'starter');
if (!STAGES.some(s => s[0] === stage)) stage = 'starter';
let edition = null, current = 0, editions = [];

function drawStages() {
  $('stages').replaceChildren(...STAGES.map(([id, name, hint]) => {
    const b = el('button', { type: 'button' }, name, el('small', { textContent: hint }));
    b.setAttribute('aria-pressed', id === stage);
    b.onclick = () => {
      stage = id; store.set('stage', id); drawStages(); drawStagePanel();
      $('stages').children[STAGES.findIndex(s => s[0] === id)].focus();
    };
    return b;
  }));
}

function drawStories() {
  $('stories').replaceChildren(...edition.stories.map((s, i) => {
    const b = el('button', { type: 'button' }, el('small', { textContent: s.category }), s.title);
    b.setAttribute('aria-pressed', i === current);
    b.onclick = () => { current = i; drawStories(); drawStory(); $('story').scrollIntoView(); $('story').focus({ preventScroll: true }); };
    return b;
  }));
}

function part(title, text) { return el('div', {}, el('h3', { textContent: title }), el('p', { textContent: text })); }

function drawStory() {
  const s = edition.stories[current];
  const terms = el('dl');
  s.terms.forEach(t => terms.append(el('div', {}, el('dt', { textContent: t.word }), el('dd', { textContent: t.meaning }))));
  const link = el('a', { href: safeUrl(s.source.url), target: '_blank', rel: 'noopener', textContent: s.source.title });
  $('story').replaceChildren(
    el('section', { className: 'band' },
      el('h2', { textContent: s.title }), el('p', { className: 'lead', textContent: s.one_line }),
      el('div', { className: 'cols' }, part('무슨 일이에요?', s.explain.what), part('쉽게 비유하면', s.explain.analogy),
        part('왜 중요해요?', s.explain.why)),
      el('div', { className: 'words' }, el('h3', { textContent: '알아둘 말' }), terms),
      el('p', { className: 'src' }, `출처: ${s.source.org}가 ${longDate(s.source.date)}에 내고 ${s.source.license}으로 개방한 “`, link, '”. 원문은 링크에서 무료로 볼 수 있고, 이 해설은 원문을 바탕으로 AI가 새로 썼어요.')),
    el('section', { className: 'band deep', id: 'panel' }),
    el('section', { className: 'band', id: 'quiz' }));
  drawStagePanel();
  drawQuiz();
}

function drawStagePanel() {
  if (!edition) return;
  const s = edition.stories[current], data = s.stages[stage], name = STAGES.find(x => x[0] === stage)[1];
  const key = `todo.${edition.date}.${current}.${stage}`, done = store.get(key, []);
  const list = el('div', {}, el('h3', { textContent: '해볼 일' }), ...data.actions.map((a, i) => {
    const box = el('input', { type: 'checkbox', id: `todo-${i}`, checked: done.includes(i) });
    box.onchange = () => {
      const now = store.get(key, []).filter(x => x !== i);
      store.set(key, box.checked ? [...now, i] : now);
    };
    return el('label', {}, box, el('span', { textContent: a }));
  }));
  $('panel').replaceChildren(
    el('h2', { textContent: `${name} 시기라면` }), el('span', { className: 'lvl', textContent: LEVEL[data.level] }),
    el('div', { className: 'cols' }, part('이런 영향이 있어요', data.impact), part('이렇게 받아들이세요', data.mindset), list));
}

function drawQuiz() {
  const s = edition.stories[current], key = `quiz.${edition.date}.${current}`, picks = store.get(key, {});
  const score = el('p', { id: 'score' });
  score.setAttribute('role', 'status');
  const right = q => (q.type === 'ox' ? (q.answer ? 0 : 1) : q.answer);
  const tally = () => {
    const n = Object.keys(picks).length;
    score.replaceChildren();
    if (n < 3) { score.textContent = n ? `세 문제 중 ${n}문제를 풀었어요.` : ''; return; }
    const again = el('button', { type: 'button', textContent: '다시 풀기' });
    again.onclick = () => { store.set(key, {}); drawQuiz(); };
    score.append(`세 문제 중 ${s.quizzes.filter((q, i) => picks[i] === right(q)).length}문제를 맞혔어요. `, again);
  };
  const cards = s.quizzes.map((q, qi) => {
    const options = q.type === 'ox' ? ['O', 'X'] : q.options, answer = el('div', { className: 'answer' });
    answer.setAttribute('role', 'status');
    const buttons = options.map((o, i) => {
      const b = el('button', { type: 'button', textContent: o });
      b.onclick = () => { picks[qi] = i; store.set(key, picks); reveal(); tally(); };
      return b;
    });
    const reveal = () => {
      const pick = picks[qi], good = right(q);
      buttons.forEach((b, i) => { b.disabled = true; b.className = i === good ? 'right' : i === pick ? 'wrong' : ''; });
      answer.replaceChildren(el('b', { textContent: pick === good ? '맞았어요.' : `아쉬워요. 정답은 “${options[good]}”예요.` }), q.explanation);
    };
    if (picks[qi] != null) reveal();
    return el('div', { className: `quiz ${q.type === 'ox' ? 'ox' : ''}` }, el('p', { className: 'kind', textContent: KIND[q.type] }),
      el('h3', { textContent: q.question }), el('div', { className: 'opts' }, ...buttons), answer);
  });
  $('quiz').replaceChildren(el('h2', { textContent: '퀴즈로 확인하기' }), el('div', { className: 'cols' }, ...cards), score);
  tally();
}

function drawEditions() {
  $('editions').replaceChildren(...editions.map(e => {
    const a = el('a', { href: '#d' + e.date }, longDate(e.date), el('span', { textContent: e.titles.join(' / ') }));
    if (e.date === edition.date) a.setAttribute('aria-current', 'true');
    return el('li', {}, a);
  }));
}

const load = async path => {
  const r = await fetch(path, { cache: 'no-cache' });
  if (!r.ok) throw new Error(r.status);
  return r.json();
};

async function open() {
  const wanted = location.hash.replace(/^#d/, '');
  const date = editions.some(e => e.date === wanted) ? wanted : editions[0].date;
  if (edition?.date === date) return;
  edition = await load(`data/${date}.json`);
  current = 0;
  const late = date === editions[0].date && date !== kstToday();
  $('date').textContent = `${longDate(date)} 호, 소식 ${edition.stories.length}건` + (late ? '. 가장 최근에 나온 호예요.' : '');
  drawStories(); drawStory(); drawEditions();
  if (wanted === date) $('today').scrollIntoView();
}
const failed = () => { $('date').textContent = '소식을 불러오지 못했어요. 잠시 뒤 새로고침해 주세요.'; };

drawStages();
load('data/index.json').then(i => { editions = i.editions; return open(); }).catch(failed);
addEventListener('hashchange', () => { if (editions.length) open().catch(failed); });
}
