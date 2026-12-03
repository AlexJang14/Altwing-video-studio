import *as THREE from'three';import{ramp}from'../characters/performance';
export type WingKind='scout'|'boost'|'shield';
export type WingControls={kind:WingKind|null;lid:number;carriage:number;unfold:number;energy:number;charges:number;flow:number};
export const SLOT:[number,number,number]=[0,.335,-.310];
export const SCOUT_START=17.7,SCOUT_SPENT=26.8;
export function realWingControls(t:number):WingControls{const showing=t>=17.0&&t<29.4,fold=1-ramp(t,26.15,27.25),u=ramp(t,18.65,20.0)*fold;return{kind:showing?'scout':null,lid:ramp(t,17.7,18.15)*(1-ramp(t,28.0,28.5)),carriage:ramp(t,18.12,18.65)*(1-ramp(t,27.25,27.95)),unfold:u,energy:ramp(t,19.7,20.3)*(1-ramp(t,25.7,26.5)),charges:t<SCOUT_SPENT?2:1,flow:t};}
export function simulationControls(kind:'boost'|'shield',s:number):WingControls{return{kind,lid:ramp(s,0,.20),carriage:ramp(s,.15,.48),unfold:ramp(s,.38,.90),energy:ramp(s,.82,1.06),charges:s<.88?1:0,flow:s};}
const find=(r:THREE.Object3D,n:string)=>r.getObjectByName(n);
export function updateWingControls(root:THREE.Group,c:WingControls){const lid=find(root,'SlotLidPivot');if(lid)lid.rotation.x=-1.35*c.lid;const carriage=find(root,'ModuleCarriage');if(carriage)carriage.position.z=-.14*c.carriage;
 for(const side of[-1,1]){const rod=find(root,'CarriageExtension'+side);if(rod){const length=.03+.14*c.carriage;rod.position.z=.025-length*.5;rod.scale.z=length;}}
 for(const kind of['scout','boost','shield']as WingKind[]){const module=find(root,kind+'Module');if(!module)continue;module.visible=kind===c.kind;for(const side of[-1,1]){const label=side<0?'L':'R',hinge=find(module,kind+'Hinge'+label);if(hinge){hinge.rotation.y=side*(1-c.unfold)*1.48;hinge.rotation.z=side*(1-c.unfold)*.42;}
  if(kind==='scout')for(let i=0;i<4;i++){const feather=find(module,'ScoutFeather'+label+i);if(feather){const u=ramp(c.unfold,i*.09,.64+i*.09);feather.rotation.z=side*(-.82*(1-u)+i*.22);feather.scale.x=.15+.85*u;}const pulse=find(module,'ScoutFlow'+label+i);if(pulse){pulse.position.x=side*(.04+.21*((c.flow*1.8+i*.17)%1));pulse.visible=c.energy>.03;}}
  if(kind==='boost'){const blade=find(module,'BoostBlade'+label),pod=find(module,'BoostPod'+label);if(blade)blade.scale.x=.22+.78*c.unfold;if(pod){pod.position.x=side*(.055+.215*c.unfold);pod.position.y=(side<0?-.042:.042)*(1-c.unfold)-.088*c.unfold;pod.rotation.x=-Math.atan(.55)*c.unfold;}}
  if(kind==='shield')for(let i=0;i<3;i++){const petal=find(module,'ShieldPetal'+label+i);if(petal){const u=ramp(c.unfold,i*.10,.76+i*.10);petal.rotation.z=side*(-.50*(1-u)+(-.20+i*.37)*u);petal.rotation.y=side*(-.18*u);petal.scale.x=.12+.88*u;}}
 }
 module.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;for(const m of(Array.isArray((o as THREE.Mesh).material)?(o as THREE.Mesh).material:[(o as THREE.Mesh).material])as THREE.MeshStandardMaterial[]){if(/Light|Line|Lens/.test(m.name))m.emissiveIntensity=.08+c.energy*(.85+.20*Math.sin(c.flow*15));}});
 }
 for(let i=0;i<2;i++){const led=find(root,'ChargeLED'+i)as THREE.Mesh|undefined;if(led){const m=led.material as THREE.MeshStandardMaterial;m.color.set(i<c.charges?'#e6bb65':'#30383d');m.emissive.set(i<c.charges?'#a57932':'#000');m.emissiveIntensity=i<c.charges?.65:0;}}
 root.updateMatrixWorld(true);return c;
}
export const chargeState=(t:number)=>({charges:t<SCOUT_SPENT?2:1,spent:t<SCOUT_SPENT?0:1});
export function canChooseEmergency(t:number,_kind:'boost'|'shield',chosen=false){return t>=49&&chargeState(t).charges===1&&!chosen;}
