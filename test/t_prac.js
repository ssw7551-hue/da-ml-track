const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  const want = {"q2-sqldrill":"QUALIFY rn|generate_series","q2-ttest":"44_700","q2-chisq":"revisit_7","q2-srm":"ab.version","q3-linreg":"make_card_region","q3-logit":"make_guarantee","q3-surv":"사고까지","q3-ts":"holt","q3-anom":"make_kcard","q3-predint":"K1 월","q1-model":"make_kcard"};
  for (const [id, pat] of Object.entries(want)) {
    await p.evaluate(id => openConcept(id), id); await p.waitForTimeout(600);
    const all = p.getByRole('button', { name: '모두 펼치기' }); if (await all.count()) { await all.first().click(); await p.waitForTimeout(300); }
    const t = await p.evaluate(() => document.querySelector('main').innerText);
    console.log(id, new RegExp(pat).test(t), /olist|DA마켓|Telco|Bike|Cookie|cookie_cats|gate_30/.test(t));
  }
  console.log('errs', errs);
  await b.close();
})();
