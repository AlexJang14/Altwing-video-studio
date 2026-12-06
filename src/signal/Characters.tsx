import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from '../call/face';
import {applyPerson,type Person} from '../reset/rig';
export const Astronaut:React.FC<{actor:Person}>=({actor})=>{const root=useModel('polish/astronaut-explorer.glb');useLayoutEffect(()=>{if(!root)return;prepareMaterials(root);applyPerson(root,actor);},[root,actor]);return root?<primitive object={root}/>:null;};
export type BackControls={deploy:number;power:number;core:number;flight?:number;missing?:boolean;pull?:number;strain?:number};
export const BACK_ANCHOR:[number,number,number]=[0,.55,-.245];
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
  const travel=root.getObjectByName('MountTravelCouplers')!;travel.visible=kitVisible&&!controls.missing&&(controls.pull??0)>.003;
  for(const side of[-1,1]){const rod=travel.getObjectByName('TravelRod'+side)!,a=new THREE.Vector3(side*.075,.50,-.258),b=new THREE.Vector3(side*.075,.50+(controls.pull??0),-.283-(controls.pull??0)*.35),d=b.clone().sub(a);rod.position.copy(a).lerp(b,.5);rod.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());rod.scale.set(1,d.length(),1);}
  kit.visible=kitVisible;kit.position.set(BACK_ANCHOR[0],BACK_ANCHOR[1]+(controls.pull??0),BACK_ANCHOR[2]-(controls.pull??0)*.35);
  applyPlush(root,actor,time,expression);updateBackWings(kit,controls);root.updateMatrixWorld(true);onRig?.(root);
 },[root,kit,actor,time,controls,expression,kitVisible,onRig]);
 return root?<primitive object={root}/>:null;
};
