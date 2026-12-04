import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from './face';
import {updateWingControls,realWingControls,SLOT,type WingControls} from './wingRig';
export {useModel,Astronaut} from '../lastLight/Characters';
export const Wangdoo:React.FC<{actor:Plush;time:number;expression?:Emotion;controls?:WingControls;onRig?:(r:THREE.Group)=>void}>=({actor,time,expression,controls,onRig})=>{
  const root=useModel('hero-v2/wangdoo-hero-v2.glb'),kit=useModel('hero-v2/wing-system.glb');
  useLayoutEffect(()=>{
    if(!root||!kit)return;
    if(!root.getObjectByName('WingAttachmentRig')){kit.position.set(...SLOT);root.getObjectByName('WangBody')!.add(kit);}
    root.traverse(o=>{if(/WangHeroSurface|WangEye|Sculpted.*beak/.test(o.name))o.receiveShadow=false;});
    applyPlush(root,actor,time,expression);
    updateWingControls(kit,controls??realWingControls(time));
    root.updateMatrixWorld(true);onRig?.(root);
  },[root,kit,actor,time,expression,controls,onRig]);
  return root?<primitive object={root}/>:null;
};
