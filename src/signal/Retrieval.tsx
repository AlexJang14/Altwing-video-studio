import React,{useLayoutEffect,useMemo,useRef} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {useModel} from '../lastLight/Characters';
import {Box,Orb,Ring} from '../geometry';
import {ramp,blendV,type V3} from '../characters/performance';
import {updateBackWings} from './Characters';
import {CHAMBER_Z,storyTime} from './motion';
const steel='#687882',dark='#16232c',amber='#edaa67';
/** Gripper placement is evaluated AFTER the actual character rig has updated. */
export function RetrievalMechanism({time,rig}:{time:number;rig:THREE.Group|null}){
 const rail=useRef<THREE.Group>(null),upper=useRef<THREE.Group>(null),lower=useRef<THREE.Group>(null),claw=useRef<THREE.Group>(null),elbow=useRef<THREE.Group>(null);
 const t=storyTime(time),closing=ramp(t,46.2,47.25),active=t>=42;
 useLayoutEffect(()=>{
  if(!rig||!rail.current||!upper.current||!lower.current||!claw.current||!elbow.current)return;
  rig.updateMatrixWorld(true);const kit=rig.getObjectByName('WangdooBackWingRoot')!,emitter=rig.getObjectByName('BackCoreEmitter')!;
  const q=kit.getWorldQuaternion(new THREE.Quaternion()),back=new THREE.Vector3(0,0,-1).applyQuaternion(q),core=emitter.getWorldPosition(new THREE.Vector3());
  const attachment=core.clone().addScaledVector(back,.105),rest=new THREE.Vector3(-.85,2.62,CHAMBER_Z-.04),reach=ramp(t,42.7,46.35);
  const tip=rest.clone().lerp(attachment,reach),base=new THREE.Vector3(-1.02,2.91,CHAMBER_Z-.30),joint=new THREE.Vector3(-1.75,2.00,CHAMBER_Z-.08).lerp(new THREE.Vector3(-1.48,1.53,CHAMBER_Z-.17),reach);
  rail.current.position.copy(base);elbow.current.position.copy(joint);
  const beam=(root:THREE.Group,a:THREE.Vector3,b:THREE.Vector3)=>{root.position.copy(a).lerp(b,.5);root.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());root.scale.set(1,a.distanceTo(b),1);};
  beam(upper.current,base,joint);beam(lower.current,joint,tip);claw.current.position.copy(tip);claw.current.quaternion.copy(q);
 },[rig,time,t]);
 if(!active)return null;
 return <group name="WingRetrievalAssembly">
  <Box p={[-1.02,3.0,CHAMBER_Z]} s={[.40,.16,2.7]} color={dark} metal={.7}/><Box p={[-1.02,2.89,CHAMBER_Z]} s={[.10,.055,2.5]} color={steel}/>
  <group ref={rail}><Orb s={[.13,.13,.13]} color={steel} metal={.75}/><Ring radius={.105} tube={.012} color={amber} glow={.35}/></group>
  <group ref={upper}><Box s={[.16,1,.115]} color={steel} metal={.75}/><Box p={[.055,0,.065]} s={[.035,.87,.02]} color={dark}/></group>
  <group ref={elbow}><Orb s={[.15,.15,.15]} color={dark} metal={.6}/><Ring radius={.105} tube={.012} color={amber} glow={.6}/></group>
  <group ref={lower}><Box s={[.105,1,.10]} color="#8c999b" metal={.8}/><Box p={[-.06,0,0]} s={[.045,.9,.05]} color={dark}/></group>
  <group ref={claw} name="RetrievalClaw">
   <Ring radius={.185} tube={.026} color={dark}/><Ring p={[0,0,-.025]} radius={.19} tube={.007} color={amber} glow={.65}/>
   {[0,1,2].map(i=>{const a=i*Math.PI*2/3+Math.PI/2,r=THREE.MathUtils.lerp(.28,.165,closing);return <group key={i} position={[Math.cos(a)*r,Math.sin(a)*r,0]} rotation={[0,0,a-Math.PI/2]}><Box p={[0,.018,.042]} s={[.060,.10,.13]} color={steel} metal={.65}/><Box p={[0,-.025,.105]} s={[.068,.037,.065]} color={dark}/><Box p={[0,.04,.10]} s={[.025,.024,.012]} color={amber} emissive="#b35c34" glow={.5}/></group>;})}
  </group>
  <pointLight position={[-1.25,1.22,CHAMBER_Z-.30]} color="#ed9b70" intensity={.7+.7*Math.sin(t*7)**2} distance={2.1}/>
 </group>;
}
/** Efficient instances of existing Wing geometry: environment props, never a body replacement. */
export function WingCollection(){
 const kit=useModel('signal/wangdoo-back-wings.glb');
 const group=useMemo(()=>{
  if(!kit)return null;updateBackWings(kit,{deploy:.70,power:.15,core:.08});kit.updateMatrixWorld(true);
  const materials=new Map<string,{material:THREE.Material;geometry:THREE.BufferGeometry[];broken:THREE.BufferGeometry[]}>();
  kit.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const mesh=o as THREE.Mesh,mat=mesh.material as THREE.MeshStandardMaterial,key=mat.name;
   const g=mesh.geometry.index?mesh.geometry.toNonIndexed():mesh.geometry.clone();for(const name of Object.keys(g.attributes))if(!['position','normal'].includes(name))g.deleteAttribute(name);g.applyMatrix4(mesh.matrixWorld);
   if(!materials.has(key)){const m=mat.clone();if(/cyan/i.test(key))m.emissiveIntensity=.25;if(/orange|amber/i.test(key))m.emissiveIntensity=.14;materials.set(key,{material:m,geometry:[],broken:[]});}materials.get(key)!.geometry.push(g);let node:THREE.Object3D|null=mesh,removed=false;while(node){if(node.name==='BackFeatherR3')removed=true;node=node.parent;}if(!removed)materials.get(key)!.broken.push(g);
  });
  const locations:{p:V3;yaw:number;scale:number;damaged:boolean}[]=[];
  for(let row=0;row<5;row++)for(let col=0;col<6;col++)locations.push({p:[-1.95+col*.78,3.45+row*.75,-12.49],yaw:Math.PI,scale:.43,damaged:(row*6+col)%7===0});
  for(const side of[-1,1])for(let row=0;row<4;row++)for(let col=0;col<3;col++)locations.push({p:[side*2.31,3.60+row*.88,-8.75-col*1.22],yaw:side*Math.PI/2,scale:.51,damaged:(row+col)%5===0});
  const g=new THREE.Group();g.name='FiftyFourCollectedWingModules';
  for(const{material,geometry,broken}of materials.values())for(const damaged of[false,true]){
   const slots=locations.filter(x=>x.damaged===damaged);const merged=mergeGeometries(damaged?broken:geometry,false);if(!merged)throw Error('Archive geometry merge failed');const instances=new THREE.InstancedMesh(merged,material,slots.length),m=new THREE.Matrix4();
   slots.forEach((slot,i)=>{const q=new THREE.Quaternion().setFromEuler(new THREE.Euler(0,slot.yaw,slot.damaged?.07:0)),scale=new THREE.Vector3(slot.scale,slot.scale*(slot.damaged?.83:1),slot.scale);m.compose(new THREE.Vector3(...slot.p),q,scale);instances.setMatrixAt(i,m);});instances.instanceMatrix.needsUpdate=true;instances.computeBoundingSphere();g.add(instances);
  }
  return g;
 },[kit]);
 return <><Box p={[0,7.25,-10.4]} s={[4.8,.15,4.9]} color="#172029"/>
 {[-1,1].map(side=><Box key={side} p={[side*2.45,5.11,-10.5]} s={[.12,4.0,4.5]} color="#202c34"/>)}<Box p={[0,5.14,-12.74]} s={[4.8,4.1,.1]} color="#26303a"/>
 {[3.32,4.20,5.08,5.96,6.84].map(y=><group key={y}><Box p={[0,y,-12.30]} s={[4.55,.055,.55]} color="#7a786d"/><Box p={[0,y+.04,-12.02]} s={[4.48,.022,.018]} color="#a88b5d" emissive="#a88b5d" glow={.25}/>{[-1,1].map(s=><Box key={s} p={[s*2.21,y,-10.6]} s={[.38,.055,3.9]} color="#636a69"/>)}</group>)}
 {group&&<primitive object={group}/>}<ambientLight intensity={.30} color="#b8c8d4"/><pointLight position={[0,5.5,-9.8]} color="#d5d9d1" intensity={14} distance={9}/><pointLight position={[-1.75,3.7,-11.7]} color="#68abc4" intensity={5} distance={6}/>
 </>;
}
