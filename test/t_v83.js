// 사용: node test/t_v83.js <book|concept|shot> <너비> ids...  (라이브러리는 v83/lib 의 npm 사본으로 연결)
const { chromium } = require('playwright'); const path = require('path');
const L = path.resolve('v83/lib'); const [mode, W, ...ids] = process.argv.slice(2);
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
(async () => {
  const b = await chromium.launch(); const open = async (port) => {
    const p = await b.newPage({ viewport: { width: +W, height: 844 } }); p.errs = [];
    p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type()==='error' && !/Failed to load/.test(m.text())) p.errs.push(m.text()); });
    await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
    await p.goto(`http://127.0.0.1:${port}/index.html`); await p.waitForTimeout(1200); return p; };
  if (mode === 'shot') {
    for (const [port, tag] of [[8766,'old'],[8765,'new']]) { const p = await open(port);
      for (const id of ['q4-did','q4-pfpolicy']) { await p.evaluate(i => openBook(i), id); await p.waitForTimeout(2500);
        const top = await p.evaluate(() => { const x=[...document.querySelectorAll('.chap h3')].find(e=>/두 번 빼기|이 트랙에서/.test(e.textContent)); return Math.round(x.getBoundingClientRect().top + scrollY); });
        console.log(tag, W, id, '본문 시작 px', top); await p.screenshot({ path: `v83/${tag}_${W}_${id}.png` }); }
      if (tag==='new') { await p.evaluate(() => openBook('q1-pffirst')); await p.waitForTimeout(2500); await p.screenshot({ path:`v83/first_${W}.png`, fullPage:true });
        console.log(await p.evaluate(() => [...document.querySelectorAll('.chap-head')].map(e=>e.innerText).join()));
        const g = p.locator('details.goals summary'); if (await g.count()) { await g.click(); console.log('goals li', await p.locator('details.goals li:visible').count()); }
        await p.evaluate(() => openBook('q4-pfpolicy')); await p.waitForTimeout(2000); await p.evaluate(()=>[...document.querySelectorAll('.chap h3')].find(e=>/현실에 더/.test(e.textContent)).scrollIntoView()); await p.screenshot({ path:`v83/noisy_${W}.png` });
        await p.evaluate(()=>[...document.querySelectorAll('.chap h3')].find(e=>/해결안: 언제/.test(e.textContent)).scrollIntoView({block:'end'})); await p.screenshot({ path:`v83/noisy2_${W}.png` });
        await p.evaluate(() => go('home')); await p.waitForTimeout(500); console.log(await p.evaluate(() => document.querySelector('.note').innerText)); console.log('errs', p.errs); }
    } } else {
    const p = await open(8765); let bad = 0;
    for (const id of ids) { p.errs.length = 0; await p.evaluate(([i,m]) => m==='book'?openBook(i):openConcept(i), [id, mode]); await p.waitForTimeout(1500);
      const r = await p.evaluate(() => ({ over: document.scrollingElement.scrollWidth - innerWidth, img: [...document.images].filter(i=>i.complete&&!i.naturalWidth).length, raw: [...document.querySelectorAll('.chap p')].filter(e=>/^\s*#{2,}|\*\*|\$\$/.test(e.textContent)).map(e=>e.textContent.slice(0,80)), math: document.querySelectorAll('mjx-container').length, len: document.body.innerText.length }));
      if (r.over>0||r.img||r.raw.length||p.errs.length||r.len<800) { bad++; console.log('BAD', id, JSON.stringify(r), p.errs); } }
    console.log(mode, W, 'checked', ids.length, 'bad', bad);
  } await b.close(); })();
