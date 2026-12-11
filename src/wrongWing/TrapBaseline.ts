import * as THREE from 'three';
import {ramp,between,blendV,type V3} from '../characters/performance';
import {humanWalk,plushWalk} from '../fakeSOS/motion';
import {restGripWorld,turnPenguin,type Person} from '../reset/rig';
import type {Plush} from '../call/face';
import type {BackControls} from './Characters';
import {blocking as originalBlocking,camera as originalCamera,leverPoint as originalLever,gateOpen as originalGate} from './SignalBaseline';
export const DURATION=62,FPS=30,FRAMES=DURATION*FPS,GREETING=10.0,REPEAT=39.3,CHAMBER_Z=-9.4;
export const CUTS=[0,1.35,2.62,3,4.6,5.8,9,11.6,13.6,15,17.38,19.88,21.8,24,25.9,26.95,27.65,28.65,31.4,34,36.3,38.4,40.2,42,44.1,45.5,47.1,48.3,49.6,51,57,57.75,59.25,60.15,60.7,61.83];
/** The opening is the only flashback. It previews the same later physical trap. */
export const storyTime=(t:number)=>t<2.62?47.45+t*1.03:t;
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
  b.otherWing={deploy:0,power:0,core:0,missing:true};
  if(raw>=11.6&&raw<24){
   const deploy=ramp(raw,14.95,17.05)*(1-ramp(raw,22.3,23.6));
   b.wing={deploy,power:deploy*.70,core:.12+.70*ramp(raw,14.55,15.10),flight:0};
   if(raw>=13.15&&raw<16.8)b.w.expression='determined';
  }
  // A pulse is followed immediately by a physical recoil and retreat.
  const duck=between(raw,26.97,27.67,.12);b.a.pose.crouch=Math.max(b.a.pose.crouch??0,.38*duck);b.a.pose.headPitch=(b.a.pose.headPitch??0)-.18*duck;
  if(duck>0){b.w.bodyPitch=(b.w.bodyPitch??0)-.16*duck;b.w.pose.headPitch=.12*duck;b.w.expression='afraid';}
  return b;
 }
 let w:Plush={p:[-.60,0,CHAMBER_Z],yaw:Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.015},expression:'surprised'};
 let other:Plush={p:[.70,0,CHAMBER_Z],yaw:-Math.PI/2,pose:{wingL:.025,wingR:.025,headRoll:.06},expression:'afraid'};
 let a:Person={p:[-1.36,0,-8.55],yaw:Math.PI/2,pose:{bodyY:-.115,headPitch:.20,headYaw:.15}};
 if(t>=35.7&&t<38.4){other=turnPenguin(other,t,-Math.PI/2,-Math.PI,35.7,37.55);other.expression='afraid';}
 if(t>=38.4){other.yaw=THREE.MathUtils.lerp(-Math.PI,-Math.PI/2,ramp(t,38.4,39.0));const warn=between(t,38.8,41.8,.3);other.pose.wingR=.025+.48*warn;other.flipperPitchR=-.8*warn;other.pose.headRoll=.10*Math.sin(t*8)*warn;}
 if(t>=42){
  const struggle=ramp(t,46.0,47.2),pull=.055*ramp(t,46.5,47.5)+.085*ramp(t,47.65,48.75)+.055*ramp(t,52.5,56.5)+.025*ramp(t,60.10,60.65);
  const recoil=.035*Math.sin(t*11)*struggle;
  w.p=[-.60+.027*Math.sin(t*10)*struggle,.022*Math.sin(t*9)**2*struggle,CHAMBER_Z+.018*Math.sin(t*8)*struggle];
  w.expression='afraid';w.pose.headRoll=.025+.075*Math.sin(t*6)*struggle;
  // He looks to the explorer, rather than solving the choice for him.
  w.pose.headYaw=-.25*ramp(t,43.2,44.1)+.42*between(t,48.1,50.9,.3);
  w.pose.headPitch=.10*struggle;w.pose.wingL=.025+.17*struggle;w.pose.wingR=.025+.12*struggle;w.bodyPitch=recoil;
  a=humanWalk(t,[[-1.36,0,-8.55],[-1.18,0,-8.70]],42.65,43.6,'run');a.yaw=Math.PI/2;a.pose.headPitch=.3;
  a.p[2]-=.25*ramp(t,48.9,50.2);a.pose.crouch=.93*ramp(t,43.3,44.15);
  const hold=ramp(t,43.5,44.5),release=ramp(t,49.65,50.7);
  const protective:V3=[w.p[0]-.02,.73+w.p[1],w.p[2]+.32];
  const modulePull=pull+.004*Math.sin(t*29)*struggle;
  const detach=new THREE.Vector3(-.13,.68+modulePull,-.305-modulePull*.35).applyEuler(new THREE.Euler(recoil,0,0)).applyAxisAngle(new THREE.Vector3(0,1,0),w.yaw).add(new THREE.Vector3(...w.p)).toArray() as V3;
  const target=blendV(protective,detach,release);
  a.pose.rightTarget=blendV(restGripWorld(a,1),target,hold);a.pose.rightPole=[-1.70,.39,-9.22];
  const left:V3=blendV([w.p[0]-.26,.62+w.p[1],w.p[2]+.60],[w.p[0]-.20,.65+w.p[1],w.p[2]+.48],release);
  a.pose.leftTarget=blendV(restGripWorld(a,-1),left,hold*.88);a.pose.leftPole=[-1.65,.54,-8.8];
  a.pose.headYaw=.11*Math.sin(t*4)-.16*release;
  const overload=between(t,47.7,49.0,.10)*(.5+.5*Math.sin(t*31)**2)+between(t,60.10,60.7,.06);
  return{a,w,other,wing:{deploy:.35-.10*struggle,power:.46-.20*struggle,core:.26+.18*Math.sin(t*7)**2+.6*overload,pull:modulePull,strain:struggle},otherWing:{deploy:0,power:0,core:0,missing:true}};
 }
 return{a,w,other,wing:{deploy:0,power:.07,core:.17},otherWing:{deploy:0,power:0,core:0,missing:true}};
}
export type Shot={p:V3;look:V3;fov:number};
export function camera(raw:number):Shot{
 const t=storyTime(raw),b=blocking(raw),w=b.w;
 if(raw<1.35)return{p:[-2.00,1.17,-10.20],look:[-1.00,.64,CHAMBER_Z],fov:60};
 if(raw<2.62)return{p:[.65,.87,-8.57],look:[-.62,.66,CHAMBER_Z],fov:43};
 if(raw<3)return{p:[0,1,-7],look:[0,1,-10],fov:60};
 if(raw>=11.6&&raw<13.6)return{p:[-.62,1.00,3.05],look:[-.40,.58,1.40],fov:49};
 if(raw>=13.6&&raw<15){const u=ramp(raw,13.6,15),ang=-Math.PI*.83*u;return{p:[w.p[0]+1.50*Math.sin(ang),1.02,w.p[2]+1.75*Math.cos(ang)],look:[w.p[0],.55,w.p[2]],fov:64};}
 if(raw>=15&&raw<17.38){const ang=w.yaw+Math.PI-.40;return{p:[w.p[0]+1.65*Math.sin(ang),1.10,w.p[2]+1.85*Math.cos(ang)],look:[w.p[0],.55,w.p[2]],fov:80};}
 if(raw>=3&&raw<24)return originalCamera(sourceTime(raw));
 if(raw>=24&&raw<25.9)return{p:[-1.45,1.73,-2.48],look:[.17,1.85,-5.35],fov:60};
 if(raw>=25.9&&raw<26.95)return{p:[.65,.91,-1.68],look:[-.42,.63,-2.68],fov:57};
 if(raw>=26.95&&raw<27.65)return{p:[.22,1.30,-3.25],look:[-2.27,.81,-.80],fov:68};
 if(raw>=27.65&&raw<28.65)return{p:[-1.10,1.20,-.65],look:[-1.10,.58,-3.25],fov:65};
 if(raw>=28.65&&raw<31.4){const u=ramp(raw,28.65,31.4);return{p:blendV([.10,2.65,-2.60],[.65,2.35,-3.55],u),look:[w.p[0],.55,w.p[2]-.15],fov:80};}
 if(raw>=31.4&&raw<34)return{p:[-1.70,1.38,-6.15],look:[b.a.p[0],.78,b.a.p[2]-.40],fov:74};
 if(raw<36.3)return{p:[.05,1.16,-6.15],look:[.05,.59,CHAMBER_Z],fov:78};
 if(raw<38.4)return{p:[1.94,1.10,-7.95],look:[.70,.55,CHAMBER_Z],fov:53};
 if(raw<40.2)return{p:[.10,1.10,-6.45],look:[.03,.55,CHAMBER_Z],fov:76};
 if(raw<42)return{p:[-.36,1.14,-8.13],look:[.64,.81,CHAMBER_Z],fov:54};
 if(raw<44.1)return{p:[-1.85,1.68,-7.0],look:[-.60,1.19,CHAMBER_Z],fov:72};
 if(raw<45.5)return{p:[-.10,1.36,-7.42],look:[-.80,.86,CHAMBER_Z],fov:66};
 if(raw<47.1)return{p:[-2.10,1.25,-10.25],look:[-1.00,.73,CHAMBER_Z],fov:58};
 if(raw<48.3)return{p:[-2.00,1.17,-10.20],look:[-1.00,.64,CHAMBER_Z],fov:60};
 if(raw<49.6)return{p:[.65,.87,-8.57],look:[-.62,.66,CHAMBER_Z],fov:43};
 if(raw<51)return{p:[-2.02,1.15,-7.43],look:[-.90,.75,CHAMBER_Z],fov:67};
 if(raw<57){const u=ramp(t,51,57);return{p:blendV([.20,1.29,-6.95],[.30,1.23,-7.05],u),look:[-.73,.72,CHAMBER_Z],fov:74};}
 if(raw<57.75){const u=ramp(raw,57,57.75);return{p:blendV([-1.65,1.25,-8.15],[-1.25,4.90,-8.45],u),look:blendV([-1.02,.90,CHAMBER_Z],[-.60,4.85,-12.0],u),fov:74};}
 if(raw<59.25){const u=ramp(raw,57.75,59.25);return{p:blendV([-1.25,4.90,-8.45],[-.65,8.7,-6.70],u),look:blendV([-.60,5.8,-14],[0,10.5,-20.8],u),fov:80};}
 if(raw<60.15){const u=ramp(raw,59.25,60.15);return{p:blendV([-.90,5.10,-8.25],[-.80,5.00,-8.60],u),look:[-.60,4.85,-11.77],fov:66};}
 if(raw<60.7)return{p:[-2.00,1.13,-10.05],look:[-1.01,.82,CHAMBER_Z],fov:51};
 return{p:[.63,.87,-8.54],look:[w.p[0],.69,CHAMBER_Z],fov:42};
}
