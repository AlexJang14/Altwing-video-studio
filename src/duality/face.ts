import * as THREE from 'three';
import {between} from '../characters/performance';
import {applyPenguin} from '../reset/rig';
export {emotionAt,faceParams,type Plush,type Emotion} from '../lastLight/face';
import {emotionAt,faceParams,type Plush,type Emotion} from '../lastLight/face';

/** Continuous new skin follows the head through a weighted, seamless neck bend. */
export function applyPlush(root:THREE.Group,w:Plush,time:number,override?:Emotion){
  if(!root.userData.heroRest){
    root.userData.heroRest=['L','R'].map(s=>root.getObjectByName('WangEye'+s)!.position.clone());
    const skin=root.getObjectByName('WangHeroSurface') as THREE.Mesh;
    skin.geometry=skin.geometry.clone();
    root.userData.skinPosition=Float32Array.from(skin.geometry.attributes.position.array as ArrayLike<number>);
    root.userData.skinNormal=Float32Array.from(skin.geometry.attributes.normal.array as ArrayLike<number>);
  }
  applyPenguin(root,{...w,pose:{...w.pose,worry:0}});
  const body=root.getObjectByName('WangBody')!,head=root.getObjectByName('WangHead')!;
  body.rotation.x=w.bodyPitch??0;
  const squash=(w as Plush&{squash?:number}).squash??0;
  body.scale.set(1+squash,1-squash,1+squash*.35);
  const e=override??w.expression??emotionAt(time),f=faceParams(e);
  const blink=[10.75,14.35,21.9,28.5,38.2,48,60.6].reduce((v,a)=>Math.max(v,between(time,a,a+.17,.075)),0);
  for(const [i,side] of ['L','R'].entries()){
    const eye=root.getObjectByName('WangEye'+side)!;
    eye.position.copy(root.userData.heroRest[i]);eye.rotation.set(0,0,0);eye.scale.set(1,1,1);
    const open=root.getObjectByName('WangEyeOpen'+side)!,smile=root.getObjectByName('WangEyeSmile'+side)!,brow=root.getObjectByName('WangBrow'+side)!;
    open.visible=f.open;open.scale.set(f.x,f.y*(1-.96*blink),1);
    smile.visible=!f.open;smile.scale.set(f.x,f.y,1);
    brow.visible=f.open;brow.scale.setScalar(1);brow.rotation.z=(i===0?1:-1)*f.brow;
  }
  const skin=root.getObjectByName('WangHeroSurface') as THREE.Mesh;
  const rest=root.userData.skinPosition as Float32Array,norm=root.userData.skinNormal as Float32Array;
  const positions=skin.geometry.attributes.position as THREE.BufferAttribute,normals=skin.geometry.attributes.normal as THREE.BufferAttribute;
  const p=new THREE.Vector3(),n=new THREE.Vector3(),rotated=new THREE.Vector3(),pivot=head.position;
  for(let i=0;i<positions.count;i++){
    p.fromArray(rest,i*3);n.fromArray(norm,i*3);
    const u=THREE.MathUtils.clamp((p.y-.43*.94)/(.20*.94),0,1),weight=u*u*(3-2*u);
    rotated.copy(p).sub(pivot).applyQuaternion(head.quaternion).add(pivot);
    p.lerp(rotated,weight);positions.setXYZ(i,p.x,p.y,p.z);
    rotated.copy(n).applyQuaternion(head.quaternion);n.lerp(rotated,weight).normalize();normals.setXYZ(i,n.x,n.y,n.z);
  }
  positions.needsUpdate=true;normals.needsUpdate=true;
  skin.geometry.computeBoundingBox();skin.geometry.computeBoundingSphere();
  if(w.flipperPitch!==undefined)for(const s of ['L','R'])root.getObjectByName('WangWing'+s)!.rotation.x=w.flipperPitch;
  root.updateMatrixWorld(true);
}
