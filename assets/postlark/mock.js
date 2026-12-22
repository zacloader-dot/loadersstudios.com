{
const TOPICS = {1:'Values and principles', 2:'What is the UK?', 3:'A long history', 4:'Modern society', 5:'Government and law'};
const STORE = 'https://apps.apple.com/gb/app/id6847297665';
const PASS = 18, LIMIT = 45 * 60;
const paper = document.getElementById('paper');
let tests, test, n, at, picks, end, tick;

const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const btn = (text, cls, onclick) => el('button', {type: 'button', className: 'btn ' + cls, textContent: text, onclick});
const show = (...kids) => { paper.replaceChildren(...kids); };
const toPaper = () => { paper.focus({preventScroll: true}); paper.scrollIntoView({block: 'start'}); };
const right = i => { const q = test[i], p = picks[i]; return p.length === q.a.length && q.a.every(x => p.includes(x)); };
const clock = () => { const s = Math.max(0, Math.round((end - Date.now()) / 1000)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
const shuffled = list => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

function start(k) {
  n = k; at = 0;
  test = tests[k].map(q => ({...q, o: q.a.length === 1 && q.o.length === 2 ? q.o : shuffled(q.o)}));
  picks = test.map(() => []);
  end = null; clearInterval(tick);
  question();
}

function begin() {
  if (end) return;
  end = Date.now() + LIMIT * 1000;
  tick = setInterval(() => {
    const t = document.getElementById('clock'); if (t) t.textContent = clock();
    if (Date.now() >= end) { finish(); toPaper(); }
  }, 1000);
}

function question(move) {
  const q = test[at], many = q.a.length > 1;
  const field = el('fieldset', {}, el('legend', {textContent: q.q}), el('p', {className: 'hint', textContent: many ? 'Choose two answers' : 'Choose one answer'}));
  q.o.forEach((text, i) => {
    const input = el('input', {type: many ? 'checkbox' : 'radio', name: 'q', id: 'o' + i, checked: picks[at].includes(text)});
    input.onchange = () => {
      begin();
      if (!many) picks[at] = [text];
      else {
        picks[at] = picks[at].filter(x => x !== text);
        if (input.checked) picks[at].push(text);
        if (picks[at].length > 2) { picks[at].pop(); input.checked = false; }
      }
    };
    field.append(el('label', {className: 'opt'}, input, el('span', {textContent: text})));
  });
  const fill = el('i'); fill.style.transform = 'scaleX(' + (at + 1) / test.length + ')'; fill.style.width = '100%';
  const last = at === test.length - 1;
  const back = btn('Back', 'line', () => { at--; question(true); }); back.disabled = at === 0;
  const row = el('div', {className: 'row'}, back, btn(last ? 'Finish and see my score' : 'Next question', 'grow', () => { begin(); if (last) finish(); else { at++; question(); } toPaper(); }));
  show(
    el('div', {className: 'top'}, el('span', {textContent: `Mock test ${n + 1}, question ${at + 1} of ${test.length}`}), el('b', {id: 'clock', textContent: end ? clock() : '45:00'})),
    el('div', {className: 'bar'}, fill), field, row);
  if (move) toPaper();
}

function finish() {
  clearInterval(tick);
  const score = test.filter((_, i) => right(i)).length, pass = score >= PASS;
  const groups = Object.keys(TOPICS).map(c => { const ids = test.map((q, i) => q.c == c ? i : -1).filter(i => i >= 0); return {name: TOPICS[c], of: ids.length, got: ids.filter(right).length}; });
  const weak = groups.filter(g => g.got / g.of < .75).sort((a, b) => (b.of - b.got) - (a.of - a.got))[0];
  const bars = groups.map(g => { const i = el('i'); i.style.width = 100 * g.got / g.of + '%'; return el('div', {className: 'topic' + (g.got / g.of < .75 ? ' weak' : '')}, el('span', {textContent: g.name}), el('div', {}, i), el('span', {textContent: `${g.got} of ${g.of}`})); });
  const review = el('ol', {className: 'rev'}, ...test.map((q, i) => el('li', {},
    el('b', {textContent: `${i + 1}. ${q.q}`}),
    ...(right(i) ? [] : [el('p', {className: 'w', textContent: 'You chose: ' + (picks[i].join(' and ') || 'nothing')})]),
    el('p', {className: 'r', textContent: 'Answer: ' + q.a.join(' and ')}), el('p', {textContent: q.e}))));
  const share = btn('Share my score', 'line', async () => {
    const text = `I got ${score} out of 24 on a Life in the UK mock test. Would you pass?`, url = 'https://loadersstudios.com/life-in-uk/';
    try { if (navigator.share) await navigator.share({text, url}); else { await navigator.clipboard.writeText(text + ' ' + url); share.textContent = 'Copied'; } } catch {}
  });
  const next = (n + 1) % tests.length;
  const cta = el('div', {className: 'next'},
    el('p', {textContent: weak ? `Start with "${weak.name}". Postlark teaches it in short lessons you can listen to, and 13 lessons are free.` : 'Keep that level until test day. Postlark has five more free timed mocks and 13 free lessons.'}),
    el('a', {className: 'btn sun', href: STORE, textContent: 'Get Postlark for iPhone'}));
  show(
    el('div', {className: 'score' + (pass ? '' : ' no')}, String(score), el('small', {textContent: 'out of 24, and you need 18'})),
    el('h2', {textContent: pass ? 'You would have passed' : `You were ${PASS - score} ${PASS - score === 1 ? 'mark' : 'marks'} short`}),
    ...bars, cta,
    el('div', {className: 'row'}, btn(`Take mock test ${next + 1}`, 'grow', () => { start(next); toPaper(); }), share),
    el('details', {}, el('summary', {textContent: 'See every answer, with the reason'}), review));
}

fetch(document.currentScript?.dataset.q || '/assets/postlark/mock.json').then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
  tests = d; start(0);
  document.getElementById('go').onclick = e => { e.preventDefault(); begin(); toPaper(); };
}).catch(() => show(el('p', {}, 'The mock test did not load. Refresh the page to try again.')));
}
