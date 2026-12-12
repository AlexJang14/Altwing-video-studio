import * as THREE from 'three';
import type {Plush} from '../call/face';
import {ramp,type V3} from '../characters/performance';
export const BACK_ANCHOR:V3=[0,.55,-.245];
export type BackControls={deploy:number;power:number;core:number;flight?:number;missing?:boolean;pull?:number;strain?:number;extract?:number;locksEngaged?:boolean;forcedExtractionWarning?:boolean};
export function bodyQuaternion(w:Plush){return new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),w.yaw).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(w.bodyPitch??0,0,w.pose.bodyRoll??0)));}
export function bodyPoint(w:Plush,p:V3):V3{return new THREE.Vector3(...p).applyEuler(new THREE.Euler(w.bodyPitch??0,0,w.pose.bodyRoll??0)).add(new THREE.Vector3(0,w.pose.bob??0,0)).applyAxisAngle(new THREE.Vector3(0,1,0),w.yaw).add(new THREE.Vector3(...w.p)).toArray()as V3;}
/** Episode 1 has no selected outcome. Grip, warning and elapsed time cannot move a mount. */
export function backKitPosition(c:BackControls):V3 {
 if((c.extract??0)!==0)throw new Error('Episode 1 cannot extract an unselected Wing');
 return [...BACK_ANCHOR];
}
export function kitPoint(w:Plush,c:BackControls,p:V3):V3{const k=backKitPosition(c);return bodyPoint(w,[k[0]+p[0],k[1]+p[1],k[2]+p[2]]);}
export const HARNESS_R:V3=[.30,.59,-.50],HARNESS_L:V3=[-.18,.61,-.36];
export function replacementPose(w:Plush,t:number){
 const arrive=ramp(t,48.1,50.2),advance=ramp(t,64,67.7);
 const hold:V3=[-1.40+.20*arrive,1.65-.50*arrive,-.75];
 // Stops beside/outside the occupied docking envelope, never installs or snaps in.
 const offset= new THREE.Vector3(...hold).lerp(new THREE.Vector3(-1.0,.55,-.55),advance);
 const p=bodyPoint(w,[offset.x,.55+offset.y,-.245+offset.z]);
 const q=bodyQuaternion(w).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),-.72-.15*(1-advance)));
 const point=(v:V3)=>new THREE.Vector3(...v).applyQuaternion(q).add(new THREE.Vector3(...p)).toArray()as V3;
 return{p,q,advance,snap:0,docking:point([0,0,.08]),guard:point([-.20,.30,-.06]),carrier:point([0,.20,-.12])};
}
