import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk,travel} from '../fakeSOS/motion';
import {restGripWorld,turnPerson,turnPenguin,type Person} from '../reset/rig';
import type {Plush} from '../call/face';
import type {BackControls} from './Characters';
export const GREETING=13.1,REPEAT=57.1;
export const taps=(t:number,at:number)=>between(t,at-.13,at+.13,.12)+between(t,at+.42-.13,at+.42+.13,.12);
export const CUTS=[0,1.3,2.7,4,7.4,10.5,12.4,14.6,20.9,23.2,25.5,27.5,29,32.2,34.3,35.55,36.4,37.55,40.7,43.7,46.5,49.2,52,55.4,58.0,60.0,63,67.6,69.82];
export const RELEASE:V3=[1.20,1.08,-1.10];
export const gateOpen=(t:number)=>ramp(t,27.4,28.55);
export const leverPoint=(t:number):V3=>[1.20,1.08-.095*ramp(t,26.85,27.4),-1.10+.045*Math.sin(Math.PI*ramp(t,26.85,27.4))];
export const CHAMBER_Z=-9.4;
export const GLASS_DISTANCE=.3695; // verified against actual organic surface by contact checks
export type Blocking={a:Person;w:Plush;other:Plush;wing:BackControls;otherWing:BackControls;contact?:{side:'L'|'R';target:V3;kind:string}};
const dockW:V3=[-.40,0,1.40],dockA:V3=[.30,0,1.20];
const crossW:V3[]=[[-.42,0,.20],[-.42,0,-2.65]],crossA:V3[]=[[.72,0,-.68],[.72,0,-2.15]];
const coverW:V3[]=[[-.42,0,-2.65],[-.80,0,-3.25]],coverA:V3[]=[[.72,0,-2.15],[-1.5,0,-2.1],[-1.65,0,-3.20]];
function coverHuman(t:number):Person{let a=humanWalk(t,coverA,35.8,37.15,'run');const u=ramp(t,36.7,37.15);a.pose.crouch=.88*u;a.pose.bodyY=(-.115)*(1-u)-.02*u;if(t<35.8){const yaw=a.yaw+Math.PI*2;a=turnPerson(a,t,Math.PI,yaw,35.35,35.8,{to:a.pose.feet});a.pose.leftTarget=undefined;a.pose.rightTarget=undefined;}return a;}
const boost:V3[]=[[-.8,0,-3.25],[.40,.16,-3.8],[1.30,.35,-4.9],[1.15,.10,-6.0],[.40,0,-6.7]];
const escapeA:V3[]=[[-1.65,0,-3.2],[.5,0,-3.80],[1.05,0,-4.5],[1.05,0,-5.85],[-1.15,0,-8.6]];
const approachW:V3[]=[[.40,0,-6.7],[-.72,0,CHAMBER_Z]];
export function blocking(t:number):Blocking{
 let a:Person={p:dockA,yaw:-.45,pose:{bodyY:-.115,headPitch:.18}},w:Plush={p:dockW,yaw:0,pose:{wingL:.025,wingR:.025,headRoll:.035},expression:t<4?'surprised':'curious'},contact:Blocking['contact'];
 let other:Plush={p:[1.12,0,CHAMBER_Z],yaw:-Math.PI/2,pose:{wingL:.025,wingR:.025},expression:'curious'};
 if(t>=10.5&&t<12.4){w=plushWalk(t,[[-.5,0,2.65],dockW],10.5,12);if(t>=12)w=turnPenguin(w,t,w.yaw,0,12,12.4,{from:w.pose.feet});a=humanWalk(t,[[.50,0,2.7],dockA],10.5,12.05);if(t>=12.05)a=turnPerson(a,t,a.yaw,-.45,12.05,12.4,{from:a.pose.feet});w.expression='curious';}
 if(t>=12.4&&t<21){
  a.pose.crouch=.94*between(t,12.1,14.65,.35);a.pose.headPitch=.25;a.pose.headYaw=-.12;
  const target:V3=[-.40,.947-.017*taps(t,GREETING),1.390],u=between(t,12.45,14.15,.35);
  a.pose.leftTarget=blendV(restGripWorld(a,-1),target,u);a.pose.leftPole=[-.7,.4,1];
  if(u>.999)contact={side:'L',target,kind:'two-tap-head-greeting'};
  w.expression=t<15.2?'happy':'curious';w.pose.headPitch=-.035;w.pose.headRoll=.055;
  if(t>=14.65){a=humanWalk(t,[dockA,[1.10,0,1.55]],14.65,15.7);if(t>=15.7)a=turnPerson(a,t,a.yaw,-.60,15.7,16.2,{from:a.pose.feet});a.pose.headYaw=-.24;a.pose.headPitch=.18;}
 }
 if(t>=21&&t<29){
  w={p:dockW,yaw:0,pose:{wingL:.025,wingR:.025},expression:'determined'};
  w=turnPenguin(w,t,0,Math.PI,21,21.7);if(t>=21.7)w=plushWalk(t,[dockW,[-.42,0,.20]],21.7,23.0);
  a=humanWalk(t,[[1.10,0,1.55],[.72,0,-.68]],24.4,26.0);
  if(t>=26)a=turnPerson(a,t,a.yaw,Math.PI,26,26.25,{from:a.pose.feet});
  if(t>=26.25){const u=between(t,26.25,27.75,.22),target=leverPoint(t);a.pose.leftTarget=blendV(restGripWorld(a,-1),target,u);a.pose.leftPole=[-.3,.1,1];if(u>.999)contact={side:'L',target,kind:'manual-emergency-release'};}
  if(t>=23){w.pose.wingL=.025+.65*between(t,24.1,25.4,.25);w.flipperPitchL=-.9*between(t,24.1,25.4,.25);w.pose.headYaw=-.28*between(t,23.7,25.6,.3);}
 }
 if(t>=28.7&&t<33.4){w=plushWalk(t,crossW,28.7,33.0);a=humanWalk(t,crossA,29.0,33.4);w.expression='curious';}
 if(t>=33.4&&t<37.55){
  w=plushWalk(t,coverW,35.85,36.6,true);a=coverHuman(t);w.expression='afraid';a.pose.headYaw=-.25;a.pose.headPitch=-.1;if(t<35.85)w=turnPenguin(w,t,Math.PI,w.yaw+Math.PI*2,35.45,35.85,{to:w.pose.feet});if(t>=37.0){const next=travel(37.55,boost,37.55,40.65,'small-run');w=turnPenguin(w,t,w.yaw+Math.PI*2,next.yaw,37.0,37.55,{from:w.pose.feet});}
 }
 if(t>=37.55&&t<41.15){
  const m=travel(t,boost,37.55,40.65,'small-run');w={p:m.p,yaw:m.yaw,pose:{wingL:.025,wingR:.025,headPitch:-.05},bodyPitch:.04*between(t,37.6,40.5,.25),expression:'determined'};
  if(t>=40.65)w=turnPenguin(w,t,w.yaw,travel(41.15,approachW,41.15,45.0,'small').yaw,40.65,41.15);
  a=humanWalk(t,escapeA,39.6,44.5,'run');if(t<39.6){a=coverHuman(37.15);a.pose.headYaw=.3;}
 }
 if(t>=41.15&&t<46.4){w=plushWalk(t,approachW,41.15,45.0);if(t>=45.0)w=turnPenguin(w,t,w.yaw,Math.PI/2,45.0,45.6,{from:w.pose.feet});w.expression='curious';a=humanWalk(t,escapeA,39.6,44.5,'run');if(t>=44.5)a=turnPerson(a,t,a.yaw,Math.PI/2,44.5,45.2,{from:a.pose.feet});a.pose.headPitch=.16;}
 if(t>=46.4){
  w={p:[-.72,0,CHAMBER_Z],yaw:Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.025},expression:t<54.8?'surprised':t<58?'curious':'relieved'};
  a={p:[-1.15,0,-8.6],yaw:Math.PI/2,pose:{bodyY:-.115,headPitch:.22,headYaw:.12}};
  other=plushWalk(t,[[1.12,0,CHAMBER_Z],[GLASS_DISTANCE,0,CHAMBER_Z]],54.8,56.4);other.yaw=-Math.PI/2;other.expression='curious';
  if(t>=54.8){w=plushWalk(t,[[-.72,0,CHAMBER_Z],[-.52,0,CHAMBER_Z]],55.0,56.5);w.yaw=Math.PI/2;w.expression=t<58?'curious':'relieved';w.pose.headPitch=-.12*ramp(t,57.7,59);}
  if(t>=59.75){a=humanWalk(t,[[-1.15,0,-8.6],[-1.40,0,-9.4],[-.95,0,-10.4]],60.35,62.35);if(t<60.35)a=turnPerson(a,t,Math.PI/2,a.yaw+Math.PI*2,59.75,60.35,{to:a.pose.feet});if(t>=62.35)a=turnPerson(a,t,a.yaw,Math.PI/2,62.35,62.9,{from:a.pose.feet});a.pose.headPitch=.17;}
  const raised=between(t,56.5,59.0,.38);other.flipperPitchL=.02;other.flipperPitchR=-1.30*raised-.28*taps(t,REPEAT);other.pose.wingL=.025;other.pose.wingR=0;
  if(t>=67.1){w=turnPenguin(w,t,Math.PI/2,2.55,67.1,67.9);other=turnPenguin(other,t,-Math.PI/2,-2.55,67.1,67.9);w.pose.headYaw=-.7;other.pose.headYaw=.7;a.pose.headYaw=-.6*ramp(t,67.8,68.5);a.pose.headPitch=.03;}
 }
 // Deployment never drives or reads a natural flipper control.
 let deploy=ramp(t,15.9,19.2)*(1-ramp(t,28.1,29.2)),power=deploy*.8,flight=0;
 if(t>=37.55&&t<41.15){deploy=between(t,37.55,40.85,.42);power=deploy;flight=1;}
 const auto=between(t,2.75,3.85,.12),sync=t>=68.25?(.28+.72*Math.sin((t-68.25)*Math.PI*3.1)**2):0;
 const core=t>=68.25?sync:Math.max(auto,.12+deploy*.68,between(t,68.02,68.23,.06));
 const otherCore=t>=68.25?sync:t>=67.78?ramp(t,67.78,68.0):.04;
 return{a,w,other,contact,wing:{deploy,power,core,flight},otherWing:{deploy:0,power:t>=67.78?otherCore:.04,core:otherCore}};
}
export type Shot={p:V3;look:V3;fov:number};
export function camera(t:number):Shot{
 const {w,a}=blocking(t);
 if(t<1.3)return{p:[75,42,-95],look:[0,11,0],fov:55};
 if(t<2.7)return{p:[-.35,.83,2.65],look:[-.40,.62,1.40],fov:45};
 if(t<4)return{p:[-1.55,.83,.05],look:[-.40,.53,1.4],fov:54};
 if(t<7.4)return{p:blendV([75,42,-95],[63,37,-83],ramp(t,4,7.4)),look:[0,11,0],fov:55};
 if(t<10.5)return{p:blendV([18,13,-56],[13,10,-45],ramp(t,7.4,10.5)),look:[0,4,-15],fov:63};
 if(t<12.4)return{p:[.10,1.16,3.85],look:[-.1,.82,1.5],fov:59};
 if(t<14.6)return{p:[-.52,1.16,2.75],look:[-.32,.78,1.39],fov:49};
 if(t<20.9){const u=ramp(t,14.6,20.9),ang=t<18.3?Math.PI*ramp(t,14.6,18.3):Math.PI+(2*Math.PI-1.05-Math.PI)*ramp(t,18.3,20.9);return{p:[w.p[0]+Math.sin(ang)*2.45,1.12,w.p[2]+Math.cos(ang)*2.45],look:[w.p[0],.51,w.p[2]],fov:74};}
 if(t<23.2)return{p:[-.30,1.40,4.5],look:[.1,.85,-.7],fov:74};
 if(t<25.5)return{p:[-1.70,1.25,1.70],look:[.30,.85,-.45],fov:72};
 if(t<27.5)return{p:[1.95,1.30,.12],look:[1.08,1.12,-1.02],fov:50};
 if(t<29)return{p:[-1.45,1.25,2.15],look:[.30,1.06,-1.45],fov:64};
 if(t<32.2)return{p:[-1.60,1.20,1.90],look:[.1,.95,-2.0],fov:67};
 if(t<34.3)return{p:[-1.65,1.90,-2.70],look:[0,2.10,-5.30],fov:60};
 if(t<35.55)return{p:[1.6,1.25,-1.2],look:[-.05,1.05,-3.55],fov:68};
 if(t<36.4)return{p:[-.45,1.55,-4.15],look:[1.50,1.23,-3.40],fov:73};
 if(t<37.55)return{p:[-1.10,1.20,-.65],look:[-1.10,.58,-3.25],fov:65};
 if(t<40.7)return{p:[.20,3.1,-2.45],look:[.35,.55,-4.85],fov:84};
 if(t<43.7)return{p:[-1.70,1.45,-6.15],look:[a.p[0],.85,a.p[2]-.40],fov:74};
 if(t<46.5)return{p:[.13,1.10,-5.95],look:[.13,.58,CHAMBER_Z],fov:76};
 if(t<49.2)return{p:[.13,1.06,-5.95],look:[.13,.52,CHAMBER_Z],fov:76};
 if(t<52)return{p:[.65,.83,-8.72],look:[-.70,.60,CHAMBER_Z],fov:46};
 if(t<55.4)return{p:[.13,1.03,-5.95],look:[.13,.52,CHAMBER_Z],fov:76};
 if(t<58.0)return{p:[-.06,.90,-7.05],look:[-.06,.55,CHAMBER_Z],fov:58};
 if(t<60.0)return{p:[.64,.83,-8.50],look:[-.52,.59,CHAMBER_Z],fov:45};
 if(t<63)return{p:[-.04,1.10,-6.1],look:[-.10,.72,CHAMBER_Z],fov:67};
 return{p:blendV([-.04,1.15,-6.0],[-.04,.97,-6.45],ramp(t,63,69.8)),look:[-.04,.63,CHAMBER_Z],fov:69};
}
