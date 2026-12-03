import *as THREE from'three';import{ramp,between,blendV,type V3}from'../characters/performance';import{blocking as savedDocking,debrisState as savedDebris}from'../docking/motion';import{blocking as savedIntro}from'../directorsCut/motion';import{humanWalk,plushWalk,travel,posePoint,packPoint,thief as oldThief}from'../fakeSOS/motion';import{turnPerson,turnPenguin,worldToLocal,restGripWorld,type Person,type Penguin}from'../reset/rig';import{type Plush}from'./face';
export{humanWalk,plushWalk,travel,posePoint,packPoint};export{transmittingActor}from'../directorsCut/motion';
export type Motion={a:Person;w:Plush;contact?:{side:'L'|'R';target:V3;kind:string};ship:boolean;exterior:boolean};
export const storyTime=(display:number)=>display<3?17.7+display:display;
export const introTime=(t:number)=>12+(t-10)*7/5.5;
export const LAMP_RELEASE=10+(14.05-12)*5.5/7,LAMP_CATCH=10+(14.32-12)*5.5/7;
export const KNOCKS=[.10,.42,.74,17.8,18.12,18.44,22.6,22.92,23.24,67.05,67.37,67.69];
export const CUTS=[0,3,5.3,8.4,10,10.9,11.6,13,14.8,15.5,17,17.7,20.6,22.7,24.4,25.7,27,28.3,30,32.2,33,37.5,42.3,47.3,47.7,48.3,49.3,52.3,52.6,55.6,56,62,65,65.45,67.05,67.82];
export const SCOUT_WAVE_1:[number,number]=[20.0,22.0],SCOUT_WAVE_2:[number,number]=[22.9,25.5];
export function scanState(t:number){const first=between(t,...SCOUT_WAVE_1,.15),second=between(t,...SCOUT_WAVE_2,.22),u=second>0?ramp(t,22.9,25.15):ramp(t,20.0,21.75);return{strength:Math.max(first,second),second,first,centreY:.68+.88*u,reveal:between(t,23.15,26.05,.35),width:second>0?.34:.055};}
export const enhancedScan=(t:number)=>scanState(t).reveal;export const hatchOpen=(_t:number)=>0;
export const enginePower=(t:number)=>ramp(t,43.2,44.9)*(.55+.45*ramp(t,49,61));
export const shipDistance=(t:number)=>t<43.2?0:t<49?1.4*ramp(t,43.2,49):1.4+6*ramp(t,49,68);
export const departureClock=(t:number)=>Math.max(0,Math.ceil(43.2-t-1e-7));export const TOW_LOCK=48.55;
const knots=[[33,26.2],[43.3,38.2],[44.8,40],[47.3,43.8],[47.7,44.5],[48,46],[48.05,48.05],[49,50.3],[65,57.5],[65.45,66.95],[67.05,68.65],[67.60,69.30],[68,69.7]];
export function actionTime(t:number){for(let i=1;i<knots.length;i++)if(t<=knots[i][0]){const[a,x]=knots[i-1],[b,y]=knots[i];return x+(y-x)*(t-a)/(b-a);}return 69.7;}
function oriented<T extends Person|Penguin>(a:T,yaw:number,small=false):T{const old=a.yaw;a.pose.feet=a.pose.feet?.map((f,i)=>{const side=i?1:-1,sep=small?.108:.132,p=new THREE.Vector3(...f.p).applyAxisAngle(new THREE.Vector3(0,1,0),old).add(new THREE.Vector3(...a.p));p.sub(new THREE.Vector3(Math.cos(old),0,-Math.sin(old)).multiplyScalar(side*sep)).add(new THREE.Vector3(Math.cos(yaw),0,-Math.sin(yaw)).multiplyScalar(side*sep));return{p:worldToLocal(p.toArray()as V3,{p:a.p,yaw}).toArray()as V3,yaw:0};});a.yaw=yaw;return a;}
export function blocking(display:number):Motion{const t=storyTime(display);
 if(t>=10&&t<15.5){const b=savedIntro(introTime(t));if(t<=LAMP_RELEASE)b.w.pose.wingR=(b.w.pose.wingR??0)+.10;b.ship=true;b.exterior=false;return b;}
 if(t>=33){const b=savedDocking(actionTime(t))as Motion;b.w.expression=t<47.65?'afraid':t<48.15?'relieved':t<49.3?'protective':'afraid';
  if(t>=49&&t<67.05){const base=savedDocking(50.3);b.w=base.w;b.w.expression='afraid';b.a=base.a;b.w=turnPenguin(b.w,t,0,2.15,49,50.7,{from:base.w.pose.feet});if(t>=58){b.w=turnPenguin(b.w,t,2.15,.15,58,58.7,{from:b.w.pose.feet});}if(t>=60){b.w=turnPenguin(b.w,t,.15,2.15,60,60.8,{from:b.w.pose.feet});}
   b.w.pose.headPitch=-.25;b.w.pose.headYaw=.04;b.w.pose.headRoll=.025*between(t,56.5,57.1,.15);b.w.pose.wingL=.10+.15*between(t,59.5,59.9,.12);b.w.pose.wingR=.10;b.a.pose.headPitch=.28;b.a.pose.headYaw=.82*(between(t,57.5,59.7,.4)+between(t,62.2,64.0,.4));
   if(t>=56){const brace=between(t,56.8,58.1,.22);b.a.pose.rightTarget=blendV(restGripWorld(b.a,1),[.25,1.18,5.92],brace);b.a.pose.rightPole=[.6,.3,1];}if(t>=65){b.a=savedDocking(Math.min(68.50,66.7+(t-65)*1.18)).a;b.a.pose.headYaw=0;b.w.pose.headPitch=-.28;}
  }
  if(t>=67.05){const u=ramp(t,67.10,67.60);b.a=savedDocking(68.65+u*.65).a;const start=savedDocking(50.3).w;b.w=turnPenguin(start,50.7,0,2.15,49,50.7,{from:start.pose.feet});b.w=turnPenguin(b.w,t,2.15,Math.PI,67.1,67.6,{from:b.w.pose.feet});b.w.pose.headPitch=.04;b.w.pose.headYaw=0;b.w.expression='afraid';}
  return b;
 }
 if(t>=17){let a:Person,w:Plush;const nearA:V3[]=[[.65,0,-8.85],[.65,0,-9.55]],nearW:V3[]=[[-.35,0,-8.25],[-.35,0,-9.0]];a=humanWalk(t,nearA,17,17.7);w=plushWalk(t,nearW,17,17.7);w.pose.headRoll=.10*between(t,17.4,18.6,.25);w.pose.headPitch=.06;
  if(t>=20&&t<20.4)a=turnPerson(a,t,Math.PI,Math.PI,20,20.4,{from:a.pose.feet,to:travel(20.4,[[.65,0,-9.55],[.65,0,-10.08]],20.4,21.7).feet});
  if(t>=20.4&&t<25.7){a=humanWalk(t,[[.65,0,-9.55],[.65,0,-10.08]],20.4,21.7);const reach=between(t,21.65,25.7,.35);a.pose.leftTarget=blendV(restGripWorld(a,-1),[.82,1.25,-10.44],reach);a.pose.leftPole=[-.5,0,1];a.pose.headPitch=.13;}
  if(t>=25.7){a=oriented(humanWalk(t,[[.65,0,-10.08],[.65,0,-9.55]],25.7,26.9),Math.PI);if(t>=27)a=turnPerson(a,t,Math.PI,5.21,27,28.3,{from:a.pose.feet});a.pose.headPitch=.32;const comfort=between(t,27.4,29.4,.4);a.pose.rightTarget=blendV(restGripWorld(a,1),posePoint([.12,1.16,.23],a),comfort);w.pose.headPitch=t<28.1?.27:-.25;w.pose.wingR=.36*between(t,27.7,29.0,.35);w.pose.headRoll=.055;}
  w.expression=t<20.3?'curious':t<22.3?'protective':t<23?'surprised':t<26.2?'protective':t<28.15?'relieved':'curious';
  if(t>=19.7&&t<26.3){w.pose.wingL=.36*between(t,19.7,26.3,.3);w.pose.wingR=.36*between(t,19.7,26.3,.3);w.pose.headRoll=t>22.1?.11*between(t,22.1,23.0,.25):0;}
  if(t>=30){a.pose.rightTarget=blendV(restGripWorld(a,1),posePoint([0,1.20,.34],a),between(t,30,32.5,.25));a.pose.headPitch=.28;w.expression='afraid';w.pose.headYaw=-.1;}
  if(t>=32.2){a=turnPerson(a,t,5.21,Math.PI*2,32.2,33,{from:a.pose.feet,to:travel(26.2,[[.65,0,-9.55],[.65,0,-3],[.52,0,1],[.25,0,5],[-.65,0,6],[-1.05,0,6.8]],26.2,38.2,'run').feet});w=turnPenguin(w,t,Math.PI,Math.PI*2,32.2,33,{from:w.pose.feet,to:travel(26.2,[[-.35,0,-9],[-.35,0,-2],[-.45,0,1],[-.6,0,5.3],[-1,0,6.25],[-1.65,0,7.25]],26.2,38.2,'small-run').feet});}
  return{a,w,ship:false,exterior:false};
 }
 return{a:{p:[.30,0,.16],yaw:-Math.PI/2,pose:{bodyY:-.115,headPitch:.2}},w:{p:[-.28,0,.25],yaw:Math.PI/2,pose:{headYaw:-.3}},ship:t>=5.3&&t<17,exterior:t>=3&&t<5.3||t>=8.4&&t<10};
}
// Use the original calibrated world transform, correcting only the 3 mm shoulder inset.
import{flipperPoint as oldFlipper,lampState as oldLamp}from'../fakeSOS/motion';
export function heldLamp(w:Plush):V3{const p=new THREE.Vector3(...oldFlipper(w));p.add(new THREE.Vector3(-.003,0,0).applyAxisAngle(new THREE.Vector3(0,1,0),w.yaw));return p.toArray()as V3;}
export const flipperPoint=heldLamp;
export function droppedLamp(t:number):V3{const p=heldLamp(blocking(LAMP_RELEASE).w),target:V3=[.02,.44,-.03],d=LAMP_CATCH-LAMP_RELEASE,u=THREE.MathUtils.clamp(t-LAMP_RELEASE,0,d);return[p[0]+(target[0]-p[0])*u/d,p[1]+((target[1]-p[1]+4.9*d*d)/d)*u-4.9*u*u,p[2]+(target[2]-p[2])*u/d];}
export function lampState(t:number,b:Motion){if(t<LAMP_RELEASE)return{p:heldLamp(b.w),yaw:b.w.yaw+Math.PI/2,roll:0};if(t<LAMP_CATCH)return{p:droppedLamp(t),yaw:Math.PI,roll:(t-LAMP_RELEASE)*10};return oldLamp(t<15.5?introTime(t):19,b as any);}
export const thief=(t:number)=>oldThief(t<2?t*3.8/2:t<4.3?3.8+(t-2)*.5/2.3:t<6.2?4.3+(t-4.3)*.8/1.9:5.1);
export const debrisState=(t:number,i:number)=>t<43.3?null:savedDebris(38.2+(t-43.3),i);
export function towEnds(t:number,b=blocking(t)){return{belt:posePoint([-.14,1.05,.14],b.a),tip:t<TOW_LOCK?b.a.pose.leftTarget??restGripWorld(b.a,-1):packPoint(b.w),socket:packPoint(b.w),locked:t>=TOW_LOCK};}
export function towPoints(t:number,b=blocking(t)):V3[]{const e=towEnds(t,b),start=new THREE.Vector3(...e.belt),end=new THREE.Vector3(...e.tip);if(!e.locked)return Array.from({length:15},(_,i)=>{const u=i/14,p=start.clone().lerp(end,u);p.y-=.07*Math.sin(Math.PI*u);return p.toArray()as V3;});const centre=new THREE.Vector3(...b.w.p),a=Math.atan2(start.x-centre.x,start.z-centre.z),c=Math.atan2(end.x-centre.x,end.z-centre.z);let diff=c-a;while(diff>Math.PI)diff-=2*Math.PI;while(diff<-Math.PI)diff+=2*Math.PI;const points:V3[]=[e.belt];for(let i=0;i<=12;i++){const u=i/12,theta=a+diff*u;points.push([centre.x+.35*Math.sin(theta),start.y+(end.y-start.y)*u-.07*Math.sin(Math.PI*u),centre.z+.35*Math.cos(theta)]);}points.push(e.tip);return points;}
