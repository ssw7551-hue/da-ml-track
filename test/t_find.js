const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  for (const id of process.argv.slice(2)) {
    await p.evaluate(id => openConcept(id), id); await p.waitForTimeout(600);
    const all = p.getByRole('button', { name: '모두 펼치기' }); if (await all.count()) { await all.first().click(); await p.waitForTimeout(300); }
    const t = await p.evaluate(() => document.querySelector('main').innerText);
    const re = /olist|Olist|Online Retail|TLC|tripdata|Bike|Kaggle|Lending|review_comment|포르투갈/g; let m;
    while ((m = re.exec(t))) console.log(id, '>>', t.slice(Math.max(0, m.index - 120), m.index + 80).replace(/\n/g, '⏎'));
  }
  await b.close();
})();
