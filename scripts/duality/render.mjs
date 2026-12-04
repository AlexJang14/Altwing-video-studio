import{bundle}from'@remotion/bundler';
import{selectComposition,renderStill,renderMedia,openBrowser}from'@remotion/renderer';
import fs from'node:fs';
const mode=process.argv[2]||'preview',chunk=Number(process.argv[3]||0),base='work/duality';
fs.mkdirSync(`${base}/renders`,{recursive:true});
const serveUrl=await bundle({entryPoint:'src/index.ts'}),o={serveUrl,browserExecutable:process.env.CHROME_PATH||'/usr/bin/chromium',timeoutInMilliseconds:120000,chromiumOptions:{gl:'swangle'}};
// A bundle contains a temporary copy of every preserved film's public assets.
// Remove only this invocation's completed build when the renderer exits.
process.on('exit',()=>{if(serveUrl.startsWith('/tmp/remotion-webpack-bundle-'))fs.rmSync(serveUrl,{recursive:true,force:true});});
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
if(['characters','qa'].includes(mode)){
 const browser=await openRenderBrowser();try{
  if(mode==='characters'){
   fs.mkdirSync(`${base}/characters`,{recursive:true});const c=await selectComposition({...o,id:'Wangdoo-Duality-Model-Views',puppeteerInstance:browser});
   for(const[f,name]of[[0,'front-happy'],[60,'front-surprised'],[120,'three-quarter'],[180,'rear-core'],[240,'rear-scout'],[330,'walking'],[390,'flying-boost'],[420,'beside-astronaut']]){
    await renderStill({...o,composition:c,puppeteerInstance:browser,frame:f,imageFormat:'png',scale:.75,output:`${base}/characters/${name}.png`});console.log('ACTUAL MODEL VIEW',name);
   }
  }
  if(mode==='qa'){
   fs.mkdirSync(`${base}/qa`,{recursive:true});const c=await selectComposition({...o,id:'It-Knows-Wangdoo-Episode1',puppeteerInstance:browser});
   const times=process.env.QA_TIMES?JSON.parse(process.env.QA_TIMES):JSON.parse(fs.readFileSync('docs/duality/RENDER-REQUEST.json')).focusedTimes;
   for(const t of times){await renderStill({...o,composition:c,puppeteerInstance:browser,inputProps:{still:true},frame:Math.round(t*30),imageFormat:'png',scale:.5,output:`${base}/qa/${t.toFixed(2)}.png`});console.log('EPISODE ACTUAL FRAME',t);}
  }
 }finally{await browser.close({silent:true});}
}else{
 if(mode==='final'&&!JSON.parse(fs.readFileSync('docs/duality/PREVIEW-REVIEW.json')).fullEpisodeInspected)throw Error('Full episode preview inspection required');
 const chunkSize=mode==='final'?135:270,start=chunk*chunkSize,end=Math.min(start+chunkSize-1,2099);if(start>2099)throw Error('Invalid chunk');
 const browser=await openRenderBrowser();try{
 const composition=await selectComposition({...o,id:'It-Knows-Wangdoo-Episode1',puppeteerInstance:browser});let last=0;
 await renderMedia({...o,composition,puppeteerInstance:browser,frameRange:[start,end],codec:'h264',crf:mode==='final'?18:20,pixelFormat:'yuv420p',colorSpace:'bt709',imageFormat:'jpeg',jpegQuality:94,scale:mode==='final'?1:.5,concurrency:2,outputLocation:`${base}/renders/duality-${mode}-${start}-${end}.mp4`,onProgress:p=>{if(Date.now()-last>15000||p.progress===1){last=Date.now();console.log(JSON.stringify({mode,start,end,frames:p.renderedFrames,progress:p.progress}));}},onBrowserLog:l=>{if(l.type==='error')console.error(l.text);}});
 }finally{await browser.close({silent:true});}
}
