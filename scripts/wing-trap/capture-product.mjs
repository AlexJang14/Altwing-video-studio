// Authentic public-site capture. Fresh anonymous context, DNT/GPC, no telemetry or data writes.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
const root='public/wing-trap/product',work='work/wing-trap/capture';
fs.mkdirSync(root,{recursive:true});fs.mkdirSync(work,{recursive:true});
const base='http://127.0.0.1:8140';
const record={capturedAtUTC:new Date().toISOString(),origin:'https://altwing.org',captureHost:base,source:'Unmodified published production HTML/assets served through a loopback-only TLS-verifying read-through capture mirror; no DOM or stylesheet substitutions',directBrowserAttempt:'Separate capture-action.mjs records a direct TLS browser probe; this capture uses only a TLS-verifying mirror.',productionSourceReviewedCommit:'Public production assets captured during this revision; see SHA-256 asset manifest',authenticated:false,privatePagesVisited:false,consent:'no',DNT:true,GPC:true,productionWrites:0,requests:[],scenes:[],errors:[]};
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});record.browser=browser.version();
async function context(scale=2){
 const c=await browser.newContext({viewport:{width:540,height:860},deviceScaleFactor:scale,extraHTTPHeaders:{DNT:'1','Sec-GPC':'1'}});
 await c.addInitScript(()=>{localStorage.setItem('altwing-analytics-consent-v1','no');Object.defineProperty(navigator,'doNotTrack',{get:()=> '1'});Object.defineProperty(navigator,'globalPrivacyControl',{get:()=>true});});
 await c.route('**/*',async route=>{const r=route.request(),u=new URL(r.url());const allowed=u.origin===base&&r.method()==='GET'&&!u.pathname.startsWith('/api/')&&!/analytics|beacon|insights|posthog|mixpanel/i.test(u.pathname);record.requests.push({url:u.origin+u.pathname,method:r.method(),allowed});await(allowed?route.continue():route.abort('blockedbyclient'));});
 return c;
}
async function frames(page,name,count,clip,interaction){
 const dir=`${work}/${name}`;fs.mkdirSync(dir,{recursive:true});
 for(let i=0;i<count;i++){
  if(interaction)await interaction(i);
  await page.mouse.move(530,850);
  await page.screenshot({path:`${dir}/${String(i).padStart(3,'0')}.jpg`,type:'jpeg',quality:96,...(clip?{clip}:{}),animations:'allow'});
  await page.waitForTimeout(75);
 }
 const out=`${root}/altwing-${name}-capture.mp4`;
 execFileSync('ffmpeg',['-v','error','-y','-framerate','12','-i',`${dir}/%03d.jpg`,'-r','30','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out]);
 record.scenes.push({name,file:out,framesCaptured:count,captureFPS:12,outputFPS:30,clip:clip||null,sha256:crypto.createHash('sha256').update(fs.readFileSync(out)).digest('hex')});
}
try{
 const c=await context(),page=await c.newPage();page.on('pageerror',e=>record.errors.push(e.message));
 await page.goto(base+'/',{waitUntil:'networkidle'});await page.locator('main:not(.aw-loading)').waitFor();await page.waitForTimeout(800);
 record.homeTitle=await page.title();record.homeHeading=await page.locator('h1').first().innerText();
 await page.locator('.aw-brand').screenshot({path:`${root}/official-altwing-wordmark.png`});
 await page.screenshot({path:`${root}/homepage-authentic.png`});
 await frames(page,'homepage',24);
 await page.goto(base+'/#/match',{waitUntil:'networkidle'});await page.getByRole('button',{name:'Launch WingMatch',exact:true}).waitFor();
 record.matchPrologue=await page.locator('.scenario-prologue').innerText();
 await page.screenshot({path:`${root}/find-my-wing-authentic.png`});
 await frames(page,'find-my-wing',24,null,async i=>{if(i===14){await page.getByRole('button',{name:'Launch WingMatch',exact:true}).click();await page.locator('.scenario-match-shell').waitFor();}});
 record.matchQuestion=await page.locator('.match-question-copy').innerText();
 await page.locator('.scenario-match-shell').evaluate(e=>e.scrollIntoView({block:'start',behavior:'instant'}));
 await page.screenshot({path:`${root}/find-my-wing-scenario.png`});
 await frames(page,'find-my-wing-scenario',42);
 await page.goto(base+'/#/aerospace-build?wing=gnc',{waitUntil:'networkidle'});await page.locator('main:not(.aw-loading)').waitFor();
 for(let i=0;i<7&&!await page.locator('.gnclab').isVisible().catch(()=>false);i++){await page.getByRole('button',{name:'CONTINUE →',exact:true}).click();await page.waitForTimeout(250);}
 await page.locator('.gnclab').waitFor();record.labText=await page.locator('.gnclab').innerText();
 if(!record.labText.includes('Three estimates.')||!record.labText.includes('TRUST RADAR'))throw Error('Actual Lost Sensor controls not found');
 await page.setViewportSize({width:540,height:1400});record.labViewport={width:540,height:1400};
 await page.locator('.gnclab').screenshot({path:`${root}/lost-sensor-full.png`});
 await page.locator('.gnclab-controls').evaluate(e=>window.scrollTo({top:window.scrollY+e.getBoundingClientRect().top-140,behavior:'instant'}));await page.waitForTimeout(250);
 const controls=await page.locator('.gnclab-controls').boundingBox(),estimate=await page.locator('.gnclab-live-estimate').boundingBox();
 const clip={x:Math.max(0,Math.floor(controls.x)-6),y:Math.max(0,Math.floor(controls.y)-12),width:Math.floor((controls.width+12)/2)*2,height:Math.ceil((estimate.y+estimate.height-controls.y+28)/2)*2};
 if(clip.y+clip.height>1400)throw Error('Actual lab capture exceeds viewport');
 await page.screenshot({path:`${root}/lost-sensor-authentic.png`,clip});

 const sliders=page.locator('.gnclab input[type=range]');if(await sliders.count()!==3)throw Error('Expected three genuine sensor-confidence controls');
 record.labInteraction=[];
 await frames(page,'lost-sensor',60,clip,async i=>{
  if(i<28&&i%2===0){await sliders.nth(0).focus();await page.keyboard.press('ArrowLeft');await page.keyboard.press('ArrowLeft');}
  if(i>=30&&i<56&&i%2===0){await sliders.nth(1).focus();await page.keyboard.press('ArrowRight');await page.keyboard.press('ArrowRight');}
  record.labInteraction.push({frame:i,weights:await sliders.evaluateAll(xs=>xs.map(x=>x.value)),estimate:await page.locator('.gnclab-live-estimate strong').innerText()});
 });
 if(record.labInteraction[0].estimate===record.labInteraction.at(-1).estimate)throw Error('Actual lab estimate did not respond');
 record.allowedNonGETRequests=record.requests.filter(r=>r.allowed&&r.method!=='GET').length;if(record.allowedNonGETRequests)throw Error('Unexpected permitted write');
 record.publicAssetManifest=JSON.parse(fs.readFileSync('work/brand/sitecache/asset-manifest.json','utf8'));record.status=record.errors.length?'CAPTURED with console errors — inspect':'PASS';await c.close();
}catch(e){record.status='FAIL';record.error=String(e.stack||e);process.exitCode=1;}finally{await browser.close();fs.writeFileSync(`${root}/capture-provenance.json`,JSON.stringify(record,null,2)+'\n');console.log(JSON.stringify({status:record.status,error:record.error,browser:record.browser,scenes:record.scenes,errors:record.errors}));}
