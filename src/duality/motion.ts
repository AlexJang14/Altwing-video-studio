import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk,travel,posePoint} from '../fakeSOS/motion';
import {turnPerson as rawTurnPerson,turnPenguin as rawTurnPenguin,restGripWorld,type Person} from '../reset/rig';
import type {Plush} from './face';
export const CUTS=[0,1.45,3.98,4,7.3,11,15.8,19,24.7,28,30.6,33,35.7,39,42.4,45.3,48,51,54.6,56,58.2,60.3,62.3,64,69.8];
export const CHASE_A:V3[]=[[.35,0,9.2],[1.05,0,13.0],[1.05,0,16.5],[-.35,0,18.5],[-.35,0,22],[.25,0,26],[.55,0,30.0]];
export const CHASE_W:V3[]=CHASE_A.map(p=>[p[0]-.92,0,p[2]-.45]);
export const CHASE_C:V3[]=[[3.85,0,8.5],[1.6,0,9.5],[.98,0,12.5],[1.10,0,16.2],[-.60,0,18.6],[-.65,0,21.3],[-.55,0,25.5],[-.25,0,27.8]];
const turnPerson=(a:Person,t:number,from:number,to:number,s:number,e:number)=>rawTurnPerson(a,t,from,to,s,e,{from:a.pose.feet});
const turnPenguin=(w:Plush,t:number,from:number,to:number,s:number,e:number)=>rawTurnPenguin(w,t,from,to,s,e,{from:w.pose.feet});
const walkA=(t:number,path:V3[],s:number,e:number,run=false)=>humanWalk(t,path,s,e,run?'run':undefined);
const walkW=(t:number,path:V3[],s:number,e:number,run=false)=>plushWalk(t,path,s,e,run) as Plush;
export type Motion={a:Person;w:Plush&{squash?:number};missing:Person;showAstronaut:boolean;showMissing:boolean;showCreature:boolean;contact?:V3};
export function blocking(t:number):Motion{
 let a=walkA(t,[[.35,0,-.8],[.35,0,4.8]],4,11),w:Plush&{squash?:number}=walkW(t,[[-.58,0,-1.1],[-.58,0,4.45]],4,11);
 let missing:Person={p:[.95,0,32.15],yaw:Math.PI,pose:{bodyY:-.03,crouch:.22,headPitch:.17}};
 if(t<4){w={p:[-1.10,0,33.6],yaw:Math.PI,pose:{headRoll:.02,headPitch:.02},expression:t<1.2?'curious':'afraid'};w.pose.headYaw=-.22*ramp(t,1.1,2.3);w.pose.bodyRoll=.006*Math.sin(t*37);}
 if(t>=11&&t<28){
  a=walkA(11,[[.35,0,-.8],[.35,0,4.8]],4,11);
  w=walkW(11,[[-.58,0,-1.1],[-.58,0,4.45]],4,11);
  const hello=between(t,11.6,17.3,.7);a.pose.crouch=.75*hello;a.pose.headPitch=.3*hello;
  const target:V3=[w.p[0]+.07,.59,w.p[2]-.33];
  a.pose.leftTarget=blendV(restGripWorld(a,-1),target,between(t,13.3,15.6,.4));a.pose.leftPole=[-.3,-.45,-1];
  w.pose.headRoll=.10*between(t,12.6,15.1,.4)-.09*between(t,17.3,19.4,.4);
  w.pose.headYaw=.12*between(t,12,16,.5)-.28*between(t,17.4,20.4,.4);
  w.pose.bob=.012*Math.sin(Math.PI*ramp(t,12.5,13.2))**2;
  if(t>=19)w=turnPenguin(w,t,0,-.15,22.5,24.1) as Plush;
  if(t>=22.5)w.pose.headYaw=-.52*between(t,22.5,25.5,.55);
  w.pose.wingL=w.pose.wingR=.06+.17*between(t,22.0,25.7,.7);
  if(t>=25.7&&t<26.4){
   const nextA=walkA(26.4,[[.35,0,4.8],[.35,0,9.2]],26.4,28),nextW=walkW(26.4,[[-.58,0,4.45],[-.57,0,8.75]],26.4,28);
   a=rawTurnPerson(a,t,0,0,25.7,26.4,{from:a.pose.feet,to:nextA.pose.feet});
   w=rawTurnPenguin(w,t,-.15,nextW.yaw,25.7,26.4,{from:w.pose.feet,to:nextW.pose.feet}) as Plush;
  }
  if(t>=26.4){const an=walkA(28,[[.35,0,4.8],[.35,0,9.2]],26.4,28),wn=walkW(28,[[-.58,0,4.45],[-.57,0,8.75]],26.4,28);a=walkA(t,[[.35,0,4.8],[.35,0,9.2]],26.4,28);w=walkW(t,[[-.58,0,4.45],[-.57,0,8.75]],26.4,28);}
  w.expression=t<16?'happy':t<19?'curious':'determined';
 }
 if(t>=28&&t<39){a=walkA(t,CHASE_A,28,39,true);w=walkW(t,CHASE_W,28,39,true);w.expression=t<29.3?'surprised':'determined';w.pose.headYaw=.20*between(t,32,33,.3);w.squash=.012*Math.sin(t*19);}
 if(t>=39&&t<48){
  a=walkA(t,[[.55,0,30.0],[.28,0,31.5]],39,41.0);w=walkW(t,[[-.37,0,29.55],[-1.05,0,31.1]],39,41.0);
  if(t>=41){a=turnPerson(a,t,a.yaw,0,41,41.7);w=turnPenguin(w,t,w.yaw,Math.PI,41.5,42.6) as Plush;}
  a.pose.headPitch=.10;a.pose.rightTarget=blendV(restGripWorld(a,1),[.61,1.02,32.0],between(t,40.6,44.0,.5));a.pose.rightPole=[.5,-.2,1];
  missing.pose.crouch=.22*(1-ramp(t,41,44));missing.pose.headPitch=.10;missing.pose.headYaw=.35*between(t,42,44,.3);
  w.expression=t<42.4?'relieved':t<45.3?'curious':'determined';
  w.pose.headYaw=.28*between(t,43.0,44.5,.3);w.pose.headRoll=.10*between(t,43,44.2,.3);
 }
 if(t>=48){
  a=walkA(t,[[.28,0,31.5],[1.6,0,30],[3.3,0,29.3],[4.45,0,29.2]],48,55.7);
  missing=walkA(t,[[.95,0,32.15],[1.6,0,30.9],[3.25,0,30.25],[4.35,0,30.1]],48,55.7);
  missing.pose.lean=-.06;missing.pose.bodyY=-.045;missing.pose.headPitch=.18;
  if(t>=50.3&&t<53.5){a.pose.headYaw=-.85*between(t,50.3,53.5,.5);a.pose.leftTarget=blendV(restGripWorld(a,-1),[.0,1.2,31.8],between(t,50.8,52.0,.3));a.pose.leftPole=[-.5,.2,1];}
  if(t<56){w=walkW(t,[[-1.05,0,31.1],[-1.40,0,32.1],[-1.10,0,33.65]],48,55.6,true);w.expression='determined';w.pose.headYaw=-.25*between(t,50,51.4,.4);}
  else{
   w=walkW(55.6,[[-1.05,0,31.1],[-1.40,0,32.1],[-1.10,0,33.65]],48,55.6,true);
   w=turnPenguin(w,t,w.yaw,Math.PI,56.0,57.2) as Plush;
   w.pose.headPitch=t<61.5?-.16:.14*ramp(t,61.5,63);w.pose.headRoll=.018*Math.sin(t*6);
   w.pose.bodyRoll=t<62?.005*Math.sin(t*37):0;
   w.pose.wingL=w.pose.wingR=t<62?.02:.10;
   w.expression=t<60.6?'afraid':t<64?'surprised':'curious';
   if(t>=65.5){w.pose.headPitch=.26*ramp(t,65.5,68.9);w.pose.wingR=.10+.34*ramp(t,67.1,69.78);w.flipperPitch=-.23*ramp(t,67.1,69.78);}
  }
 }
 return{a,w,missing,showAstronaut:t>=4&&t<56,showMissing:t>=39&&t<56,showCreature:t<4||t>=28};
}
export function escapeSeparation(t:number){const b=blocking(t);return Math.hypot(b.w.p[0]-b.a.p[0],b.w.p[2]-b.a.p[2]);}
