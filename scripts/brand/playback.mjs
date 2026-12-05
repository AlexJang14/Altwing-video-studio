// Actual local MP4 playback/phone-sized screenshots, not a separate web-player deliverable.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
import crypto from 'node:crypto';
const folder=process.env.BRAND_DELIVERY_DIR||'work/brand/deliverables',base=process.env.BRAND_PLAYBACK_URL||'http://127.0.0.1:8124/';
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']});
const specs=[{name:'the-last-wing-ep01-altwing-branded-final.mp4',duration:70,seeks:[.7,2,14.5,16,22,49.5,55,57,63.5,67.52,69.9]},{name:'meet-wangdoo-discover-your-wing-promo.mp4',duration:20,seeks:[.7,4.5,7.8,9.8,13.5,18.5]}];
const results=await Promise.all(specs.map(async spec=>{
 const result={file:spec.name,mediaSHA256:crypto.createHash('sha256').update(fs.readFileSync(`${folder}/${spec.name}`)).digest('hex'),browser:browser.version(),viewport:{width:360,height:640},humanAudioAudition:false,consoleErrors:[],externalRequests:[],screenshots:[],status:'RUNNING'};
 const context=await browser.newContext({viewport:result.viewport,deviceScaleFactor:1});
 await context.route('**/*',async r=>{if(!r.request().url().startsWith(base)){result.externalRequests.push(r.request().url().split('?')[0]);await r.abort();}else await r.continue();});
 const page=await context.newPage();page.on('pageerror',e=>result.consoleErrors.push(e.message));
 try{
  await page.goto(base);
  result.playback=await page.evaluate(async spec=>{
   const response=await fetch(spec.name);if(!response.ok)throw Error('MP4 fetch failed');const blob=await response.blob();
   const video=document.createElement('video');video.muted=true;video.playsInline=true;video.src=URL.createObjectURL(blob);video.style.cssText='display:block;width:100vw;height:100vh;object-fit:contain;';document.body.style.cssText='margin:0;background:#101216;overflow:hidden;';document.body.replaceChildren(video);
   await new Promise((resolve,reject)=>{video.onloadedmetadata=resolve;video.onerror=()=>reject(Error(video.error?.message||'Metadata failed'));});
   const start=performance.now();let callbacks=0;function count(){callbacks++;video.requestVideoFrameCallback(count);}video.requestVideoFrameCallback(count);
   const ended=new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Playback timed out')),(spec.duration+40)*1000);video.onended=()=>{clearTimeout(timer);resolve();};video.onerror=()=>reject(Error(video.error?.message||'Playback failed'));});await video.play();await ended;
   const quality=video.getVideoPlaybackQuality();return {ended:video.ended,duration:video.duration,width:video.videoWidth,height:video.videoHeight,currentTime:video.currentTime,elapsedSeconds:(performance.now()-start)/1000,totalVideoFrames:quality.totalVideoFrames,droppedVideoFrames:quality.droppedVideoFrames,presentedCallbacks:callbacks,error:video.error?.message||null};
  },spec);
  if(!result.playback.ended||Math.abs(result.playback.duration-spec.duration)>.05||result.playback.width!==1080||result.playback.height!==1920)throw Error('Actual MP4 playback failed');
  for(const t of spec.seeks){const frame=await page.evaluate(async t=>{const v=document.querySelector('video');await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Seek timeout')),10000);v.onseeked=()=>{clearTimeout(timer);resolve();};v.currentTime=t;});await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));const c=document.createElement('canvas');c.width=360;c.height=640;c.getContext('2d').drawImage(v,0,0,360,640);return {actualTime:v.currentTime,png:c.toDataURL('image/png').split(',')[1]};},t);const name=spec.duration===70?`phone-episode-${t}.png`:`phone-promo-${t}.png`;fs.writeFileSync(`${folder}/${name}`,Buffer.from(frame.png,'base64'));result.screenshots.push({file:name,requestedTime:t,actualTime:frame.actualTime,method:'Actual Chromium-decoded video frame read through Canvas at 360 x 640; avoids stale headless compositor screenshots'});}
  if(result.consoleErrors.length||result.externalRequests.length)throw Error('Unexpected browser error or external request');result.status='PASS';
 }catch(e){result.status='FAIL';result.error=String(e.stack||e);process.exitCode=1;}finally{await context.close();}
 return result;
}));
await browser.close();fs.writeFileSync(`${folder}/browser-playback-verification.json`,JSON.stringify({status:results.every(r=>r.status==='PASS')?'PASS':'FAIL',method:'Complete real-time playback of both actual exports plus requested seeks and phone-sized decoded-frame images in headless Chromium; no human audio audition',results},null,2)+'\n');console.log(JSON.stringify(results));
