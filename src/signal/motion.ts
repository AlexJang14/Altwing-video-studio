import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk} from '../fakeSOS/motion';
import {restGripWorld,turnPenguin,type Person} from '../reset/rig';
import type {Plush} from '../call/face';
import type {BackControls} from './Characters';
import {blocking as originalBlocking,camera as originalCamera,leverPoint as originalLever,gateOpen as originalGate} from './SignalBaseline';
export const DURATION=62,FPS=30,FRAMES=DURATION*FPS,GREETING=10.0,REPEAT=39.3,CHAMBER_Z=-9.4;
export const CUTS=[0,1.35,2.62,3,4.6,5.8,9,11.6,15,17.38,19.88,21.8,24,25.9,26.95,27.65,28.65,31.4,34,36.3,38.4,40.2,42,44.1,45.5,47.1,48.3,49.6,51,54,57,59.5,60.3,61.4,61.83];
/** The opening is the only flashback. It previews the same later physical trap. */
export const storyTime=(t:number)=>t<2.62?48.2+t*.70:t;
export function sourceTime(t:number){
 if(t>=3&&t<4.6)return THREE.MathUtils.lerp(1.35,2.65,(t-3)/1.6);
 if(t>=4.6&&t<5.8)return THREE.MathUtils.lerp(7.5,10.4,(t-4.6)/1.2);
 if(t>=5.8&&t<9)return THREE.MathUtils.lerp(10.5,12.4,(t-5.8)/3.2);
 if(t>=9&&t<11.6)return THREE.MathUtils.lerp(12.4,14.6,(t-9)/2.6);
 if(t>=11.6&&t<15)return THREE.MathUtils.lerp(14.6,20.9,(t-11.6)/3.4);
 if(t>=15&&t<24)return THREE.MathUtils.lerp(21,29.3,(t-15)/9);
 if(t>=24&&t<34)return THREE.MathUtils.lerp(32.2,43.7,(t-24)/10);
 return 46.4;
}
export const gateOpen=(t:number)=>t>=24?1:originalGate(sourceTime(t));
export const leverPoint=(t:number):V3=>originalLever(sourceTime(t));
export const taps=(t:number,at:number)=>between(t,at-.13,at+.13,.12)+between(t,at+.42-.13,at+.42+.13,.12);
export type Blocking={a:Person;w:Plush;other:Plush;wing:BackControls;otherWing:BackControls;contact?:{side:'L'|'R';target:V3;kind:string}};
export function blocking(raw:number):Blocking{
 const t=storyTime(raw);
 if(raw>=3&&raw<34){const b=originalBlocking(sourceTime(raw));
  // The reuse is the actual existing performance and back-only deployment, not a stand-in.
  b.otherWing={deploy:0,power:0,core:0,missing:true};return b;
 }
 let w:Plush={p:[-.60,0,CHAMBER_Z],yaw:Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.015},expression:'surprised'};
 let other:Plush={p:[.70,0,CHAMBER_Z],yaw:-Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.06},expression:'afraid'};
 let a:Person={p:[-1.36,0,-8.55],yaw:Math.PI/2,pose:{bodyY:-.115,headPitch:.20,headYaw:.15}};
 if(t>=35.7&&t<38.4){other=turnPenguin(other,t,-Math.PI/2,-Math.PI,35.7,37.55);other.expression='afraid';}
 if(t>=38.4){other.yaw=THREE.MathUtils.lerp(-Math.PI,-Math.PI/2,ramp(t,38.4,39.0));const warn=between(t,38.8,41.8,.3);other.pose.wingR=.025+.48*warn;other.flipperPitchR=-.8*warn;other.pose.headRoll=.10*Math.sin(t*8)*warn;}
 if(t>=42){
  const struggle=ramp(t,46.7,47.9),pull=ramp(t,48.2,61.7);
  w.p=[-.60+.025*Math.sin(t*13)*struggle,.012*Math.sin(t*11)**2*struggle,CHAMBER_Z+.015*Math.sin(t*9)*struggle];
  w.expression='afraid';w.pose.headRoll=.025+.06*Math.sin(t*6)*struggle;w.pose.headYaw=-.25*ramp(t,43.2,44.1);w.pose.wingL=.025+.13*struggle;w.pose.wingR=.025+.10*struggle;w.bodyPitch=.025*Math.sin(t*7)*struggle;
  a=humanWalk(t,[[-1.36,0,-8.55],[-1.18,0,-8.70]],43.0,44.0,'run');a.yaw=Math.PI/2;a.pose.headPitch=.3;
  a.pose.crouch=.93*ramp(t,43.75,44.55);const hold=ramp(t,44.0,45.1);
  const target:V3=[w.p[0]-.02,.73+w.p[1],w.p[2]+.25];a.pose.rightTarget=blendV(restGripWorld(a,1),target,hold);a.pose.rightPole=[-1.75,.30,-8.9];
  a.pose.leftTarget=blendV(restGripWorld(a,-1),[w.p[0]-.26,.62+w.p[1],w.p[2]+.60],hold*.85);a.pose.leftPole=[-1.6,.65,-9.0];
  a.pose.headYaw=.11*Math.sin(t*4);
  return{a,w,other,wing:{deploy:.30-.09*pull,power:.55-.34*pull,core:.25+.2*Math.sin(t*7)**2,pull:.13*pull+.006*Math.sin(t*30)*struggle,strain:struggle},otherWing:{deploy:0,power:0,core:0,missing:true}};
 }
 return{a,w,other,wing:{deploy:0,power:.07,core:.17},otherWing:{deploy:0,power:0,core:0,missing:true}};
}
export type Shot={p:V3;look:V3;fov:number};
export function camera(raw:number):Shot{
 const t=storyTime(raw),b=blocking(raw),w=b.w;
 if(raw<1.35)return{p:[-2.00,1.17,-10.20],look:[-1.00,.64,CHAMBER_Z],fov:60};
 if(raw<2.62)return{p:[.65,.87,-8.57],look:[-.62,.66,CHAMBER_Z],fov:43};
 if(raw<3)return{p:[0,1,-7],look:[0,1,-10],fov:60};
 if(raw>=3&&raw<24)return originalCamera(sourceTime(raw));
 if(raw>=24&&raw<25.9)return{p:[-1.45,1.73,-2.48],look:[.17,1.85,-5.35],fov:60};
 if(raw>=25.9&&raw<26.95)return{p:[.65,.91,-1.68],look:[-.42,.63,-2.68],fov:57};
 if(raw>=26.95&&raw<27.65)return{p:[.22,1.30,-3.25],look:[-2.27,.81,-.80],fov:68};
 if(raw>=27.65&&raw<28.65)return{p:[-1.10,1.20,-.65],look:[-1.10,.58,-3.25],fov:65};
 if(raw>=28.65&&raw<31.4)return originalCamera(39.0);
 if(raw>=31.4&&raw<34)return originalCamera(42.0);
 if(raw<36.3)return{p:[.05,1.16,-6.15],look:[.05,.59,CHAMBER_Z],fov:78};
 if(raw<38.4)return{p:[1.94,1.10,-7.95],look:[.70,.55,CHAMBER_Z],fov:53};
 if(raw<40.2)return{p:[.10,1.10,-6.45],look:[.03,.55,CHAMBER_Z],fov:76};
 if(raw<42)return{p:[-.36,1.14,-8.13],look:[.64,.81,CHAMBER_Z],fov:54};
 if(raw<44.1)return{p:[-1.85,1.68,-7.0],look:[-.60,1.19,CHAMBER_Z],fov:72};
 if(raw<45.5)return{p:[-2.03,1.36,-8.05],look:[-1.02,.92,CHAMBER_Z],fov:61};
 if(raw<47.1)return{p:[1.94,1.10,-7.95],look:[.70,.55,CHAMBER_Z],fov:49};
 if(raw<48.3)return{p:[-2.00,1.17,-10.20],look:[-1.00,.64,CHAMBER_Z],fov:60};
 if(raw<49.6)return{p:[.65,.87,-8.57],look:[-.62,.66,CHAMBER_Z],fov:43};
 if(raw<51)return{p:[-2.02,1.15,-7.43],look:[-.90,.75,CHAMBER_Z],fov:67};
 if(raw<57){const u=ramp(t,51,57);return{p:blendV([.20,1.29,-6.95],[.30,1.23,-7.05],u),look:[-.73,.72,CHAMBER_Z],fov:74};}
 if(raw<60.3){const u=ramp(t,57,59.55);return{p:blendV([-1.8,1.25,-7.6],[-.75,4.80,-8.35],u),look:blendV([-1.05,.85,CHAMBER_Z],[0,5.15,-12.2],u),fov:74};}
 if(raw<61.4)return{p:[.63,.84,-8.54],look:[w.p[0],.66,CHAMBER_Z],fov:42};
 return{p:[-2.00,1.11,-10.05],look:[-1.01,.72,CHAMBER_Z],fov:51};
}
