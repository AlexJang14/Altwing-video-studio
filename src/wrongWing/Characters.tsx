import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from '../call/face';
import {applyPerson,type Person} from '../reset/rig';
import {BACK_ANCHOR,backKitPosition,HARNESS_R,HARNESS_L,type BackControls} from './rigMath';
export {BACK_ANCHOR,type BackControls} from './rigMath';
export const Astronaut:React.FC<{actor:Person;onRig?:(r:THREE.Group)=>void}>=({actor,onRig})=>{const root=useModel('polish/astronaut-explorer.glb');useLayoutEffect(()=>{if(!root)return;prepareMaterials(root);if(!root.getObjectByName('ExplorerLampEmitter')){const lamp=new THREE.Group();lamp.name='ExplorerLampEmitter';lamp.position.set(.10,1.43,.153);root.getObjectByName('AstroBody')!.add(lamp);const shell=new THREE.Mesh(new THREE.CylinderGeometry(.020,.023,.028,16),new THREE.MeshStandardMaterial({color:'#26313a',roughness:.55,metalness:.6}));shell.rotation.x=Math.PI/2;lamp.add(shell);const lens=new THREE.Mesh(new THREE.CircleGeometry(.016,16),new THREE.MeshStandardMaterial({color:'#e5e9e8',emissive:'#dbe6e9',emissiveIntensity:.8}));lens.position.z=.015;lamp.add(lens);}applyPerson(root,actor);onRig?.(root);},[root,actor,onRig]);return root?<primitive object={root}/>:null;};
export function addHarness(root:THREE.Group){
 if(root.getObjectByName('WingSafetyHarness'))return;
 const g=new THREE.Group();g.name='WingSafetyHarness';root.getObjectByName('WangBody')!.add(g);
 const m=new THREE.MeshStandardMaterial({color:'#4b5962',roughness:.90,metalness:.12});
 const tube=(name:string,a:number[],b:number[],r:number)=>{const aa=new THREE.Vector3(...a),bb=new THREE.Vector3(...b),v=bb.clone().sub(aa),o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,v.length(),12),m);o.name=name;o.position.copy(aa).lerp(bb,.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());o.castShadow=true;g.add(o);};
 for(const side of[-1,1]){tube('Rear harness anchor strap '+side,[side*.105,.52,-.255],[side*.105,.61,-.36],.008);tube('Harness pressure mount '+side,[side*.105,.52,-.255],[side*.105,.60,-.257],.009);}
 tube('Safety harness grip bar',[-.20,.61,-.36],[.13,.61,-.36],.009);
 for(const[n,p]of[['SafetyHarnessGripR',HARNESS_R],['SafetyHarnessGripL',HARNESS_L]]as const){const mark=new THREE.Group();mark.name=n;mark.position.set(...p);g.add(mark);}
 const receiver=new THREE.Group();receiver.name='BodyWingReceiver';receiver.position.set(...BACK_ANCHOR);g.add(receiver);
 const plate=new THREE.Mesh(new THREE.BoxGeometry(.145,.12,.006),new THREE.MeshStandardMaterial({color:'#35434c',roughness:.74,metalness:.45}));plate.name='BodyMountedDockingPlate';receiver.add(plate);
 for(const side of[-1,1]){const socket=new THREE.Mesh(new THREE.CircleGeometry(.010,16),new THREE.MeshStandardMaterial({color:'#070c11',roughness:.95}));socket.position.set(side*.052,0,-.0035);socket.rotation.y=Math.PI;receiver.add(socket);}
}
/** Only these NEW rigid joints respond to deployment. Organic rig is imported unchanged. */
export function updateBackWings(kit:THREE.Group,c:BackControls){
 const smooth=(a:number,b:number,v:number)=>{const u=THREE.MathUtils.clamp((v-a)/(b-a),0,1);return u*u*(3-2*u);};
 for(const side of [-1,1]){
  const s=side<0?'L':'R',d=THREE.MathUtils.clamp(c.deploy,0,1),f=c.flight??0;
  kit.getObjectByName('BackShoulder'+s)!.visible=!c.missing;
  kit.getObjectByName('BackShoulder'+s)!.position.set(side*THREE.MathUtils.lerp(.075,.105,d),THREE.MathUtils.lerp(-.045,.065,d),-.055);
  kit.getObjectByName('BackShoulder'+s)!.rotation.set(0,0,side*THREE.MathUtils.lerp(-1.38,-.12-.08*f,smooth(0,.60,d))+side*(c.strain??0)*.014*Math.sin((c.pull??0)*140));
  kit.getObjectByName('BackElbow'+s)!.rotation.set(0,0,side*THREE.MathUtils.lerp(2.66,.04+.08*f,smooth(.15,.83,d)));
  for(let i=0;i<4;i++){
   const u=smooth(.28+i*.07,.70+i*.07,d);
   kit.getObjectByName('BackFeather'+s+i)!.rotation.set(0,0,side*THREE.MathUtils.lerp(-.025*i,-.024*i,u));
  }
 }
 kit.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;
  if(/cyan/i.test(m.name))m.emissiveIntensity=.04+c.power*.95;
  if(/amber|orange/i.test(m.name))m.emissiveIntensity=c.missing?0:.04+c.core*1.8;
 });const sockets=kit.getObjectByName('VacantWingSockets');if(sockets)sockets.visible=!!c.missing;kit.updateMatrixWorld(true);
}
export function prepareMaterials(root:THREE.Group){if(root.userData.signalMaterials)return;root.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=o as THREE.Mesh;m.material=Array.isArray(m.material)?m.material.map(x=>x.clone()):m.material.clone();m.castShadow=true;m.receiveShadow=!/WangHero|beak|Eye/.test(m.name);});root.userData.signalMaterials=true;}
export const Wangdoo:React.FC<{actor:Plush;time:number;controls?:BackControls;expression?:Emotion;kitVisible?:boolean;onRig?:(r:THREE.Group)=>void}>=({actor,time,controls={deploy:0,power:0,core:0},expression,kitVisible=true,onRig})=>{
 const root=useModel('signal/wangdoo-preferred-organic-locked.glb'),kit=useModel('polish/wangdoo-curved-back-wings.glb');
 useLayoutEffect(()=>{
  if(!root||!kit)return;prepareMaterials(root);prepareMaterials(kit);
  if(!kit.getObjectByName('VacantWingSockets')){const g=new THREE.Group();g.name='VacantWingSockets';const recess=new THREE.Mesh(new THREE.CircleGeometry(.070,40),new THREE.MeshStandardMaterial({color:'#04080c',roughness:.9}));recess.position.set(0,0,-.095);recess.rotation.y=Math.PI;g.add(recess);for(let i=0;i<3;i++){const contact=new THREE.Mesh(new THREE.SphereGeometry(.005,8,6),new THREE.MeshStandardMaterial({color:'#879296',metalness:.8,roughness:.45}));contact.position.set(.035*Math.cos(i*Math.PI*2/3),.035*Math.sin(i*Math.PI*2/3),-.099);g.add(contact);}for(const side of[-1,1]){const ring=new THREE.Mesh(new THREE.TorusGeometry(.033,.006,8,24),new THREE.MeshStandardMaterial({color:'#7b8588',metalness:.75,roughness:.35}));ring.position.set(side*.105,.065,-.092);g.add(ring);const hole=new THREE.Mesh(new THREE.CircleGeometry(.026,24),new THREE.MeshStandardMaterial({color:'#04080c',roughness:.8}));hole.position.set(side*.105,.065,-.093);hole.rotation.y=Math.PI;g.add(hole);}kit.add(g);}

  if(!root.getObjectByName('WangdooBackWingRoot')){kit.position.set(...BACK_ANCHOR);kit.name='WangdooBackWingRoot';root.getObjectByName('WangBody')!.add(kit);}
  if(!root.getObjectByName('MountTravelCouplers')){const travel=new THREE.Group();travel.name='MountTravelCouplers';root.getObjectByName('WangBody')!.add(travel);for(const side of[-1,1]){const rod=new THREE.Mesh(new THREE.CylinderGeometry(.006,.006,1,10),new THREE.MeshStandardMaterial({color:'#65747a',metalness:.75,roughness:.47}));rod.name='TravelRod'+side;travel.add(rod);}}
  const travel=root.getObjectByName('MountTravelCouplers')!;travel.visible=kitVisible&&!controls.missing&&((controls.pull??0)>.003||(controls.extract??0)>.003);
  for(const side of[-1,1]){const rod=travel.getObjectByName('TravelRod'+side)!,a=new THREE.Vector3(side*.075,.50,-.258),b=new THREE.Vector3(side*.075+backKitPosition(controls)[0],backKitPosition(controls)[1]-.05,backKitPosition(controls)[2]-.038),d=b.clone().sub(a);rod.position.copy(a).lerp(b,.5);rod.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());rod.scale.set(1,d.length(),1);}
  addHarness(root);kit.visible=kitVisible;kit.position.set(...backKitPosition(controls));
  if(controls.missing&&!kit.getObjectByName('MechanicalScrapeMarks')){const marks=new THREE.Group();marks.name='MechanicalScrapeMarks';const material=new THREE.MeshStandardMaterial({color:'#adb8ba',roughness:.93});for(let i=0;i<9;i++){const curve=new THREE.LineCurve3(new THREE.Vector3(-.105+i*.024,-.09+(i%3)*.045,-.087),new THREE.Vector3(-.092+i*.024,-.061+(i%3)*.045,-.089));const line=new THREE.Mesh(new THREE.TubeGeometry(curve,2,.0013,5,false),material);marks.add(line);}kit.add(marks);}
  root.getObjectByName('WingSafetyHarness')!.visible=!controls.missing;
  applyPlush(root,actor,time,expression);updateBackWings(kit,controls);root.updateMatrixWorld(true);onRig?.(root);
 },[root,kit,actor,time,controls,expression,kitVisible,onRig]);
 return root?<primitive object={root}/>:null;
};
