import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill, renderMedia, openBrowser} from '@remotion/renderer';
import fs from 'node:fs';
import crypto from 'node:crypto';
const mode=process.argv[2]||'characters',chunk=Number(process.argv[3]||0),base='work/moon';fs.mkdirSync(base,{recursive:true});
const serveUrl=await bundle({entryPoint:'src/moon/index.tsx'}),options={serveUrl,browserExecutable:process.env.CHROME_PATH||'/usr/bin/chromium',timeoutInMilliseconds:180000,chromiumOptions:{gl:'swangle'}};
process.on('exit',()=>{if(serveUrl.startsWith('/tmp/remotion-webpack-bundle-'))fs.rmSync(serveUrl,{recursive:true,force:true});});
const browser=await openBrowser('chrome',options);
try{
 const character=mode==='characters',c=await selectComposition({...options,id:character?'Wangdoo-Moon-Model-Views':'The-Moon-Opened-Episode1',puppeteerInstance:browser});
 if(mode==='assets'){
  fs.mkdirSync(base+'/assets',{recursive:true});
  for(const[frame,name]of[[300,'moon-closed.glb'],[1530,'moon-open.glb'],[2151,'moon-breached.glb']].filter(([,name])=>!process.env.ASSET_NAMES||JSON.parse(process.env.ASSET_NAMES).includes(name))){
   await renderStill({...options,composition:c,puppeteerInstance:browser,inputProps:{still:true,exportAsset:name},frame,imageFormat:'png',scale:.2,output:`${base}/assets/${name}.png`});console.log('EXPORTED ACTUAL ENVIRONMENT',name);
  }
 }else if(character||mode==='qa'){
  const dir=base+'/'+(character?'characters':'qa');fs.mkdirSync(dir,{recursive:true});
  const samples=character?[[0,'front'],[60,'side'],[120,'back'],[180,'three-quarter'],[240,'scout'],[300,'flight'],[360,'lights-off']]:(process.env.QA_TIMES?JSON.parse(process.env.QA_TIMES):[.5,2.8,5.5,8,10,13,15,18,20.3,23.5,26,29.5,32,35.5,38.5,40,42.5,44.5,47,51,55,58.5,61.8,65,68,71.5,73.3]).map(t=>[Math.round(t*30),t.toFixed(2)]);
  for(const[frame,name]of samples){await renderStill({...options,composition:c,puppeteerInstance:browser,inputProps:{still:true},frame,imageFormat:'png',scale:character ? .7 : .5,output:`${dir}/${name}.png`});console.log('ACTUAL MODEL/SCENE FRAME',name);}
 }else{
  const final=mode==='final',focused=!final&&chunk>=10,size=final?75:focused?60:300,start=focused?300+(chunk-10)*60:chunk*size,end=Math.min(start+size-1,2219);if(start>2219)throw Error('Invalid Moon chunk');fs.mkdirSync(base+'/renders',{recursive:true});
  if(final){const review=JSON.parse(fs.readFileSync('docs/moon/PREVIEW-REVIEW.json'));if(!review.fullEpisodeInspected||!review.postPreviewCorrectionsReviewed)throw Error('Inspect complete preview and focused corrections before native rendering');if(crypto.createHash('sha256').update(fs.readFileSync('public/moon/wangdoo-moon-hero.glb')).digest('hex')!==review.approvedModelSHA256)throw Error('Moon model differs from inspected model');}
  let last=0;await renderMedia({...options,composition:c,puppeteerInstance:browser,frameRange:[start,end],codec:'h264',crf:final?18:21,colorSpace:'bt709',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:95,scale:final?1:.5,concurrency:1,outputLocation:`${base}/renders/moon-${mode}-${start}-${end}.mp4`,onProgress:p=>{if(Date.now()-last>15000||p.progress===1){last=Date.now();console.log(JSON.stringify({mode,start,end,rendered:p.renderedFrames,progress:p.progress}));}},onBrowserLog:l=>{if(l.type==='error')console.error(l.text);}});
 }
}finally{await browser.close({silent:true});}
