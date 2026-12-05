import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {ramp} from '../characters/performance';
import {useModel} from '../lastLight/Characters';
import {applyPlush,type Plush,type Emotion} from './face';
export {Astronaut} from '../lastLight/Characters';
export type WingState={deploy:number;energy:number;core:number};
export function updateWings(root:THREE.Group,c:WingState){
 for(const side of [-1,1])for(let i=0;i<3;i++){const j=root.getObjectByName('ScoutJoint'+(side<0?'L':'R')+i)!;j.rotation.set(c.deploy*.12*i,side*c.deploy*.08*i,side*c.deploy*(.77+i*.17));}
 root.traverse(o=>{if((o as THREE.Mesh).isMesh){const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(!m.emissive)return;if(/Cyan|cyan/.test(m.name))m.emissiveIntensity=c.energy*1.05;if(/warm wing/i.test(m.name))m.emissiveIntensity=c.core*1.75;}});
 root.updateMatrixWorld(true);
}
export const Wangdoo:React.FC<{actor:Plush;time:number;expression?:Emotion;controls?:WingState;old?:boolean;onRig?:(r:THREE.Group)=>void}>=({actor,time,expression,controls,old=false,onRig})=>{
 const root=useModel('call/wangdoo-coherent.glb');
 useLayoutEffect(()=>{
  if(!root)return;
  if(!root.userData.ownMaterials){root.traverse(o=>{if((o as THREE.Mesh).isMesh){const mesh=o as THREE.Mesh;mesh.material=(mesh.material as THREE.MeshStandardMaterial).clone();const m=mesh.material as THREE.MeshStandardMaterial;if(old){m.roughness=Math.min(.94,m.roughness+.14);if(/navy|titanium/i.test(m.name))m.color.multiplyScalar(.73);}m.userData.restColor=m.color.clone();mesh.castShadow=true;mesh.receiveShadow=!/WangHero|beak|Eye/.test(mesh.name);}});root.userData.ownMaterials=true;}
  if(old)root.traverse(o=>{if((o as THREE.Mesh).isMesh){const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;m.color.copy(m.userData.restColor).multiplyScalar(.035+.965*ramp(time,48.6,49.2));}});
  applyPlush(root,actor,time,expression);updateWings(root,controls??{deploy:0,energy:0,core:0});onRig?.(root);
 },[root,actor,time,expression,controls,old,onRig]);
 return root?<primitive object={root}/>:null;
};
