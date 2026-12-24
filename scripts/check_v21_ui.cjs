// Run against a temporary local test server with Playwright and Chrome.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME || '/usr/bin/google-chrome'});
  try {
    const page = await browser.newPage({viewport:{width:1500,height:1000}});
    let cards;
    page.on('response', async response => {
      if (response.url().endsWith('/predictive-matrix') && response.ok())
        cards = (await response.json()).bilingual_cards;
    });
    page.on('console', msg => { if(msg.type()==='error')console.error(msg.text()) });
    page.on('pageerror', e => console.log(e.message));
    await page.goto('http://127.0.0.1:'+process.argv[2]);
    await page.click('#btn-gen');
    await page.waitForSelector('#predictive-matrix-panel',{state:'attached',timeout:150000});
    for (const lang of ['hi','en']) {
      if (await page.evaluate(()=>LANG) !== lang) await page.click('#lang-btn');
      await page.click('#m-predictions');
      const panel = page.locator('#predictive-matrix-panel details details').nth(1);
      await panel.waitFor({state:'attached',timeout:90000});
      await page.click('#m-predictions');
      await page.waitForFunction(()=>document.querySelectorAll('#predictive-matrix-panel details details')[1]?.querySelectorAll('.rule-card').length===20);
      await panel.evaluate(d=>{d.open=true;d.scrollIntoView()});
      await page.waitForFunction(txt=>document.getElementById('predictive-matrix-panel').textContent.includes(txt),Object.values(cards)[0].summary[lang]);
      assert.ok(!(await page.locator('#pm-tbody').textContent()).includes('[object Object]'));
      const contents = await panel.textContent();
      assert.equal(Object.keys(cards).length,20);
      for (const card of Object.values(cards)) assert.ok(contents.includes(card.summary[lang]));
      await panel.screenshot({path:'docs/v21/evidence/v21_ui_predictions_'+lang+'.png'});
      console.log(lang, '20/20 summaries matched');
    }
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
