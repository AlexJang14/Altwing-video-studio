import React,{useMemo,useLayoutEffect,useState,useRef} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {useModel} from '../lastLight/Characters';
import {Box,Orb,Ring,Line3D} from '../geometry';
import {Plate} from '../rescue/World';
import {ramp,type V3} from '../characters/performance';
import {prepareMaterials,updateBackWings} from './Characters';
import {ArticulatedArm,ExtractionClaw,StandardWing} from './Mechanisms';
export const COLLECTION_COUNT=420;
export function WingArchive(){
 const group=useMemo(()=>{
  const g=new THREE.Group();g.name='FourHundredTwentyCollectedWingModules';
  const materials=[new THREE.MeshStandardMaterial({color:'#a9b3b6',roughness:.56,metalness:.48}),new THREE.MeshStandardMaterial({color:'#c2c3bd',roughness:.6,metalness:.65}),new THREE.MeshStandardMaterial({color:'#46a6be',emissive:'#3bafcb',emissiveIntensity:.44,roughness:.4})];
  const slots:{p:V3;yaw:number;variant:number;damage:boolean;active:boolean}[]=[];
  for(let row=0;row<12;row++)for(let col=0;col<11;col++)slots.push({p:[-7+col*1.40,4.1+row*1.12,-24.0],yaw:Math.PI,variant:(row+col)%4,damage:(row*11+col)%9===0,active:(row+col*2)%7===0});
  for(const side of[-1,1])for(let row=0;row<12;row++)for(let col=0;col<12;col++)slots.push({p:[side*7.90,4.1+row*1.12,-8.35-col*1.36],yaw:side*Math.PI/2,variant:(row+col+2)%4,damage:(row*12+col)%11===0,active:(row+col*3)%8===0});
  for(let variant=0;variant<4;variant++)for(const damage of[false,true])for(const active of[false,true]){
   const matching=slots.filter(s=>s.variant===variant&&s.damage===damage&&s.active===active);if(!matching.length)continue;
   const bodies:THREE.BufferGeometry[]=[],lights:THREE.BufferGeometry[]=[];
   const shell=new THREE.SphereGeometry(.18,12,8);shell.scale(1,1.15,.42);bodies.push(shell);
   const core=new THREE.TorusGeometry(.067,.012,6,16);core.translate(0,0,-.083);lights.push(core);
   for(const side of[-1,1])for(let i=0;i<(damage&&side===1?2:3);i++){
    const sh=new THREE.Shape();const len=[.54,.45,.64,.41][variant]-.065*i,chord=[.16,.21,.105,.25][variant];
    sh.moveTo(.10,-.01-i*.07);sh.bezierCurveTo(.22,.25-i*.06,len*.87,.22-i*.08,len,.04-i*.07);sh.bezierCurveTo(len+.08,-.07-i*.08,len*.55,-chord-i*.07,.13,-.10-i*.07);sh.closePath();
    const geo=new THREE.ExtrudeGeometry(sh,{depth:.027,bevelEnabled:true,bevelSize:.016,bevelThickness:.009,bevelSegments:2,steps:1,curveSegments:8});geo.scale(side,1,1);geo.translate(0,0,-.038-i*.019);bodies.push(geo);
    if(active){const line=new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(side*.15,.01-i*.07,-.063-i*.019),new THREE.Vector3(side*len*.62,.18-i*.08,-.063-i*.019),new THREE.Vector3(side*len,.03-i*.07,-.063-i*.019)),12,.003,4,false);lights.push(line);}
   }
   for(const [geometry,material]of[[mergeGeometries(bodies.map(g=>g.index?g.toNonIndexed():g),false),materials[variant%2]],[mergeGeometries(lights.map(g=>g.index?g.toNonIndexed():g),false),active?materials[2]:materials[1]]]as const){
    if(!geometry)throw Error('Archive LOD merge failed');const inst=new THREE.InstancedMesh(geometry,material,matching.length),m=new THREE.Matrix4();matching.forEach((s,i)=>{m.compose(new THREE.Vector3(...s.p),new THREE.Quaternion().setFromEuler(new THREE.Euler(0,s.yaw,s.damage?.08:0)),new THREE.Vector3(.68+.08*(i%4),.67+.07*(i%4),.75));inst.setMatrixAt(i,m);inst.setColorAt(i,new THREE.Color(['#9b775b','#6a8e9c','#82986d','#8b7b9d','#a89b6e','#678d87','#a0a8ac','#997b83'][(i+s.variant*3)%8]));});inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();g.add(inst);
   }
  }
  g.userData.moduleCount=slots.length;return g;
 },[]);
 return <><Box p={[0,18.2,-16.3]} s={[16,.15,16.6]} color="#16212a"/>
 {[-1,1].map(side=><Box key={side} p={[side*8.15,10.2,-16.3]} s={[.18,15.8,16.6]} color="#182731"/>)}<Box p={[0,10.2,-24.3]} s={[16.2,15.8,.16]} color="#26323a"/>
 {Array.from({length:12},(_,i)=>3.65+i*1.12).map(y=><group key={y}><Box p={[0,y,-23.8]} s={[15.9,.055,.65]} color="#61696a"/>{[-1,1].map(s=><group key={s}><Box p={[s*7.78,y,-16]} s={[.6,.055,16.6]} color="#536066"/><Box p={[s*7.45,y+.05,-16]} s={[.018,.018,16.4]} color="#9ba7aa" emissive="#9ba7aa" glow={.15}/></group>)}</group>)}
 <primitive object={group}/><Box p={[0,3.58,-18.45]} s={[16,.15,11.6]} color="#28343c"/>{[-1,1].map(s=><Box key={s} p={[s*5.05,3.58,-9.5]} s={[6.1,.15,6.2]} color="#28343c"/>)}
 <Line3D points={[[-1.05,2.90,-9.73],[-1.05,5.25,-10.1],[-2.7,5.25,-12.8],[-3.4,5.25,-16]]} radius={.029} color="#6b7d87" glow={0}/>
 <ambientLight intensity={.29} color="#bdced8"/><pointLight position={[0,10,-16]} color="#e0e9ed" intensity={120} distance={23}/><pointLight position={[-4,13,-20]} color="#91bdd1" intensity={85} distance={23}/><pointLight position={[4,6,-10]} color="#c7d2d6" intensity={70} distance={17}/>
 </>;
}
function ProcessedUniqueWing({time,onRig}:{time:number;onRig:(r:THREE.Group)=>void}){const root=useModel('polish/wangdoo-curved-back-wings.glb');useLayoutEffect(()=>{if(!root)return;prepareMaterials(root);if(!root.userData.stationStockFinish){root.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(/navy/i.test(m.name))m.color.set('#927453');if(/cyan/i.test(m.name)){m.color.set('#79aa97');m.emissive.set('#4a9a86');}});root.userData.stationStockFinish=true;root.name='PreviouslyCollectedBronzeWingNotWangdoo';}const feed=ramp(time,61.75,62.65),strip=ramp(time,62.8,63.45),press=ramp(time,63.45,63.85);root.position.set(-3.4+3.4*feed,5.05-.35*press,-16);root.rotation.set(0,Math.PI,0);root.scale.setScalar(.8);updateBackWings(root,{deploy:.72,power:.55*(1-strip),core:.45*(1-strip)});for(const side of[-1,1]){const node=root.getObjectByName('BackShoulder'+(side<0?'L':'R'))!;node.position.x+=side*.70*strip;node.position.y+=.35*press;}root.updateMatrixWorld(true);onRig(root);},[root,time,onRig]);return root?<primitive object={root}/>:null;}
function StrippingTools({time,rig}:{time:number;rig:THREE.Group|null}){if(!rig)return null;const reach=ramp(time,62.55,62.90);rig.updateMatrixWorld(true);return <>{[-1,1].map(side=>{const label=side<0?'L':'R',point=rig.getObjectByName('BackShoulder'+label)!.getWorldPosition(new THREE.Vector3()),target=point.clone().add(new THREE.Vector3(0,.10,.045)),rest=new THREE.Vector3(side*1.40,5.5,-15.85),tip=rest.lerp(target,reach).toArray()as V3;return <ArticulatedArm key={side} name={'PanelStrippingTool'+label} base={[-side*1.55,6.0,-16.35]} joint={[-side*1.30,5.70,-15.85]} tip={tip} orientation={new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),Math.PI)}><group position={[0,-.10,0]} scale={.45}><ExtractionClaw close={ramp(time,62.65,62.95)}/></group></ArticulatedArm>;})}</>;}
function FinishedConveyor({time}:{time:number}){const model=useModel('wrong-wing/standard-wing.glb'),group=useMemo(()=>{if(!model)return null;model.updateMatrixWorld(true);const byMaterial=new Map<THREE.Material,THREE.BufferGeometry[]>();model.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=o as THREE.Mesh;if(Array.isArray(m.material))return;const geometry=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();for(const n of Object.keys(geometry.attributes))if(!['position','normal'].includes(n))geometry.deleteAttribute(n);geometry.applyMatrix4(m.matrixWorld);if(!byMaterial.has(m.material))byMaterial.set(m.material,[]);byMaterial.get(m.material)!.push(geometry);});const root=new THREE.Group();root.name='StandardizedFinishedWingConveyors';for(const[material,geometries]of byMaterial){const geometry=mergeGeometries(geometries,false)!;const mesh=new THREE.InstancedMesh(geometry,material.clone(),35);mesh.userData.finishedModules=true;root.add(mesh);}return root;},[model]);
 useLayoutEffect(()=>{if(!group)return;const phase=(time-65)*.30;for(const mesh of group.children as THREE.InstancedMesh[]){const m=new THREE.Matrix4();let index=0;for(let lane=0;lane<3;lane++)for(let i=0;i<12;i++){if(lane===0&&i===5)continue;const z=-20.75+(((i+phase)%12+12)%12)*.95;m.compose(new THREE.Vector3(2.5+lane*1.25,4.62,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(-.14,Math.PI,0)),new THREE.Vector3(.68,.68,.68));mesh.setMatrixAt(index++,m);}mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();}},[group,time]);
 return <>{[0,1,2].map(lane=><group key={lane}><Box p={[2.5+lane*1.25,4.35,-15.2]} s={[1.05,.18,11.8]} color="#1d272e"/>{[-1,1].map(s=><Box key={s} p={[2.5+lane*1.25+s*.48,4.48,-15.2]} s={[.025,.10,11.8]} color="#86959b"/>)}{Array.from({length:18},(_,i)=><mesh key={i} position={[2.5+lane*1.25,4.45,-20.4+i*.65]} rotation={[0,0,Math.PI/2]}><cylinderGeometry args={[.037,.037,.92,8]}/><meshStandardMaterial color="#5b686d" metalness={.65} roughness={.6}/></mesh>)}</group>)}{group&&<primitive object={group}/>}</>;
}
export function FactorySystem({time}:{time:number}){const[rig,setRig]=useState<THREE.Group|null>(null),capture=React.useCallback((r:THREE.Group)=>setRig(old=>old===r?old:r),[]),press=ramp(time,63.45,63.85)*(1-ramp(time,64.1,64.5)),newWing=ramp(time,63.95,65.0);return <group name="StandardizationAssemblySystem">
 <Box p={[0,4.2,-16]} s={[3.3,1.12,2.0]} color="#26343d"/><Box p={[0,6.9,-16]} s={[3.3,.25,2.0]} color="#6a7b84"/>{[-1,1].map(s=><Box key={s} p={[s*1.56,5.63,-16]} s={[.16,2.7,1.8]} color="#3f515e"/>)}
 <Box p={[0,6.30-.96*press,-16]} s={[2.78,.38,1.64]} color="#77878d"/><Box p={[0,6.51-.96*press,-16]} s={[.18,.82,.16]} color="#25343d" metal={.75}/>
 <Box p={[-2.78,4.69,-16]} s={[3.0,.15,1.0]} color="#27333b"/>{Array.from({length:12},(_,i)=><mesh key={i} position={[-4.25+i*.26,4.79,-16]} rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[.037,.037,.92,8]}/><meshStandardMaterial color="#65747a" roughness={.6} metalness={.6}/></mesh>)}
 <ProcessedUniqueWing time={time} onRig={capture}/><StrippingTools time={time} rig={rig}/>
 {[-1,1].map(s=><group key={s}><Box p={[s*1.38,4.83,-16]} s={[.46,.70,1.4]} color="#18232b"/><Box p={[s*1.38,5.20,-16]} s={[.50,.08,1.46]} color="#52656e"/></group>)}
 {time>=63.95&&<><Box p={[1.9,4.47,-16]} s={[3.9,.13,.85]} color="#34424b"/><StandardWing time={0} p={[.15+2.35*newWing,4.64,-16+Math.max(0,time-65)*.285]} q={new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),Math.PI)} scale={.68}/></>}
 <FinishedConveyor time={time}/><Plate text="STANDARD WING" position={[3.8,6.12,-16.25]} size={[3.6,.42]} color="#edf3f5" bg="#1b252d"/>
 <pointLight position={[0,6.6,-14.5]} color="#e8f0f3" intensity={42} distance={8}/><pointLight position={[4.1,5.9,-13.4]} color="#d4e0e6" intensity={35} distance={10}/>
 </group>;}
