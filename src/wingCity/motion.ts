import * as THREE from 'three';
import {ramp,between,blendV,yawMix,type V3} from '../characters/performance';
import * as baseline from '../perfectWing/motion';
import {walk}from'../reset/rig';
export const FPS=30,DURATION=65,FRAMES=1950,BLACK=64.82;
export const BUTTON=baseline.BUTTON,CANCEL=baseline.CANCEL,HOVER=baseline.HOVER;
// Preserve the physically tested original paths, with an explicit monotonic
// story-clock map. The factory is an observational cut; both actors stay held.
const timing=[[0,7.4],[13,7.4],[18.8,12],[20,13.55],[28,21],[37,30.2],[43,39.2],[50,46.2],[58,49],[59.8,60.85],[61.6,62.85],[65,65]];
export function sceneTime(t:number){for(let i=1;i<timing.length;i++){if(t<=timing[i][0]){const[a,x]=timing[i-1],[b,y]=timing[i];return THREE.MathUtils.lerp(x,y,(t-a)/(b-a));}}return 65;}
export function storyAt(s:number){for(let i=1;i<timing.length;i++){if(s<=timing[i][1]&&timing[i][1]>timing[i-1][1]){const[a,x]=timing[i-1],[b,y]=timing[i];return THREE.MathUtils.lerp(a,b,(s-x)/(y-x));}}return 65;}
export const CUTS=[2.8,6.4,9.4,11.4,13,15.5,18.8,20,22.1,24.7,26.8,28,31.2,35.4,37,39.2,41,43,45.4,47.1,50,51.3,52.7,55,57,59.8,61.6,63.5];
export const escapeScan=(t:number)=>between(t,33.2,34.7,.15);
function rawBlocking(t:number){const b=baseline.blocking(sceneTime(t));b.deploy=Math.max(b.deploy,escapeScan(t)*.72);b.power=Math.max(b.power,escapeScan(t));
 if(t<20){const goal=baseline.blocking(13.55),w=walk(t,[[-.50,0,.65],goal.w.p],18.5,20,true),a=walk(t,[[.48,0,.22],goal.a.p],18.5,20);
  const wy=yawMix(yawMix(.28,w.yaw,ramp(t,17.85,18.5)),goal.w.yaw,ramp(t,19.7,20)),ay=yawMix(yawMix(-.20,a.yaw,ramp(t,17.85,18.5)),goal.a.yaw,ramp(t,19.7,20));
  b.w={...b.w,p:w.p,yaw:wy,expression:t<18.2?'curious':'determined',pose:{feet:w.feet,bob:.005*w.gait}};
  b.a={p:a.p,yaw:ay,pose:{feet:a.feet,gait:a.gait,phase:a.phase}};
 }
 // Restrained reactions; preserve the original tested reachable palm targets.
 if(b.a.pose.lean)b.a.pose.lean=Math.min(.08,b.a.pose.lean);
 if(b.a.pose.crouch)b.a.pose.crouch=Math.min(.36,b.a.pose.crouch);
 return b;}
export function blocking(t:number){const b=rawBlocking(t),samples=[-3,-2,-1,0,1,2,3].map(i=>({b:rawBlocking(Math.max(0,Math.min(65,t+i*.045))),w:4-Math.abs(i)}));
 for(const key of['w','a']as const){const actor=b[key],original=actor.yaw;let delta=0,total=0;for(const s of samples){const d=s.b[key].yaw-original;delta+=Math.atan2(Math.sin(d),Math.cos(d))*s.w;total+=s.w;}actor.yaw=original+delta/total;
  // Counter-rotate local foot targets so world-space planted feet stay fixed.
  if(actor.pose.feet)actor.pose.feet=actor.pose.feet.map(f=>({p:new THREE.Vector3(...f.p).applyAxisAngle(new THREE.Vector3(0,1,0),original-actor.yaw).toArray()as V3,yaw:f.yaw+original-actor.yaw}));
 }return b;}
