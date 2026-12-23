const { chromium } = require('playwright');
const MODE = process.argv[2]; const ids = process.argv.slice(3);
(async () => {
  const b = await chromium.launch();
  const res = [];
  for (const w of [390, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    const errs = [];
    p.on('pageerror', e => errs.push('pageerror ' + e.message));
    p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push('console ' + m.text()); });
    await p.goto('http://127.0.0.1:8765/index.html#book');
    await p.waitForTimeout(800);
    for (const id of ids) {
      errs.length = 0;
      await p.evaluate(([id, m]) => m === "book" ? openBook(id) : openConcept(id), [id, MODE]);
      await p.waitForTimeout(MODE === "book" ? 1500 : 700);
      const info = await p.evaluate(() => {
        const sw = document.scrollingElement.scrollWidth, iw = window.innerWidth;
        const imgs = [...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'));
        const wide = [...document.querySelectorAll('main *')].filter(e => e.getBoundingClientRect().right > window.innerWidth + 1 && !e.closest('pre,table,.scroll,.tbl,[style*="overflow"]')).slice(0, 3).map(e => e.tagName + '.' + e.className);
        return { over: sw - iw, imgs, wide, text: document.body.innerText.length };
      });
      // 실습 탭
      let prac = null;
      const btn = p.getByRole('button', { name: /^실습/ }).first();
      if (await btn.count()) { await btn.click(); await p.waitForTimeout(400);
        prac = await p.evaluate(() => ({ pre: document.querySelectorAll('pre').length, over: document.scrollingElement.scrollWidth - window.innerWidth })); }
      res.push({ w, id, ...info, prac, errs: [...errs] });
    }
    await p.close();
  }
  await b.close();
  const bad = res.filter(r => r.over > 0 || r.imgs.length || r.errs.length || (r.prac && r.prac.over > 0));
  console.log(JSON.stringify(bad, null, 1));
  console.log('checked', res.length, 'bad', bad.length);
  console.log(JSON.stringify(res.filter(r=>r.w===390).map(r=>[r.id, r.text, r.prac && r.prac.pre])));
})();
