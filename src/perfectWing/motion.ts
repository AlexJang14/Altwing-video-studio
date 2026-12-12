import * as THREE from 'three';
import {ramp,between,blendV,yawMix,type V3} from '../characters/performance';
import {walk,turnPenguin,turnPerson,restGripWorld,type Person,type Foot} from '../reset/rig';
import {type Plush} from '../call/face';
export const FPS=30,DURATION=65,FRAMES=1950,BLACK=64.82;
export const CUTS=[1.40,2.65,5,7.4,10.1,12,13.55,14.65,16.0,17.1,18.55,19.75,21,24.5,26.1,30,31.8,33.8,36.5,39,41.0,43.0,46.0,49,56,57,58.35,59.75,60.85,62.85,63.7];
export const BUTTON:V3=[1.70,1.16,-1.12],CANCEL:V3=[-2.15,1.42,-10.50],HOVER:V3=[-2.00,1.13,-10.50];
const WSTART:V3=[-.55,0,1.8],ASTART:V3=[.45,0,1.90],WEND:V3=[-1.05,0,-9.25],AEND:V3=[-1.80,0,-8.60];
const emptyFeet=(small:boolean):Foot[]=>[-1,1].map(s=>({p:[s*(small?.108:.132),small?0:.07,small?.014:0],yaw:0}));
export const scoutDeploy=(t:number)=>ramp(t,13.55,14.45)*(1-ramp(t,20.35,21));
export const scan=(t:number)=>between(t,14.70,16.65,.15),scanX=(t:number)=>-1.75+3.50*ramp(t,14.7,16.65);
export const reveal=(t:number)=>ramp(t,16.1,16.55),buttonPush=(t:number)=>between(t,17.85,18.5,.12),gateOpen=(t:number)=>ramp(t,18.55,19.50),security=(t:number)=>ramp(t,19.88,20.38);
export const trap=(t:number)=>ramp(t,39.2,40.5),held=(t:number)=>t>=40.75,droneFire=(t:number)=>between(t,23.25,23.35,.035);
export const boostFlicker=(t:number)=>between(t,48.45,49.35,.12)*(.2+.8*Math.sin(t*19)**8);
export function dronePosition(t:number):V3{if(t<22.40)return blendV([2.70,1.38,-5.45],[.30,1.43,-5.15],ramp(t,21.45,22.4));if(t<24.4)return blendV([.30,1.43,-5.15],[.35,1.46,-4.80],ramp(t,22.4,24.2));if(t<29.8)return blendV([.35,1.46,-4.80],[.55,1.46,-7.25],ramp(t,24.4,29.8));return [.55,1.46,-7.25];}
export const droneHit:V3=[-1.30,.83,-4.61];
export function blocking(t:number){
 let w:Plush={p:WSTART,yaw:Math.PI,expression:'curious',pose:{feet:emptyFeet(true),wingL:.02,wingR:.02}},a:Person={p:ASTART,yaw:Math.PI,pose:{feet:emptyFeet(false)}};
 if(t<12){w={...w,p:[-.50,0,.65],yaw:.28,expression:t<10?'afraid':'determined',pose:{feet:emptyFeet(true),headYaw:.12,wingL:.03,wingR:.03}};a={...a,p:[.48,0,.22],yaw:-.20,pose:{feet:emptyFeet(false),headYaw:t>9?-.35:.05}};}
 else if(t<20.3){const wp=walk(t,[WSTART,[-.70,0,-.05]],12,13.45,true),ap=walk(t,[ASTART,[.5,0,.7],[1.18,0,-.70]],12,13.6);w={...w,p:wp.p,yaw:wp.yaw,expression:'determined',pose:{feet:wp.feet,bob:.006*wp.gait,headYaw:0,wingL:between(t,16.6,17.3,.2)*.30,wingR:.02}};a={...a,p:ap.p,yaw:ap.yaw,pose:{feet:ap.feet,gait:ap.gait,phase:ap.phase,headYaw:t>16?.14:0}};
  if(t>=13.45){const yaw=wp.yaw+Math.atan2(Math.sin(Math.PI-wp.yaw),Math.cos(Math.PI-wp.yaw));w=turnPenguin(w,t,wp.yaw,yaw,13.45,13.95,{from:wp.feet});}if(t>=13.6){a=turnPerson(a,t,ap.yaw,Math.PI,13.6,14.12,{from:ap.feet});}
  if(t>=17.1&&t<18.65){const r=restGripWorld(a,-1),u=between(t,17.1,18.65,.38);a.pose.leftTarget=blendV(r,BUTTON,u);a.pose.leftPole=[-.5,-.15,-1];a.pose.headPitch=.12;}
 }
 else if(t<22.65){const wp=walk(t,[[-.70,0,-.05],[-.40,0,-2.80]],20.3,22.2,true),ap=walk(t,[[1.18,0,-.70],[.62,0,-2.65]],20.3,22.2);w={...w,p:wp.p,yaw:wp.yaw,expression:t<21.8?'curious':'surprised',pose:{feet:wp.feet,bob:wp.gait*.005,headYaw:t>22?.25:0}};a={...a,p:ap.p,yaw:ap.yaw,pose:{feet:ap.feet,gait:ap.gait,phase:ap.phase,headYaw:t>22?-.20:0}};}
 else if(t<24.35){const wp=walk(t,[[-.40,0,-2.80],[-1.50,0,-3.16]],22.65,23.18,true),ap=walk(t,[[.62,0,-2.65],[-.70,0,-3.0]],22.65,23.18);w={...w,p:wp.p,yaw:yawMix(wp.yaw,Math.PI,ramp(t,23.18,23.6)),expression:'afraid',pose:{feet:wp.feet,bodyRoll:.018*Math.sin(t*15)}};a={...a,p:ap.p,yaw:yawMix(ap.yaw,Math.PI,ramp(t,23.18,23.6)),pose:{feet:ap.feet,gait:ap.gait,phase:ap.phase,crouch:.58*ramp(t,23.18,23.5)*(1-ramp(t,23.95,24.35)),lean:.10*(1-ramp(t,24,24.35))}};}
 else if(t<30.2){const wp=walk(t,[[-1.50,0,-3.16],[.12,0,-3.03],[1.05,0,-3.95],[1.05,0,-5.75],[.40,0,-7.05],WEND],24.35,29.75,true),ap=walk(t,[[-.70,0,-3.0],[.88,0,-2.70],[1.78,0,-3.65],[1.78,0,-5.45],[1.0,0,-5.70],AEND],24.35,30.15);w={...w,p:wp.p,yaw:wp.yaw,expression:'afraid',pose:{feet:wp.feet,bob:wp.gait*.008}};a={...a,p:ap.p,yaw:ap.yaw,pose:{feet:ap.feet,gait:ap.gait,phase:ap.phase,lean:.13*ap.gait}};}
 else{w={...w,p:WEND,yaw:Math.PI/2,expression:t<34?'surprised':'afraid',pose:{feet:emptyFeet(true),headPitch:.025}};a={...a,p:AEND,yaw:Math.PI/2,pose:{feet:emptyFeet(false),headYaw:.08}};
  if(t<31.2){const wp=walk(29.75,[[-1.50,0,-3.16],[.12,0,-3.03],[1.05,0,-3.95],[1.05,0,-5.75],[.40,0,-7.05],WEND],24.35,29.75,true),ap=walk(30.15,[[-.70,0,-3.0],[.88,0,-2.70],[1.78,0,-3.65],[1.78,0,-5.45],[1.0,0,-5.70],AEND],24.35,30.15);w=turnPenguin(w,t,wp.yaw,Math.PI/2,30.2,31.15);a=turnPerson(a,t,ap.yaw,Math.PI/2,30.2,31.15);}
  if(t>=37.3)w=turnPenguin(w,t,Math.PI/2,-Math.PI/2,37.3,38.8);
  if(t>=39.3){const ap=walk(t,[AEND,[-1.75,0,-9.45],[-1.67,0,-10.50]],39.3,40.75);a={p:ap.p,yaw:ap.yaw,pose:{feet:ap.feet,gait:ap.gait,phase:ap.phase,headPitch:.10}};if(t>=40.75){a=turnPerson(a,t,ap.yaw,Math.PI*1.5,40.75,41.25,{from:ap.feet});}}
  if(t>=41.45&&t<43.3){const r=restGripWorld(a,-1),u=between(t,41.45,43.3,.30);a.pose.leftTarget=blendV(r,CANCEL,u);a.pose.leftPole=[-.5,-.15,-1];}
  if(t>=46){const r=restGripWorld(a,-1),p=blendV(HOVER,[-2.08,1.13,-10.50],ramp(t,63.7,64.75));a.pose.leftTarget=blendV(r,p,ramp(t,46,47));a.pose.leftPole=[-.5,-.15,-1];a.pose.headPitch=.15;}
  if(t>=40.75){w.pose.headYaw=-.60*ramp(t,41,43);w.pose.wingL=.10+.035*Math.sin(t*8);w.pose.wingR=.08;w.pose.bob=.001*Math.sin(t*13);w.pose.bodyRoll=.008*Math.sin(t*7);}
 }
 const captive:Plush={p:[.60,0,-9.25],yaw:-Math.PI/2,expression:'afraid',pose:{feet:emptyFeet(true),wingR:between(t,33.8,37.4,.3)*.38,headPitch:.04,headYaw:-.08}};
 return {w,a,captive,deploy:scoutDeploy(t),power:scan(t),boost:boostFlicker(t),wingAttached:true,selected:null,extract:0,install:0};
}
export function camera(t:number):{p:V3;look:V3;fov:number}{
 const shot=(p:V3,look:V3,fov=55)=>({p,look,fov}),b=blocking(t);
 if(t<1.4)return shot(blendV([26,14,38],[22,11,33],ramp(t,0,1.4)),[0,0,0],50);
 if(t<2.65)return shot([0,2.45,7.0],[0,2.1,-2.8],64);
 if(t<5)return shot([.2,1.3,4.7],[0,.75,-.5],70);
 if(t<7.4)return shot([1.58,1.12,-10.55],[.60,.56,-9.25],48);
 if(t<10.1)return shot(blendV([.2,1.25,3.6],[-.05,1.06,2.9],ramp(t,7.4,10.1)),[-.05,.75,.4],58);
 if(t<12)return shot([21,9,30],[0,0,0],47);
 if(t<13.55)return shot([-.05,1.70,3.5],[-.10,.8,-.3],60);
 if(t<14.65)return shot([-.5,1.05,2.65],[-.70,.61,-.05],54);
 if(t<16)return shot([-.20,1.45,2.1],[.1,1.1,-1.3],59);
 if(t<17.1)return shot([2.15,1.45,-.15],[1.70,1.16,-1.12],55);
 if(t<18.55)return shot([2.15,1.45,-.15],[1.70,1.16,-1.12],55);
 if(t<19.75)return shot([-.7,1.65,1.8],[0,1.30,-1.45],62);
 if(t<21)return shot([1.1,2.28,-.08],[1.67,2.60,-1.60],72);
 if(t<24.5)return shot([2.05,2.05,-1.55],[-.45,1.15,-4.25],70);
 if(t<26.1)return shot(blendV([1.7,1.85,-1.9],[1.65,1.75,-2.9],ramp(t,24.5,26.1)),[.15,.65,-4.8],70);
 if(t<30)return shot([b.w.p[0]-1.65,1.65,b.w.p[2]-2.15],[b.w.p[0]+.1,.8,b.w.p[2]+.3],71);
 if(t<31.8)return shot([1.6,1.12,-10.5],[.6,.60,-9.25],46);
 if(t<33.8)return shot([.1,1.2,-10.7],[-.42,.7,-9.25],57);
 if(t<36.5)return shot([-1.96,1.48,-8.0],[.05,.74,-9.3],57);
 if(t<39)return shot([-2.15,1.52,-10.85],[-.6,.8,-9.25],65);
 if(t<41)return shot([.8,1.25,-10.6],[-.90,.65,-9.25],68);
 if(t<43)return shot([-1.35,1.55,-11.30],[-2.15,1.30,-10.50],70);
 if(t<46)return shot([-2.25,1.1,-10.18],[-1.05,.64,-9.25],65);
 if(t<49)return shot([-1.05,1.65,-12.35],[-1.05,.85,-9.6],78);
 if(t<56)return shot([-1.05,1.65,-12.35],[-1.05,.85,-9.6],78);
 if(t<57)return shot(blendV([-2.0,2,-10.75],[-3.4,6.4,-13.5],ramp(t,56,57)),[-1.8,4.6,-13.8],66);
 if(t<58.35)return shot([6.9,10,-11.2],[0,9,-22.4],63);
 if(t<59.75)return shot([-2.6,5.9,-12.6],[0,5.2,-16],56);
 if(t<60.85)return shot([6.5,5.8,-12.3],[3.7,4.8,-17],62);
 if(t<62.85)return shot(blendV([-3.4,7.5,-20.3],[-3.4,7.48,-21.4],ramp(t,60.85,62.85)),[-3.4,7.25,-23.8],45);
 if(t<63.7)return shot([-2.26,1.0,-10.15],[-1.0,.64,-9.25],55);
 if(t<64.35)return shot([-1.35,1.55,-11.30],[-2.15,1.22,-10.50],70);
 return shot([-1.05,1.70,-12.35],[-1.05,.85,-9.6],80);
}
