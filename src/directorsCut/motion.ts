import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {blocking as previous,thief as previousThief,travel,humanWalk,plushWalk,posePoint,packPoint,flipperPoint,droppedLamp,lampState,LAMP_RELEASE,LAMP_CATCH,type Motion} from '../fakeSOS/motion';
import {turnPerson,turnPenguin,worldToLocal,restGripWorld,type Person,type Penguin} from '../reset/rig';
export {travel,humanWalk,plushWalk,posePoint,packPoint,flipperPoint,droppedLamp,lampState,LAMP_RELEASE,LAMP_CATCH,type Motion};
export const storyTime=(t:number)=>t;
export const KNOCKS=[21.7,22,22.3,24.8,25.1,25.4,29.2,29.5,29.8,71,71.3,71.6];
export const CUTS=[0,1.15,2.7,3,4,6.8,9,12,12.65,13.72,14.4,15.8,17.75,19,21,22.6,24,26.25,26.55,28.45,29.35,30.6,32,35.3,40.7,43,43.8,46.27,46.98,48.28,50.26,52.68,54,55.1,56.5,57.2,59,60.5,61.5,67.4,68,68.85,70.45,71.64];
export function oldTime(t:number){if(t<4)return 6.9;if(t<26.4)return t;if(t<32)return 26.4+(t-26.4)*10.6/5.6;if(t<43)return 37+(t-32)*9/11;if(t<54)return 46+(t-43)*10/11;if(t<56.5)return 56+(t-54)*2.45/2.5;return 58.45;}
export const gateGap=(t:number)=>t<45.64?3.15:t<46.74?3.15-1.53*ramp(t,45.64,46.74):t<53.8?1.62:t<61.5?1.62-.32*ramp(t,53.8,61.5):t<67.5?1.30-.28*ramp(t,61.5,67.5):1.02-.94*ramp(t,67.5,71.64);
export const shipDistance=(t:number)=>t<43?0:t<46.7?.35*ramp(t,43,46.7):t<54?.35+3.40*ramp(t,46.7,54):3.75+7*ramp(t,54,72);
export const hatchOpen=(t:number)=>ramp(t,28.75,29.25);
export const enhancedScan=(t:number)=>between(t,26.25,28.65,.45);
export const departureClock=(t:number)=>Math.max(0,Math.ceil(46.7-t));
function oriented<T extends Person|Penguin>(a:T,yaw:number,small:boolean):T{
 const old=a.yaw; a.pose.feet=a.pose.feet?.map((f,i)=>{const side=i?1:-1,sep=small?.108:.132;
 const p=new THREE.Vector3(...f.p).applyAxisAngle(new THREE.Vector3(0,1,0),old).add(new THREE.Vector3(...a.p));
 p.sub(new THREE.Vector3(Math.cos(old),0,-Math.sin(old)).multiplyScalar(side*sep)).add(new THREE.Vector3(Math.cos(yaw),0,-Math.sin(yaw)).multiplyScalar(side*sep));
 return{p:worldToLocal(p.toArray() as V3,{p:a.p,yaw}).toArray() as V3,yaw:0};}); a.yaw=yaw;return a;
}
export function blocking(t:number):Motion{
 const b=previous(oldTime(t));
 b.ship=t>=6.8&&t<19;b.exterior=(t>=4&&t<6.8)||(t>=9&&t<12);
 if(t>=12&&t<19){b.w.pose.wingR=.43+.77*between(t,12.8,14.35,.3);
 const pat=b.w.pat??0;if(b.a.pose.leftTarget)b.a.pose.leftTarget[1]+=.010*pat;if(b.contact?.kind==='gentle-head-pat')b.contact.target[1]+=.010*pat;
 for(const [s,e] of [[17.85,18.03],[18.22,18.38]])if(t>=s&&t<=e)b.w.p[1]+=4.9*(t-s)*(e-t);
 }
 if(t>=42.2&&t<43){b.a.pose.headYaw=.5;b.w.pose.headYaw=-.55;}
 if(t>=56.5){
  const oldFeetA=b.a.pose.feet,oldFeetW=b.w.pose.feet;
  if(t<57.2){b.a=turnPerson(b.a,t,-.94,-.94,56.5,57.2,{from:oldFeetA,to:oriented(humanWalk(57.2,[[.35,0,6.5],[.35,0,7.05]],57.2,61,'crouch'),-.94,false).pose.feet});b.w=turnPenguin(b.w,t,Math.PI,Math.PI,56.5,57.2,{from:oldFeetW,to:oriented(plushWalk(57.2,[[-.22,0,6.92],[-.22,0,7.47]],57.2,61),Math.PI,true).pose.feet});}
  else{
   const later=t>=61.5,start=later?61.5:57.2,end=later?67.4:61;
   b.a=oriented(humanWalk(t,[[.35,0,later?7.05:6.50],[.35,0,later?7.60:7.05]],start,end,'crouch'),-.94,false);
   b.w=oriented(plushWalk(t,[[-.22,0,later?7.47:6.92],[-.22,0,later?8.02:7.47]],start,end),Math.PI,true);
  }
  b.a.pose.crouch=.75;b.a.pose.bodyY=-.055;b.a.pose.headYaw=-.05;b.a.pose.headPitch=.25;b.w.pose.headYaw=-.72;b.w.pose.headPitch=-.27;b.w.pose.wingR=.04;b.w.pose.wingL=.04;
  if(t>=67.4)b.a=turnPerson(b.a,t,-.94,-Math.PI,67.4,68.65,{from:b.a.pose.feet});
  if(t>=68.7){b.a.pose.rightTarget=blendV(restGripWorld(b.a,1),posePoint([-.02,1.28,.36],b.a),ramp(t,68.7,68.88));b.a.pose.rightPole=[.7,.3,1];b.a.pose.headPitch=.30-.45*ramp(t,70.65,71.2);b.a.pose.lean=-.045*ramp(t,70.65,71.2);}
  if(t>=71)b.w.pose.headYaw=-.72+.95*ramp(t,71,71.5);
  delete b.contact;
 }
 return b;
}
export function thief(t:number):Person{return previousThief(t<3.3?t*3.8/3.3:t<6.7?3.8+(t-3.3)*.5/3.4:t<8.7?4.3+(t-6.7)*.8/2:5.1);}
export function openingActor(t:number):Person{return previousThief(t<1.15?.3+1.5*t:4.2+.7*(t-1.15));}
export function transmittingActor(t:number):Person{let a=previousThief(5.4);a=turnPerson(a,t,Math.PI,3.0,0,.28,{from:a.pose.feet});a.pose.headYaw=-1.12;a.pose.headPitch=-.08;a.pose.leftTarget=blendV(restGripWorld(a,-1),[.65,1.09,-2.06],ramp(t,.28,.62));a.pose.leftPole=[-.5,0,1];return a;}

// A real quarter-panel lands on the deck; collision extent includes both rotations.
export function fallingPanelState(t:number){if(t<58.7)return null;const angle=.25*(1-ramp(t,58.7,59.287)),rotation:[number,number,number]=[angle,.15,0],m=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...rotation)),e=m.elements,half=Math.abs(e[1])*.125+Math.abs(e[5])*.045+Math.abs(e[9])*.12;return{p:[.92+.20*ramp(t,58.7,59.287),Math.max(1.75-4.9*(t-58.7)**2,half+.001),7.10+.70*ramp(t,58.7,59.287)] as V3,rotation};}
