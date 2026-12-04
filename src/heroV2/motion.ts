import *as THREE from'three';import{ramp,between,blendV,type V3}from'../characters/performance';
import{humanWalk,plushWalk,travel,posePoint,packPoint}from'../fakeSOS/motion';import{turnPerson,turnPenguin,restGripWorld,type Person,type Penguin}from'../reset/rig';import{type Plush}from'./face';import{CHASE_A,CHASE_W,POWER_SWITCH,switchState,ESCAPE_BUTTON}from'../lastLight/worldState';
export{humanWalk,plushWalk,travel,packPoint,posePoint};
export type Motion={a:Person;w:Plush&{squash?:number};missing:Person;contact?:{actor:'hero'|'missing';side:'L'|'R';point:V3;kind:string}};
export const CUTS=[0,.65,3.5,5,9.2,12,13.3,16.6,20,23,24.5,27,29.2,31,33,35,37.5,39,39.7,42.2,46.5,49,51.8,54.6,55.8,58.2,59,61.4,63,68.2,69.84];
const entryA:V3[]=[[.2,0,-.3],[.2,0,3.6]],entryW:V3[]=[[-.7,0,-.9],[-.7,0,3.0]],scoutW:V3[]=[[-.7,0,3],[-.55,0,4.0]],nearA:V3[]=[[.2,0,3.6],[-.1,0,9.2]],nearW:V3[]=[[-.55,0,4.0],[-1.0,0,8.5]],medA:V3[]=[[.95,0,32.8],[1.05,0,34.35]],medW:V3[]=[[.05,0,32.1],[.15,0,33.7]];
function aEntry(t:number){return humanWalk(t,entryA,0,4.8);}function wEntry(t:number){return plushWalk(t,entryW,0,4.8);}
function wScout(t:number):Plush{return plushWalk(t,scoutW,6.7,9.2);}
function aNear(t:number){return humanWalk(t,nearA,19.8,22.2,'run');}function wNear(t:number){return plushWalk(t,nearW,19.8,22.2,true);}
function aChase(t:number){return humanWalk(t,CHASE_A,27,38.2,'run');}function wChase(t:number){return plushWalk(t,CHASE_W,27,38.2,true);}
function toA(a:Person,t:number,from:number,to:number,start:number,end:number,next?:Person){return turnPerson(a,t,from,to,start,end,{from:a.pose.feet,to:next?.pose.feet});}
function toW(w:Plush,t:number,from:number,to:number,start:number,end:number,next?:Plush){return turnPenguin(w,t,from,to,start,end,{from:w.pose.feet,to:next?.pose.feet})as Plush;}
export function controlPoint(t:number):V3{return[-.24,1.29-.25*switchState(t),35.865];}
export function missingActor(t:number):Person{
 let a:Person={p:[-.60,0,36.35],yaw:Math.PI,pose:{bodyY:-.115,headPitch:.10,feet:[{p:[-.132,.07,0],yaw:0},{p:[.132,.07,0],yaw:0}]}};
 const neutral=structuredClone(a);if(t>=40.2&&t<42.2){const u=between(t,40.2,42.2,.35);a.pose.leftTarget=blendV(restGripWorld(a,-1),[-.05,1.36,36.01],u);a.pose.leftPole=[-.4,.1,1];}
 if(t>=42.1&&t<43.05){a=toA(a,t,Math.PI,1.20,42.1,42.9);a.pose.headYaw=-.55*ramp(t,42.3,42.85);a.pose.headPitch=.26;}
 if(t>=43.05&&t<43.85){const b=toA(neutral,42.9,Math.PI,1.20,42.1,42.9);a=toA(b,t,1.20,Math.PI,43.05,43.85);a.pose.headPitch=.28;}
 if(t>=43.85){const b=toA(toA(neutral,42.9,Math.PI,1.20,42.1,42.9),43.85,1.20,Math.PI,43.05,43.85);a=b;const u=between(t,43.95,46.8,.4);a.pose.leftTarget=blendV(restGripWorld(a,-1),controlPoint(t),u);a.pose.leftPole=[-.6,-.1,1];a.pose.headPitch=.29;}
 const path:V3[]=[[-.6,0,36.35],[-.65,0,37.70],[0,0,38.15]],next=humanWalk(48.4,path,48.4,51.3);
 if(t>=47.9&&t<48.4){const base=a;a=toA(base,t,Math.PI,next.yaw,47.9,48.4,next);a.pose.leftTarget=undefined;}
 if(t>=48.4){a=humanWalk(t,path,48.4,51.3);if(t>=51.3)a=toA(a,t,a.yaw,Math.PI/2,51.3,51.9);a.pose.crouch=.40*ramp(t,51.8,52.4);a.pose.headPitch=.40;a.pose.headYaw=0;}
 return a;
}
export function blocking(t:number):Motion{
 let a=aEntry(t),w:Plush&{squash?:number}=wEntry(t);
 if(t>=6.2&&t<6.7){const n=wScout(6.7);w=toW(w,t,w.yaw,n.yaw,6.2,6.7,n);}
 if(t>=6.7)w=wScout(t);
 if(t>=11.1&&t<19.8){a=aEntry(4.8);const kneel=ramp(t,11.1,11.8)*(1-ramp(t,13.25,14.0));a.pose.crouch=.90*kneel;a.pose.bodyY=-.115+.095*kneel;a.pose.roll=.20*kneel;a.pose.headPitch=.25;const u=between(t,11.8,13.22,.25);a.pose.leftTarget=blendV(restGripWorld(a,-1),packPoint(w),u);a.pose.leftPole=[-.2,-.35,-1.0];w.pose.headYaw=.6*between(t,11.8,13.1,.2);w.pose.headRoll=.09*between(t,12.0,14.1,.35);}
 if(t>=19.35&&t<19.8){const an=aNear(19.8),wn=wNear(19.8);a=toA(a,t,a.yaw,an.yaw,19.35,19.8,an);w=toW(w,t,w.yaw,wn.yaw,19.35,19.8,wn);}
 if(t>=19.8&&t<27){a=aNear(t);w=wNear(t);
  if(t>=22.2){a=toA(a,t,a.yaw,1.85,22.2,22.7);w=toW(w,t,w.yaw,1.50,22.2,22.7);a.pose.headPitch=.14;w.pose.wingL=.18+.25*between(t,22.4,24.1,.2);w.pose.wingR=.18+.25*between(t,22.4,24.1,.2);w.pose.headRoll=-.11*between(t,22.5,23.3,.18);}
  if(t>=24.2){a=toA(a,t,1.85,0,24.2,25.2);w=toW(w,t,1.50,0,24.2,25.2);}
  if(t>=26.5){const an=aChase(27),wn=wChase(27);a=toA(a,t,0,an.yaw,26.5,27,an);w=toW(w,t,0,wn.yaw,26.5,27,wn);}
 }
 if(t>=27&&t<39.8){a=aChase(t);w=wChase(t);a.pose.headYaw=.15*between(t,28.5,29.2,.2);w.pose.headYaw=.23*between(t,31,32,.2);
  if(t>=39.35){const an=humanWalk(39.8,medA,39.8,41.2),wn=plushWalk(39.8,medW,39.8,41.2);a=toA(a,t,a.yaw,an.yaw,39.35,39.8,an);w=toW(w,t,w.yaw,wn.yaw,39.35,39.8,wn);}
 }
 if(t>=39.8){a=humanWalk(t,medA,39.8,41.2);w=plushWalk(t,medW,39.8,41.2);a.pose.headPitch=.05;w.pose.headPitch=-.28;
  if(t>=41.2){a=toA(a,t,a.yaw,0,41.2,41.6);w=toW(w,t,w.yaw,0,41.2,41.6);}
  if(t>=46.2){a.pose.lean=-.045*between(t,46.2,46.7,.15);w.pose.headRoll=.08*between(t,46.2,46.8,.15);w=toW(w,t,0,Math.PI,46.3,47.2);}
  if(t>=47.1&&t<48.7){const u=between(t,47.1,48.7,.18),beat=[47.38,47.85].reduce((n,k)=>Math.max(n,between(t,k-.12,k+.10,.10)),0);a.pose.leftTarget=blendV(restGripWorld(a,-1),[.93,1.35,34.84+.09*beat],u);a.pose.leftPole=[-.45,.1,1];}
  if(t>=48.1)w=toW(w,t,Math.PI,.85,48.1,49.0);
  if(t>=54.65){a=toA(a,t,0,-1.35,54.65,55.35);a.pose.headPitch=.32;a.pose.headYaw=.12;const u=between(t,55.5,58.5,.5);a.pose.rightTarget=blendV(restGripWorld(a,1),posePoint([.19,1.10,.24],a),u);}
  w.pose.headPitch=-.22;w.pose.headYaw=-.12*between(t,65.4,66.1,.2);w.pose.headRoll=.035*Math.sin(t*4.0);w.pose.wingL=.12+.16*between(t,55.3,56.2,.25);w.pose.wingR=.12;
 }
 w.expression=t<1.1?'curious':t<5?'afraid':t<11.8?'curious':t<13.15?'happy':t<20?'determined':t<23?'afraid':t<24.2?'surprised':t<26.5?'relieved':t<38.25?'determined':t<40?'relieved':t<45.8?'curious':t<49?'afraid':t<54.5?'surprised':t<65?'determined':'afraid';
 if(t<3.6){w.pose.headYaw=-.68*between(t,1.0,3.2,.25);w.pose.headRoll=-.10*between(t,1.1,2.5,.25);}
 if(t>=13.4&&t<19.8){w.pose.wingL=.30;w.pose.wingR=.30;w.pose.headYaw=.25*between(t,18,19.3,.2);}
 w.squash=t>=27&&t<38.2?.014*Math.sin(t*18):t>=46.2&&t<46.8?.025*between(t,46.2,46.8,.2):0;
 const missing=missingActor(t);let contact:Motion['contact'];if(t>=12.05&&t<=12.9)contact={actor:'hero',side:'L',point:packPoint(w),kind:'gentle backpack check'};if(t>=44.35&&t<=45.9)contact={actor:'missing',side:'L',point:controlPoint(t),kind:'physical corridor-to-medical power switch'};
 return{a,w,missing,contact};
}
export type SimKind='shield'|'boost';
export function simulationBlocking(kind:SimKind,s:number):Motion{const b=structuredClone(blocking(55.4));b.w.expression='determined';b.w.yaw=0;b.w.pose.headYaw=0;b.w.squash=0;
 if(kind==='shield'){b.a=humanWalk(41.2,medA,39.8,41.2);b.a.yaw=0;b.a.pose.rightTarget=blendV(restGripWorld(b.a,1),[1.35,1.20,34.93],ramp(s,.45,1.0));b.a.pose.rightPole=[.6,-.1,1];b.w.pose.wingL=.25;b.w.pose.wingR=.25;}
 else{const u=ramp(s,.75,2.02),arc=Math.sin(Math.PI*u),start:V3=[.15,0,33.7],end:V3=[2.25,.616,30.3];b.w.p=blendV(start,end,u);b.w.p[1]+=1.05*arc-4.9*Math.max(0,s-2.12)**2;b.w.yaw=2.60+(Math.PI/2-2.60)*ramp(s,1.70,1.98);b.w.pose.headPitch=0;b.w.pose.headRoll=0;b.w.bodyPitch=.12*between(s,.75,2.0,.3);b.w.pose.wingL=.06;b.w.pose.wingR=.06;b.w.pose.feet=[{p:[-.108,0,.014],yaw:0},{p:[.108,0,.014],yaw:0}];}
 return b;
}
