const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  const want = {"q7-tabular":"make_guarantee","q8-track":"k2-guarantee-pd","q8-rag":"make_kcard","q8-agent":"kcard.db","q8-risk":"ceo60","q8-bigml":"card_region","q7-micro":"신용점수","q8-mixed":"시도 무작위"};
  for (const [id, pat] of Object.entries(want)) {
    await p.evaluate(id => openConcept(id), id); await p.waitForTimeout(600);
    const all = p.getByRole('button', { name: '모두 펼치기' }); if (await all.count()) { await all.first().click(); await p.waitForTimeout(300); }
    const t = await p.evaluate(() => document.querySelector('main').innerText);
    console.log(id, new RegExp(pat).test(t), /\bolist|Olist|DA마켓|Telco|Bike|Cookie|cookie_cats|gate_30/.test(t));
  }
  console.log('errs', errs);
  await b.close();
})();
