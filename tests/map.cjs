// Optional browser smoke test. Serve the output of python -m forktown.web on localhost.
const {chromium, webkit} = require('playwright');
const assert = require('node:assert/strict');

const origin = process.argv[2] || 'http://127.0.0.1:8000/';
const base = new URL(origin);
const local = ['127.0.0.1','localhost'].includes(base.hostname);

async function inspect(browser, width, lang) {
  const page = await browser.newPage({viewport:{width,height:860},reducedMotion:'reduce'});
  page.setDefaultTimeout(3500);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => {
    if(r.method() !== 'GET' || new URL(r.url()).origin !== base.origin) errors.push(r.url());
  });
  const click = selector => page.locator(selector).click();
  const panel = page.locator('#panel');
  const fit = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'overflow');
  try {
    await page.goto(origin+'?lang='+lang);
    await panel.locator('h2').waitFor();
    assert.equal(await page.locator('html').getAttribute('lang'),lang);
    assert.equal(await page.locator('#motion').getAttribute('aria-pressed'),'false');
    assert(await page.locator('#terrain').evaluate(img=>img.naturalWidth===1200));
    const data = await (await page.request.get(origin+'village.json')).json();
    if(data.founding){
      const next = data.jobOrder.find(k=>!data.roles.includes(k));
      if(next) assert((await panel.innerText()).includes(data.jobs[next][lang][0]));
      assert((await panel.locator('a.primary').getAttribute('href')).endsWith('/issues/'+data.registration));
    }
    await fit();
    for(const light of ['night','day','dusk','auto']){
      const sel='[data-light='+light+']';
      await click(sel);
      assert.equal(await page.locator(sel).getAttribute('aria-pressed'),'true');
    }
    await click('[data-place=bridge]');
    await click('#panel [data-go=wave]');
    if(data.tree){
      await click('#panel [data-go=seed]');
      assert((await panel.innerText()).includes(data.tree[lang]));
    }
    for(const key of ['stores','house','nilo','ada','seed','bridge','jobs','sheep','duck','bell','board']){
      if(key==='seed'&&!data.tree)continue;
      await click('[data-place='+key+']');
      assert.equal(new URL(page.url()).hash,'#'+key);
      if(key==='stores')assert((await panel.innerText()).includes(String(data.stats.food)));
      if(key==='bell' && data.founding)assert(!((await panel.innerText()).includes('Ponteluna')));
      if(key==='board')assert((await panel.locator('a.primary').getAttribute('href')).endsWith(lang==='en'?'proposal.yml':'proposta.yml'));
      await fit();
    }
    await click('nav [href="#journal"]');
    assert.equal(await panel.locator('.events li').count(),data.events.length);
    await page.selectOption('#where','valley');
    await click('#labels');
    await click('#motion');
    await click(lang==='en'?'#it':'#en');
    await panel.locator('h2').waitFor();
    assert.notEqual(await page.locator('html').getAttribute('lang'),lang);
    assert.deepEqual(errors,[]);
    console.log(browser.browserType().name(), width, lang, 'ok');
  } finally {await page.close()}
}

async function ballot(browser){
  const page=await browser.newPage({viewport:{width:360,height:720}});
  const s=await (await page.request.get(origin+'village.json')).json();
  const ballot={number:999,due:'2027-01-20T21:00:00+01:00',
    offer:{title:{it:'Voto di prova'},hint:{it:'Esempio'},options:['A','B','C'].map(it=>({label:{it},effect:{it:'Prova'}}))}};
  await page.route('**/village.json*',r=>r.fulfill({json:{...s,players:11,founding:false,registration:null,poll:ballot}}));
  await page.goto(origin+'#bell');
  assert.equal(await page.locator('#panel h2').textContent({timeout:3000}),'Voto di prova');
  assert.equal(await page.locator('#panel li').count(),3);
  assert((await page.locator('#panel a.primary').getAttribute('href')).endsWith('/issues/999'));
  await page.close();
  console.log('Local ballot preview ok');
}

(async()=>{
  for(const [engine, options] of [[chromium,{channel:process.env.CHROME_CHANNEL||'chrome'}], [webkit,{}]]) {
    const browser=await engine.launch(options);
    try {
      const sizes=local ? [320,390,768,930,1280,1440] : [390,1280];
      for(const width of sizes) await inspect(browser,width,[320,768,1280].includes(width)?'it':'en');
      if(local)await ballot(browser);
    } finally {await browser.close()}
  }
})().catch(err=>{console.error(err);process.exitCode=1});
