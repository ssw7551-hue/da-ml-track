// 학습 확인 흐름: 답 쓰고 풀이 열기, 예상과 실제, 다 읽었어요 → 복습, 날짜 간격, 예전 기록 유지, 계정 저장
// 실행: node t_learn.js <너비>  (site/에서 8791 서버, 스크래치패드 폴더에서)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), L = path.resolve('v83/lib'), PR = process.env.PRETENDARD;
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
const W = +process.argv[2] || 1280, SHOT = process.argv[3]; let bad = 0; const ok = (c, t, x) => { if (!c) bad++; console.log(c ? 'ok ' : 'BAD', t, c ? '' : JSON.stringify(x)); };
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
  const open = async (p, id) => { await p.evaluate(x => openBook(x), id); await p.waitForSelector('.exs .ex'); await p.waitForTimeout(250); };
  const day = async (p, n) => { await p.evaluate(n => localStorage.setItem('test-off', n), n); await p.reload(); await p.waitForTimeout(900); };
  const st = p => p.evaluate(() => JSON.parse(localStorage.getItem('da-track-state-v1')));
  const ex = (p, k) => p.locator('.exs .ex').nth(k), btn = (x, t) => x.getByRole('button', { name: t, exact: true });
  const over = p => p.evaluate(() => document.scrollingElement.scrollWidth - innerWidth);

  // 1. 새로 시작하는 사람
  const p = await mk(); const id = 'q1-select'; await open(p, id);
  ok(await btn(ex(p, 0), '풀이 보기').isDisabled(), '답을 안 쓰면 풀이가 안 열린다');
  ok(await p.locator('.guess .btn').count() === 4, '예상 단추 4개'); await p.locator('.guess').getByRole('button', { name: '3개' }).click();
  await ex(p, 0).locator('textarea').fill('   '); ok(await btn(ex(p, 0), '풀이 보기').isDisabled(), '빈칸만 쓰면 안 열린다');
  await ex(p, 0).locator('textarea').fill('SELECT COUNT(*) FROM txns'); await btn(ex(p, 0), '풀이 보기').click(); ok(await ex(p, 0).locator('.ans').isVisible(), '한 줄 쓰면 열린다');
  ok(!await p.locator('.guess-out').isVisible(), '세 문제 전에는 결과가 안 나온다'); await btn(ex(p, 0), '맞았어요').click();
  ok(await p.locator('.guess .btn').first().isDisabled(), '풀기 시작하면 예상을 못 바꾼다');
  if (SHOT) await p.locator('.exs').screenshot({ path: `${SHOT}-문제-${W}.png` });
  await btn(ex(p, 1), '모르겠어요').click(); ok(await ex(p, 1).locator('.ans').isVisible() && /틀렸어요/.test(await ex(p, 1).locator('.ex-mark').textContent()), '모르겠어요: 풀이가 열리고 틀린 걸로 적힌다');
  await ex(p, 2).locator('textarea').fill('1개'); await btn(ex(p, 2), '풀이 보기').click(); await btn(ex(p, 2), '틀렸어요').click();
  ok(/예상 3개, 실제 1개/.test(await p.locator('.guess-out').textContent()), '예상과 실제', await p.locator('.guess-out').textContent());
  if (SHOT) await p.locator('.exs').screenshot({ path: `${SHOT}-결과-${W}.png` });
  let s = await st(p); ok(s.progress[id] !== 2 && !s.reviews[id], '다 읽었어요 전에는 완료도 복습도 아니다', s.progress);
  await p.locator('.say textarea').fill('내 말로 쓴 한 줄이에요'); await p.getByRole('button', { name: /다 읽었어요/ }).click(); await p.waitForTimeout(200); s = await st(p);
  const at = (n, t) => { const d = new Date(Date.now() + 0); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + n); return Math.abs(t - d) < 1000; };
  ok(s.progress[id] === 2 && s.reviews[id].step === 0 && at(1, s.reviews[id].due), '다 읽었어요 + 세 문제 = 완료, 내일 복습', s.reviews[id]);
  ok(/완료했어요. 다음 복습은/.test(await p.locator('.read-note').textContent()) && /완료 ✓/.test(await p.locator('.chap-head .meta').textContent()), '아래 안내와 머리글');
  ok(await over(p) <= 0, '옆으로 안 넘친다'); await p.reload(); await p.waitForTimeout(900); await open(p, id);
  ok(await ex(p, 0).locator('textarea').inputValue() === 'SELECT COUNT(*) FROM txns' && /맞았어요/.test(await ex(p, 0).locator('.ex-mark').textContent()) && /예상 3개/.test(await p.locator('.guess-out').textContent()), '새로고침해도 답·채점·예상이 남는다');
  await p.evaluate(() => go('review')); await p.waitForTimeout(200); ok(/오늘은 복습할 개념이 없어요/.test(await p.textContent('h1')), '오늘은 아직 없다');
  // 2. 복습: 틀린 문제부터, 1·3·7·21·60일
  let off = 1; const rv = p.locator('.rev'); await day(p, off); await p.evaluate(() => go('review')); await p.waitForSelector('.rev .ex');
  ok(/1\.1\.\d+-2/.test(await rv.locator('.ex-head').textContent()) && /지난번에 틀린/.test(await rv.textContent()), '틀린 문제부터 나온다', await rv.locator('.ex-head').textContent());
  ok(await rv.locator('textarea').inputValue() === '' && await btn(rv, '풀이 보기').isDisabled(), '복습 답 칸은 비어 있고 풀이는 잠겨 있다'); ok(await over(p) <= 0, '복습 화면 안 넘친다');
  if (SHOT) await p.screenshot({ path: `${SHOT}-복습-${W}.png` });
  await btn(rv, '모르겠어요').click(); ok(!await btn(rv, '맞았어요').isVisible(), '모르겠어요 뒤에는 맞았어요가 없다'); await rv.getByRole('button', { name: /내일 다시 볼게요/ }).click(); await p.waitForTimeout(200);
  ok(/틀렸어요.*다시 나와요/.test(await p.locator('.rev-log').textContent()) && /오늘 복습을 마쳤어요/.test(await p.textContent('h1')), '틀리면 내일 다시'); if (SHOT) await p.screenshot({ path: `${SHOT}-복습끝-${W}.png` });
  const gaps = [], qs = []; for (const g of [0, 3, 7, 21, 60]) { off += g || 1; await day(p, off - 1); await p.evaluate(() => go('review')); await p.waitForTimeout(300); if (g > 1) ok(await rv.count() === 0, `${g}일이 되기 하루 전에는 안 나온다`);
    await day(p, off); await p.evaluate(() => go('review')); await p.waitForSelector('.rev .ex'); qs.push((await rv.locator('.ex-head b').textContent()).split('-')[1]); await rv.locator('textarea').fill('이유까지 쓴 내 답이에요'); await btn(rv, '풀이 보기').click(); await btn(rv, '맞았어요').click(); await p.waitForTimeout(150); s = await st(p); gaps.push(s.reviews[id].step); }
  ok(gaps.join() === '1,2,3,4,5' && s.reviews[id].mastered, '맞으면 3·7·21·60일, 다섯 번이면 장기 기억', gaps); ok(qs.join() === '2,3,4,5,6', '틀린 문제 다음에는 안 푼 문제', qs); ok(!p.errs.length, '오류 없음', p.errs);

  // 3. 예전 기록이 있는 사람
  const far = Date.now() + 5 * 864e5, old = { v: 1, startedAt: '2026-10-01', progress: { 'q1-select': 1, 'q1-agg': 2, 'q1-join': 1 }, reviews: { 'q1-agg': { step: 2, due: far } }, logs: [{ date: '2026-12-01', text: '기록' }], notion: null, book: { read: { 'q1-select': '2026-12-20', 'q1-agg': '2026-12-21', 'q1-join': '2026-12-22', 'q1-dist': '2026-12-23', 'q1-pandas': '2026-12-24' }, notes: { 'q1-agg': '2026-12-21' }, ex: { 'q1-select': [0, 4] }, last: 'q1-select', easy: true, mustOnly: false, myans: { 'q4-scenario#0': '예전 답' } }, proj: {} };
  const o = await mk(old); await open(o, 'q1-select'); s = await st(o);
  ok(JSON.stringify([s.book.read, s.book.notes, s.book.ex, s.reviews, s.progress, s.logs, s.book.myans]) === JSON.stringify([old.book.read, old.book.notes, old.book.ex, old.reviews, old.progress, old.logs, old.book.myans]), '예전 기록이 그대로 남는다', s);
  ok(/전에 풀었어요/.test(await ex(o, 0).locator('.ex-mark').textContent()) && await o.locator('.exs .ex').count() > 4, '예전에 푼 표시와 뒤쪽 문제가 보인다');
  await o.evaluate(() => go('review')); await o.waitForTimeout(200); ok(/읽었지만 복습에 없는 글이 4개/.test(await o.textContent('#view')), '복습에 없는 글 4개 안내'); if (SHOT) await o.screenshot({ path: `${SHOT}-예전기록-${W}.png` });
  await o.getByRole('button', { name: '복습에 넣기' }).click(); s = await st(o); const due = Object.entries(s.reviews).filter(([k]) => k !== 'q1-agg').map(([, r]) => at(1, r.due) ? 1 : at(2, r.due) ? 2 : 0).sort(); ok(due.join() === '1,1,1,2' && s.reviews['q1-agg'].step === 2, '하루 3개씩 나눠 넣고 있던 복습은 안 바뀐다', s.reviews);
  await open(o, 'q1-join'); await o.getByRole('button', { name: '읽음 취소' }).click(); s = await st(o); ok(!s.book.read['q1-join'] && !s.reviews['q1-join'], '읽음 취소하면 복습에서도 빠진다');
  await open(o, 'q1-agg'); await o.getByRole('button', { name: '읽음 취소' }).click(); s = await st(o); ok(s.reviews['q1-agg'].step === 2, '완료한 글은 읽음을 취소해도 복습 기록이 남는다');
  await open(o, 'q4-scenario'); ok(await ex(o, 0).locator('textarea').inputValue() === '예전 답', '예전 시나리오 답이 남는다'); ok(!o.errs.length, '오류 없음', o.errs);

  // 4. 계정 저장: 다른 기기에서 쓴 답과 합친다
  const key = 'data/users/u1/', c = await mk(null, { [key + 'state']: old, [key + 'ans-q1-select']: { a: { 1: '다른 기기에서 쓴 답' }, updated: 5 } });
  await open(c, 'q1-select'); await c.waitForTimeout(300); ok(await ex(c, 1).locator('textarea').inputValue() === '다른 기기에서 쓴 답', '다른 기기의 답이 보인다'); await ex(c, 0).locator('textarea').fill('여기서 쓴 답'); await c.waitForTimeout(1100);
  let D = await c.evaluate(() => window.__db); ok(D[key + 'ans-q1-select'].a[0] === '여기서 쓴 답' && D[key + 'ans-q1-select'].a[1] === '다른 기기에서 쓴 답', '두 답이 합쳐져 계정에 저장된다', D[key + 'ans-q1-select']);
  await btn(ex(c, 0), '풀이 보기').click(); await btn(ex(c, 0), '맞았어요').click(); await c.waitForTimeout(1000); D = await c.evaluate(() => window.__db); ok(D[key + 'state'].book.res['q1-select'][0] === 1 && !JSON.stringify(D[key + 'state']).includes('여기서 쓴 답'), '채점은 기록에, 긴 답은 따로 저장된다'); ok(!c.errs.length, '오류 없음', c.errs);
  console.log(W, 'BAD', bad); await b.close(); })().catch(e => { console.log('BAD 멈춤', e.message.slice(0, 600)); process.exit(1); });
