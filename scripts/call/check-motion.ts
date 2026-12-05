import fs from 'node:fs';import * as THREE from 'three';import {blocking,CUTS} from '../../src/call/motion';import {camera} from '../../src/call/Camera';
const errors:any[]=[],steps:any[]=[],slides:any[]=[],last=new Map<string,any>();let maxSlide=0,minPair=Infinity;
for(let f=0;f<2100;f++){
 const t=f/30,b=blocking(t),cam=camera(t);if(![...cam.p,...cam.look,cam.fov,...Object.values(b.wing)].every(Number.isFinite))errors.push({t,kind:'nonfinite'});
 if(b.exterior)continue;
 const distance=Math.hypot(b.a.p[0]-b.w.p[0],b.a.p[2]-b.w.p[2]);minPair=Math.min(minPair,distance);if(distance<.55)errors.push({t,kind:'central body proximity',distance});
 for(const [name,a,small] of [['hero',b.a,false],['Wangdoo02',b.w,true],...(b.lab?[['Wangdoo01',b.other,true]]:[])] as [string,any,boolean][]){
  if(!a.p.every(Number.isFinite))errors.push({t,name,kind:'actor nonfinite'});
  for(let i=0;i<2;i++){
   const foot=a.pose.feet?.[i]??{p:[(i===0?-1:1)*(small?.108:.132),small?0:.07,small?.014:0],yaw:0},p=new THREE.Vector3(...foot.p).applyAxisAngle(new THREE.Vector3(0,1,0),a.yaw).add(new THREE.Vector3(...a.p)),y=p.y-(small?0:.07),key=name+i,prev=last.get(key);
   if(y<-.008)errors.push({t,name,kind:'below floor',y});
   if(prev&&y<.002&&prev.y<.002&&!CUTS.some(c=>Math.abs(t-c)<.08)){const delta=Math.hypot(p.x-prev.p.x,p.z-prev.p.z);maxSlide=Math.max(maxSlide,delta);if(delta>.025)slides.push({t,name,i,delta});}
   if(prev&&y<=.004&&prev.y>.004&&t-(prev.at??-10)>.15){steps.push({at:t,small,name,side:i});last.set(key,{p,y,at:t});}else last.set(key,{p,y,at:prev?.at??-10});
  }
 }
}
const report={status:errors.length||slides.length?'FAIL':'PASS',frames:2100,minimumHeroPenguinCentralSeparation:minPair,maximumPlantedFootDisplacement:maxSlide,errors,slides,method:'Every-frame finite camera/actor inputs, central character separation, supplied planted-foot positions. Not arbitrary mesh collision proof; head/glass/hand contacts tested on actual exported meshes separately.'};
fs.mkdirSync('work/call',{recursive:true});fs.writeFileSync('work/call/motion-validation.json',JSON.stringify(report,null,2));fs.writeFileSync('work/call/footsteps.json',JSON.stringify(steps,null,2));console.log(JSON.stringify({...report,errors:errors.slice(0,5),slides:slides.slice(0,15)}));if(report.status==='FAIL')process.exitCode=1;
