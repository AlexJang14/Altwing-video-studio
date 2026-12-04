import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from './face';
import {updateWingControls,controlsAt,SLOT,type WingControls} from './wingRig';
export {useModel,Astronaut} from '../lastLight/Characters';
export const Wangdoo:React.FC<{actor:Plush;time:number;expression?:Emotion;controls?:WingControls;onRig?:(r:THREE.Group)=>void}>=({actor,time,expression,controls,onRig})=>{
  const root=useModel('duality/wangdoo-duality.glb'),kit=useModel('duality/wing-system.glb');
  useLayoutEffect(()=>{
    if(!root||!kit)return;
    if(!root.getObjectByName('WingAttachmentRig')){kit.position.set(...SLOT);root.getObjectByName('WangBody')!.add(kit);}
    root.traverse(o=>{if(/WangHeroSurface|WangEye|Sculpted.*beak/.test(o.name))o.receiveShadow=false;});
    applyPlush(root,actor,time,expression);
    const control=controls??controlsAt(time);
    updateWingControls(kit,control);
    if(!root.userData.rearMaterials){root.traverse(o=>{if((o as THREE.Mesh).isMesh&&(o as THREE.Mesh).material){const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(m.emissive&&(m.name.includes('Cyan')||m.name.includes('warm wing')))(o as THREE.Mesh).material=m.clone();}});root.userData.rearMaterials=true;}
    root.traverse(o=>{if((o as THREE.Mesh).isMesh){const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(m.emissive&&(m.name.includes('Cyan')||m.name.includes('warm wing')))m.emissiveIntensity=.12+control.energy*.85;}});
    root.updateMatrixWorld(true);onRig?.(root);
  },[root,kit,actor,time,expression,controls,onRig]);
  return root?<primitive object={root}/>:null;
};
