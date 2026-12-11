import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk} from '../fakeSOS/motion';
import {restGripWorld,turnPenguin,type Person} from '../reset/rig';
import type {Plush} from '../call/face';
import {blocking as priorBlocking,camera as priorCamera,sourceTime as priorSource,gateOpen as priorGate,leverPoint as priorLever} from './TrapBaseline';
import {bodyPoint,kitPoint,replacementPose,HARNESS_R,HARNESS_L,type BackControls} from './rigMath';
export const DURATION=71,FPS=30,FRAMES=2130,CHAMBER_Z=-9.4;
export const CUTS=[0,1.35,2.62,3,5,7,10,12.6,15.6,18,20.3,22.8,24.0,26,27.8,28.6,29.3,29.72,30.45,32.3,34,36.3,38.5,40.2,42,44.0,45.8,47.1,48.4,50.0,53,60,61.8,64.5,67,68.2,69.7,70.45,70.82];
export const storyTime=(raw:number)=>raw<2.62?69.3+raw*.45:raw;
export function priorTime(t:number){
 if(t>=3&&t<5)return THREE.MathUtils.lerp(4.6,5.8,(t-3)/2);
 if(t>=5&&t<7)return THREE.MathUtils.lerp(3,4.6,(t-5)/2);
 if(t>=7&&t<10)return THREE.MathUtils.lerp(5.8,9,(t-7)/3);
 if(t>=10&&t<12.6)return 9+t-10;
 if(t>=12.6&&t<15.6)return THREE.MathUtils.lerp(11.6,13.6,(t-12.6)/3);
 if(t>=15.6&&t<18)return THREE.MathUtils.lerp(13.6,15,(t-15.6)/2.4);
 if(t>=18&&t<26)return THREE.MathUtils.lerp(15,24,(t-18)/8);
 if(t>=26&&t<28.6)return THREE.MathUtils.lerp(24,25.9,(t-26)/2.6);
 if(t>=28.6&&t<34)return THREE.MathUtils.lerp(25.9,34,(t-28.6)/5.4);
 return t;
}
export const sourceTime=(t:number)=>priorSource(priorTime(t));
export const gateOpen=(t:number)=>t>=26?1:priorGate(priorTime(t));
export const leverPoint=(t:number)=>priorLever(priorTime(t));
export type Blocking={a:Person;w:Plush;other:Plush;wing:BackControls;otherWing:BackControls;contact?:{side:'L'|'R';target:V3;kind:string}};
export function blocking(raw:number):Blocking{
 const t=storyTime(raw);
 if(raw>=3&&raw<34){const b=structuredClone(priorBlocking(priorTime(raw)));
  if(raw>=12.8&&raw<18.8)b.w.p[0]+=.055*ramp(raw,12.8,13.5)*(1-ramp(raw,18,18.8));
  if(raw>=5&&raw<7){b.a.pose.headYaw=-.38*ramp(raw,5.5,6.5);b.w.expression='surprised';}
  if(raw>=27.0&&raw<28.5){b.a.pose.headYaw=-.65*between(raw,27,28.5,.25);b.a.pose.headPitch=-.19*between(raw,27,28.5,.25);b.w.expression='curious';}
  return b;
 }
 let w:Plush={p:[-.60,0,CHAMBER_Z],yaw:Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.015},expression:'surprised'};
 let other:Plush={p:[.70,0,CHAMBER_Z],yaw:-Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.06},expression:'afraid'};
 let a:Person={p:[-1.36,0,-8.55],yaw:Math.PI/2,pose:{bodyY:-.115,headPitch:.20,headYaw:.15}};
 if(t>=35.7&&t<38.5)other=turnPenguin(other,t,-Math.PI/2,-Math.PI,35.7,37.55);
 if(t>=38.5){other.yaw=THREE.MathUtils.lerp(-Math.PI,-Math.PI/2,ramp(t,38.5,39.5));other.p[0]=THREE.MathUtils.lerp(.70,.405,ramp(t,38.5,39.6));const warn=between(t,39.2,42.0,.25);other.pose.wingR=.025+.50*warn;other.flipperPitchR=-.80*warn;other.pose.headRoll=.07*Math.sin(t*6)*warn;}
 if(t>=40.2){a.pose.headPitch=.20-.43*ramp(t,40.2,41.8);a.pose.headYaw=.1-.3*ramp(t,40.2,41.8);}
 if(t>=42){
  const catchPull=ramp(t,44.8,46.3),resist=ramp(t,44.7,45.5),strain=ramp(t,44.65,45.3),extract=.22*ramp(t,47.2,53)+.78*ramp(t,67.2,70.6),pull=.10*ramp(t,44.8,46.8)+.055*ramp(t,53,59.5)+.04*ramp(t,67,70.6);
  const move=plushWalk(t,[[-.60,0,CHAMBER_Z],[-.64,0,-9.0]],42.8,44.0,true);w={...move,yaw:Math.PI/2,expression:'afraid'};
  w.p[0]-=.16*catchPull;w.p[0]+=.012*Math.sin(t*10)*strain;w.pose.bob=.012*Math.sin(t*8)**2*strain;w.bodyPitch=.025*Math.sin(t*6)*strain;w.pose.headYaw=.23*between(t,46,48.6,.3);w.pose.headRoll=.05*Math.sin(t*5)*strain;w.pose.headPitch=.045;w.pose.wingL=.025+.12*strain;w.pose.wingR=.025+.08*strain;
  const wing:BackControls={deploy:.18+.06*Math.sin(t*2)**2,power:.36-.15*catchPull,core:.19+.45*Math.sin(t*12)**6,pull,extract,strain};
  a=humanWalk(t,[[-1.36,0,-8.55],[-1.25,0,-8.55]],42.35,44.15,'run');a.yaw=Math.PI/2;a.p[0]-=.05*ramp(t,45,47);a.pose.bodyY=-.115*(1-ramp(t,43.2,44.25));a.pose.crouch=1.15*ramp(t,43.2,44.25);a.pose.headPitch=.26;a.pose.headYaw=.13*Math.sin(t*3);
  const hold=ramp(t,43.5,44.8),hR=bodyPoint(w,HARNESS_R),hL=bodyPoint(w,HARNESS_L),tab=kitPoint(w,wing,[-.13,.13,-.060]),release=between(t,51.3,60.0,.70),slip=ramp(t,68.9,70.75);
  const right=blendV(hR,tab,release);if(t>=67){right[1]-=.21*slip;right[0]-=.045*slip;}
  a.pose.rightTarget=blendV(restGripWorld(a,1),right,hold);a.pose.rightPole=[.30,-.90,.20];
  let left=hL;if(t>=69)left=blendV(hL,replacementPose(w,t).guard,ramp(t,69,69.8));
  a.pose.leftTarget=blendV(restGripWorld(a,-1),left,hold);a.pose.leftPole=[-.30,-.90,.20];
  if(t>=53&&t<60){a.pose.headYaw=.18-.38*between(t,54,56,.4);a.pose.headPitch=.25+.10*between(t,56,58,.4);}
  if(t>=67){w.expression=t>=68.45?'surprised':'afraid';w.pose.headYaw=-.12;w.pose.headPitch=-.025;a.pose.headYaw=-.20;a.pose.headPitch=.20;}
  const pound=between(t,44.9,52.8,.3),beat=(1+Math.cos((t-45.30)*Math.PI*4))/2;other.yaw=-Math.PI/2-.68*pound;other.pose.headYaw=.55*pound;other.pose.wingR=.025+.10*pound;other.flipperPitchR=-.20-.18*beat*pound;other.pose.bob=.008*beat*pound;
  return{a,w,other,wing,otherWing:{deploy:0,power:0,core:0,missing:true}};
 }
 return{a,w,other,wing:{deploy:0,power:.07,core:.17},otherWing:{deploy:0,power:0,core:0,missing:true}};
}
export type Shot={p:V3;look:V3;fov:number};
export function camera(raw:number):Shot{
 const t=storyTime(raw),b=blocking(raw),w=b.w;
 if(raw<1.35)return{p:[-2.30,1.35,-11.05],look:[-1.50,.85,-9.25],fov:84};
 if(raw<2.62)return{p:[.56,.91,-8.31],look:[w.p[0],.69,w.p[2]],fov:47};
 if(raw<3)return{p:[0,1,-7],look:[0,1,-10],fov:60};
 if(raw<5)return{p:blendV([75,42,-95],[63,37,-83],ramp(raw,3,5)),look:[0,11,0],fov:55};
 if(raw<7)return{p:[.20,1.12,3.80],look:[.05,1.12,.32],fov:66};
 if(raw>=24.1&&raw<25.0)return{p:[1.66,2.54,.30],look:[1.66,2.52,-1.55],fov:65};
 if(raw<26)return priorCamera(priorTime(raw));
 if(raw<27.8)return{p:[-1.52,1.30,.15],look:[-.50,1.05,-2.65],fov:69};
 if(raw<28.6)return{p:[.85,1.35,-1.60],look:[-.72,1.25,-2.85],fov:68};
 if(raw<29.0)return{p:[-1.45,1.73,-2.48],look:[.17,1.85,-5.35],fov:60};
 if(raw<29.3)return{p:[.65,.91,-1.68],look:[-.42,.63,-2.68],fov:57};
 if(raw<34)return priorCamera(priorTime(raw));
 if(raw<36.3)return{p:[.05,1.18,-6.25],look:[.03,.59,CHAMBER_Z],fov:78};
 if(raw<38.5)return{p:[1.96,1.10,-7.90],look:[.70,.55,CHAMBER_Z],fov:53};
 if(raw<40.2)return{p:[.08,1.05,-6.6],look:[-.02,.59,CHAMBER_Z],fov:74};
 if(raw<42)return{p:[-2.20,2.30,-8.15],look:[0,1.45,-9.65],fov:72};
 if(raw<44)return{p:[-1.80,1.60,-7.12],look:[-.68,1.22,-9.05],fov:70};
 if(raw<45.8)return{p:[-2.10,1.20,-10.18],look:[-1.00,.73,-9.05],fov:66};
 if(raw<47.1)return{p:[.55,.95,-8.03],look:[w.p[0],.70,w.p[2]],fov:48};
 if(raw<48.4)return{p:[.08,1.14,-6.25],look:[-.30,.72,-9.05],fov:78};
 if(raw<50)return{p:[-.15,1.60,-11.90],look:[-1.50,1.12,-9.40],fov:84};
 if(raw<53)return{p:[-2.20,1.27,-10.12],look:[-1.13,.85,-9.06],fov:65};
 if(raw<60)return{p:blendV([.30,1.24,-6.92],[.25,1.21,-7.02],ramp(raw,53,60)),look:[-.68,.72,-9.0],fov:74};
 if(raw<60.85){const u=ramp(raw,60,60.85);return{p:blendV([-1.7,1.26,-8.15],[-1.25,4.9,-8.45],u),look:blendV([-1.04,1.0,-9.12],[-.6,5.6,-14],u),fov:76};}
 if(raw<61.8){const u=ramp(raw,60.85,61.8);return{p:blendV([-1.25,4.9,-8.45],[-.65,8.7,-6.7],u),look:blendV([-.6,5.6,-14],[0,10.5,-20.8],u),fov:80};}
 if(raw<64.5){const u=ramp(raw,61.8,64.5);return{p:blendV([-2.8,6.55,-9.9],[-1.8,6.20,-10.2],u),look:blendV([-1.4,5.1,-16],[0,5.05,-16],u),fov:70};}
 if(raw<67)return{p:blendV([6.4,6.15,-8.2],[5.8,5.9,-8.7],ramp(raw,64.5,67)),look:[3.8,4.80,-16.2],fov:72};
 if(raw<68.2)return{p:[-2.30,1.35,-11.05],look:[-1.50,.85,-9.25],fov:84};
 if(raw<69.7)return{p:[.58,.94,-8.19],look:[w.p[0],.71,w.p[2]],fov:48};
 if(raw<70.45)return{p:[-2.30,1.35,-11.05],look:[-1.50,.85,-9.25],fov:84};
 return{p:[-.85,.91,-7.60],look:[-.95,.75,-9.0],fov:52};
}
