// 직접 치기 화면: 배지 수, 가리고 써 보기(준비 줄·빈 답·정답·틀린 답), 코딩테스트 펼치기, 넘침, 키 이동
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'); const L = path.resolve('v83/lib'), PR = process.env.PRETENDARD;
const B = JSON.parse(fs.readFileSync('/home/user/da-ml-track/site/book/q'+(process.argv[4]||1)+'.json')); const W = +process.argv[2], SHOT = process.argv[3];
const CT = Object.keys(B).find(k => B[k].ct); const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: 900 }, deviceScaleFactor: 1 }); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.route(/jsdelivr/, r => { const f = PR + '/' + decodeURI(r.request().url().split('/variable/')[1]).replace('.min.css', '.css'); return fs.existsSync(f) ? r.fulfill({ path: f, contentType: /css$/.test(f) ? 'text/css' : 'font/woff2', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
  await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
  await p.goto('http://127.0.0.1:8791/index.html'); await p.waitForTimeout(1000); let bad = 0, T = 0, pre = 0;
  for (const id of Object.keys(B)) { const P = await p.evaluate(i => partIds(i), id), R = []; for (const x of P) { await p.evaluate(i => openBook(i), x); await p.waitForTimeout(300);
    const r = await p.evaluate(async () => { document.querySelectorAll('.chap details').forEach(d => d.open = true); await new Promise(r => setTimeout(r, 60)); const o = { on: document.querySelectorAll('.ty.on').length, off: document.querySelectorAll('.ty:not(.on)').length, plain: 0, bad: [], pre: 0, ct: document.querySelectorAll('.ctbox .ex').length };
      for (const w of [...document.querySelectorAll('.codewrap')].filter(x => x.querySelector('.ty.on'))) { const code = w.querySelector('pre code').textContent, lang = w.querySelector('.codebar span').textContent; w.querySelector('.copy').click(); const ta = w.querySelector('textarea'); if (ta.value) o.pre++;
        const go = () => { w.querySelector('.rew .btn.primary').click(); return w.querySelector('.rew-r').textContent; };
        if (code.startsWith(ta.value.trimEnd()) === false) o.bad.push(['prefix', code.slice(0, 50)]);
        if (!/아직 쓴/.test(go())) o.bad.push(['empty', code.slice(0, 60)]);
        ta.value = code.replace(/  +/g, ' ').replace(/"/g, "'"); if (!/그대로 다/.test(go()) && !/'/.test(code)) o.bad.push(['same', code.slice(0, 60), w.querySelector('.rew-r').textContent.slice(0, 80)]);
        ta.value = code + '\nzzz'; if (!/더 쓴/.test(go())) o.bad.push(['extra', code.slice(0, 50)]);
        ta.value = code.split('\n').slice(0, -1).join('\n') || 'x'; go(); if (!w.querySelector('.rew-r mark') && !/^\s*(#|--)/.test(code.split('\n').pop()) && !/^\W*$/.test(code.split('\n').pop())) o.bad.push(['miss', code.slice(-60)]);
        if (w.scrollWidth > w.clientWidth + 1) o.bad.push(['over', code.slice(0, 40)]);
        w.querySelector('.rew .btn.quiet').click(); if (w.querySelector('pre code').textContent !== code) o.bad.push(['back']); }
      document.querySelectorAll('.ctbox .ex button').forEach(x => x.click()); o.over = document.scrollingElement.scrollWidth - innerWidth; o.off -= document.querySelectorAll('.prep .ty').length; return o; }); R.push(r); }
    const sum = f => R.reduce((a, x) => a + x[f], 0), r = { on: sum('on'), off: sum('off'), pre: sum('pre'), ct: R[R.length - 1].ct, bad: R.flatMap(x => x.bad), over: Math.max(...R.map(x => x.over)) };   // 나눈 글은 편을 모두 더해 원래 표시와 견준다
    const t = B[id].typ; T += r.on; pre += r.pre; if (r.on !== (t.match(/t/g) || []).length || r.off !== (t.match(/c/g) || []).length || r.bad.length || r.over > 0 || r.ct !== (B[id].ct || []).length || errs.length) { bad++; console.log('BAD', id, t, JSON.stringify(r), errs); errs.length = 0; } }
  // 저장: 풀었어요 → 다시 열어도 남는다. 필기 대비 절은 배지가 없다
  await p.evaluate(i => openBook(partIds(i).pop()), CT); await p.waitForTimeout(300); await p.evaluate(() => { document.querySelector('.ctbox').open = true; document.querySelector('.ctbox input').click(); }); await p.waitForTimeout(700); await p.reload(); await p.waitForTimeout(1000); await p.evaluate(i => openBook(partIds(i).pop()), CT); await p.waitForTimeout(500);
  console.log(W, '문제 절', bad, '| 직접 치기', T, '| 준비 줄 있는 것', pre, '| 저장', await p.textContent('.ctbox > summary small'));
  await p.evaluate(() => openExam('n-layer')); await p.waitForTimeout(700); console.log('필기 대비 배지(0이어야 함)', await p.locator('.ty,.ctbox').count());
  if (SHOT) { const q = await b.newPage({ viewport: { width: W, height: 900 }, deviceScaleFactor: 1 }); await q.close(); await p.evaluate(i => openBook(partIds(i).pop()), CT); await p.waitForTimeout(500);
    const w = p.locator('.codewrap:has(.ty.on)').nth(1), full = (await w.locator('pre code').textContent()).split('\n'); await w.locator('.copy').first().click(); const ta = w.locator('textarea');
    const n = (await ta.inputValue()).split('\n').length - 1; await ta.fill(full.slice(0, -1).join('\n')); await w.locator('.btn.primary').click(); await w.scrollIntoViewIfNeeded(); await w.screenshot({ path: SHOT + '_a.png' }); console.log('준비 줄', n);
    await p.locator('.ctbox > summary').click(); await p.waitForTimeout(300); await p.locator('.ctbox').screenshot({ path: SHOT + '_b.png' }); }
  await b.close(); })();
