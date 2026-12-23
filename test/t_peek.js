const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  for (const id of ['q1-olist','q1-kdata']) {
    await p.evaluate(id => openConcept(id), id); await p.waitForTimeout(1500);
    console.log(id, JSON.stringify(await p.evaluate(() => [...document.querySelectorAll('main button, main [role=tab]')].map(b => b.innerText.trim()).filter(Boolean).slice(0, 40))));
    console.log((await p.evaluate(() => document.querySelector('main').innerText)).slice(0, 600));
  }
  await b.close();
})();
