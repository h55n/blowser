import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
const origin=new URL(process.env.FIXTURE_URL);
assert.equal(origin.protocol,'http:');assert.equal(origin.hostname,'127.0.0.1');assert.ok(origin.port);
const browser=await chromium.launch({executablePath:process.env.CHROME,headless:true,chromiumSandbox:true,timeout:10000});
const context=await browser.newContext({viewport:{width:800,height:500},serviceWorkers:'block'});
const requests=[],denied=[],outcomes=[];
await context.route('**/*',route=>{const u=new URL(route.request().url());if(u.origin!==origin.origin){denied.push(u.origin);return route.abort();}requests.push(u.pathname);return route.continue();});
const page=await context.newPage();page.setDefaultTimeout(5000);
const url=new URL('/media',origin).href;
const sample=async(name,f)=>{try{outcomes.push({name,ok:true,result:await f()});}catch(e){outcomes.push({name,ok:false,error:String(e)});}};
try {
 await sample('pause, resume, end, restart',async()=>{
  const response=await page.goto(url);assert.equal(response.status(),200);
  const data=await page.locator('#clip').evaluate(async v=>{
   const canvas=document.createElement('canvas');canvas.width=16;canvas.height=16;const ctx=canvas.getContext('2d');
   const rgb=()=>{ctx.drawImage(v,0,0,16,16);return [...ctx.getImageData(0,0,1,1).data].slice(0,3);};
   const framePause=()=>new Promise((resolve,reject)=>{let t=setTimeout(()=>{v.cancelVideoFrameCallback(id);reject(new Error('frame timeout'));},5000);const id=v.requestVideoFrameCallback((_,m)=>{clearTimeout(t);v.pause();resolve({at:v.currentTime,mediaTime:m.mediaTime,pixel:rgb(),paused:v.paused});});v.play().catch(e=>{clearTimeout(t);v.cancelVideoFrameCallback(id);reject(e);});});
   const first=await framePause();await new Promise(r=>setTimeout(r,300));const pauseAfter=v.currentTime;
   const end=await new Promise((resolve,reject)=>{const t=setTimeout(()=>{v.removeEventListener('ended',done);reject(new Error('ended timeout'));},6000);function done(){clearTimeout(t);resolve({at:v.currentTime,pixel:rgb(),ended:v.ended,duration:String(v.duration)});}v.addEventListener('ended',done,{once:true});v.play().catch(e=>{clearTimeout(t);v.removeEventListener('ended',done);reject(e);});});
   const restarted=await framePause();return {first,pauseAfter,end,restarted,width:v.videoWidth,height:v.videoHeight,muted:v.muted};
  });
  const red=rgb=>rgb[0]>200&&rgb[1]<40&&rgb[2]<40;const blue=rgb=>rgb[2]>200&&rgb[0]<40&&rgb[1]<40;
  console.log(JSON.stringify({rawPlayback:data}));assert.ok(red(data.first.pixel));assert.ok(data.first.paused);assert.ok(Math.abs(data.pauseAfter-data.first.at)<0.05);assert.ok(data.end.ended&&blue(data.end.pixel));assert.ok(data.end.at>=1.5);assert.ok(red(data.restarted.pixel)&&data.restarted.at<1);assert.equal(data.width,16);assert.equal(data.height,16);assert.equal(data.muted,true);return data;
 });
 await sample('seek into blue interval',async()=>{
  const response=await page.goto(url);assert.equal(response.status(),200);await page.waitForFunction(()=>document.querySelector('#clip').readyState>=2);
  const data=await page.locator('#clip').evaluate(async v=>{
   const duration=String(v.duration);const ranges=Array.from({length:v.seekable.length},(_,i)=>[v.seekable.start(i),v.seekable.end(i)]);
   if(!Number.isFinite(v.duration)||!ranges.some(r=>r[0]<=1.25&&r[1]>=1.25))return {duration,ranges,available:false};
   v.pause();await new Promise((resolve,reject)=>{const t=setTimeout(()=>{v.removeEventListener('seeked',done);reject(new Error('seek timeout'));},4000);function done(){clearTimeout(t);resolve();}v.addEventListener('seeked',done,{once:true});v.currentTime=1.25;});
   const canvas=document.createElement('canvas');canvas.width=16;canvas.height=16;const ctx=canvas.getContext('2d');ctx.drawImage(v,0,0,16,16);
   return {duration,ranges,available:true,at:v.currentTime,pixel:[...ctx.getImageData(0,0,1,1).data].slice(0,3)};
  });
  console.log(JSON.stringify({rawSeek:data}));assert.equal(data.available,true,'finite duration/seek range unavailable');assert.ok(Math.abs(data.at-1.25)<0.25);assert.ok(data.pixel[2]>200&&data.pixel[0]<40&&data.pixel[1]<40);return data;
 });
 assert.deepEqual(denied,[]);assert.ok(requests.includes('/media/sample.webm'));
}finally{await context.close();await browser.close();console.log(JSON.stringify({outcomes,requests,denied},null,2));}
assert.ok(outcomes.every(x=>x.ok),'reference media case failed');
