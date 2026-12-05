import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk,travel} from '../fakeSOS/motion';
import {restGripWorld,turnPerson,turnPenguin,localToWorld,type Person} from '../reset/rig';
import type {Plush} from './face';
import type {WingState} from './Characters';
export const CUTS=[0,1.45,2.7,4,7.8,11,12.4,14,16.1,19,20.8,22.1,24.3,26.2,28.1,29,30.2,32.1,34.6,36.2,38.5,39.1,39.9,41,44,47,49.2,52,54.0,56.0,58.3,61,63.0,66,67.7,68.9,69.8];
export const SIGNALS=[1.25,8.25,42.6,47.4];
export const GREETINGS=[12.8,14.2,67.1];
export const taps=(t:number,at:number)=>between(t,at-.13,at+.13,.12)+between(t,at+.42-.13,at+.42+.13,.12);
const aPath:V3[]=[[.72,0,2.1],[.72,0,-.68]],wPath:V3[]=[[-.42,0,2.0],[-.42,0,-1.95]];
const dashA:V3[]=[[-1.27,0,-3.10],[-.94,0,-3.8],[.60,0,-5.25],[.47,0,-7.2]],dashW:V3[]=[[-.46,0,-4.10],[-.13,0,-4.5],[-.28,0,-5.90],[-.39,0,-7.75]];
export type Blocking={a:Person;w:Plush;other:Plush;ship:boolean;exterior:boolean;lab:boolean;wing:WingState;otherWing:WingState;contact?:{side:'L'|'R';target:V3;kind:string}};
export function blocking(t:number):Blocking{
 let a:Person={p:[.30,0,.60],yaw:-.45,pose:{bodyY:-.115,headPitch:.20}},w:Plush={p:[-.40,0,.80],yaw:0,pose:{headRoll:.035}},other:Plush={p:[.97,0,0],yaw:-Math.PI/2,pose:{headPitch:.03},expression:'curious'};
 let contact:Blocking['contact'];
 const ship=t<19,exterior=t>=4&&t<7.8,lab=t>=41;
 if(t<11){a.pose.rightTarget=localToWorld(new THREE.Vector3(.05,1.12,.40),a).toArray() as V3;a.pose.headYaw=t>=8.8?-.38:0;w.pose.headYaw=-.13;w.expression=t>=1.5&&t<4?'surprised':'curious';}
 else if(t<19){
  const path:V3[]=[[-.90,0,1.60],[-.40,0,.80]];w=plushWalk(t,path,11.0,12.25);
  if(t>=12.25)w=turnPenguin(w,t,w.yaw,0,12.25,12.65,{from:w.pose.feet});
  w.expression=t<12.3?'curious':'happy';w.pose.headRoll=.055;w.pose.headPitch=-.04;w.pose.wingL=.03;w.pose.wingR=.03+.10*taps(t,14.2);w.flipperPitch=-.36*taps(t,14.2);
  a.pose.crouch=.94*between(t,11.9,18.6,.60);a.pose.headPitch=.25;a.pose.headYaw=-.12;
  const u=between(t,12.25,13.85,.43);const target:V3=[-.40,.947-.017*taps(t,12.8),.790];
  a.pose.leftTarget=blendV(restGripWorld(a,-1),target,u);a.pose.leftPole=[-.7,.4,1];
  if(t>=12.65&&t<=13.53&&taps(t,12.8)>.95)contact={side:'L',target,kind:'two-tap-head-greeting'};
  if(t>=16.1){w=turnPenguin(w,t,0,-1.30,16.1,17.3,{from:w.pose.feet});w.pose.headYaw=-.15;const p=localToWorld(new THREE.Vector3(.06,.485,-.323),w).toArray() as V3;const u=between(t,17.05,18.45,.3);a.pose.leftTarget=blendV(restGripWorld(a,-1),p,u);a.pose.leftPole=[-.6,0,1];if(u>.999)contact={side:'L',target:p,kind:'equipment-check'};}
 }
 else if(t<29){
  a=humanWalk(t,aPath,24.2,26.15);w=plushWalk(t,wPath,27.0,29.0);w.expression=t<20.7?'curious':'determined';
  // Hold Wangdoo for the continuous front-to-back transformation.
  if(t<27.0){w={p:[-.42,0,2],yaw:0,pose:{wingL:.025,wingR:.025,headRoll:.04},expression:t<20.8?'curious':'determined'};}
  if(t>=26.4&&t<27.0){const next=plushWalk(27,wPath,27,29);w=turnPenguin(w,t,0,next.yaw,26.4,27,{from:w.pose.feet,to:next.pose.feet});}
  a.pose.headYaw=-.16;
  if(t>=26.15){const target:V3=[1.12,1.12,-1.13];const u=between(t,26.15,27.95,.3);a.pose.leftTarget=blendV(restGripWorld(a,-1),target,u);a.pose.leftPole=[-.3,.1,1];if(u>.999)contact={side:'L',target,kind:'manual-release'};}
  if(t>=28.1)a=humanWalk(t,[[.72,0,-.68],[.72,0,-1.9]],28.1,29.0);
 }
 else if(t<41){
  const coverA:V3[]=[[.72,0,-1.9],[.55,0,-3.10],[-1.27,0,-3.10]],coverW:V3[]=[[-.42,0,-1.95],[-.46,0,-4.10]];
  a=humanWalk(t,coverA,30.6,32.3,'crouch');w=plushWalk(t,coverW,29.6,31.0,true);w.expression='afraid';
  if(t>=32.4&&t<35.25){a.pose.headYaw=-.40;a.pose.headPitch=-.12;w.pose.headYaw=.35;w.pose.headPitch=-.10;w.pose.wingL=.04;w.pose.wingR=.04;}
  if(t>=34.55&&t<35.25){const na=humanWalk(35.25,dashA,35.25,39.95,'run'),nw=plushWalk(35.25,dashW,35.25,40,true);a=turnPerson(a,t,a.yaw,na.yaw,34.55,35.25,{from:a.pose.feet,to:na.pose.feet});w=turnPenguin(w,t,w.yaw,nw.yaw,34.55,35.25,{from:w.pose.feet,to:nw.pose.feet});a.pose.crouch=(a.pose.crouch??0)*(1-ramp(t,34.55,35.25));}
  if(t>=35.25){a=humanWalk(t,dashA,35.25,39.95,'run');w=plushWalk(t,dashW,35.25,40.0,true);w.expression='determined';}
 }
 else{
  const ap:V3[]=[[-1.50,0,2.65],[-1.42,0,-.72]],wp:V3[]=[[-.95,0,1.85],[-.62,0,0]];
  a=humanWalk(t,ap,41.2,46.8);w=plushWalk(t,wp,41.2,47.0);
  if(t>=46.8)a=turnPerson(a,t,a.yaw,Math.PI/2,46.8,48.1,{from:a.pose.feet});
  if(t>=47)w=turnPenguin(w,t,w.yaw,Math.PI/2,47,48.15,{from:w.pose.feet});
  w.expression=t<49.2?'curious':t<66?'afraid':'surprised';w.pose.headRoll=t<49.2?.10:-.035;w.pose.headPitch=.015;
  a.pose.headPitch=t<56?.12:.30;a.pose.headYaw=t>=56?-.12:.08;
  const op:V3[]=[[.97,0,0],[.62,0,0]];other=plushWalk(t,op,50.4,53.0);other.expression='curious';
  if(t>=53)other=turnPenguin(other,t,other.yaw,-Math.PI/2,53,53.8,{from:other.pose.feet});
  if(t>=66){other=plushWalk(t,[[.62,0,0],[.3695,0,0]],66.0,66.65);other.yaw=-Math.PI/2;other.pose.headPitch=0;other.pose.headRoll=0;other.expression='curious';
   const raised=ramp(t,66.6,67.03);other.flipperPitchL=.02;other.flipperPitchR=-1.30*raised-.28*taps(t,67.1);other.pose.wingR=0;other.pose.wingL=.025;
   w.pose.headPitch=-.20*ramp(t,67.2,68.5);a.pose.headPitch=-.02;
  }
 }
 const signal=Math.max(...SIGNALS.map(at=>between(t,at-.10,at+.85,.10))),deploy=ramp(t,21.7,23.15)*(1-ramp(t,40.0,41.2))*(1-.75*between(t,29.2,34.75,.5));
 const wing:WingState={deploy,energy:Math.max(deploy,signal*.8),core:Math.max(signal,between(t,2.85,3.75,.12),ramp(t,20.8,21.3)*(1-ramp(t,40,41.3))*.7)};
 const otherWing={deploy:0,energy:t>=49.2?.10:0,core:t>=68.6?ramp(t,68.6,69.15):t>=49.2?.25:0};
 return {a,w,other,contact,ship,exterior,lab,wing,otherWing};
}