export const scoutDeploy=(t:number)=>blocking(t).deploy,scan=(t:number)=>baseline.scan(sceneTime(t));
export const scanX=(t:number)=>baseline.scanX(sceneTime(t)),reveal=(t:number)=>baseline.reveal(sceneTime(t));
export const buttonPush=(t:number)=>baseline.buttonPush(sceneTime(t)),gateOpen=(t:number)=>baseline.gateOpen(sceneTime(t));
export const security=(t:number)=>baseline.security(sceneTime(t)),trap=(t:number)=>baseline.trap(sceneTime(t));
export const droneFire=(t:number)=>baseline.droneFire(sceneTime(t)),dronePosition=(t:number)=>baseline.dronePosition(sceneTime(t));
export const droneHit=baseline.droneHit;
export const replacementPose=(t:number)=>baseline.replacementPose(sceneTime(t));
export const factoryTime=(t:number)=>t<51.3?56+(t-50)/1.3:t<52.7?57+(t-51.3)*1.35/1.4:t<55?58.35+(t-52.7)*1.85/2.3:60.2+(t-55)*.45;
export function camera(t:number):{p:V3;look:V3;fov:number}{
 const shot=(p:V3,look:V3,fov=57)=>({p,look,fov});
 if(t<2.8)return shot(blendV([19,17,34],[16,14,29],ramp(t,0,2.8)),[0,2.2,8],52);
 if(t<6.4)return shot(blendV([2.5,2.7,11],[1.8,2.2,9.6],ramp(t,2.8,6.4)),[.2,.75,5.2],60);
 if(t<9.4)return shot([.3,2.8,8],[0,2.0,-.4],58);
 if(t<11.4)return shot([-5.5,3.1,8.6],[-1.0,1.2,4.6],60);
 if(t<13)return shot([5.4,6,2],[0,1.4,-5],63);
 if(t<15.5)return shot([1.8,3.0,7.5],[.65,.7,1.45],75);
 if(t<18.8)return shot(blendV([.45,1.18,3.45],[.15,1.10,3.1],ramp(t,15.5,18.8)),[0,.72,.35],62);
 if(t<20)return shot([-.15,1.65,3.6],[-.1,.8,-.3],63);
 if(t<22.1)return shot([-.9,1.14,2.7],[-.7,.63,-.05],56);
 if(t<24.7)return shot([1.10,1.85,3.6],[.5,1.05,-.6],72);
 if(t<26.8)return shot([2.15,1.48,-.15],[1.60,1.12,-1.12],58);
 if(t<28)return shot([-.6,1.7,1.8],[0,1.25,-1.45],63);
 if(t<31.2)return shot([.1,2.5,1.7],[0,.9,-5],75);
 if(t<35.4)return shot([0,2.45,.8],[0,.9,-4.5],79);
 if(t<37)return shot([-1.6,2.1,-10.9],[.5,.75,-6.7],77);
 if(t<39.2)return shot([1.58,1.13,-10.55],[.6,.56,-9.25],49);
 if(t<41)return shot([-1.96,1.48,-8],[.05,.76,-9.3],59);
 if(t<43)return shot([-2.12,1.75,-10.8],[-.1,1.2,-8.9],67);
 if(t<45.4)return shot([.85,1.35,-10.6],[-.9,.65,-9.25],68);
 if(t<47.1)return shot([-1.35,1.55,-11.3],[-2.15,1.30,-10.5],70);
 if(t<50)return shot([-2.25,1.1,-10.18],[-1.05,.64,-9.25],65);
 // Rise through the actual open shaft, never diagonally through a floor panel.
 if(t<51.3)return shot(blendV([-2.1,2.2,-11.8],[-2.1,7.0,-11.8],ramp(t,50,51.3)),[-1.8,7.1,-20],66);
 if(t<52.7)return shot([6.9,10,-11.2],[0,9,-22.4],63);
 if(t<55)return shot([2.5,6.4,-12.6],[0,4.9,-16.1],61);
 if(t<57)return shot([6.5,5.8,-12.3],[3.7,4.8,-17],62);
 if(t<59.8)return shot([-1.05,1.65,-12.35],[-1.05,.85,-9.6],78);
 if(t<61.6)return shot(blendV([-3.4,7.5,-20.3],[-3.4,7.48,-21.4],ramp(t,59.8,61.6)),[-3.4,7.25,-23.8],45);
 if(t<63.5)return shot([-2.26,1.0,-10.15],[-1.0,.64,-9.25],55);
 return shot([-1.05,1.70,-12.35],[-1.05,.85,-9.6],80);
}
