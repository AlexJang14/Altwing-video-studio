import * as THREE from 'three';
import type {Plush} from '../call/face';
import {ramp,type V3} from '../characters/performance';
export const BACK_ANCHOR:V3=[0,.55,-.245];
export type BackControls={deploy:number;power:number;core:number;flight?:number;missing?:boolean;pull?:number;strain?:number;extract?:number};
export function bodyQuaternion(w:Plush){return new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),w.yaw).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(w.bodyPitch??0,0,w.pose.bodyRoll??0)));}
export function bodyPoint(w:Plush,p:V3):V3{return new THREE.Vector3(...p).applyEuler(new THREE.Euler(w.bodyPitch??0,0,w.pose.bodyRoll??0)).add(new THREE.Vector3(0,w.pose.bob??0,0)).applyAxisAngle(new THREE.Vector3(0,1,0),w.yaw).add(new THREE.Vector3(...w.p)).toArray()as V3;}
export function backKitPosition(c:BackControls):V3{const e=c.extract??0,p=c.pull??0;return[.42*Math.sqrt(e),.55+p+.25*e,-.245-.35*p-.75*e];}
export function kitPoint(w:Plush,c:BackControls,p:V3):V3{const k=backKitPosition(c);return bodyPoint(w,[k[0]+p[0],k[1]+p[1],k[2]+p[2]]);}
export const HARNESS_R:V3=[.07,.61,-.36],HARNESS_L:V3=[-.18,.61,-.36];
export function replacementPose(w:Plush,t:number){
 const arrive=ramp(t,46.6,50.0),creep=ramp(t,50,60),advance=ramp(t,67.1,70.60);
 const hold:V3=[1.10-.30*arrive,1.50-.55*arrive-.10*creep,-.85+.25*arrive];
 const offset:V3=[hold[0]*(1-advance),hold[1]*(1-advance),hold[2]*(1-advance)-.105*advance];
 const p=bodyPoint(w,[offset[0],.55+offset[1],-.245+offset[2]]),q=bodyQuaternion(w).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),.65*(1-advance))),snap=.018*ramp(t,70.55,70.81);
 const point=(v:V3)=>new THREE.Vector3(...v).applyQuaternion(q).add(new THREE.Vector3(...p)).toArray()as V3;
 return{p,q,advance,snap,docking:point([0,0,.08+snap]),guard:point([-.20,.30,-.06]),carrier:point([0,.20,-.12])};
}
