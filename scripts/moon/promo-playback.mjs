// Technical playback of the real exported promo; no separate player product.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
const root='work/moon/deliverables',name='meet-wangdoo-moon-opened-altwing-promo.mp4';
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--autoplay-policy=no-user-gesture-required','--disable-dev-shm-usage']});
let report={file:name,browserVersion:browser.version(),humanAudioAudition:false,method:'Continuous real-time playback of the actual encoded 20-second promotional edit'};
try {
 const page=await browser.newPage();await page.goto(process.env.ALTWING_PROMO_BASE_URL||'http://127.0.0.1:8128/');
 const result=await page.evaluate(async name=>{
  const v=document.createElement('video');v.muted=true;v.playsInline=true;v.src=name;document.body.replaceChildren(v);
  await new Promise((resolve,reject)=>{v.onloadedmetadata=resolve;v.onerror=()=>reject(Error(v.error?.message||'Video failed to load'));});
  const start=performance.now();const ended=new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Promo playback timed out')),40000);v.onended=()=>{clearTimeout(timer);resolve();};v.onerror=()=>{clearTimeout(timer);reject(Error(v.error?.message||'Decode failed'));};});
  await v.play();await ended;const quality=v.getVideoPlaybackQuality();return {ended:v.ended,currentTime:v.currentTime,duration:v.duration,width:v.videoWidth,height:v.videoHeight,elapsedSeconds:(performance.now()-start)/1000,totalVideoFrames:quality.totalVideoFrames,droppedVideoFrames:quality.droppedVideoFrames,error:v.error?.message??null};
 },name);
 Object.assign(report,result);
 if(!result.ended||Math.abs(result.duration-20)>.05||result.width!==1080||result.height!==1920||result.error)throw Error('Actual promotional playback failed');
 report.status='PASS';
}catch(error){report.status='FAIL';report.error=String(error);process.exitCode=1;}
finally{await browser.close();fs.writeFileSync(root+'/promo-playback-verification.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));}
