import {bundle} from '@remotion/bundler';
import {selectComposition,renderStill,renderMedia,openBrowser} from '@remotion/renderer';
import fs from 'node:fs';import crypto from 'node:crypto';
const mode=process.argv[2]||'characters',chunk=Number(process.argv[3]||0),base='work/wrong-wing-corrected';fs.mkdirSync(base,{recursive:true});
const serveUrl=await bundle({entryPoint:'src/wrongWing/index.tsx',symlinkPublicDir:true,webpackOverride:config=>({...config,cache:false})}),options={serveUrl,browserExecutable:process.env.CHROME_PATH||'/usr/bin/chromium',timeoutInMilliseconds:180000,chromiumOptions:{gl:'swangle'}};
process.on('exit',()=>{if(serveUrl.startsWith('/tmp/remotion-webpack-bundle-'))fs.rmSync(serveUrl,{recursive:true,force:true});});
const browser=await openBrowser('chrome',options);
try{const characters=mode==='characters',promo=mode==='promo',c=await selectComposition({...options,id:promo?'AltWing-Horror-Promo':characters?'Wrong-Wing-Mechanism-Inspection':'The-Wrong-Wing-Episode1',puppeteerInstance:browser});
 if(promo){fs.mkdirSync(base+'/deliverables',{recursive:true});await renderMedia({...options,composition:c,puppeteerInstance:browser,codec:'h264',crf:18,colorSpace:'bt709',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:96,concurrency:2,outputLocation:base+'/deliverables/altwing-find-your-own-wing-horror-promo-15s.mp4'});console.log('Complete 15-second character-matched Reel rendered');}else
 if(characters||mode==='qa'){
  const dir=base+'/'+(characters?'characters':'qa');fs.mkdirSync(dir,{recursive:true});
  const samples=characters?(process.env.MODEL_FRAMES?JSON.parse(process.env.MODEL_FRAMES):[0,30,60,90,120,150]).map(f=>[f,`view-${String(f/30).padStart(2,'0')}`]):(process.env.QA_TIMES?JSON.parse(process.env.QA_TIMES):[.6,1.9,10,13.6,16.2,18.5,22.7,25.0,27.10,29.8,37.5,43.6,46.3,48.0,50.4,52.4,57.4,58.9,59.8,60.4,61.4]).map(t=>[Math.round(t*30),t.toFixed(2)]);
  for(const [frame,name]of samples){await renderStill({...options,composition:c,puppeteerInstance:browser,inputProps:{still:true},frame,imageFormat:'png',scale:characters?.55:.5,output:`${dir}/${name}.png`});console.log('ACTUAL RENDER',name);}
 }else{
  const final=mode==='final',focus=mode==='motion',size=final?75:150,start=focus?Number(process.env.FRAME_START):chunk*size,end=focus?Number(process.env.FRAME_END):Math.min(start+size-1,2039);if(!Number.isInteger(start)||!Number.isInteger(end)||start<0||end>2039||end<start)throw Error('Invalid film chunk');fs.mkdirSync(base+'/renders',{recursive:true});
  if(final){const r=JSON.parse(fs.readFileSync('docs/wrong-wing-corrected/PREVIEW-REVIEW.json'));if(!r.fullEpisodeInspected||!r.characterComparisonsInspected)throw Error('Full preview and actual model review required');for(const [f,h]of Object.entries(r.approvedAssetSHA256))if(crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')!==h)throw Error('Reviewed asset changed '+f);}
  let last=0;await renderMedia({...options,composition:c,puppeteerInstance:browser,frameRange:[start,end],codec:'h264',crf:final?12:21,colorSpace:'bt709',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:95,scale:final?1:.5,concurrency:1,outputLocation:`${base}/renders/wrong-wing-corrected-${mode}-${start}-${end}.mp4`,onProgress:p=>{if(Date.now()-last>20000||p.progress===1){last=Date.now();console.log(JSON.stringify({mode,start,end,rendered:p.renderedFrames,progress:p.progress}));}},onBrowserLog:l=>{if(l.type==='error')console.error(l.text);}});
 }
}finally{await browser.close({silent:true});}
