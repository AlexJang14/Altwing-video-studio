import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from '../call/face';
export {Astronaut} from '../lastLight/Characters';
export type BackControls={deploy:number;power:number;core:number;flight?:number};
export const BACK_ANCHOR:[number,number,number]=[0,.55,-.245];
/** Only these NEW rigid joints respond to deployment. Organic rig is imported unchanged. */
export function updateBackWings(kit:THREE.Group,c:BackControls){
 for(const side of [-1,1]){
  const s=side<0?'L':'R',d=THREE.MathUtils.clamp(c.deploy,0,1),f=c.flight??0;
  kit.getObjectByName('BackShoulder'+s)!.rotation.set(0,0,side*THREE.MathUtils.lerp(-1.30,.12-.04*f,d));
  kit.getObjectByName('BackElbow'+s)!.rotation.set(0,0,side*THREE.MathUtils.lerp(2.85,-.04-.09*f,d));
  for(let i=0;i<4;i++)kit.getObjectByName('BackFeather'+s+i)!.rotation.set(0,0,side*THREE.MathUtils.lerp(-.045*i,-.16*i,d));
 }
 kit.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;
  if(/cyan/i.test(m.name))m.emissiveIntensity=.04+c.power*.95;
  if(/amber|orange/i.test(m.name))m.emissiveIntensity=.04+c.core*1.8;
 });kit.updateMatrixWorld(true);
}
export function prepareMaterials(root:THREE.Group){if(root.userData.signalMaterials)return;root.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=o as THREE.Mesh;m.material=Array.isArray(m.material)?m.material.map(x=>x.clone()):m.material.clone();m.castShadow=true;m.receiveShadow=!/WangHero|beak|Eye/.test(m.name);});root.userData.signalMaterials=true;}
export const Wangdoo:React.FC<{actor:Plush;time:number;controls?:BackControls;expression?:Emotion;kitVisible?:boolean;onRig?:(r:THREE.Group)=>void}>=({actor,time,controls={deploy:0,power:0,core:0},expression,kitVisible=true,onRig})=>{
 const root=useModel('signal/wangdoo-preferred-organic-locked.glb'),kit=useModel('signal/wangdoo-back-wings.glb');
 useLayoutEffect(()=>{
  if(!root||!kit)return;prepareMaterials(root);prepareMaterials(kit);
  if(!root.getObjectByName('WangdooBackWingRoot')){kit.position.set(...BACK_ANCHOR);kit.name='WangdooBackWingRoot';root.getObjectByName('WangBody')!.add(kit);}
  kit.visible=kitVisible;
  applyPlush(root,actor,time,expression);updateBackWings(kit,controls);root.updateMatrixWorld(true);onRig?.(root);
 },[root,kit,actor,time,controls,expression,kitVisible,onRig]);
 return root?<primitive object={root}/>:null;
};
