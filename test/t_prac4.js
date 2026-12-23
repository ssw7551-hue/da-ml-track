const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  const want = {"q4-did":"make_card_region","q4-rfm":"이탈 위험 단골","q4-text":"memo","q4-spark":"kcard_txns","q4-dbt":"stg_complaints","q4-review":"FakeAnthropic","q4-tsml":"sale","q4-score":"make_guarantee","q4-discrim":"OOT","q4-vintage":"mob_seen","q4-scoremon":"binomtest","q4-ltv":"approved_at","q4-llm":"MemoTag"};
  for (const [id, pat] of Object.entries(want)) {
    await p.evaluate(id => openConcept(id), id); await p.waitForTimeout(600);
    const all = p.getByRole('button', { name: '모두 펼치기' }); if (await all.count()) { await all.first().click(); await p.waitForTimeout(300); }
    const t = await p.evaluate(() => document.querySelector('main').innerText);
    console.log(id, new RegExp(pat).test(t), /olist|Olist|Online Retail|TLC|tripdata|Bike|Kaggle|Lending|review_comment|포르투갈/.test(t));
  }
  console.log('errs', errs);
  await b.close();
})();
