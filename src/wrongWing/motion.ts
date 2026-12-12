import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk,posePoint} from '../fakeSOS/motion';
import {restGripWorld,turnPenguin,turnPerson,type Person} from '../reset/rig';
import type {Plush} from '../call/face';
import {blocking as previousBlocking,camera as previousCamera} from './TrapBaseline';
import {bodyPoint,HARNESS_R,type BackControls} from './rigMath';

export const DURATION=68,FPS=30,FRAMES=DURATION*FPS,CHAMBER_Z=-9.4,BLACK_CUT=67.82;
export const CUTS=[0,1.55,2.62,3,5,7,10,12.6,13.4,15.8,17,18.6,20,20.88,21.6,22.5,23.8,25,26,27,30.6,31.6,34.2,36,37,38.4,40.5,43,45.4,46.4,47.4,49,50.5,51.05,52,58,59.4,61.75,64,65,66.2,67.82];
/** The cold open previews APPROACHING, never an already selected outcome. */
export const storyTime=(raw:number)=>raw<2.62?43.05+raw*.82:raw;
export type RetrievalState='DETECTED'|'APPROACHING'|'GRIPPED'|'EXTRACTION_ARMED'|'WAITING_FOR_DECISION';
export function retrievalState(t:number):RetrievalState {
 if(t<43)return 'DETECTED';if(t<45.25)return 'APPROACHING';
 if(t<48)return 'GRIPPED';if(t<52)return 'EXTRACTION_ARMED';return 'WAITING_FOR_DECISION';
}
export const BRACE_RAIL:V3=[-1.79,.76,-8.78];
export const BOOST_SWITCH:V3=[.13,.68,-.54];
export const gateOpen=(t:number)=>ramp(t,23.85,24.75);
export const panelOpen=(t:number)=>ramp(t,22.50,22.95);
export const panelHandle=(t:number):V3=>new THREE.Vector3(.35,.02,.045).applyAxisAngle(new THREE.Vector3(0,1,0),-1.10*panelOpen(t)).add(new THREE.Vector3(1.45,1.08,-1.12)).toArray()as V3;
export const revealRelease=(t:number)=>ramp(t,20.85,21.18)*(1-ramp(t,22.3,22.5));
export const leverPoint=(t:number):V3=>[1.70,1.12-.14*ramp(t,23.20,23.65),-1.075];
export const boostIgnition=(t:number)=>between(t,13.25,15.25,.15)*(.40+.60*Math.sin(t*27)**2);
export const scoutScan=(t:number)=>t>=19.6&&t<21.6;
export const scannerX=(t:number)=>THREE.MathUtils.lerp(-1.82,1.75,ramp(t,19.6,21.12));
export const securityAwake=(t:number)=>ramp(t,25.05,25.55);
export const droneHit:V3=[-1.30,.83,-4.605];
export const dronePulse=(t:number)=>between(t,29.10,29.22,.018);
export function dronePosition(t:number):V3 {
 if(t<28.15)return blendV([.25,1.86,-6.40],[.18,1.72,-5.80],ramp(t,27,28.15));
 if(t<29.35)return blendV([.18,1.72,-5.80],[-.45,1.56,-5.25],ramp(t,28.15,29.35));
 if(t<30.6)return blendV([-.45,1.56,-5.25],[-.55,1.62,-4.88],ramp(t,29.35,30.6));
 if(t<31.8)return blendV([-.55,1.62,-4.88],[-.20,1.68,-3.80],ramp(t,30.6,31.8));
 if(t<33.1)return blendV([-.20,1.68,-3.80],[.48,1.62,-4.30],ramp(t,31.8,33.1));
 return blendV([.48,1.62,-4.30],[.50,1.68,-6.50],ramp(t,33.1,36.5));
}
export type Blocking={a:Person;w:Plush;other:Plush;wing:BackControls;otherWing:BackControls;contact?:{side:'L'|'R';target:V3;kind:string}};
const emptyOther=():Plush=>({p:[.70,0,CHAMBER_Z],yaw:-Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.06},expression:'afraid'});
function captivePerformance(t:number){let other=emptyOther();
 if(t>=36.4&&t<38.4)other=turnPenguin(other,t,-Math.PI/2,-Math.PI,36.4,37.8);
 else if(t>=38.4){other.yaw=THREE.MathUtils.lerp(-Math.PI,-Math.PI/2,ramp(t,38.4,39));other.p[0]=THREE.MathUtils.lerp(.70,.405,ramp(t,38.4,39.6));const warn=between(t,39.2,42.7,.3);other.pose.wingR=.025+.50*warn;other.flipperPitchR=-.80*warn;other.pose.headRoll=.07*Math.sin(t*6)*warn;}
 return other;}
