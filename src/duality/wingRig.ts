import * as THREE from 'three';
import {ramp,between} from '../characters/performance';
export type WingKind='scout'|'boost'|'shield';
export type WingControls={kind:WingKind|null;lid:number;carriage:number;unfold:number;energy:number;charges:number;flow:number};
export const SLOT:[number,number,number]=[0,.532,-.310];
export const scanBursts=[.35,22.7,25.0,32.1,43.0,48.8,51.7,65.1];
export function scanPower(t:number){return scanBursts.reduce((v,s)=>Math.max(v,between(t,s,s+1.35,.20)),0);}
export function controlsAt(t:number):WingControls{
 const opening=t<4,deploy=opening?1:ramp(t,20.8,24.0);
 const energy=t<4?.8:t<19?0:t<56?Math.max(.22,1-(t-23)*.020):Math.max(.08,.34-(t-56)*.025);
 return{kind:opening||t>=20.5?'scout':null,lid:deploy,carriage:deploy,unfold:deploy,energy,charges:t<23?2:t<49?1:0,flow:t};
}
/** All panels move around physical pins at fixed scale; carriers slide on rails. */
export function updateWingControls(root:THREE.Group,c:WingControls){
 for(const kind of ['scout','boost','shield'] as WingKind[]){
  const module=root.getObjectByName(kind+'Module');if(!module)continue;
  module.visible=c.kind===kind;
  for(const side of [-1,1]){
   const label=side<0?'L':'R';
   const carrier=root.getObjectByName(kind+'Carrier'+label)!;
   carrier.position.set(side*(.145+.030*c.carriage),.015,-.028-.020*c.carriage);
   const hinge=root.getObjectByName(kind+'Hinge'+label)!;
   hinge.rotation.set(.08*(1-c.unfold),side*.24*(1-c.unfold),side*(-1.24*(1-c.unfold)+.18*c.unfold));
   const latch=root.getObjectByName(kind+'Latch'+label)!;latch.position.y=.024+.013*c.lid;
   for(let j=0;j<(kind==='boost'?2:3);j++){
    const leaf=root.getObjectByName(kind+'Leaf'+label+j)!;
    leaf.rotation.z=side*(j-1)*.18*c.unfold;
   }
  }
  module.traverse(o=>{if((o as THREE.Mesh).isMesh){const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(m.name.includes('Inlay')||m.name.includes('Lens'))m.emissiveIntensity=.12+c.energy*(.9+.13*Math.sin(c.flow*8));}});
 }
 root.updateMatrixWorld(true);return c;
}
