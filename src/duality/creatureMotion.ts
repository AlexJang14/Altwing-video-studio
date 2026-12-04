import * as THREE from 'three';
import {ramp,blendV,smooth,type V3} from '../characters/performance';
import {travel} from '../fakeSOS/motion';
import {applyCreature as baseApply,type CreaturePose} from '../lastLight/creatureMotion';
import {CHASE_C} from './motion';
export type Presence=CreaturePose&{offer:number;reach:number};
const curves=new Map<string,THREE.CatmullRomCurve3>();
function route(t:number,path:V3[],s:number,e:number):Presence{
 const b=travel(t,path,s,e,'run'),key=JSON.stringify(path);if(!curves.has(key))curves.set(key,new THREE.CatmullRomCurve3(path.map(p=>new THREE.Vector3(...p))));
 const curve=curves.get(key)!,length=curve.getLength(),oldCycle=length/Math.max(1,Math.round(length/1.20)),distance=b.phase/(Math.PI*2)*oldCycle,cycle=length/Math.max(1,Math.round(length/.85));
 const point=(d:number)=>{const u=THREE.MathUtils.clamp(d/length,0,1),p=curve.getPointAt(u),v=curve.getTangentAt(u);if(d<0)p.addScaledVector(v,d);if(d>length)p.addScaledVector(v,d-length);return{p,yaw:Math.atan2(v.x,v.z)};};
 const feet=Array.from({length:4},(_,i)=>{const side=i%2?-1:1,front=i<2?1:-1,offset=i===0||i===3?0:.5,phase=distance/cycle+offset,k=Math.floor(phase),q=phase-k,swing=q>.54,u=(q-.54)/.46,stamp=point((k-offset+.23)*cycle+(swing?smooth(u)*cycle:0)),v=stamp.p.clone().add(new THREE.Vector3(side*.52,0,front*.45).applyAxisAngle(new THREE.Vector3(0,1,0),stamp.yaw));v.y+=swing?.15*Math.sin(Math.PI*u)**2:0;return v.toArray()as V3;});
 return{p:b.p,yaw:b.yaw,phase:distance/cycle*Math.PI*2,speed:b.gait,fear:0,offer:0,reach:0,feet};
}
export function creatureBlocking(t:number):Presence{
 if(t<4){const b=route(t,[[-.65,0,29.0],[-.60,0,30.6]],1.3,3.9);b.yaw=0;return b;}
 if(t<39)return route(t,CHASE_C,28,39);
 if(t<48){const b=route(t,[[-.25,0,27.8],[-.6,0,29.3]],39,48);b.yaw=.08-.25*ramp(t,43.0,43.6);return b;}
 if(t<56){const b=route(t,[[-.6,0,29.3],[-1.0,0,29.7],[-.75,0,31.0]],48,56);b.yaw=-.20*ramp(t,48.6,49.2)+.16*ramp(t,51,52);return b;}
 const b=route(t,[[-.75,0,31.0],[-.65,0,31.55]],56,58.7);b.yaw=-.13;b.speed=0;b.offer=ramp(t,59.5,61.8);b.reach=ramp(t,58.6,59.8)*(1-ramp(t,60.4,62.5));return b;
}
export function offeringPoint(t:number):V3{
 const high:V3=[-.82,1.50,32.25],low:V3=[-1.06,.10,32.52];
 if(t>=63.5)return blendV(low,[-.90,.65,32.05],ramp(t,63.5,64.8));
 return blendV(high,low,ramp(t,61.0,63.4));
}
export function applyPresence(root:THREE.Group,c:Presence,t:number){
 baseApply(root,c);
 if(!root.getObjectByName('OfferingArm')){
  const g=new THREE.Group();g.name='OfferingArm';root.add(g);
  const m=new THREE.MeshStandardMaterial({color:'#242b30',roughness:.82,metalness:.12});
  for(const n of ['OfferingUpper','OfferingFore']){const x=new THREE.Mesh(new THREE.CapsuleGeometry(.070,1,8,20),m);x.name=n;x.castShadow=true;g.add(x);}
  const hand=new THREE.Group();hand.name='OfferingPalm';g.add(hand);
  const palm=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),m);palm.scale.set(.15,.052,.19);palm.castShadow=true;hand.add(palm);
  for(let i=0;i<4;i++){const x=new THREE.Mesh(new THREE.CapsuleGeometry(.023,.17,8,14),m);x.name='OfferingFinger'+i;x.rotation.x=Math.PI/2-.34;x.position.set((i-1.5)*.062,.033,.18);x.castShadow=true;hand.add(x);}
 }
 const arm=root.getObjectByName('OfferingArm')!;arm.visible=t>=56;
 const inv=root.matrixWorld.clone().invert(),target=new THREE.Vector3(...offeringPoint(t)).applyMatrix4(inv);
 if(t<59.6)target.lerp(new THREE.Vector3(-.43,.60,.34),1-ramp(t,58.2,59.6));
 const wrist=target.clone().add(new THREE.Vector3(0,-.015,-.24));
 const shoulder=new THREE.Vector3(-.31,1.22,.36),axis=wrist.clone().sub(shoulder),d=Math.min(1.55,axis.length()),v=axis.normalize();
 const perp=new THREE.Vector3(-1,.15,.1).addScaledVector(v,-new THREE.Vector3(-1,.15,.1).dot(v)).normalize();
 const elbow=shoulder.clone().addScaledVector(v,d*.5).addScaledVector(perp,Math.sqrt(Math.max(.01,.81**2-(d*.5)**2)));
 const aim=(name:string,a:THREE.Vector3,b:THREE.Vector3)=>{const x=root.getObjectByName(name)!;x.position.copy(a).add(b).multiplyScalar(.5);x.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());x.scale.y=a.distanceTo(b)/1.14;};
 aim('OfferingUpper',shoulder,elbow);aim('OfferingFore',elbow,wrist);
 const hand=root.getObjectByName('OfferingPalm')!;hand.position.copy(target);hand.rotation.set(.10*(1-c.offer),0,0);
 for(let i=0;i<4;i++){root.getObjectByName('OfferingFinger'+i)!.rotation.x=Math.PI/2-.34-(1-c.offer)*.55;}
 root.updateMatrixWorld(true);
}
