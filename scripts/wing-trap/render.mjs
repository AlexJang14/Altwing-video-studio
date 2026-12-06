import {bundle} from '@remotion/bundler';
import {selectComposition,renderStill,renderMedia,openBrowser} from '@remotion/renderer';
import fs from 'node:fs';import crypto from 'node:crypto';
const mode=process.argv[2]||'characters',chunk=Number(process.argv[3]||0),base='work/wing-trap';fs.mkdirSync(base,{recursive:true});
const serveUrl=await bundle({entryPoint:'src/signal/index.tsx',symlinkPublicDir:true}),options={serveUrl,browserExecutable:process.env.CHROME_PATH||'/usr/bin/chromium',timeoutInMilliseconds:180000,chromiumOptions:{gl:'swangle'}};
process.on('exit',()=>{if(serveUrl.startsWith('/tmp/remotion-webpack-bundle-'))fs.rmSync(serveUrl,{recursive:true,force:true});});
const browser=await openBrowser('chrome',options);
try{const characters=mode==='characters',promo=mode==='promo',c=await selectComposition({...options,id:promo?'AltWing-Find-Your-Wing-Promo':characters?'Wangdoo-Signal-Model-Views':'The-Wing-Trap-Episode1',puppeteerInstance:browser});
 if(promo){fs.mkdirSync(base+'/deliverables',{recursive:true});await renderMedia({...options,composition:c,puppeteerInstance:browser,codec:'h264',crf:18,colorSpace:'bt709',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:96,concurrency:2,outputLocation:base+'/deliverables/altwing-find-your-wing-promo-15s.mp4'});console.log('Complete native 15-second conversion Reel rendered');}else
 if(characters||mode==='qa'){
  const dir=base+'/'+(characters?'characters':'qa');fs.mkdirSync(dir,{recursive:true});
  const samples=characters?[[0,'original-front'],[30,'new-front'],[60,'side-folded'],[90,'rear-folded'],[120,'rear-deployed'],[150,'three-quarter'],[180,'flight']]:(process.env.QA_TIMES?JSON.parse(process.env.QA_TIMES):[.6,1.9,2.8,3.6,5.1,7.5,10.0,12.8,14.4,16.2,18.5,20.5,22.5,24.8,26.3,27.10,28.1,29.8,32.6,34.8,37.5,39.2,41.0,42.8,44.8,46.2,47.6,48.9,50.2,52.4,55.5,57.4,58.9,59.8,60.8,61.5,61.9]).map(t=>[Math.round(t*30),t.toFixed(2)]);
  for(const [frame,name]of samples){await renderStill({...options,composition:c,puppeteerInstance:browser,inputProps:{still:true},frame,imageFormat:'png',scale:characters?.65:.5,output:`${dir}/${name}.png`});console.log('ACTUAL RENDER',name);}
 }else{
  const final=mode==='final',size=final?75:150,start=chunk*size,end=Math.min(start+size-1,1859);if(start>1859)throw Error('Invalid Signal chunk');fs.mkdirSync(base+'/renders',{recursive:true});
  if(final){const r=JSON.parse(fs.readFileSync('docs/wing-trap/PREVIEW-REVIEW.json'));if(!r.fullEpisodeInspected||!r.characterComparisonsInspected)throw Error('Full preview and actual model review required');for(const [f,h]of Object.entries(r.approvedAssetSHA256))if(crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')!==h)throw Error('Reviewed asset changed '+f);}
  let last=0;await renderMedia({...options,composition:c,puppeteerInstance:browser,frameRange:[start,end],codec:'h264',crf:final?12:21,colorSpace:'bt709',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:95,scale:final?1:.5,concurrency:1,outputLocation:`${base}/renders/wing-trap-${mode}-${start}-${end}.mp4`,onProgress:p=>{if(Date.now()-last>20000||p.progress===1){last=Date.now();console.log(JSON.stringify({mode,start,end,rendered:p.renderedFrames,progress:p.progress}));}},onBrowserLog:l=>{if(l.type==='error')console.error(l.text);}});
 }
}finally{await browser.close({silent:true});}
