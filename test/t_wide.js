const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  await p.goto('http://127.0.0.1:8765/' + (process.argv[3] || 'index.html') + '#book'); await p.waitForTimeout(800);
  await p.evaluate(id => openConcept(id), process.argv[2]); await p.waitForTimeout(800);
  console.log(await p.evaluate(() => { const r = []; document.querySelectorAll('.codewrap *').forEach(e => { const b = e.getBoundingClientRect(); if (b.right > innerWidth + 1) r.push(e.tagName + '.' + e.className + ' w=' + Math.round(b.width) + ' ' + (e.innerText || '').slice(0, 80).replace(/\n/g, '⏎')); }); return [document.scrollingElement.scrollWidth - innerWidth, r.slice(0, 8)]; }));
  await b.close();
})();
