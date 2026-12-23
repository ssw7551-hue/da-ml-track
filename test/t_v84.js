// 사용: node test/t_v84.js <너비> <조각번호> <조각수>  — 교재 전 절을 열어 별표·넘침·깨진 그림·JS 오류를 본다(접힌 글 포함)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const L = path.resolve('v83/lib'); const [W, K, N] = process.argv.slice(2).map(Number);
const MAP = [[/dompurify/, L+'/dompurify-3.1.6/package/dist/purify.min.js'], [/highlight/, L+'/highlightjs-cdn-assets-11.9.0/package/highlight.min.js'], [/marked/, L+'/marked-12.0.2/package/marked.min.js'], [/mathjax/, L+'/mathjax-3.2.2/package/es5/tex-svg.js']];
const ids = []; for (let q=1;q<=8;q++) ids.push(...Object.keys(JSON.parse(fs.readFileSync(`site/book/q${q}.json`))));
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: 844 }, deviceScaleFactor: 1 }); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error' && !/Failed to load/.test(m.text())) errs.push(m.text()); });
  await p.route(/cdnjs/, r => { const m = MAP.find(x => x[0].test(r.request().url())); return m ? r.fulfill({ path: m[1], contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }) : r.abort(); });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(1200);
  if (K === 0) console.log(JSON.stringify(await p.evaluate(() => ['효과는 **3%p(FDR)**을 봐요', '일반 **굵게** 글', '`a**b(c)**d` 와 **"인용"**은', '```py\nx = (a)**b(c)**d\n```', '<img src=x onerror=alert(1)>**(가)**는'].map(t => md(t).innerHTML.trim())), null, 1));
  let bad = 0, n = 0; for (const id of ids.filter((_, i) => i % N === K)) { errs.length = 0; n++; await p.evaluate(i => openBook(i), id); await p.waitForTimeout(700);
    const r = await p.evaluate(() => { document.querySelectorAll('img').forEach(i => i.loading = 'eager'); const raw = []; const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) { const t = w.currentNode; if (/\*\*/.test(t.data) && !t.parentElement.closest('pre,code,script,style,textarea')) raw.push(t.data.slice(0, 60)); }
      return { over: document.scrollingElement.scrollWidth - innerWidth, raw, md: document.querySelectorAll('.md').length, st: document.querySelectorAll('.md strong').length }; });
    await p.waitForTimeout(250); r.img = await p.evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth).length);
    if (r.over > 0 || r.raw.length || r.img || !r.md || errs.length) { bad++; console.log('BAD', id, JSON.stringify(r), errs); } }
  if (K === 0) { await p.evaluate(() => openBook('q4-did')); await p.waitForTimeout(2000); await p.evaluate(() => [...document.querySelectorAll('.md strong')].find(e => /추정치 한 줄/.test(e.textContent)).scrollIntoView({ block: 'center' })); await p.screenshot({ path: `v84/did_${W}.png` }); }
  console.log(W, 'checked', n, 'bad', bad); await b.close(); })();
