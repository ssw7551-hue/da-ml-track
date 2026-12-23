const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  for (const id of process.argv.slice(2)) {
    await p.evaluate(id => openBook(id), id); await p.waitForTimeout(2500);
    await p.evaluate(async () => { for (const im of document.querySelectorAll('img')) { im.loading = 'eager'; im.scrollIntoView(); await new Promise(r => setTimeout(r, 300)); } });
    await p.waitForTimeout(800);
    console.log(id, await p.evaluate(() => [...document.querySelectorAll('img')].filter(i => !i.src.startsWith('data:')).map(i => [i.getAttribute('src'), i.naturalWidth])));
  }
  await b.close();
})();
