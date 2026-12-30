import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import {setTimeout as delay} from 'node:timers/promises';
import {fileURLToPath,pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
assert.ok(process.env.CHROME,'verified local Chromium executable required');
const server=spawn('python3',['-I',fileURLToPath(new URL('../../fixtures/server.py',import.meta.url)),'--port','0'],{stdio:['ignore','pipe','pipe']});
const lines=createInterface({input:server.stdout,crlfDelay:Infinity});
const events=[],outcomes=[],requests=[],denied=[];
let origin,serverError,stderr='',browser,context,browserVersion;
const exited=new Promise(resolve=>server.once('close',(code,signal)=>resolve({code,signal})));
server.once('error',error=>{serverError=String(error);});
server.stderr.on('data',data=>{stderr=(stderr+String(data)).slice(-2048);});
lines.on('line',line=>{
 try{
  if(!origin){
   const u=new URL(line);
   assert.equal(u.protocol,'http:');assert.equal(u.hostname,'127.0.0.1');
   assert.ok(u.port);assert.equal(u.username,'');assert.equal(u.password,'');
   assert.equal(u.pathname,'/');assert.equal(u.search,'');assert.equal(u.hash,'');
   origin=u;
  }else{
   const event=JSON.parse(line);
   assert.equal(typeof event.route,'string');assert.equal(typeof event.event,'string');
   assert.ok(events.length<256,'fixture event cap');events.push(event);
  }
 }catch(error){serverError=String(error);}
});
async function until(predicate,label,ms=4000){
 const deadline=performance.now()+ms;
 for(;;){
  assert.equal(serverError,undefined);
  assert.equal(server.exitCode,null,'fixture exited');assert.equal(server.signalCode,null);
  if(predicate())return;
  assert.ok(performance.now()<deadline,label);await delay(20);
 }
}
async function run(name,fn){
 try{outcomes.push({name,ok:true,result:await fn()});}
 catch(error){outcomes.push({name,ok:false,error:String(error)});}
}
const expected=Buffer.from('Blowser local sample\n001,amber\n002,blue\n','utf8');
try{
 await until(()=>origin,'fixture startup timeout');
 browser=await chromium.launch({executablePath:process.env.CHROME,headless:true,chromiumSandbox:true,timeout:10000});
 browserVersion=browser.version();
 context=await browser.newContext({viewport:{width:800,height:500},serviceWorkers:'block',acceptDownloads:true});
 await context.route('**/*',route=>{
  const u=new URL(route.request().url());
  if(u.origin!==origin.origin){denied.push(u.origin);return route.abort();}
  requests.push(u.pathname);return route.continue();
 });
 const page=await context.newPage();page.setDefaultTimeout(5000);page.setDefaultNavigationTimeout(5000);
 const url=path=>new URL(path,origin).href;
 const go=async(path,waitUntil='load')=>{const r=await page.goto(url(path),{waitUntil});assert.equal(r.status(),200);assert.equal(r.url(),url(path));return r;};
 const checkArticle=async()=>{assert.equal(page.url(),url('/article'));assert.equal(await page.locator('#heading').textContent(),'Local field notes');assert.equal(await page.locator('section').count(),40);};
 const checkTable=async()=>{assert.equal(page.url(),url('/table'));assert.equal(await page.locator('h1').textContent(),'Measured samples');assert.equal(await page.locator('tbody tr').count(),100);assert.equal(await page.locator('tbody tr').last().textContent(),'100Sample 10010000');};
 await run('link/back/forward/reload',async()=>{
  const pathSequence=[];const record=()=>pathSequence.push(new URL(page.url()).pathname);
  await go('/article');await checkArticle();record();
  await Promise.all([page.waitForURL(url('/table')),page.locator('#next').click()]);await checkTable();record();
  await page.goBack();await checkArticle();record();
  await page.goForward();await checkTable();record();
  assert.equal((await page.reload()).status(),200);await checkTable();record();
  assert.deepEqual(pathSequence,['/article','/table','/article','/table','/table']);
  assert.ok(requests.includes('/article')&&requests.includes('/table'));
  return {pathSequence,finalRows:await page.locator('tbody tr').count()};
 });
 await run('attachment bytes and unchanged page',async()=>{
  await go('/');const before=events.length;
  const [download]=await Promise.all([page.waitForEvent('download',{timeout:5000}),page.getByRole('link',{name:'Download',exact:true}).click()]);
  assert.equal(download.url(),url('/download'));assert.equal(download.suggestedFilename(),'fixture.txt');
  const stream=await download.createReadStream();assert.ok(stream);
  let total=0;const parts=[];
  for await(const chunk of stream){total+=chunk.length;assert.ok(total<=expected.length,'unexpected attachment size');parts.push(chunk);}
  assert.equal(await download.failure(),null);
  assert.deepEqual(Buffer.concat(parts),expected);
  assert.equal(page.url(),url('/'));assert.equal(await page.locator('h1').textContent(),'Fixture index');
  await until(()=>events.slice(before).some(e=>e.route==='/download'&&e.event==='complete'),'missing actual download completion');
  return {suggestedFilename:download.suggestedFilename(),bytes:total};
 });
 await run('interrupt committed slow stream and recover',async()=>{
  const before=events.length;
  await go('/slow','commit');
  await until(()=>events.slice(before).some(e=>e.route==='/slow'&&e.event==='started'),'slow stream did not start');
  await page.waitForFunction(()=>document.body?.innerText.includes('local fixture stream'),null,{timeout:2000});
  assert.ok(!events.slice(before).some(e=>e.route==='/slow'&&e.event==='complete'),'stream completed before cancellation');
  await page.evaluate(()=>window.stop());
  await go('/article');await checkArticle();
  await until(()=>events.slice(before).some(e=>e.route==='/slow'&&e.event==='connection_closed')&&events.slice(before).some(e=>e.route==='/article'&&e.event==='complete'),'server did not observe cancellation and recovery');
  const scoped=events.slice(before).filter(e=>e.route==='/slow'||e.route==='/article');
  assert.deepEqual(scoped.filter(e=>e.route==='/slow').map(e=>e.event),['started','connection_closed']);
  assert.ok(scoped.some(e=>e.route==='/article'&&e.event==='complete'));
  return {serverEvents:scoped,finalURL:page.url()};
 });
 assert.deepEqual(denied,[]);assert.equal(serverError,undefined);assert.ok(browserVersion);
}finally{
 try{if(context)await context.close();}finally{
  try{if(browser)await browser.close();}finally{
   if(server.exitCode===null&&server.signalCode===null)server.kill('SIGTERM');
   let exit=await Promise.race([exited,delay(3000,null,{ref:false})]);
   if(!exit){server.kill('SIGKILL');exit=await Promise.race([exited,delay(1000,null,{ref:false})]);}
   lines.close();
   console.log(JSON.stringify({browserVersion,outcomes,requests,denied,events,serverError,stderr,fixtureExit:exit},null,2));
   assert.ok(exit,'fixture subprocess did not stop');
  }
 }
}
assert.ok(outcomes.length===3&&outcomes.every(o=>o.ok),'reference interaction cases failed');
