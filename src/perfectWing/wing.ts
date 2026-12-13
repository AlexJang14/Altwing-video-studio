import * as THREE from 'three';
import {ramp} from '../characters/performance';
export const BACK:[number,number,number]=[0,.55,-.245];
function mesh(g:THREE.BufferGeometry,m:THREE.Material,name:string,p:[number,number,number]=[0,0,0]){const o=new THREE.Mesh(g,m);o.name=name;o.position.set(...p);o.castShadow=true;return o;}
function correctMirror(g:THREE.BufferGeometry){if(g.index){const a=g.index;for(let i=0;i<a.count;i+=3){const b=a.getX(i+1);a.setX(i+1,a.getX(i+2));a.setX(i+2,b);}a.needsUpdate=true;}else for(const a of Object.values(g.attributes)){for(let i=0;i<a.count;i+=3)for(let k=0;k<a.itemSize;k++){const data=a.array as unknown as number[],j=(i+1)*a.itemSize+k,l=(i+2)*a.itemSize+k,v=data[j];data[j]=data[l];data[l]=v;}a.needsUpdate=true;}return g;}
function panel(){const s=new THREE.Shape();s.moveTo(0,-.09);s.bezierCurveTo(.12,-.15,.37,-.15,.47,-.055);s.bezierCurveTo(.53,.005,.51,.09,.43,.13);s.bezierCurveTo(.28,.175,.10,.14,0,.07);s.closePath();return new THREE.ExtrudeGeometry(s,{depth:.018,bevelEnabled:true,bevelSize:.014,bevelThickness:.008,bevelSegments:3,steps:1,curveSegments:16});}
export function createHeroWing(){
 const r=new THREE.Group();r.name='IndependentBackWingSystem';
 const navy=new THREE.MeshStandardMaterial({name:'HeroNavy',color:'#132d48',roughness:.47,metalness:.44}),edge=new THREE.MeshStandardMaterial({name:'HeroChampagne',color:'#b09a74',roughness:.45,metalness:.7}),cyan=new THREE.MeshStandardMaterial({name:'ScoutChannel',color:'#74dff1',emissive:'#45d9ff',emissiveIntensity:.18,roughness:.4,metalness:.3}),amber=new THREE.MeshStandardMaterial({name:'BoostCore',color:'#edb363',emissive:'#f69b47',emissiveIntensity:.12}),dark=new THREE.MeshStandardMaterial({color:'#0a121d',roughness:.8});
 const shell=new THREE.SphereGeometry(1,28,18);shell.scale(.17,.20,.085);r.add(mesh(shell,navy,'CompactCoreHousing',[0,0,-.045]));
 const base=mesh(new THREE.CylinderGeometry(.082,.095,.025,32),dark,'PropulsionRecess',[0,-.015,-.126]);base.rotation.x=Math.PI/2;r.add(base);
 r.add(mesh(new THREE.TorusGeometry(.066,.007,8,40),edge,'CoreProtectiveRim',[0,-.015,-.145]));r.add(mesh(new THREE.TorusGeometry(.043,.005,8,36),amber,'WarmPropulsionCore',[0,-.015,-.15]));
 r.add(mesh(new THREE.SphereGeometry(.022,14,10),amber,'PropulsionEmitter',[0,-.015,-.154]));
 for(const side of [-1,1]){const h=new THREE.Group();h.name='CompactHinge'+(side<0?'L':'R');h.position.set(side*.105,.025,-.055);r.add(h);h.add(mesh(new THREE.SphereGeometry(.036,14,10),edge,'ConcealedRotaryBearing'));
  for(let i=0;i<3;i++){const g=panel();g.scale(side*(1-i*.13),1-i*.10,1);if(side<0)correctMirror(g);g.translate(side*i*.015,-i*.058,-i*.022);h.add(mesh(g,navy,'RoundedAeroPanel'+side+'-'+i));const curve=new THREE.QuadraticBezierCurve3(new THREE.Vector3(side*(.025+i*.015),.02-i*.058,-.026-i*.022),new THREE.Vector3(side*.25,.12-i*.058,-.028-i*.022),new THREE.Vector3(side*(.45-i*.065),.045-i*.055,-.027-i*.022));h.add(mesh(new THREE.TubeGeometry(curve,22,.0032,5,false),cyan,'ThinCyanEnergyChannel'+side+'-'+i));}
  const emitter=new THREE.Group();emitter.name='ScoutEmitter'+(side<0?'L':'R');emitter.position.set(side*.46,.045,-.027);h.add(emitter);
  const vent=mesh(new THREE.CapsuleGeometry(.012,.062,4,8),dark,'RearCoolingVent'+side,[side*.065,-.135,-.109]);vent.rotation.z=.14*side;r.add(vent);
  const lock=mesh(new THREE.BoxGeometry(.025,.022,.025),edge,'EngagedDockLock'+side,[side*.06,.13,.012]);r.add(lock);
 }
 const mount=new THREE.Group();mount.name='WingMountOrigin';r.add(mount);return r;
}
export function updateHeroWing(r:THREE.Group,t:number,deploy:number,power:number,boost:number){
 for(const side of [-1,1]){const h=r.getObjectByName('CompactHinge'+(side<0?'L':'R'))!;h.rotation.z=side*THREE.MathUtils.lerp(-1.10,.08,deploy);}
 r.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;for(const m of(Array.isArray((o as THREE.Mesh).material)?(o as THREE.Mesh).material:[(o as THREE.Mesh).material])as THREE.MeshStandardMaterial[]){if(m.name==='ScoutChannel')m.emissiveIntensity=.10+power*.9;if(m.name==='BoostCore')m.emissiveIntensity=.12+boost*1.45;}});r.updateMatrixWorld(true);
}
export function createStandardWing(){const r=new THREE.Group();r.name='IdenticalGrayStandardWing';const m=new THREE.MeshStandardMaterial({name:'PlainStandardGray',color:'#a4aaab',roughness:.83,metalness:.12});const core=new THREE.SphereGeometry(1,16,10);core.scale(.13,.16,.065);r.add(mesh(core,m,'StandardCore'));
 for(const side of [-1,1]){const g=panel();g.scale(side*.77,.74,.70);if(side<0)correctMirror(g);r.add(mesh(g,m,'StandardRoundedPanel'+side,[side*.055,-.015,.018]));}return r;}
export function collectionGeometry(variant:number){const parts:THREE.BufferGeometry[]=[];const core=new THREE.SphereGeometry(.12,12,8);core.scale(1,1.1,.45);parts.push(core);
 if(variant===6){const g=new THREE.TorusGeometry(.26,.044,8,24);g.translate(0,.025,0);parts.push(g);}else for(const side of[-1,1]){for(let i=0;i<(variant%3===0?3:1);i++){let g:THREE.BufferGeometry;if(variant===4){g=new THREE.SphereGeometry(1,12,8);g.scale(.29,.27,.045);g.translate(side*.22,0,0);}else{g=panel();g.scale(side*[1,.85,1.22,.7,.9,1.12,.8,.65][variant],variant===2?.55:1,.7);if(side<0)correctMirror(g);g.rotateZ(side*(variant===3?.30:variant===5?-.23:0));g.translate(side*.03,-i*.09,-i*.022);}parts.push(g);}}
 return parts;
}

export function scannerOrigin(root:THREE.Group,targetX:number){const points=['L','R'].map(s=>root.getObjectByName('ScoutEmitter'+s)!.getWorldPosition(new THREE.Vector3()));points.sort((a,b)=>a.x-b.x);return points[targetX<root.position.x?0:1].toArray()as[number,number,number];}
