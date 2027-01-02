// AI 튜터 흐름: 첫 말, 버튼 4개와 더보기, 보내는 글(지침·연습 문제·내 답), 예전 대화 유지
// 실행: node t_tutor.js <너비> [캡처 앞이름]  (site/에서 8791 서버, 스크래치패드 폴더에서)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), L = path.resolve('v83/lib'), PR = process.env.PRETENDARD;
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
const W = +process.argv[2] || 1280, SHOT = process.argv[3]; let bad = 0; const ok = (c, t, x) => { if (!c) bad++; console.log(c ? 'ok ' : 'BAD', t, c ? '' : JSON.stringify(x === undefined ? null : x).slice(0, 500)); };
(async () => { const b = await chromium.launch();
  const mk = async (ai, old) => { const cx = await b.newContext({ viewport: { width: W, height: W < 500 ? 844 : 900 }, deviceScaleFactor: SHOT ? 2 : 1 }), p = await cx.newPage(); p.errs = []; p.setDefaultTimeout(6000); p.on('pageerror', e => p.errs.push(e.message));
    await p.route(/jsdelivr/, r => { const f = PR + '/' + decodeURI(r.request().url().split('/variable/')[1]).replace('.min.css', '.css'); return fs.existsSync(f) ? r.fulfill({ path: f, contentType: /css$/.test(f) ? 'text/css' : 'font/woff2', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
    await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
    await p.addInitScript(([ai, old]) => { for (const k in old || {}) if (!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(old[k]));
      if (ai) { window.__sent = []; const A = ['어느 부분까지는 됐는지 볼게요. `WHERE`와 `SELECT` 중에 **먼저 처리되는 쪽**은 어디일까요?', '좋아요. 그러면 `fee`라는 이름은 언제 만들어질까요?']; let n = 0; window.claude = { use: async k => k === 'sample' ? async (h, o) => { window.__sent.push(JSON.parse(JSON.stringify(h))); const t = A[n++ % 2]; o && o.onText && o.onText({ text: t, delta: t }); await new Promise(r => setTimeout(r, 60)); return { text: t, truncated: false }; } : null }; } }, [ai, old]);
    await p.goto('http://localhost:8791/'); await p.waitForTimeout(900); return p; };
  const btn = (x, t) => x.getByRole('button', { name: t, exact: true }), T = p => p.locator('.tutor'), over = p => p.evaluate(() => document.scrollingElement.scrollWidth - innerWidth), snap = async (p, n) => { if (SHOT) { await p.mouse.move(2, 2); await p.waitForTimeout(200); await p.screenshot({ path: `${SHOT}-${n}-${W}.png` }); } };
  const last = p => p.evaluate(() => window.__sent[window.__sent.length - 1]), vis = l => l.evaluateAll(a => a.filter(x => x.offsetParent).map(x => x.textContent));

  // 1. 교재에서 막혀서 튜터로: 문제와 내 답이 같이 간다
  const p = await mk(true); await p.evaluate(() => openBook('q1-select')); await p.waitForSelector('.exs .ex'); const ex = k => p.locator('.exs .ex').nth(k);
  ok(/한 줄로 설명해요/.test(await p.locator('.how').textContent()), '이렇게 공부해요에 한 줄 설명 단계'); if (SHOT) { await p.locator('.how').scrollIntoViewIfNeeded(); await p.locator('.how').screenshot({ path: `${SHOT}-공부법-${W}.png` }); }
  await ex(0).locator('textarea').fill('SELECT COUNT(*) FROM txns'); await btn(ex(0), '풀이 보기').click(); await btn(ex(0), '맞았어요').click(); await ex(1).locator('textarea').fill('이름이 틀려서'); await btn(ex(1), '풀이 보기').click(); await btn(ex(1), '틀렸어요').click();
  await btn(p.locator('.how'), '튜터에게 묻기').click(); await p.waitForTimeout(300);
  ok(await p.textContent('h1') === 'AI 튜터', '제목은 AI 튜터'); ok(await p.locator('.tutor .empty h2').textContent() === '어디서 막혔어요?', '첫 말');
  const box = await p.locator('.tutor .empty h2').boundingBox(); ok(box.y > 60 && box.y < 420, '첫 말이 처음 화면에 보인다', box); ok(await over(p) <= 0, '옆으로 안 넘친다'); await snap(p, '첫화면');
  ok((await vis(p.locator('.quick button'))).join() === '더보기', '시작 전에는 더보기만 보인다', await vis(p.locator('.quick button')));
  const ta = p.locator('#tutorInput'); await btn(T(p), '문제에서 막혔어요').click(); ok(/^연습 문제 1\.1\.7-2번에서 막혔어요\.\n여기까지 해 봤어요: $/.test(await ta.inputValue()), '틀린 문제 번호를 적어 준다', await ta.inputValue());
  await btn(T(p), '본문이 이해가 안 돼요').click(); ok(await ta.inputValue() === '이 문장이 이해가 안 돼요: ', '고른 말을 바꿀 수 있다'); await p.reload(); await p.waitForTimeout(900); await p.evaluate(() => openTutor('q1-select')); await p.waitForTimeout(300); ok(await ta.inputValue() === '이 문장이 이해가 안 돼요: ', '쓰던 말이 새로고침해도 남는다'); await btn(T(p), '문제에서 막혔어요').click(); ok(/1\.1\.7-2번에서/.test(await ta.inputValue()), '새로고침한 뒤에도 고른 말을 바꿀 수 있다', await ta.inputValue()); await ta.press('End'); await ta.pressSequentially('별칭 문제 같아요');
  await btn(T(p), '코드에서 오류가 나요').click(); ok(/별칭 문제 같아요/.test(await ta.inputValue()), '이미 쓴 말은 안 지운다'); await btn(T(p), '보내기').click(); await p.waitForTimeout(400);
  let m = (await last(p))[0].content; ok(/어디서 막혔어요\?"라고 물었다/.test(m) && /힌트 하나나 질문 하나/.test(m) && !/워크플로우/.test(m) && !/1단계\(개념\)/.test(m), '새 지침이 간다'); ok(/1\.1\.7-2 \[해석\]/.test(m) && /학습자가 쓴 답: 이름이 틀려서/.test(m) && /스스로 채점: 틀림/.test(m) && /스스로 채점: 맞음/.test(m), '연습 문제와 내 답이 간다'); ok(/별칭 문제 같아요$/.test(m), '내 말이 마지막에 간다'); console.log('    보낸 글자 수', m.length);
  ok((await vis(p.locator('.quick button'))).join() === '힌트 하나만 더,내 답 봐줘,더 쉽게 설명해줘,문제 내줘,더보기', '버튼 4개와 더보기', await vis(p.locator('.quick button'))); ok(await over(p) <= 0, '대화 화면 안 넘친다'); await snap(p, '대화');
  await ta.fill('WHERE가 먼저예요'); await btn(T(p), '내 답 봐줘').click(); await p.waitForTimeout(400); m = await last(p); ok(m[m.length - 1].content === '내 답 봐줘.\n\nWHERE가 먼저예요' && await ta.inputValue() === '', '쓴 답과 함께 보낸다', m[m.length - 1]);
  // 더보기: 예전 버튼이 모두 남아 있고 예전과 같은 말을 보낸다
  const more = p.locator('.quick-more'); await btn(T(p), '더보기').click(); ok(await more.isVisible(), '더보기가 열린다'); await snap(p, '더보기'); const mb = await more.boundingBox(), tb = await T(p).boundingBox(); ok(mb.y >= tb.y - 1 && mb.x >= 0 && mb.x + mb.width <= W, '더보기가 상자 안에 있다', [mb, tb]);
  const names = await vis(more.locator('button')); ok(names.length === 12 && ['모의 면접', '한 장 리포트 채점', '분석 요청 받기', '연습 데이터 만들어줘', '근거 채점', '세션 4줄 요약', '실습 과제 내줘', '내 코드 리뷰'].every(x => names.includes(x)), '교재에서 부르는 버튼이 모두 있다', names);
  await p.keyboard.press('Escape'); ok(!await more.isVisible(), 'Esc로 닫힌다'); await btn(T(p), '더보기').click(); await btn(more, '모의 면접').click(); await p.waitForTimeout(400); m = await last(p); ok(m[m.length - 1].content === '지금부터 모의 면접을 해줘. [모의 면접] 규칙을 따라 첫 질문 하나만 해줘.', '모의 면접은 예전과 같은 말', m[m.length - 1]);
  await p.reload(); await p.waitForTimeout(900); await p.evaluate(() => openTutor('q1-select')); await p.waitForTimeout(300); ok(await p.locator('.msg.user').count() === 3, '새로고침해도 대화가 남는다'); ok(!p.errs.length, '오류 없음', p.errs);

  // 2. 튜터를 바로 열기(교재를 안 연 상태), 과제, 예전 대화
  const o = await mk(true, { 'da-chat-q1-agg': [{ role: 'user', content: "'집계' 학습을 시작할게. 1단계(개념)부터 진행해줘." }, { role: 'assistant', content: '예전 답이에요' }] });
  await o.evaluate(() => openTutor('q2-ab')); await btn(T(o), '막힌 곳은 없어요. 문제 내줘').click(); await o.waitForTimeout(900); m = (await last(o))[0].content; ok(/\[연습 문제와 내 답\]/.test(m) && /문제 내줘$/.test(m), '교재를 안 열어도 연습 문제를 안다');
  await o.evaluate(() => openTutor('q1-agg')); await o.waitForTimeout(300); ok(/예전 답이에요/.test(await T(o).textContent()), '예전 대화가 그대로 보인다');
  const task = await o.evaluate(() => CONCEPTS.find(c => IS_TASK(c)).id); await o.evaluate(x => openTutor(x), task); await o.waitForTimeout(300); ok(await btn(T(o), '아직 시작 전이에요. 과제 내줘').isVisible(), '과제는 과제 말로 시작한다'); await btn(T(o), '아직 시작 전이에요. 과제 내줘').click(); await o.waitForTimeout(500); m = (await last(o))[0].content; ok(/실습 과제 내줘$/.test(m), '과제를 부탁한다'); ok(!o.errs.length, '오류 없음', o.errs);
  // 3. 지침 크기: 모든 글에서 너무 길지 않은가
  const big = await o.evaluate(async () => { for (const q of QUARTERS) await loadBook(q.id); const A = BOOK_SECS.filter(c => !c.of).map(c => [(RULES + conceptContext(c)).length, c.id]).sort((a, b) => b[0] - a[0]); return [A.length, A[0], A[Math.floor(A.length / 2)]]; }); ok(big[1][0] < 26000, '보내는 글이 너무 길지 않다', big); console.log('    글자 수(글 수, 최대, 중간)', JSON.stringify(big));
  // 4. AI 연결이 없을 때
  const f = await mk(false); await f.evaluate(() => openTutor('q1-select')); await f.waitForTimeout(300); ok(await f.locator('.note.warn').isVisible() && await btn(T(f), '문제에서 막혔어요').isDisabled() && await btn(T(f), '교재 읽기').isEnabled(), 'AI가 없으면 안내하고 버튼을 잠근다'); ok(await over(f) <= 0, '안 넘친다'); await snap(f, '연결없음'); ok(!f.errs.length, '오류 없음', f.errs);
  console.log(W, 'BAD', bad); await b.close(); })().catch(e => { console.log('BAD 멈춤', e.message.slice(0, 600)); process.exit(1); });
