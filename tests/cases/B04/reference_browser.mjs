import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
const origin=new URL(process.env.FIXTURE_URL);
assert.equal(origin.protocol,'http:');assert.equal(origin.hostname,'127.0.0.1');assert.ok(origin.port);
const browser=await chromium.launch({executablePath:process.env.CHROME,headless:true,chromiumSandbox:true,timeout:10000});
const context=await browser.newContext({viewport:{width:800,height:500},serviceWorkers:'block'});
const requests=[],denied=[];
await context.route('**/*',async route=>{
 const u=new URL(route.request().url());
 if(u.origin!==origin.origin){denied.push(u.origin);return route.abort();}
 requests.push(u.pathname);return route.continue();
});
const page=await context.newPage();page.setDefaultTimeout(5000);
const go=async path=>{const r=await page.goto(new URL(path,origin).href);assert.equal(r.status(),200);};
const outcomes=[];async function test(name,f){try{await f();outcomes.push({name,ok:true});}catch(error){outcomes.push({name,ok:false,error:String(error)});}}
try {
 await test('multilingual form and focus',async()=>{
  const before=requests.length;await go('/form');await page.locator('#name').focus();
  await page.keyboard.insertText('नमस्ते hello العربية');await page.keyboard.press('Tab');
  assert.equal(await page.evaluate(()=>document.activeElement.id),'note');await page.keyboard.insertText('स्थानीय note');
  await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.id),'ok');await page.keyboard.press('Enter');
  assert.equal(await page.locator('#name').inputValue(),'नमस्ते hello العربية');assert.equal(await page.locator('#note').inputValue(),'स्थानीय note');assert.equal(await page.locator('#status').textContent(),'Saved locally');
  assert.equal(requests.slice(before).filter(x=>x==='/form').length,1);
 });
 await test('counter persistent state',async()=>{
  const before=requests.length;await go('/app');assert.equal(await page.locator('#count').textContent(),'0');await page.locator('#increment').click();assert.equal(await page.locator('#count').textContent(),'1');await page.locator('#increment').click();assert.equal(await page.locator('#count').textContent(),'2');assert.equal(requests.slice(before).filter(x=>x==='/app').length,1);
 });
 await test('article scroll and link, table',async()=>{
  const before=requests.length;await go('/article');assert.equal(await page.locator('section').count(),40);await page.mouse.move(300,300);await page.mouse.wheel(0,900);await page.waitForFunction(()=>window.scrollY>0);assert.equal(requests.slice(before).filter(x=>x==='/article').length,1);await page.locator('#next').focus();assert.equal(await page.evaluate(()=>document.activeElement.id),'next');await page.keyboard.press('Enter');await page.waitForURL(new URL('/table',origin).href);assert.equal(await page.locator('tbody tr').count(),100);assert.equal(await page.locator('tbody tr').last().textContent(),'100Sample 10010000');
 });
 await test('grid, RTL, frame and gallery',async()=>{
  await go('/grid');assert.deepEqual(await page.locator('#grid').evaluate(e=>[getComputedStyle(e).gridTemplateColumns,getComputedStyle(e).gap]),['100px 100px','8px']);assert.deepEqual(await page.locator('#inner').evaluate(e=>[getComputedStyle(e).gridTemplateColumns,getComputedStyle(e).gap]),['40px 40px','4px']);
  await go('/rtl');assert.equal(await page.locator('main').getAttribute('dir'),'rtl');await page.locator('#rtl-focus').focus();assert.equal(await page.evaluate(()=>document.activeElement.id),'rtl-focus');
  await go('/frame');assert.equal(await page.frameLocator('#child').locator('#heading').textContent(),'Local field notes');
  await go('/gallery');await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));assert.equal(await page.locator('img').count(),2);assert.deepEqual(await page.locator('img').evaluateAll(es=>es.map(e=>[e.naturalWidth,e.naturalHeight])),[[80,60],[80,60]]);
 });
 await test('media decode',async()=>{
  await go('/media');await page.locator('#clip').evaluate(v=>v.play());await page.waitForFunction(()=>{const v=document.querySelector('#clip');return v.readyState>=2&&v.videoWidth===16&&v.videoHeight===16;});assert.equal(await page.locator('#clip').evaluate(v=>v.muted),true);assert.ok(requests.includes('/media/sample.webm'));
 });
 assert.deepEqual(denied,[]);
} finally {await context.close();await browser.close();console.log(JSON.stringify({origin:origin.origin,outcomes,requests,denied},null,2));}
assert.ok(outcomes.every(x=>x.ok),'fixture reference smoke failed');
