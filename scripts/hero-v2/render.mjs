import{bundle}from'@remotion/bundler';
import{selectComposition,renderStill,renderMedia,openBrowser}from'@remotion/renderer';
import fs from'node:fs';
const mode=process.argv[2]||'preview',chunk=Number(process.argv[3]||0),base='work/hero-v2';
fs.mkdirSync(`${base}/renders`,{recursive:true});
const serveUrl=await bundle({entryPoint:'src/index.ts'}),o={serveUrl,browserExecutable:process.env.CHROME_PATH||'/usr/bin/chromium',timeoutInMilliseconds:120000,chromiumOptions:{gl:'swangle'}};
async function openRenderBrowser(){
 for(let attempt=1;attempt<=3;attempt++){
  try{return await openBrowser('chrome',o);}
  catch(error){
   if(attempt===3||!String(error).includes('while trying to connect to the browser'))throw error;
   console.warn('Chrome startup connection timed out; retrying a fresh browser',attempt);
   await new Promise(r=>setTimeout(r,1000));
  }
 }
 throw Error('Browser startup exhausted');
}
if(['characters','support','simulations','qa','wing-qa'].includes(mode)){
 const browser=await openRenderBrowser();try{
  if(mode==='characters'||mode==='support'){
   fs.mkdirSync(`${base}/characters`,{recursive:true});const c=await selectComposition({...o,id:'Hero-V2-Model-Views',puppeteerInstance:browser});
   for(const[f,name]of[[0,'front-happy'],[60,'three-quarter-neutral'],[120,'side-profile'],[180,'rear-equipment'],[270,'walking'],[330,'flying-boost']]){
    await renderStill({...o,composition:c,puppeteerInstance:browser,frame:f,imageFormat:'png',scale:.75,output:`${base}/characters/${name}.png`});console.log('ACTUAL MODEL VIEW',name);
   }
  }
  if(mode==='support'||mode==='simulations')for(const[id,file]of[['Hero-V2-Shield','possibility-shield.mp4'],['Hero-V2-Boost','possibility-boost.mp4']]){
   if(!fs.existsSync(`public/hero-v2/${file}`)){
    const c=await selectComposition({...o,id,puppeteerInstance:browser});let last=0;
    await renderMedia({...o,composition:c,puppeteerInstance:browser,frameRange:[0,71],codec:'h264',crf:18,pixelFormat:'yuv420p',colorSpace:'bt709',imageFormat:'jpeg',jpegQuality:94,concurrency:2,outputLocation:`public/hero-v2/${file}`,onProgress:p=>{if(Date.now()-last>15000||p.progress===1){last=Date.now();console.log(file,p.renderedFrames,p.progress);}}});
   }
  }
  if(mode==='wing-qa'){
   fs.mkdirSync(`${base}/wing-qa`,{recursive:true});
   for(const [id,name] of [['Hero-V2-Boost','boost'],['Hero-V2-Shield','shield']]){
    const c=await selectComposition({...o,id,puppeteerInstance:browser});
    for(const f of [30,45,62]){await renderStill({...o,composition:c,puppeteerInstance:browser,frame:f,imageFormat:'png',scale:.6,output:`${base}/wing-qa/${name}-${f}.png`});console.log('ACTUAL WING',name,f);}
   }
  }
  if(mode==='qa'){
   fs.mkdirSync(`${base}/qa`,{recursive:true});const c=await selectComposition({...o,id:'Hero-V2-Episode1',puppeteerInstance:browser});
   const times=process.env.QA_TIMES?JSON.parse(process.env.QA_TIMES):JSON.parse(fs.readFileSync('docs/hero-v2/RENDER-REQUEST.json')).focusedTimes;
   for(const t of times){await renderStill({...o,composition:c,puppeteerInstance:browser,inputProps:{still:true},frame:Math.round(t*30),imageFormat:'png',scale:.5,output:`${base}/qa/${t.toFixed(2)}.png`});console.log('EPISODE ACTUAL FRAME',t);}
  }
 }finally{await browser.close({silent:true});}
}else{
 if(mode==='final'&&!JSON.parse(fs.readFileSync('docs/hero-v2/PREVIEW-REVIEW.json')).fullEpisodeInspected)throw Error('Full episode preview inspection required');
 const start=chunk*270,end=Math.min(start+269,2099);if(start>2099)throw Error('Invalid chunk');
 const browser=await openRenderBrowser();try{
 const composition=await selectComposition({...o,id:'Hero-V2-Episode1',puppeteerInstance:browser});let last=0;
 await renderMedia({...o,composition,puppeteerInstance:browser,frameRange:[start,end],codec:'h264',crf:mode==='final'?18:20,pixelFormat:'yuv420p',colorSpace:'bt709',imageFormat:'jpeg',jpegQuality:94,scale:mode==='final'?1:.5,concurrency:2,outputLocation:`${base}/renders/hero-v2-${mode}-${start}-${end}.mp4`,onProgress:p=>{if(Date.now()-last>15000||p.progress===1){last=Date.now();console.log(JSON.stringify({mode,start,end,frames:p.renderedFrames,progress:p.progress}));}},onBrowserLog:l=>{if(l.type==='error')console.error(l.text);}});
 }finally{await browser.close({silent:true});}
}
