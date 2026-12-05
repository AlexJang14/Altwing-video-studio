/** Reject reuse if any rendered pose/camera frame or common visual/audio input changed. */
import fs from 'node:fs';import{execFileSync}from'node:child_process';import{pathToFileURL}from'node:url';import path from'node:path';
import{blocking,camera}from'../../src/signal/motion';
const r=JSON.parse(fs.readFileSync('docs/signal/RENDER-REQUEST.json','utf8'));
if(r.reusePreviewRun){
 const baseline=r.reusePreviewCommit; if(!/^[0-9a-f]{40}$/.test(baseline))throw Error('Explicit preview baseline SHA required');
 const common=['src/signal/Characters.tsx','src/signal/Film.tsx','src/signal/World.tsx','src/signal/ModelViews.tsx','src/signal/index.tsx','src/call/face.ts','src/reset/rig.ts','public/signal'];
 if(execFileSync('git',['diff',baseline,'HEAD','--',...common],{encoding:'utf8'}).trim())throw Error('Common model, rig, scene, overlays or sound changed; full preview render required');
 const file=path.resolve('src/signal/temporary-baseline-motion.ts');fs.writeFileSync(file,execFileSync('git',['show',baseline+':src/signal/motion.ts']));
 try{
  const old=await import(pathToFileURL(file).href),changed=new Map<number,{chunk:number;first:number;last:number;frames:number}>();
  for(let frame=0;frame<2100;frame++){const t=frame/30;if(JSON.stringify(blocking(t))!==JSON.stringify(old.blocking(t))||JSON.stringify(camera(t))!==JSON.stringify(old.camera(t))){const chunk=Math.floor(frame/150),v=changed.get(chunk)??{chunk,first:frame,last:frame,frames:0};v.last=frame;v.frames++;changed.set(chunk,v);if(!r.chunks.includes(chunk))throw Error('Attempted reuse of changed preview frame '+frame);}}
  const report={status:'PASS',baselineCommit:baseline,baselineRun:r.reusePreviewRun,method:'All 2100 pose/camera frame states compared exactly; common model/scene/overlay/audio inputs unchanged',changedChunks:[...changed.values()],renderedChunks:r.chunks,reusedChunks:Array.from({length:14},(_,i)=>i).filter(i=>!r.chunks.includes(i))};fs.mkdirSync('work/signal',{recursive:true});fs.writeFileSync('work/signal/preview-reuse-validation.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
 }finally{fs.rmSync(file);}
}else console.log('All sections freshly rendered; no preview sections reused.');
