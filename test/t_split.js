// 나눈 글: 이어 붙이면 원래 본문과 같은지, 편마다 화면, 기록 옮기기, 완료·복습·메모·튜터 번호
// 실행: node t_split.js <너비> flow|all|all:1/3 [캡처]  (site/에서 8791 서버, 스크래치패드 폴더에서)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), L = path.resolve('v83/lib'), PR = process.env.PRETENDARD;
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
const W = +process.argv[2] || 1280, MODE = process.argv[3] || 'flow', SHOT = process.argv[4]; let bad = 0; const ok = (c, t, x) => { if (!c) bad++; console.log(c ? 'ok ' : 'BAD', t, c ? '' : JSON.stringify(x)); };
(async () => { const b = await chromium.launch();
  const mk = async (old, far) => { const cx = await b.newContext({ viewport: { width: W, height: 860 }, deviceScaleFactor: SHOT ? 2 : 1 }), p = await cx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
    await p.route(/jsdelivr/, r => { const f = PR + '/' + decodeURI(r.request().url().split('/variable/')[1]).replace('.min.css', '.css'); return fs.existsSync(f) ? r.fulfill({ path: f, contentType: /css$/.test(f) ? 'text/css' : 'font/woff2', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
    await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
    await p.addInitScript(([old, far]) => {
      const off = +(localStorage.getItem('test-off') || 0), T = Date, now = T.now.bind(T); if (off) { window.Date = class extends T { constructor(...a) { a.length ? super(...a) : super(now() + off * 864e5); } static now() { return now() + off * 864e5; } }; }
      if (old && !localStorage.getItem('test-in')) { localStorage.setItem('da-track-state-v1', JSON.stringify(old)); localStorage.setItem('test-in', '1'); }
      if (far) { const D = JSON.parse(localStorage.getItem('test-db') || JSON.stringify(far)); window.__db = D; const fz = x => Object.freeze(JSON.parse(JSON.stringify(x)));
        window.claude = { use: async n => n === 'user' ? { id: async () => 'u1' } : n === 'db' ? { doc: k => ({ get: async () => ({ exists: k in D, data: () => fz(D[k]) }), set: async v => { D[k] = JSON.parse(JSON.stringify(v)); localStorage.setItem('test-db', JSON.stringify(D)); } }) } : null }; }
    }, [old, far]);
    await p.goto('http://localhost:8791/'); await p.waitForTimeout(900); return p; };
  const open = async (p, id) => { await p.evaluate(x => openBook(x), id); await p.waitForSelector('.exs .ex'); await p.waitForTimeout(150); };
  const day = async (p, n) => { await p.evaluate(n => localStorage.setItem('test-off', n), n); await p.reload(); await p.waitForTimeout(900); };
  const st = p => p.evaluate(() => JSON.parse(localStorage.getItem('da-track-state-v1')));
  const ex = (p, k) => p.locator('.exs .ex').nth(k), btn = (x, t) => x.getByRole('button', { name: t, exact: true }), txt = (p, q) => p.locator(q).first().textContent();
  const over = p => p.evaluate(() => document.scrollingElement.scrollWidth - innerWidth), noErr = p => ok(!p.errs.length, '오류 없음', p.errs);
  const solve = async (p, k, good = true) => { await ex(p, k).locator('textarea').fill('이유까지 쓴 내 답이에요'); await btn(ex(p, k), '풀이 보기').click(); await btn(ex(p, k), good ? '맞았어요' : '틀렸어요').click(); };

  if (MODE.startsWith('all')) {   // 나눈 글 128편을 모두 열어 본다
    const p = await mk(); for (const q of ['q1', 'q2', 'q3', 'q4', 'q5', 'q6', 'q7', 'q8']) await p.evaluate(q => loadBook(q), q);
    const FIX = process.env.ORIG && JSON.parse(fs.readFileSync(process.env.ORIG, 'utf8'));
    const R = await p.evaluate(() => Object.keys(SPLIT).map(id => ({ id, parts: partBody(id, BOOK[id].body), body: BOOK[id].body, n: BOOK[id].exercises.length, exs: BOOK[id].exercises.map(e => [e.q, e.a || '']), practice: BOOK[id].practice || '', ex: SPLIT[id].ex, ids: partIds(id), mins: partIds(id).map(i => MINS[i]) })));
    ok(R.length === 63 && R.every(r => r.parts.length === r.ids.length), '나눈 주제 63개');
    const sec = t => t.split(/^(?=### )/m).filter(x => x.trim()).map(x => x.replace(/^### 더 깊이: (?=5)/, '### '));
    ok(R.every(r => sec(r.parts.join('')).sort().join('') === sec(r.body).sort().join('')), '이어 붙이면 소제목 덩어리가 하나도 안 빠지고 안 겹친다');
    ok(R.every(r => r.id === 'q6-choose' || r.parts.join('').length === r.body.length), '글자 수도 같다');
    if (FIX) {   // 고친 말(WORDS)만 v120에 그대로 적용하면 지금 본문·문제·풀이와 글자 하나까지 같아야 한다
      const py = 'import ast,json,sys\nW=[]\nfor f in sys.argv[1:]:\n  for n in ast.parse(open(f,encoding="utf-8").read()).body:\n    if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="WORDS": W+=ast.literal_eval(n.value)\nprint(json.dumps(W))';
      const C = path.resolve(__dirname, '../code'), WD = JSON.parse(require('child_process').execFileSync('python3', ['-I', '-c', py, C + '/v121_split.py', C + '/v122_split2.py'], { encoding: 'utf8' })), F = {};
      for (const r of R) { const o = FIX[r.id]; F[r.id] = { body: o.body, practice: o.practice || '', exs: o.exercises.map(e => [e.q, e.a || '']) }; }
      for (const [k, f, a, b] of WD) { const o = F[k]; if (!o) continue; if (typeof f === 'string') o[f] = o[f].replace(a, () => b); else { const [e, x] = Array.isArray(f) ? [f[0], 1] : [f, 0]; o.exs[e][x] = o.exs[e][x].replace(a, () => b); } }
      const d = R.filter(r => r.body !== F[r.id].body || r.practice !== F[r.id].practice || JSON.stringify(r.exs) !== JSON.stringify(F[r.id].exs)); ok(!d.length && WD.length > 50, `v120에서 바뀐 건 가리키는 말 ${WD.length}곳뿐`, d.map(x => x.id)); }
    ok(R.every(r => [...r.ex.flat()].sort((a, b) => a - b).join() === [...Array(r.n).keys()].join()), '문제가 편마다 한 번씩만 나온다'); ok(R.every(r => r.mins.every(m => m >= 3 && m <= 10)), '모든 편 10분 이하', R.map(r => r.mins));
    const [PA, PN] = (MODE.split(':')[1] || '1/1').split('/').map(Number), R2 = R.filter((_, i) => i % PN === PA - 1), want = R2.reduce((a, r) => a + r.ids.length, 0); if (PN === 1) ok(want === 128, '나눈 글 128편', want);
    let n = 0; const B = [];
    for (const r of R2) for (let k = 0; k < r.ids.length; k++) { n++; const id = r.ids[k]; await p.evaluate(x => openBook(x), id); await p.waitForSelector('.exs .ex'); await p.waitForTimeout(60);
      const v = await p.evaluate(async () => { document.querySelectorAll('details').forEach(d => d.open = true); for (let i = 0; i < 40 && document.querySelector('.chap .md') && /\\\(|\\\[/.test(document.querySelector('.chap').innerText); i++) await new Promise(r => setTimeout(r, 100));
        const q = s => document.querySelectorAll(s).length, im = [...document.querySelectorAll('.chap img')]; im.forEach(i => i.loading = 'eager'); await Promise.all(im.map(i => i.decode().catch(() => 0)));
        return { over: document.scrollingElement.scrollWidth - innerWidth, img: im.filter(i => !i.naturalWidth).length, math: q('mjx-merror, [data-mjx-error]'), raw: /\\\(|\\\[|@@|undefined|NaN/.test(document.querySelector('.chap-head').innerText + [...document.querySelectorAll('.chap > *:not(.cpair):not(.codewrap)')].map(e => [...e.childNodes].filter(x => !x.matches || !x.matches('.cpair,.codewrap,pre')).map(x => x.textContent).join(' ')).join(' ').replace(/NaN|undefined/g, '')),
          nav: q('.pnav button'), cur: [...document.querySelectorAll('.pnav button')].findIndex(b => b.hasAttribute('aria-current')), ex: q('.exs .ex'), more: (document.querySelector('.exmore') || { textContent: '' }).textContent, guess: q('.guess'), goals: q('.goals'), use: q('.intro'), deep: q('.deepbox'), prep: q('.prep'), how: q('.how'), typed: q('.chap > .md .codebar.typed, .deepbox .codebar.typed'), code: q('.chap > .md .codebar, .deepbox .codebar'), no: document.querySelector('.ex-head b').textContent, sec: document.querySelector('.meta').textContent, next: (document.querySelector('.next b') || {}).textContent }; });
      const last = k === r.ids.length - 1, first = !k, shown = v.ex + +(v.more.match(/\d+/) || [0])[0], e = [];
      if (v.over > 0) e.push('넘침' + v.over); if (v.img) e.push('그림'); if (v.math || v.raw) e.push('수식'); if (v.nav !== r.ids.length || v.cur !== k) e.push('위쪽 단추'); if (shown !== r.ex[k].length) e.push('문제 수 ' + shown);
      if (!!v.guess !== last || !!v.goals !== first || !!v.use !== first || !!v.deep !== last || !v.how) e.push('자리 ' + JSON.stringify(v)); if (!v.sec.includes(v.no.replace(/-\d+$/, ''))) e.push('번호 ' + v.no); if (id !== 'q1-kdata-2' && v.typed !== v.code) e.push(`코드 표시 ${v.typed}/${v.code}`); if (!last && !/: /.test(v.next)) e.push('다음 글 ' + v.next);
      if (v.prep !== ({ 'q1-window': 1, 'q1-cohort': 1, 'q4-score': 1, 'q6-choose': 2, 'q4-pfpolicy': 1, 'q6-aidata': 1, 'q7-finxai': 1 }[r.id] === k ? 1 : 0)) e.push('준비 코드'); if (e.length) B.push([id, ...e]); }
    ok(n === want && !B.length, `나눈 글 ${n}편 화면`, B); noErr(p); console.log('BAD', bad); await b.close(); process.exit(bad ? 1 : 0); }

  // 1. 새로 시작하는 사람: 1편 → 2편 → 완료
  const p = await mk(), id = 'q1-center'; const home = await p.textContent('#view');
  ok([29, 18, 24, 21, 12].length && /필수 글 \d+개/.test(home) && await p.evaluate(() => BOOK_SECS.filter(isMust).length) === 92 && await p.evaluate(() => BOOK_SECS.length) === 242, '필수 글 92개, 전체 242개');
  await open(p, id); ok(/1편 · 5분/.test(await txt(p, '.pnav')) && await p.locator('.pnav button').count() === 2, '위에 1편·2편 단추', await txt(p, '.pnav')); if (SHOT) await p.screenshot({ path: `${SHOT}-1편-${W}.png` });
  ok(await p.locator('.exs .ex').count() === 1 && await p.locator('.guess').count() === 0 && await p.locator('.deepbox, .ctbox').count() === 0, '1편 끝에는 문제 하나만');
  if (SHOT) { await p.locator('.exs').scrollIntoViewIfNeeded(); await p.evaluate(() => window.scrollBy(0, 260)); await p.waitForTimeout(300); await p.screenshot({ path: `${SHOT}-1편끝-${W}.png` }); }
  await solve(p, 0); ok(/누르면 내일부터/.test(await txt(p, '.read-note')), '안내'); await p.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await p.getByRole('button', { name: /다 읽었어요/ }).click(); await p.waitForTimeout(150); let s = await st(p);
  ok(s.book.read[id] && !s.book.read[id + '-2'] && s.progress[id] === 1 && s.reviews[id] && !(id + '-2' in s.reviews) && !(id + '-2' in s.progress), '1편만 읽음. 복습은 주제에 하나', s);
  ok(/2편도 읽고 앞의 세 문제를 풀면/.test(await txt(p, '.read-note')), '2편 안내', await txt(p, '.read-note')); ok(/평균과 중앙값: 직접 해 보기/.test(await txt(p, '.next')), '다음 글이 2편');
  await p.evaluate(() => go('home')); await p.waitForTimeout(150); ok(/평균과 중앙값: 직접 해 보기/.test(await txt(p, '.feat')) || /평균과 중앙값: 직접 해 보기/.test(await txt(p, '#view')), '홈에서 2편을 이어서 읽는다', await txt(p, '.feat'));
  await open(p, id); await p.locator('.next').click(); await p.waitForSelector('.guess'); await p.waitForTimeout(150); ok(/평균과 중앙값: 직접 해 보기/.test(await txt(p, 'h1')) && await p.evaluate(() => scrollY) < 5, '2편이 맨 위부터 열린다'); if (SHOT) await p.screenshot({ path: `${SHOT}-2편-${W}.png` });
  const no1 = await p.evaluate(() => [exNo('q1-center', 0), exNo('q1-center', 1), exNo('q1-center', 7), exNo('q1-simpson', 3), exNo('q1-simpson', 0), exNo('q1-select', 2)]); ok(/^1\.2\.(\d+)-1 1\.2\.(\d+)-1 1\.2\.\2-7 1\.3\.(\d+)-1 1\.3\.\d+-1 1\.1\.\d+-3$/.test(no1.join(' ')), '문제 번호는 편마다 1부터', no1);
  await p.locator('.guess').getByRole('button', { name: '2개' }).click(); await solve(p, 0); await solve(p, 1, false); ok(!await p.locator('.guess-out').isVisible(), '두 문제까지는 결과 없음'); await solve(p, 2);
  ok(/예상 2개, 실제 2개/.test(await txt(p, '.guess-out')), '예상과 실제는 2편의 앞 세 문제', await txt(p, '.guess-out')); s = await st(p); ok(s.progress[id] === 1, '2편을 안 읽었으면 완료가 아니다');
  ok(JSON.stringify(s.book.res[id]) === '{"0":1,"1":1,"2":0,"3":1}' && s.book.guess[id] === 2 && Object.keys(JSON.parse(await p.evaluate(() => localStorage.getItem('da-ans-q1-center'))).a).filter(k => /^\d+$/.test(k)).join() === '0,1,2,3', '답·채점·예상은 원래 자리에', s.book.res);
  await p.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await p.getByRole('button', { name: /다 읽었어요/ }).click(); await p.waitForTimeout(150); s = await st(p); ok(s.progress[id] === 2 && /완료했어요/.test(await txt(p, '.read-note')) && /완료 ✓/.test(await txt(p, '.meta')), '두 편 읽고 세 문제 = 완료'); ok(await over(p) <= 0, '안 넘친다');
  // 메모는 편마다, 튜터 대화는 주제에 하나
  await p.locator('#memoBtn').click(); await p.locator('.memo textarea').fill('2편 메모'); await p.waitForTimeout(900); await open(p, id); ok(await p.locator('.memo textarea').inputValue() === '', '1편 메모 칸은 따로'); s = await st(p); ok(s.book.notes[id + '-2'] && !s.book.notes[id], '메모 표시도 편마다', s.book.notes); await p.evaluate(() => showMemo(false));
  await open(p, id + '-2'); await p.getByRole('button', { name: '튜터에게 묻기' }).last().click(); await p.waitForTimeout(200); ok(await p.evaluate(() => tutorConcept) === id, '튜터는 주제로 열린다');
  const ctx = await p.evaluate(() => bookContext(BY_ID['q1-center'])); ok(/글 2편으로 나뉜다/.test(ctx) && /직접 해 보기\(읽음\)/.test(ctx) && ctx.includes(no1[2] + ' ['), '튜터에게 주는 번호가 화면과 같다', ctx.slice(0, 300));
  await p.getByRole('button', { name: '교재 읽기' }).click(); await p.waitForTimeout(150); ok(/직접 해 보기/.test(await txt(p, 'h1')), '교재 읽기는 읽던 편으로');
  // 전체 목차
  await p.evaluate(() => openToc()); await p.waitForTimeout(150); ok(/필수 글 92개 중 2개/.test(await txt(p, '.tocd')) && await p.locator('.tocd .sec[data-id="q1-center-2"]').count() === 1 && await p.locator('.tocd .sec[data-id="q1-center-2"].read').count() === 1, '목차에 2편이 있고 읽음 표시', (await txt(p, '.tocd')).slice(0, 90));
  ok(await p.evaluate(() => document.querySelectorAll('.tocd .sec:not(.task)').length) === 242, '목차 글 242개'); if (SHOT) await p.screenshot({ path: `${SHOT}-목차-${W}.png` }); await p.evaluate(() => document.querySelector('.tocd').close());
  // 복습: 읽은 편의 문제만
  const rv = p.locator('.rev'); await day(p, 1); await p.evaluate(() => go('review')); await p.waitForSelector('.rev .ex'); ok(await rv.locator('.ex-head b').textContent() === await p.evaluate(() => exNo('q1-center', 2)), '틀린 문제가 편 번호로 나온다'); await rv.getByRole('button', { name: '본문 보기' }).click(); await p.waitForTimeout(150); ok(/직접 해 보기/.test(await txt(p, 'h1')), '본문 보기는 그 문제가 있는 편으로'); noErr(p);
  const g = await mk(); await open(g, 'q1-corr'); await g.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await g.getByRole('button', { name: /다 읽었어요/ }).click(); const pool = async () => g.evaluate(() => { const a = []; for (let i = 0; i < 9; i++) { const k = pickEx('q1-corr', BOOK['q1-corr'].exercises.length); a.push(k); setRes('q1-corr', k, 1); state.reviews['q1-corr'].k = k; } return a.join(); });
  ok(await pool() === '0,0,0,0,0,0,0,0,0', '1편만 읽었으면 1편 문제만'); await g.evaluate(() => readMark('q1-corr-2', true)); const q2 = await pool(); ok(/^1,2,3,4,5,6,0,1,2$/.test(q2), '2편까지 읽으면 전부', q2);
  // 준비 코드가 접혀 있고 1편 코드와 같다
  await open(g, 'q4-score-2'); ok(!await g.locator('.prep').evaluate(d => d.open) && await g.evaluate(() => { const t = document.querySelector('.prep code').textContent, b = BOOK['q4-score'].body; return t.split('\n\n').every(x => b.includes(x)) && /def woe_table/.test(t) && /BINS = /.test(t); }), '준비 코드는 접혀 있고 1편 코드 그대로'); await g.locator('.prep summary').click(); if (SHOT) await g.screenshot({ path: `${SHOT}-준비코드-${W}.png` }); ok(await over(g) <= 0, '준비 코드를 펴도 안 넘친다');
  await open(g, 'q6-choose-3'); ok(await g.locator('.pnav button').count() === 3 && /5단계/.test(await g.locator('.deepbox').textContent()) && !/^5단계/m.test(await g.evaluate(() => [...document.querySelectorAll('.chap > .md > h3')].map(x => x.textContent).join('\n'))), '세 편으로 나눈 글, 5단계는 심화'); if (SHOT) await g.screenshot({ path: `${SHOT}-세편-${W}.png` }); noErr(g);

  // 2. 예전 기록이 있는 사람: 나뉜 편도 읽음으로, 딱 한 번만
  const far = Date.now() + 5 * 864e5, old = { v: 1, startedAt: '2026-10-01', progress: { 'q1-agg': 2, 'q1-center': 1, 'q6-choose': 2 }, reviews: { 'q1-agg': { step: 2, due: far }, 'q1-center': { step: 0, due: far } }, logs: [], notion: null, book: { read: { 'q1-agg': '2026-11-01', 'q1-center': '2026-11-02', 'q1-select': '2026-11-03', 'q6-choose': '2026-11-04' }, notes: { 'q1-agg': '2026-11-01' }, ex: { 'q1-agg': [0, 1, 2], 'q1-center': [0] }, last: 'q1-center', easy: true, mustOnly: false, res: { 'q1-agg': { 0: 1, 1: 0, 2: 1 } }, guess: { 'q1-agg': 3 }, myans: { 'q1-agg#0': '예전 답' } } };
  const o = await mk(old); await open(o, 'q1-agg-2'); await btn(ex(o, 2), '모르겠어요').click(); s = await st(o);
  ok(['q1-agg-2:2026-11-01', 'q1-center-2:2026-11-02', 'q6-choose-2:2026-11-04', 'q6-choose-3:2026-11-04'].every(x => { const [a, d] = x.split(/:(?=2026)/); return s.book.read[a] === d; }) && !('q1-select-2' in s.book.read) && s.book.read['~split'] === 2, '읽은 글은 나뉜 편도 읽음', s.book.read);
  ok(JSON.stringify([s.progress, s.reviews, s.book.notes, s.book.guess]) === JSON.stringify([old.progress, old.reviews, old.book.notes, old.book.guess]) && s.book.res['q1-agg'][1] === 0, '진도·복습·메모·예상·채점 그대로', s.progress);
  await o.evaluate(() => readMark('q1-center-2', false)); await o.reload(); await o.waitForTimeout(900); s = await st(o); ok(!s.book.read['q1-center-2'] && s.book.read['q1-center'] && s.reviews['q1-center'], '한 번 옮긴 뒤에는 다시 안 옮긴다', s.book.read);
  await o.evaluate(() => { bookId = null; go('home'); }); await o.waitForTimeout(150); noErr(o);
  // 3. 계정에 있던 예전 기록(읽기 전용 객체)
  const c = await mk(null, { 'data/users/u1/state': old }); await c.waitForTimeout(300); ok(await c.evaluate(() => state.book.read['q1-agg-2'] === '2026-11-01' && state.progress['q1-agg'] === 2), '계정 기록도 옮긴다'); await open(c, 'q1-dist'); await c.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await c.getByRole('button', { name: /다 읽었어요/ }).click(); await c.waitForTimeout(1200);
  ok(await c.evaluate(() => { const r = window.__db['data/users/u1/state'].book.read; return r['q1-dist'] && !r['q1-dist-2'] && r['~split'] === 2; }), '계정에 저장'); await c.reload(); await c.waitForTimeout(1000); ok(await c.evaluate(() => !state.book.read['q1-dist-2'] && !!state.book.read['q1-dist']), '다시 열어도 1편만 읽음'); noErr(c);
  // 3-2. 1단계(v121)를 이미 쓰던 사람: 새로 나눈 선택 글만 옮기고, 1편만 읽은 글은 건드리지 않는다
  const v1 = JSON.parse(JSON.stringify(old)); v1.book.read = { '~split': 1, 'q1-agg': '2026-12-20', 'q6-choose': '2026-12-21', 'q6-choose-2': '2026-12-22', 'q4-arima': '2026-12-01', 'q7-finxai': '2026-12-02' }; v1.progress['q4-arima'] = 2; v1.book.res['q4-arima'] = { 0: 1, 1: 1, 2: 0 };
  const e = await mk(v1); await open(e, 'q4-arima-2'); await btn(ex(e, 2), '모르겠어요').click(); s = await st(e);
  ok(s.book.read['q4-arima-2'] === '2026-12-01' && s.book.read['q7-finxai-2'] === '2026-12-02' && s.book.read['q7-finxai-3'] === '2026-12-02' && !('q1-agg-2' in s.book.read) && !('q6-choose-3' in s.book.read) && s.book.read['~split'] === 2, '1단계를 쓰던 기록은 새로 나눈 글만 옮긴다', s.book.read);
  ok(s.progress['q4-arima'] === 2 && s.book.res['q4-arima'][0] === 1 && s.book.res['q4-arima'][3] === 0, '완료와 채점 그대로', s.book.res);
  await open(e, 'q7-finxai-2'); ok(await e.locator('.pnav button').count() === 3 && /1편에서 만든/.test(await txt(e, '.prep')) && await e.evaluate(() => { const t = document.querySelector('.prep code').textContent, b = BOOK['q7-finxai'].body; return /class LSTMNet/.test(t) && /yc = /.test(t) && t.split(/\n\n(?=def dm_test)/).every(x => b.includes(x)); }), '가운데 편에도 준비 코드'); if (SHOT) await e.screenshot({ path: `${SHOT}-가운데편-${W}.png` });
  await open(e, 'q7-finxai-3'); ok(await e.locator('.prep').count() === 0 && await e.locator('.deepbox').count() === 1, '끝 편에는 준비 코드가 없다'); ok(await over(e) <= 0, '안 넘친다'); noErr(e);
  // 3-3. 선택 글도 1편 → 2편 → 다음 필수 글로 이어진다
  const n = await mk(); await open(n, 'q3-poisson'); ok(/포아송·음이항 회귀: 직접 해 보기/.test(await txt(n, '.next')), '선택 글의 다음 글은 2편', await txt(n, '.next')); await n.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await n.getByRole('button', { name: /다 읽었어요/ }).click(); await n.evaluate(() => { bookId = null; go('home'); }); await n.waitForTimeout(150);
  ok(/포아송·음이항 회귀: 직접 해 보기/.test(await txt(n, '.feat')) && await n.evaluate(() => { const q = readingQueue(); return new Set(q).size === q.length && isMust(q[1]); }), '홈도 2편을 이어서 권한다', await txt(n, '.feat'));
  await n.locator('.feat').click(); await n.waitForSelector('.exs .ex'); ok(/분류 평가 지표/.test(await txt(n, '.next')) && /이전 글: 포아송·음이항 회귀$/.test(await n.getByRole('button', { name: /이전 글/ }).textContent()), '2편 다음은 필수 글, 이전은 1편'); await n.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await n.getByRole('button', { name: /다 읽었어요/ }).click(); await n.evaluate(() => { bookId = null; go('home'); }); await n.waitForTimeout(150); ok(await n.evaluate(() => isMust(readingQueue()[0])), '두 편을 읽으면 필수 글로', await txt(n, '.feat')); noErr(n);
  // 4. 다른 화면의 연결
  await c.evaluate(() => go('roadmap')); ok(/필수 0|필수 \d+ \/ \d+/.test(await txt(c, '#view')) && await c.evaluate(() => counts(CONCEPTS.filter(isMust)).total) === 68, '로드맵은 주제 68개(관문 포함)로 센다'); await c.evaluate(() => go('log')); ok(/진도필수 68개 중 \d+개 완료 · 계획대로면/.test(await txt(c, '#view')), '학습 기록 말'); await c.evaluate(() => openMethod(Object.keys(BY_ID).length && 'did')).catch(() => 0); noErr(c);
  console.log('BAD', bad); await b.close(); process.exit(bad ? 1 : 0); })();
