const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 900 } }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html#book'); await p.waitForTimeout(800);
  await p.evaluate(() => openBook('q4-apidatalab')); await p.waitForTimeout(2000);
  console.log('img', await p.evaluate(() => [...document.querySelectorAll('main img')].map(i => [i.getAttribute('src'), i.naturalWidth])));
  console.log('box', await p.evaluate(() => /포폴 체크/.test(document.querySelector('main').innerText)));
  await p.evaluate(() => openBook('q4-scenario')); await p.waitForTimeout(2000);
  const n = await p.locator('textarea[aria-label="내 답"]').count(); console.log('textareas', n);
  await p.locator('textarea[aria-label="내 답"]').first().fill('테스트 답'); await p.waitForTimeout(500);
  await p.reload(); await p.waitForTimeout(800); await p.evaluate(() => openBook('q4-scenario')); await p.waitForTimeout(2000);
  console.log('persist', await p.locator('textarea[aria-label="내 답"]').first().inputValue());
  console.log('must', await p.evaluate(() => MUST.has('q4-scenario') && RAW.some(r => r[0] === 'q4-pfpipe')));
  await p.screenshot({ path: 'test/v80_scn.png', fullPage: false });
  console.log('errs', errs); await b.close();
})();
