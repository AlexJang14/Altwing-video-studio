import * as THREE from 'three';
import {between} from '../characters/performance';
import {applyPenguin} from '../reset/rig';
export {faceParams,type Emotion} from '../lastLight/face';
export type Plush=BasePlush&{flipperPitchL?:number;flipperPitchR?:number};
import {faceParams,type Plush as BasePlush,type Emotion} from '../lastLight/face';
export const emotionAt=(t:number):Emotion=>t<1.6?'curious':t<4?'surprised':t<11?'curious':t<19?'happy':t<29?'determined':t<41?'afraid':t<50?'curious':t<66?'afraid':'surprised';
const smooth=(a:number,b:number,x:number)=>{const u=THREE.MathUtils.clamp((x-a)/(b-a),0,1);return u*u*(3-2*u);};
type Skin={mesh:THREE.Mesh;rest:Float32Array;norm:Float32Array;skin:boolean;side:number};
/** Fused organic anatomy and conforming exoshell follow the SAME flipper pivots. */
export function applyPlush(root:THREE.Group,w:Plush,time:number,override?:Emotion){
 if(!root.userData.coherentRest){
  root.userData.coherentRest=['L','R'].map(s=>root.getObjectByName('WangEye'+s)!.position.clone());
  const skins:Skin[]=[];
  root.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=o as THREE.Mesh;
   const skin=m.name==='WangHeroSurface',side=m.userData.flipperDeform==='L'?-1:m.userData.flipperDeform==='R'?1:0;
   if(skin||side){m.geometry=m.geometry.clone();skins.push({mesh:m,rest:Float32Array.from(m.geometry.attributes.position.array as ArrayLike<number>),norm:Float32Array.from(m.geometry.attributes.normal.array as ArrayLike<number>),skin,side});}
  });root.userData.deformMeshes=skins;
 }
 applyPenguin(root,{...w,pose:{...w.pose,worry:0}});
 const body=root.getObjectByName('WangBody')!,head=root.getObjectByName('WangHead')!;body.rotation.x=w.bodyPitch??0;
 const squash=(w as Plush&{squash?:number}).squash??0;body.scale.set(1+squash,1-squash,1+squash*.35);
 for(const s of ['L','R'] as const){const value=w[s==='L'?'flipperPitchL':'flipperPitchR']??w.flipperPitch;if(value!==undefined)root.getObjectByName('WangWing'+s)!.rotation.x=value;}
 const e=override??w.expression??emotionAt(time),f=faceParams(e),blink=[5.7,14.9,18.2,28.7,43.5,58.4].reduce((v,a)=>Math.max(v,between(time,a,a+.16,.07)),0);
 for(const[i,s]of ['L','R'].entries()){
  const eye=root.getObjectByName('WangEye'+s)!;eye.position.copy(root.userData.coherentRest[i]);eye.rotation.set(0,0,0);eye.scale.set(1,1,1);
  const open=root.getObjectByName('WangEyeOpen'+s)!,smile=root.getObjectByName('WangEyeSmile'+s)!,brow=root.getObjectByName('WangBrow'+s)!;
  open.visible=f.open;open.scale.set(f.x,f.y*(1-.97*blink),1);smile.visible=!f.open;smile.scale.set(f.x,f.y,1);brow.visible=f.open;brow.scale.setScalar(1);brow.rotation.z=(i===0?1:-1)*f.brow;
 }
 const p=new THREE.Vector3(),n=new THREE.Vector3(),r=new THREE.Vector3(),rn=new THREE.Vector3();
 for(const d of root.userData.deformMeshes as Skin[]){
  const pos=d.mesh.geometry.attributes.position as THREE.BufferAttribute,nor=d.mesh.geometry.attributes.normal as THREE.BufferAttribute;
  for(let i=0;i<pos.count;i++){
   p.fromArray(d.rest,i*3);n.fromArray(d.norm,i*3);const x=p.x,y=p.y;
   const side=d.side||Math.sign(x),pivot=root.getObjectByName('WangWing'+(side<0?'L':'R'))!;
   const weight=(d.skin?smooth(.285*.94,.366*.94,Math.abs(x)):1)*(1-smooth(.48*.94,.615*.94,y));
   if(weight>0){r.copy(p).sub(pivot.position).applyQuaternion(pivot.quaternion).add(pivot.position);p.lerp(r,weight);rn.copy(n).applyQuaternion(pivot.quaternion);n.lerp(rn,weight).normalize();}
   if(d.skin){const hw=smooth(.43*.94,.63*.94,y);r.copy(p).sub(head.position).applyQuaternion(head.quaternion).add(head.position);p.lerp(r,hw);rn.copy(n).applyQuaternion(head.quaternion);n.lerp(rn,hw).normalize();}
   pos.setXYZ(i,p.x,p.y,p.z);nor.setXYZ(i,n.x,n.y,n.z);
  }pos.needsUpdate=true;nor.needsUpdate=true;d.mesh.geometry.computeBoundingSphere();
 }
 root.updateMatrixWorld(true);
}
