// 사용: node test/t_v85.js <너비> <조각> <조각수> [권,권…]  — site를 8765로 띄우고, v83/lib가 있는 폴더에서 실행
// 교재: 별표·넘침·깨진 그림·JS 오류·코드 따라가기 자리. 조각 0은 모음집(펼치기·검색·링크)도 본다.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const L = path.resolve('v83/lib'); const [W, K, N] = process.argv.slice(2, 5).map(Number); const Q = (process.argv[5] || '1,2,3,4,5,6,7,8').split(',');
const SITE = '/home/user/da-ml-track/site';
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
const ids = [], B = {}; for (const q of Q) { const d = JSON.parse(fs.readFileSync(`${SITE}/book/q${q}.json`)); Object.assign(B, d); ids.push(...Object.keys(d)); }
const M = JSON.parse(fs.readFileSync(`${SITE}/book/methods.json`)).items;
const scan = p => p.evaluate(() => { document.querySelectorAll('img').forEach(i => i.loading = 'eager'); const raw = []; const w = document.createTreeWalker(document.querySelector('#view'), 4);
  while (w.nextNode()) { const t = w.currentNode; if (/\*\*|@@[TMC]\d|```|\?\? /.test(t.data) && !t.parentElement.closest('pre,code,script,style,textarea,mjx-container,dt')) raw.push(t.data.slice(0, 60)); if (t.data.includes('`') && t.parentElement.closest('dd')) raw.push(t.data.slice(0, 60)); }
  return { over: document.scrollingElement.scrollWidth - innerWidth, raw, walk: document.querySelectorAll('.chap .md > .cwalk, .chap .md .deep > .cwalk').length, intro: document.querySelectorAll('.intro section').length, merr: document.querySelectorAll('mjx-merror,[data-mjx-error]').length }; });
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: 844 }, deviceScaleFactor: 1 }); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error' && !/Failed to load/.test(m.text())) errs.push(m.text()); });
  await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(1200); let bad = 0, n = 0;
  for (const id of ids.filter((_, i) => i % N === K)) { errs.length = 0; n++; await p.evaluate(i => openBook(i), id); await p.waitForTimeout(700); const r = await scan(p); await p.waitForTimeout(200);
    r.img = await p.evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth).length); const want = (B[id].body.match(/```walk\n/g) || []).length;
    if (r.over > 0 || r.raw.length || r.img || r.merr || errs.length || r.walk !== want || r.intro !== (B[id].use ? 2 : 0)) { bad++; console.log('BAD', id, want, JSON.stringify(r), errs); } }
  let mb = 0; if (N === 1 || K < 3) { const part = N === 1 ? M : M.filter((_, i) => i % 3 === K);
    for (const m of part) { errs.length = 0; await p.evaluate(i => openMethod(i), m.id); await p.waitForTimeout(450); const r = await scan(p);
      const o = await p.evaluate(([id, nsec]) => { const c = document.getElementById('m-' + id); return { open: c.open, h3: c.querySelectorAll('.m-body h3').length, walk: c.querySelectorAll('.cwalk').length, out: c.querySelectorAll('pre.outblock').length, link: [...c.querySelectorAll('.m-body > section:last-child .row:first-of-type button')].length === nsec, top: Math.round(c.getBoundingClientRect().top), merr: c.querySelectorAll('mjx-merror,[data-mjx-error]').length }; }, [m.id, m.secs.length]);
      if (r.over > 0 || r.raw.length || errs.length || !o.open || o.h3 !== 3 || o.walk !== 1 || o.out !== 1 || !o.link || o.merr) { mb++; console.log('BAD 모음집', m.id, JSON.stringify(r), JSON.stringify(o), errs); } }
    if (K === 0) { await p.evaluate(() => go('methods')); await p.waitForTimeout(200); const find = async t => { await p.fill('.m-search', t); return p.evaluate(() => [...document.querySelectorAll('.mcard')].filter(x => !x.hidden && !x.closest('[hidden]')).map(x => x.querySelector('b').textContent)); };
      console.log('검색 연체:', (await find('연체')).join(', ')); console.log('검색 두 지점 비교:', (await find('두 지점 비교')).join(', ')); console.log('검색 없는말:', (await find('ㅁㄴㅇㄹ')).length, await p.isVisible('text=찾는 분석법이 없어요')); console.log('전체:', (await find('')).length);
      await p.evaluate(() => openMethod('did')); await p.waitForTimeout(300); await p.click('#m-did .m-body > section:last-child button'); await p.waitForTimeout(500); console.log('링크 →', await p.textContent('.chap-head h1')); await p.click('text=이중차분 (DID) →'); await p.waitForTimeout(500); console.log('되돌아옴', await p.evaluate(() => current + ' ' + document.getElementById('m-did').open)); } }
  console.log(W, K, '절', n, '문제', bad, '| 모음집 문제', mb); await b.close(); })();
