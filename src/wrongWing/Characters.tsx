import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from '../call/face';
import {applyPerson,type Person} from '../reset/rig';
import {BACK_ANCHOR,backKitPosition,HARNESS_R,HARNESS_L,type BackControls} from './rigMath';
export {BACK_ANCHOR,type BackControls} from './rigMath';
export function applyAstronaut(root:THREE.Group,actor:Person){
 applyPerson(root,actor);
 // Twist around the wrist-to-palm axis, retaining the true palm contact point.
 for(const side of ['L','R']){
  const hand=root.getObjectByName('AstroHand'+side)!;
  hand.quaternion.setFromAxisAngle(new THREE.Vector3(0,-.063,.015).normalize(),actor.pose.crouch&&actor.pose.crouch>1?(side==='R'?.12:-.10):0);
  if(!hand.getObjectByName('ActualPalmContact'+side)){const p=new THREE.Group();p.name='ActualPalmContact'+side;p.position.set(0,-.063,.015);hand.add(p);}
 }
 let panel=root.getObjectByName('EmergencyWristOptions');
 if(!panel){panel=new THREE.Group();panel.name='EmergencyWristOptions';panel.position.set(0,-.16,.085);const face=new THREE.Mesh(new THREE.BoxGeometry(.095,.13,.018),new THREE.MeshStandardMaterial({color:'#15222b',roughness:.5,metalness:.45}));panel.add(face);for(const side of [-1,1]){const led=new THREE.Mesh(new THREE.BoxGeometry(.025,.060,.006),new THREE.MeshStandardMaterial({color:side<0?'#45d9ff':'#e6bb65',emissive:side<0?'#45d9ff':'#e6bb65',emissiveIntensity:.5}));led.position.set(side*.023,0,.012);panel.add(led);if(typeof document!=='undefined'){const c=document.createElement('canvas');c.width=64;c.height=96;const x=c.getContext('2d')!;x.font='bold 73px sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#101820';x.fillText(side<0?'A':'B',32,50);const texture=new THREE.CanvasTexture(c);texture.colorSpace=THREE.SRGBColorSpace;const label=new THREE.Mesh(new THREE.PlaneGeometry(.022,.043),new THREE.MeshBasicMaterial({map:texture,transparent:true,depthWrite:false,toneMapped:false}));label.position.set(side*.023,0,.016);panel.add(label);}}root.getObjectByName('AstroForearmR')!.add(panel);}
 panel.visible=(actor.pose.crouch??0)>1;
 root.updateMatrixWorld(true);
}
export const Astronaut:React.FC<{actor:Person;onRig?:(r:THREE.Group)=>void}>=({actor,onRig})=>{const root=useModel('polish/astronaut-explorer.glb');useLayoutEffect(()=>{if(!root)return;prepareMaterials(root);if(!root.getObjectByName('ExplorerLampEmitter')){const lamp=new THREE.Group();lamp.name='ExplorerLampEmitter';lamp.position.set(.10,1.43,.153);root.getObjectByName('AstroBody')!.add(lamp);const shell=new THREE.Mesh(new THREE.CylinderGeometry(.020,.023,.028,16),new THREE.MeshStandardMaterial({color:'#26313a',roughness:.55,metalness:.6}));shell.rotation.x=Math.PI/2;lamp.add(shell);const lens=new THREE.Mesh(new THREE.CircleGeometry(.016,16),new THREE.MeshStandardMaterial({color:'#e5e9e8',emissive:'#dbe6e9',emissiveIntensity:.8}));lens.position.z=.015;lamp.add(lens);}applyAstronaut(root,actor);onRig?.(root);},[root,actor,onRig]);return root?<primitive object={root}/>:null;};
export function addHarness(root:THREE.Group){
 if(root.getObjectByName('WingSafetyHarness'))return;
 const g=new THREE.Group();g.name='WingSafetyHarness';root.getObjectByName('WangBody')!.add(g);
 const m=new THREE.MeshStandardMaterial({color:'#8c9b9f',roughness:.80,metalness:.25});
 const tube=(name:string,a:number[],b:number[],r:number)=>{const aa=new THREE.Vector3(...a),bb=new THREE.Vector3(...b),v=bb.clone().sub(aa),o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,v.length(),12),m);o.name=name;o.position.copy(aa).lerp(bb,.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());o.castShadow=true;g.add(o);};
 for(const side of[-1,1]){tube('Rear harness anchor strap '+side,[side*.105,.52,-.255],[side*.105,.59,-.50],.008);tube('Harness pressure mount '+side,[side*.105,.52,-.255],[side*.105,.60,-.257],.009);}
 tube('Safety harness grip bar',[-.20,.59,-.50],[.35,.59,-.50],.009);
 for(const[n,p]of[['SafetyHarnessGripR',HARNESS_R],['SafetyHarnessGripL',HARNESS_L]]as const){const mark=new THREE.Group();mark.name=n;mark.position.set(...p);g.add(mark);}
 const receiver=new THREE.Group();receiver.name='BodyWingReceiver';receiver.position.set(...BACK_ANCHOR);g.add(receiver);
 const sw=new THREE.Mesh(new THREE.BoxGeometry(.045,.033,.025),new THREE.MeshStandardMaterial({color:'#b2a685',emissive:'#cb8c43',emissiveIntensity:.25,roughness:.6}));sw.name='BoostCalibrationSwitch';sw.position.set(.13,.68,-.54);g.add(sw);
 tube('Calibration switch bracket',[.13,.59,-.50],[.13,.68,-.54],.006);
 for(const side of [-1,1]){const lock=new THREE.Mesh(new THREE.BoxGeometry(.045,.024,.015),new THREE.MeshStandardMaterial({color:'#d9ad62',emissive:'#c39043',emissiveIntensity:.35,roughness:.5,metalness:.65}));lock.name='EngagedMountLock'+side;lock.position.set(side*.070,-.015,-.010);receiver.add(lock);}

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
  // No travel couplers or extraction translation exist in this episode.
  if(!kit.getObjectByName('OuterWingGrip')){const mark=new THREE.Group();mark.name='OuterWingGrip';mark.position.set(.30,.041,-.016);kit.getObjectByName('BackFeatherR0')!.add(mark);}
  addHarness(root);kit.visible=kitVisible;kit.position.set(...backKitPosition(controls));
  if(controls.missing&&!kit.getObjectByName('MechanicalScrapeMarks')){const marks=new THREE.Group();marks.name='MechanicalScrapeMarks';const material=new THREE.MeshStandardMaterial({color:'#adb8ba',roughness:.93});for(let i=0;i<9;i++){const curve=new THREE.LineCurve3(new THREE.Vector3(-.105+i*.024,-.09+(i%3)*.045,-.087),new THREE.Vector3(-.092+i*.024,-.061+(i%3)*.045,-.089));const line=new THREE.Mesh(new THREE.TubeGeometry(curve,2,.0013,5,false),material);marks.add(line);}kit.add(marks);}
  root.getObjectByName('WingSafetyHarness')!.visible=!controls.missing;
  applyPlush(root,actor,time,expression);updateBackWings(kit,controls);
  for(const side of [-1,1]){const lock=root.getObjectByName('EngagedMountLock'+side)as THREE.Mesh;lock.visible=!controls.missing;const material=lock.material as THREE.MeshStandardMaterial;material.emissive.set(controls.forcedExtractionWarning?'#f35a3e':'#c39043');material.emissiveIntensity=controls.forcedExtractionWarning ? .25+1.0*Math.sin(time*15)**8 : .35;}
  root.updateMatrixWorld(true);onRig?.(root);
 },[root,kit,actor,time,controls,expression,kitVisible,onRig]);
 return root?<primitive object={root}/>:null;
};
