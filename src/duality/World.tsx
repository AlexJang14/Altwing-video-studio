import React,{useLayoutEffect,useMemo} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {useModel} from './Characters';
import {blocking} from './motion';
import {ramp,between} from '../characters/performance';
import {scanPower} from './wingRig';
import {TargetSpot} from '../emptyRoom/Stage';
import {SoftEnvironment} from '../episode2/Lighting';
import {Plate} from '../rescue/World';
export const scanZ=(t:number)=>t<28?4.5+12*ramp(t,22.7,26.5):blocking(t).w.p[2]+4*ramp((t-32.1)%3,0,1.3);
export const World:React.FC<{time:number}>=({time:t})=>{
 const loaded=useModel('last-light/station-environment.glb');
 const root=useMemo(()=>{if(!loaded)return null;const g=new Map<THREE.Material,THREE.BufferGeometry[]>();loaded.updateMatrixWorld(true);loaded.traverse(o=>{if(!(o as THREE.Mesh).isMesh)return;const m=o as THREE.Mesh;if(Array.isArray(m.material)||m.material.transparent)return;const geo=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();geo.applyMatrix4(m.matrixWorld);for(const a of Object.keys(geo.attributes))if(!['position','normal','uv'].includes(a))geo.deleteAttribute(a);if(!geo.attributes.uv)geo.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count*2),2));const list=g.get(m.material)??[];list.push(geo);g.set(m.material,list);m.visible=false;});for(const[m,list]of g){const geo=mergeGeometries(list,false);list.forEach(x=>x.dispose());if(geo){const material=m.clone() as THREE.MeshStandardMaterial;material.onBeforeCompile=(shader:any)=>{shader.uniforms.scanZ={value:0};shader.uniforms.scanPower={value:0};material.userData.uniforms=shader.uniforms;shader.vertexShader='varying vec3 scanWorld;\n'+shader.vertexShader;shader.vertexShader=shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nscanWorld=(modelMatrix*vec4(transformed,1.)).xyz;');shader.fragmentShader='varying vec3 scanWorld;uniform float scanZ;uniform float scanPower;\n'+shader.fragmentShader;shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\nfloat band=(1.-smoothstep(.03,.19,abs(scanWorld.z-scanZ)))*scanPower;totalEmissiveRadiance+=vec3(.08,.53,.68)*band;');};const n=new THREE.Mesh(geo,material);n.castShadow=n.receiveShadow=true;loaded.add(n);}}return loaded;},[loaded]);
 useLayoutEffect(()=>{root?.traverse(o=>{const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(m?.userData.uniforms){m.userData.uniforms.scanZ.value=scanZ(t);m.userData.uniforms.scanPower.value=scanPower(t);}});},[root,t]);
 const b=blocking(t),w=b.w.p,a=b.a.p,key=t<4||t>=56?w:a;
 const lit=t<28?1:t<39?.50+.14*Math.sin(t*13)**6:.48;
 return<><color attach="background" args={['#04090e']}/><fog attach="fog" args={['#0b131c',8,65]}/><SoftEnvironment/>
  <ambientLight color="#b8c9d9" intensity={.16}/><hemisphereLight args={['#9aafc3','#24262c',.32]}/>
  <TargetSpot p={[key[0]+1.6,2.7,key[2]+2]} look={[key[0]-.25,.55,key[2]]} color="#ffe1bb" intensity={t>=19&&t<26?23:16} shadow/>
  <TargetSpot p={[w[0]-1.65,2.4,w[2]-1.7]} look={[w[0],.65,w[2]]} color="#83c9ed" intensity={14} />
  <pointLight position={[2.0,1.9,29.25]} intensity={7} distance={6} color="#c1d7df"/>
  <pointLight position={[w[0]+.6,1.3,w[2]+1.4]} intensity={1.8} distance={4} color="#d3dce2"/>
  {root&&<primitive object={root}/>}
  {[1.4,5.0,11,18,24,32].map((z,i)=><group key={z}><mesh position={[0,2.74,z]}><boxGeometry args={[.85,.025,.16]}/><meshBasicMaterial color="#c9d6e3" transparent opacity={lit}/></mesh><TargetSpot p={[0,2.7,z]} look={[0,0,z]} color="#91bbda" intensity={9*lit}/></group>)}
  {[-1,1].map(side=>[2,10,18,26,33].map(z=><group key={side+'-'+z}><mesh position={[side*2.63,.44,z]}><boxGeometry args={[.035,.045,.55]}/><meshBasicMaterial color="#c69b58"/></mesh><pointLight position={[side*2.4,.65,z]} color="#c89b67" intensity={.65} distance={3}/></group>))}
  <Plate text="EMERGENCY EXIT →" position={[2.60,2.25,29.2]} rotation={[0,-Math.PI/2,0]} size={[1.55,.19]} color="#d8e6cf" bg="#192524"/>
  <Plate text="RESCUE ROUTE" position={[4.45,2.0,29.9]} rotation={[0,-Math.PI/2,0]} size={[1.2,.16]} color="#e6cf9b" bg="#18222b"/>
  {t<11&&<><group position={[0,.1,-9]}>{/* Existing authentic project rescue craft. */}<Ship/></group><Plate text="ONE PERSON MISSING" position={[0,2.35,-.5]} size={[1.7,.18]} color="#e6bb65" bg="#131e28"/></>}
 </>;
};
const Ship:React.FC=()=>{const r=useModel('empty-room/rescue-craft.glb');return r?<primitive object={r}/>:null;};