const early=(t:number)=>structuredClone(previousBlocking(t<5?4.6+(t-3)*.6:t<7?3+(t-5)*.8:t<10?5.8+(t-7)*1.0666667:t<12.6?9+t-10:11.6));
const wingControl=(deploy=0,power=.07,core=.12):BackControls=>({deploy,power,core,pull:0,extract:0,locksEngaged:true});
/** Both actors use the same route clock, obstacle and refuge; no inherited chase blocking. */
export function chaseBlocking(t:number):{a:Person;w:Plush} {
 let w:Plush,a:Person;
 if(t<28.35){
  w={p:[-.35,0,-2.75],yaw:Math.PI,pose:{headYaw:-.16,wingL:.025,wingR:.025},expression:'curious'};
  a={p:[.68,0,-2.65],yaw:Math.PI,pose:{bodyY:-.115,headYaw:.20*ramp(t,27.35,28),headPitch:-.15*ramp(t,27.35,28)}};
 }else if(t<30.65){
  w=plushWalk(t,[[-.35,0,-2.75],[-1.46,0,-3.22]],28.35,29.08,true);
  a=humanWalk(t,[[.68,0,-2.65],[-.70,0,-3.00]],28.35,29.08,'run');
  const duck=between(t,28.45,30.68,.18);w.bodyPitch=.22*duck;w.pose.bob=(w.pose.bob??0)-.025*duck;w.expression='afraid';
  a.pose.crouch=.63*duck;a.pose.lean=.12*duck;a.pose.headPitch=-.20*duck;
  // A reachable protective reach, not a falsely claimed grasp.
  a.pose.rightTarget=posePoint([.15,1.14,.31],a);a.pose.rightPole=[.65,-.3,-.2];
  if(t>=29.08){a=turnPerson(a,t,a.yaw,-Math.PI,29.08,29.58,{from:a.pose.feet});w=turnPenguin(w,t,w.yaw,-Math.PI,29.08,29.58,{from:w.pose.feet});w.pose.headYaw=-.40*ramp(t,29.4,30.4);}
 }else{
  const route:V3[]=[[-1.46,0,-3.22],[.12,0,-3.03],[1.05,0,-3.95],[1.05,0,-5.75],[.40,0,-7.05],[-.60,0,-9.40]];
  w=plushWalk(t,route,30.65,36,true);w.expression='determined';
  const astronautRoute:V3[]=[[-.70,0,-3.00],[.88,0,-2.70],[1.78,0,-3.65],[1.78,0,-5.45],[1.0,0,-5.70],[-1.37,0,-8.55]];
  a=humanWalk(t,astronautRoute,30.65,36.45,'run');
  if(t>=36)w=turnPenguin(w,t,w.yaw,-Math.PI*1.5,36,36.50,{from:w.pose.feet});
  const relax=ramp(t,36.15,36.45);if(a.pose.leftTarget)a.pose.leftTarget=blendV(a.pose.leftTarget,restGripWorld(a,-1),relax);if(a.pose.rightTarget)a.pose.rightTarget=blendV(a.pose.rightTarget,restGripWorld(a,1),relax);
  if(t>=36.45){delete a.pose.leftTarget;delete a.pose.rightTarget;a=turnPerson(a,t,a.yaw,-Math.PI*1.5,36.45,37,{from:a.pose.feet});}
  a.pose.headPitch=.05;a.pose.headYaw=-.12;
 }
 return{a,w};
}
export function blocking(raw:number):Blocking {
 const t=storyTime(raw);let other=captivePerformance(t);
 if(raw>=3&&raw<12.6){const b=early(raw);return{...b,wing:wingControl(),other,otherWing:{...wingControl(),missing:true}};}
 if(raw>=12.6&&raw<17){
  const ignition=boostIgnition(raw),stand=ramp(raw,15.70,16.35);
  const w:Plush={p:[-.40,0,1.4],yaw:0,bodyPitch:.025*Math.sin(raw*27)*ignition,pose:{headRoll:.05*Math.sin(raw*19)*ignition,bodyRoll:.035*Math.sin(raw*16)*ignition,wingL:.025,wingR:.025},expression:ignition>.1?'surprised':'happy'};
  const a:Person={p:[.30,0,1.20],yaw:-.45,pose:{bodyY:-.115,crouch:.94*(1-stand),headPitch:.25,headYaw:-.12,leftPole:[-.7,-.3,-1]}};
  const touch=between(raw,14.25,15.75,.30),target=bodyPoint(w,BOOST_SWITCH);
  a.pose.leftTarget=blendV(restGripWorld(a,-1),target,touch);
  return{a,w,other,wing:wingControl(0,.08,.15+ignition*.8),otherWing:{...wingControl(),missing:true}};
 }
 if(raw>=17&&raw<27){
  let w:Plush=plushWalk(raw,[[-.40,0,1.4],[-.42,0,.08]],17,18.40),a=humanWalk(raw,[[.30,0,1.20],[.72,0,.0]],17,18.40);
  const deploy=ramp(raw,18.55,19.50)*(1-.70*ramp(raw,24.85,26.20));
  if(raw>=18.4){w.yaw=Math.PI;a.yaw=Math.PI;a.pose.headPitch=.10;a.pose.headYaw=.32*between(raw,18.5,21.5,.3);}
  if(raw>=21.50){w=plushWalk(raw,[[-.42,0,.08],[.08,0,-.15]],21.50,22.35);w.yaw=Math.PI;w.pose.wingR=.025;w.pose.wingL=.025+.42*between(raw,21.4,22.9,.25);w.flipperPitchL=-.8*between(raw,21.4,22.9,.25);w.pose.headYaw=-.45;}
  if(raw>=21.55){a=humanWalk(raw,[[.72,0,.0],[1.20,0,-.68]],21.55,22.45);a.yaw=Math.PI;a.pose.headYaw=-.3;}
  if(raw>=22.45&&raw<24.7){a.pose.leftPole=[-.6,-.25,.75];const cover=panelHandle(raw),target=blendV(cover,leverPoint(raw),ramp(raw,22.98,23.18));const touch=between(raw,22.45,24.55,.25);a.pose.leftTarget=blendV(restGripWorld(a,-1),target,touch);}
  if(raw>=24.85){w=plushWalk(raw,[[.08,0,-.15],[-.35,0,-2.75]],24.85,27);a=humanWalk(raw,[[1.20,0,-.68],[.68,0,-2.65]],24.85,27);a.pose.headYaw=-.25*between(raw,25.8,26.6,.2);}
  return{a,w,other,wing:wingControl(deploy,scoutScan(raw)?.85:.22,.18),otherWing:{...wingControl(),missing:true}};
 }
 if(raw>=27&&raw<37){const{a,w}=chaseBlocking(raw);return{a,w,other,wing:wingControl(.30,.3+.5*between(raw,30.05,31.65,.2),.17),otherWing:{...wingControl(),missing:true}};}
 let w:Plush={p:[-.60,0,CHAMBER_Z],yaw:Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.015},expression:'surprised'};
 let a:Person={p:[-1.37,0,-8.55],yaw:Math.PI/2,pose:{bodyY:-.115,headPitch:.20,headYaw:.15}};
 if(t>=40.5){a.pose.headPitch=.20-.48*ramp(t,40.5,41.5);a.pose.headYaw=-.24*ramp(t,40.5,41.5);}
 if(t>=43){
  const resist=ramp(t,44.7,45.5),pulse=Math.sin(t*8)*resist;
  w.p[0]+=.004*pulse;w.pose.bob=.004*Math.sin(t*8)**2*resist;w.bodyPitch=.009*pulse;w.pose.headRoll=.025*Math.sin(t*6)*resist;w.pose.headYaw=.20*between(t,47,50,.4);w.pose.wingL=.025+.08*resist;w.pose.wingR=.025+.05*resist;w.expression=t>=65?'surprised':'afraid';
  a=humanWalk(t,[[-1.37,0,-8.55],[-1.57,0,-9.30]],43,44.4);a.yaw=Math.PI/2;
  const brace=ramp(t,43.65,44.55);a.pose.crouch=1.08*brace;a.pose.bodyY=-.115*(1-brace)-.025*brace;a.pose.lean=-.035*brace-.008*pulse;const notice=between(t,50.4,52,.3);a.pose.headPitch=.25+.30*notice;a.pose.headYaw=.05+.60*notice;
  const right=bodyPoint(w,HARNESS_R),hold=ramp(t,44.15,44.90),leftHold=ramp(t,44.25,44.90);
  a.pose.rightTarget=blendV(restGripWorld(a,1),right,hold);a.pose.leftTarget=blendV(restGripWorld(a,-1),BRACE_RAIL,leftHold);
  a.pose.rightPole=[.68,-.34,-.50];a.pose.leftPole=[-.70,-.40,.50];
  const pound=between(t,44.4,51.8,.3),beat=(1+Math.cos((t-45.0)*Math.PI*4))/2;other.yaw=-Math.PI/2-.68*pound;other.pose.headYaw=.55*pound;other.pose.wingR=.025+.10*pound;other.flipperPitchR=-.20-.18*beat*pound;other.pose.bob=.008*beat*pound;
  return{a,w,other,wing:{...wingControl(.32,.30,.18),strain:resist,locksEngaged:true,forcedExtractionWarning:t>=64},otherWing:{...wingControl(),missing:true}};
 }
 return{a,w,other,wing:wingControl(.30,.16,.14),otherWing:{...wingControl(),missing:true}};
}
export type Shot={p:V3;look:V3;fov:number};
export function camera(raw:number):Shot {
 const b=blocking(raw),w=b.w;
 if(raw<1.55)return{p:[-2.28,1.33,-10.95],look:[-1.03,.80,-9.35],fov:76};
 if(raw<2.62)return{p:[.56,.95,-8.20],look:[-.60,.70,CHAMBER_Z],fov:47};
 if(raw<3)return{p:[0,1,-7],look:[0,1,-10],fov:60};
 if(raw<5)return{p:blendV([75,42,-95],[63,37,-83],ramp(raw,3,5)),look:[0,11,0],fov:55};
 if(raw<7)return{p:[.20,1.12,3.80],look:[.05,1.12,.32],fov:66};
 if(raw<12.6)return previousCamera(raw<10?5.8+(raw-7)*1.0666667:9+raw-10);
 if(raw<13.4){const angle=THREE.MathUtils.lerp(.1,2.6,ramp(raw,12.6,13.4));return{p:[-.4+1.65*Math.sin(angle),1.04,1.4+1.65*Math.cos(angle)],look:[-.25,.57,1.35],fov:65};}
 if(raw<15.8)return{p:[-1.7,1.12,.20],look:[-.17,.63,1.36],fov:67};
 if(raw<17)return{p:[-.40,1.06,3.05],look:[-.25,.59,1.25],fov:62};
 if(raw<18.6)return{p:[-1.65,1.70,2.45],look:[.35,1.03,-1.03],fov:71};
 if(raw<20)return{p:[-1.48,1.02,1.38],look:[-.35,.58,.02],fov:72};
 if(raw<20.88)return{p:[2.20,1.65,1.80],look:[.45,1.00,-.80],fov:76};
 if(raw<21.6)return{p:[2.22,1.42,-.08],look:[1.68,1.17,-1.12],fov:72};
 if(raw<22.5)return{p:[-1.30,1.25,1.55],look:[.72,.77,-.40],fov:72};
 if(raw<23.8)return{p:[2.22,1.42,-.08],look:[1.68,1.17,-1.12],fov:72};
 if(raw<25)return{p:[-.68,1.55,1.75],look:[.38,1.15,-1.43],fov:73};
 if(raw<26)return{p:[1.67,2.55,.18],look:[1.67,2.50,-1.55],fov:70};
 if(raw<27)return{p:[-1.60,1.35,1.05],look:[-.1,.74,-2.50],fov:72};
 // Uninterrupted establishing / attack / impact / refuge shot, all actors visible.
 if(raw<30.6)return{p:[2.02,2.05,.75],look:[-.30,1.00,-4.20],fov:76};
 if(raw<31.6)return{p:[1.90,2.15,.28],look:[-.20,.65,-4.05],fov:78};
 if(raw<34.2)return{p:blendV([-1.65,2.35,-1.15],[-1.55,2.35,-3.15],ramp(raw,31.6,34.2)),look:[.50,.78,w.p[2]-.2],fov:76};
 if(raw<36)return{p:[-1.82,1.45,-5.35],look:[-.10,.80,-8.35],fov:76};
 if(raw<38.4)return{p:[1.96,1.10,-7.90],look:[.70,.55,CHAMBER_Z],fov:53};
 if(raw<40.5)return{p:[-.95,1.75,-7.52],look:[.02,1.08,-9.65],fov:72};
 if(raw<43)return{p:[-2.15,2.05,-8.02],look:[-.55,1.42,-9.50],fov:73};
 if(raw<45.4)return{p:[-2.15,1.24,-10.65],look:[-1.12,.81,-9.15],fov:76};
 if(raw<46.4)return{p:[-2.20,1.03,-7.95],look:[-1.72,.76,-8.80],fov:64};
 if(raw<47.4)return{p:[-2.25,.89,-9.72],look:[-1.10,.60,-9.62],fov:62};
 if(raw<49)return{p:[-2.10,1.12,-10.85],look:[-.98,.74,-9.58],fov:65};
 if(raw<50.5)return{p:[-.05,1.65,-11.90],look:[-1.22,1.09,-9.35],fov:82};
 if(raw<51.05)return{p:[-2.10,1.22,-10.15],look:[-1.22,.82,-9.1],fov:65};
 if(raw<52)return{p:[-.96,1.25,-9.61],look:[-1.206,.734,-9.659],fov:50};
 if(raw<58)return{p:blendV([.32,1.24,-6.92],[.25,1.21,-7.02],ramp(raw,52,58)),look:[-.69,.72,-9.08],fov:74};
 if(raw<59.4)return{p:blendV([-1.7,1.26,-8.15],[-.65,8.7,-6.7],ramp(raw,58,59.4)),look:blendV([-1.04,1,-9.12],[0,10.5,-20.8],ramp(raw,58,59.4)),fov:80};
 if(raw<61.75)return{p:blendV([-2.8,6.55,-9.9],[-1.8,6.20,-10.2],ramp(raw,59.4,61.75)),look:blendV([-1.4,5.1,-16],[0,5.05,-16],ramp(raw,59.4,61.75)),fov:70};
 if(raw<64)return{p:blendV([6.4,6.15,-8.2],[5.8,5.9,-8.7],ramp(raw,61.75,64)),look:[3.8,4.80,-16.2],fov:72};
 if(raw<65)return{p:blendV([-2.05,1.65,-12.0],[-2.05,1.45,-11.6],ramp(raw,64,67.82)),look:[-1.05,1.00,-9.0],fov:80};
 if(raw<66.2)return{p:[.58,.94,-8.19],look:[w.p[0],.71,w.p[2]],fov:48};
 return{p:blendV([-2.05,1.65,-12.0],[-2.05,1.45,-11.6],ramp(raw,64,67.82)),look:[-1.05,1.00,-9.0],fov:80};
}
