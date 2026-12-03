import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {blocking as preservedIntro} from '../directorsCut/motion';
import {travel,humanWalk,plushWalk,posePoint,packPoint,flipperPoint,droppedLamp as oldDrop,lampState as oldLamp,thief as oldThief,type Motion} from '../fakeSOS/motion';
import {turnPerson,turnPenguin,worldToLocal,restGripWorld,type Person,type Penguin} from '../reset/rig';
export {travel,humanWalk,plushWalk,posePoint,packPoint,flipperPoint,type Motion};
export const storyTime=(t:number)=>t;
export const introTime=(t:number)=>12+(t-10)*7/6;
export const LAMP_RELEASE=10+(14.05-12)*6/7,LAMP_CATCH=10+(14.32-12)*6/7;
export const droppedLamp=(t:number)=>oldDrop(introTime(t));
export const lampState=(t:number,b:Motion)=>oldLamp(t<16?introTime(t):19,b);
export const KNOCKS=[17.1,17.4,17.7,20.1,20.4,20.7,22.0,22.3,22.6,69.0,69.3,69.6];
export const CUTS=[0,3,5.2,8,10,10.6,11.474,13.0,14.886,15.5,16,17.8,19,20.7,22.8,24,25,27.2,28.7,31.2,32.8,34,36.8,37.5,44.3,46,48,49.6,50.4,52.8,56,63,66,66.85,68.65,69.64];
export const enhancedScan=(t:number)=>between(t,20.65,24.0,.35);
export const hatchOpen=(_t:number)=>0; // Scout sees through the service cover; the locked door never opens.
export const enginePower=(t:number)=>ramp(t,37.2,39.6)*(.55+.45*ramp(t,46,54));
export const shipDistance=(t:number)=>t<37.2?0:t<44?1.5*ramp(t,37.2,44):1.5+5.0*ramp(t,44,70);
export const departureClock=(t:number)=>Math.max(0,Math.ceil(37.2-t));
export const hookTime=(t:number)=>39.3+t*.75;
export const TOW_LOCK=49.2;
function oriented<T extends Person|Penguin>(a:T,yaw:number,small:boolean):T{const old=a.yaw;a.pose.feet=a.pose.feet?.map((f,i)=>{const side=i?1:-1,sep=small?.108:.132,p=new THREE.Vector3(...f.p).applyAxisAngle(new THREE.Vector3(0,1,0),old).add(new THREE.Vector3(...a.p));p.sub(new THREE.Vector3(Math.cos(old),0,-Math.sin(old)).multiplyScalar(side*sep)).add(new THREE.Vector3(Math.cos(yaw),0,-Math.sin(yaw)).multiplyScalar(side*sep));return{p:worldToLocal(p.toArray()as V3,{p:a.p,yaw}).toArray()as V3,yaw:0};});a.yaw=yaw;return a;}
const runA:V3[]=[[.65,0,-9.55],[.65,0,-3],[.52,0,1.0],[.25,0,5.0]],runW:V3[]=[[-.35,0,-9.0],[-.35,0,-2],[-.45,0,1.0],[-.60,0,5.3]];
const approachA:V3[]=[[.25,0,5],[-.65,0,6.0],[-1.05,0,6.8]],approachW:V3[]=[[-.60,0,5.3],[-1.0,0,6.25],[-1.65,0,7.25]];
const braceA:V3[]=[[-1.05,0,6.8],[-1.05,0,6.65]],braceW:V3[]=[[-1.65,0,7.25],[-1.65,0,7.10]];
const fullRunA:V3[]=[...runA,...approachA.slice(1)],fullRunW:V3[]=[...runW,...approachW.slice(1)];
const pullA:V3[]=[[-1.05,0,6.8],[0,0,5.35]],pullW:V3[]=[[-1.65,0,7.25],[-.60,0,5.80]];
export function blocking(t:number):Motion{
 if(t>=10&&t<16){const b=preservedIntro(introTime(t));b.ship=true;b.exterior=false;return b;}
 let a:Person={p:[.30,0,.16],yaw:-Math.PI/2,pose:{bodyY:-.115,headPitch:.2}},w:Motion['w']={p:[-.28,0,.25],yaw:Math.PI/2,pose:{headYaw:-.3}};let contact:Motion['contact'];
 const ship=t>=5.2&&t<16,exterior=t>=3&&t<5.2||t>=8&&t<10;
 if(t<3){a={p:[.65,0,2.6],yaw:0,pose:{bodyY:-.115,headPitch:-.1}};w={p:[-.35,0,2.9],yaw:0,pose:{headPitch:-.15}};return{a,w,ship:false,exterior:false};}
 if(t>=16&&t<17.8){a=humanWalk(t,[[.62,0,-6.0],[.62,0,-7.1]],16,17.8);w=plushWalk(t,[[-.35,0,-5.5],[-.35,0,-6.6]],16,17.8);}
 else if(t>=17.8&&t<24.3){a=humanWalk(t,[[.62,0,-7.1],[.65,0,-9.55]],17.8,20.7);w=plushWalk(t,[[-.35,0,-6.6],[-.35,0,-9.0]],17.9,20.8);a.pose.headYaw=.2;w.pose.headPitch=.10;w.pose.headRoll=.05;}
 else if(t>=24.3&&t<26.2){a=humanWalk(20.7,[[.62,0,-7.1],[.65,0,-9.55]],17.8,20.7);w=plushWalk(20.8,[[-.35,0,-6.6],[-.35,0,-9.0]],17.9,20.8);a=turnPerson(a,t,Math.PI,0,25.45,26.2,{from:a.pose.feet,to:travel(26.2,fullRunA,26.2,38.2,'run').feet});w=turnPenguin(w,t,Math.PI,0,25.45,26.2,{from:w.pose.feet,to:travel(26.2,fullRunW,26.2,38.2,'small-run').feet});a.pose.rightTarget=blendV(restGripWorld(a,1),posePoint([0,1.20,.34],a),between(t,25.0,25.9,.20));a.pose.headPitch=.25*between(t,25,25.9,.20);w.pose.headYaw=-.45*between(t,25,26,.2);}
 else if(t>=26.2&&t<38.2){a=humanWalk(t,fullRunA,26.2,38.2,'run');w=plushWalk(t,fullRunW,26.2,38.2,true);a.pose.headYaw=-.20*ramp(t,37.2,38.2);}
 else if(t>=38.2&&t<40){a=humanWalk(38.2,fullRunA,26.2,38.2,'run');w=plushWalk(38.2,fullRunW,26.2,38.2,true);a=turnPerson(a,t,a.yaw,0,38.2,39.2,{from:a.pose.feet,to:oriented(humanWalk(40,pullA,40,43.8,'crouch'),0,false).pose.feet});w=turnPenguin(w,t,w.yaw,0,38.2,39.2,{from:w.pose.feet,to:oriented(plushWalk(40,pullW,40,43.8),0,true).pose.feet});a.pose.crouch=.90*ramp(t,38.8,39.45);a.pose.bodyY=-.115+.07*ramp(t,38.8,39.45);a.pose.headYaw=-.32;a.pose.headPitch=.1;w.pose.wingL=.23;w.pose.wingR=.23;w.pose.headRoll=.06*Math.sin(t*20);w.pose.headPitch=-.17;w.bodyPitch=-.06*between(t,38.8,40,.2);const reach=ramp(t,39.5,40);a.pose.leftTarget=blendV(restGripWorld(a,-1),packPoint(w),reach);a.pose.leftPole=[-.4,0,-1];}
 else if(t>=40){a=oriented(humanWalk(t,pullA,40,43.8,'crouch'),0,false);w=oriented(plushWalk(t,pullW,40,43.8),0,true);a.pose.crouch=.90;a.pose.bodyY=-.045;a.pose.headPitch=.24;w.pose.wingL=.18;w.pose.wingR=.18;w.pose.headPitch=-.18;w.pose.headYaw=.4;
  const help=1-ramp(t,44.0,44.5);if(t<44.5){a.pose.leftTarget=blendV(restGripWorld(a,-1),packPoint(w),help);a.pose.leftPole=[-.4,0,-1];if(help>.999)contact={side:'L',target:packPoint(w),kind:'exhaust-harness-pull'};}
  if(t>=44.5){a=turnPerson(a,t,0,-.93,44.5,46,{from:a.pose.feet});a.pose.crouch=.90;a.pose.bodyY=-.045;a.pose.headPitch=.26;a.pose.headYaw=.12;w.pose.headYaw=.7;w.pose.headPitch=-.24;w.pose.wingL=.03;w.pose.wingR=.03;}
  if(t>=48&&t<50.3){a.pose.lean=.10;const reach=between(t,48.05,49.7,.45);a.pose.leftTarget=blendV(restGripWorld(a,-1),packPoint(w),reach);a.pose.leftPole=[-.4,0,-1];if(reach>.999)contact={side:'L',target:packPoint(w),kind:'tow-carabiner-lock'};}
  if(t>=50.3){w=turnPenguin(w,t,0,-.60,50.3,51.7,{from:w.pose.feet});a.pose.lean=.02;a.pose.headYaw=-.06+.14*Math.sin(t*.8);w.pose.headYaw=-.65*ramp(t,50.3,51.7);w.pose.headPitch=-.12;w.pose.bodyRoll=.008*Math.sin(t*9);a.pose.headYaw=.12+.82*ramp(t,54.5,56);a.pose.bodyY+=.005*Math.sin(t*7);}
  if(t>=66.7){a.pose.rightTarget=blendV(restGripWorld(a,1),posePoint([-.02,1.28,.36],a),ramp(t,66.7,66.88));a.pose.rightPole=[.7,.3,1];a.pose.headPitch=.30;}
  if(t>=68.65){a=turnPerson(a,t,-.93,-2.60,68.65,69.30,{from:a.pose.feet});w=turnPenguin(w,t,-.60,-2.50,68.65,69.35,{from:w.pose.feet});a.pose.headYaw=-.54*ramp(t,68.65,69.2);a.pose.headPitch=.30-.35*ramp(t,68.65,69.2);w.pose.headYaw=-.65;w.pose.headPitch=.04;}
 }
 return{a,w,contact,ship,exterior};
}
export function thief(t:number):Person{return oldThief(t<2?t*3.8/2:t<4.3?3.8+(t-2)*.5/2.3:t<6.2?4.3+(t-4.3)*.8/1.9:5.1);}
export {transmittingActor} from '../directorsCut/motion';
export function towEnds(t:number,b=blocking(t)){const belt=posePoint([-.14,1.05,.14],b.a),hand=b.a.pose.leftTarget??restGripWorld(b.a,-1),socket=packPoint(b.w);return{belt,tip:t<TOW_LOCK?hand:socket,socket,locked:t>=TOW_LOCK};}
export function debrisState(t:number,i:number){const start=38.4+i*.19,cycle=3.2,age=((t-start)%cycle+cycle)%cycle;if(t<start||age>2.25)return null;const v=.30+.035*(i%9),p:V3=[-2.6+.12*Math.sin(i*2.1)+v*age,.78+.25*Math.sin(i*1.7)+(1.0+.12*(i%3))*age-1.4*age*age,9.15-(2.65+.18*(i%4))*age];if(p[1]<.045)return null;return{p,rotation:[age*6+i,age*4,i]as V3};}

export function towPoints(t:number,b=blocking(t)):V3[]{const e=towEnds(t,b),start=new THREE.Vector3(...e.belt),end=new THREE.Vector3(...e.tip);if(!e.locked)return Array.from({length:15},(_,i)=>{const u=i/14,p=start.clone().lerp(end,u);p.y-=.07*Math.sin(Math.PI*u);return p.toArray()as V3;});const centre=new THREE.Vector3(...b.w.p),a=Math.atan2(start.x-centre.x,start.z-centre.z),c=Math.atan2(end.x-centre.x,end.z-centre.z);let diff=c-a;while(diff>Math.PI)diff-=2*Math.PI;while(diff<-Math.PI)diff+=2*Math.PI;const points:V3[]=[e.belt];for(let i=0;i<=12;i++){const u=i/12,theta=a+diff*u;points.push([centre.x+.35*Math.sin(theta),start.y+(end.y-start.y)*u-.07*Math.sin(Math.PI*u),centre.z+.35*Math.cos(theta)]);}points.push(e.tip);return points;}
