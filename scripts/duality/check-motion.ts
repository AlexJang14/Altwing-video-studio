import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import {blocking,escapeSeparation,CUTS} from '../../src/duality/motion';
import {creatureBlocking,offeringPoint} from '../../src/duality/creatureMotion';
import {camera} from '../../src/duality/Camera';
import {SOLIDS} from '../../src/lastLight/worldState';
import {controlsAt} from '../../src/duality/wingRig';
const errors:any[]=[],steps:any[]=[],slides:any[]=[],lastFeet=new Map<string,{y:number;at:number;world:THREE.Vector3}>();
let envChecks=0,finiteChecks=0,maxSlide=0,minSeparation=Infinity;const chase:any[]=[];
const add=(kind:string,t:number,detail:any)=>{if(errors.length<120)errors.push({kind,at:t,...detail});};
function actorCheck(name:string,p:number[],r:number,h:number,t:number){
 if(!p.every(Number.isFinite))add('nonfinite actor',t,{name,p});
 for(const s of SOLIDS){if(['Ceiling','Med door leaf','Medical bed'].includes(s.name)||s.p[2]>35.1)continue;envChecks++;
  // Conservative central body capsule/box. Limb surfaces are inspected separately.
  const dy=Math.abs(p[1]+h*.5-s.p[1])-(h*.5+s.s[1]*.5);if(dy>=0)continue;
  const dx=Math.max(Math.abs(p[0]-s.p[0])-s.s[0]*.5,0),dz=Math.max(Math.abs(p[2]-s.p[2])-s.s[2]*.5,0);
  if(Math.hypot(dx,dz)<r-.01)add('body/environment proxy overlap',t,{name,solid:s.name,depth:r-Math.hypot(dx,dz)});
 }
}
for(let frame=0;frame<2100;frame++){
 const t=frame/30,b=blocking(t),c=creatureBlocking(t),cam=camera(t),control=controlsAt(t);
 for(const [name,a,active,small] of [['Wangdoo',b.w,true,true],['astronaut',b.a,b.showAstronaut,false],['survivor',b.missing,b.showMissing,false]] as const){
  if(!active)continue;actorCheck(name,a.p,small?.30:.25,small?.90:1.78,t);
  for(let i=0;i<(a.pose.feet?.length??0);i++){
   const f=a.pose.feet![i],p=new THREE.Vector3(...f.p).applyAxisAngle(new THREE.Vector3(0,1,0),a.yaw).add(new THREE.Vector3(...a.p));
   const floor=small?0:.07,y=p.y-floor,key=name+i,last=lastFeet.get(key);
   if(y<-.009)add('foot below floor',t,{name,i,y});
   if(last&&y<=.002&&last.y<=.002&&frame>0&&!CUTS.some(k=>Math.abs(t-k)<.08)){const delta=Math.hypot(p.x-last.world.x,p.z-last.world.z);maxSlide=Math.max(maxSlide,delta);if(delta>.02)slides.push({t,name,i,delta});}
   if(last&&y<=.004&&last.y>.004&&t-last.at>.16){steps.push({at:t,small,name,side:i});lastFeet.set(key,{y,at:t,world:p});}else lastFeet.set(key,{y,at:last?.at??-1,world:p});
  }
 }
 if(b.showCreature)actorCheck('creature',c.p,.40,1.6,t);
 const check=(name:string,v:number[])=>{finiteChecks++;if(!v.every(Number.isFinite))add('nonfinite',t,{name,v});};
 check('camera',[...cam.p,...cam.look,cam.fov]);check('Wing controls',[control.unfold,control.carriage,control.energy]);check('offering',offeringPoint(t));
 actorCheck('camera clearance',cam.p,.035,.01,t);
 if(t>=28&&t<=39){const d=Math.hypot(c.p[0]-b.w.p[0],c.p[2]-b.w.p[2]);minSeparation=Math.min(minSeparation,d);if(frame%30===0)chase.push({at:t,creatureToWangdoo:d,hero:b.a.p,wangdoo:b.w.p,creature:c.p});}
 if(b.showAstronaut){const d=Math.hypot(b.a.p[0]-b.w.p[0],b.a.p[2]-b.w.p[2]);if(d<.46)add('hero/penguin centres too close',t,{distance:d});}
 if(b.showMissing){const d=Math.hypot(b.a.p[0]-b.missing.p[0],b.a.p[2]-b.missing.p[2]);if(d<.46)add('astronaut pair centres too close',t,{distance:d});}
}
if(maxSlide>.02)errors.push({kind:'planted foot discontinuity',maximum:maxSlide,events:slides});
const report={status:errors.length?'FAIL':'PASS',frames:2100,finiteChecks,environmentBodyProxyChecks:envChecks,errors,maximumConsecutivePlantedFootDisplacementMetres:maxSlide,largePlantedDisplacements:slides,minimumChaseCentreSeparationMetres:minSeparation,chase,escapeSeparationAt55:escapeSeparation(55),method:'Every-frame actual blocking, camera, energy and fixed foot-plant inputs; conservative central body proxies against inherited station solids. These checks are not arbitrary mesh collision proof. Shot cuts and deliberate contact require rendered inspection.'};
fs.mkdirSync('work/duality',{recursive:true});fs.writeFileSync('work/duality/motion-validation.json',JSON.stringify(report,null,2));fs.writeFileSync('work/duality/footsteps.json',JSON.stringify(steps,null,2));console.log(JSON.stringify({...report,errors:errors.slice(0,12),chase:chase.map(x=>({at:x.at,d:x.creatureToWangdoo}))}));assert.equal(errors.length,0,'Motion inconsistencies require correction');
