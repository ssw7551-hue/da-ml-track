const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  await p.evaluate(id => openConcept(id), process.argv[2]); await p.waitForTimeout(800);
  console.log(await p.evaluate(() => { let e = [...document.querySelectorAll('.codewrap pre')].find(x => x.getBoundingClientRect().right > innerWidth + 1); const r = []; while (e && e !== document.body) { const s = getComputedStyle(e); r.push(e.tagName + '.' + e.className + ' w=' + Math.round(e.getBoundingClientRect().width) + ' disp=' + s.display + ' minw=' + s.minWidth + ' ov=' + s.overflowX); e = e.parentElement; } return r; }));
  await b.close();
})();
