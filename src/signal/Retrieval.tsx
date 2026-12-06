import React,{useLayoutEffect,useMemo,useRef} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {useModel} from '../lastLight/Characters';
import {Box,Orb,Ring,Line3D} from '../geometry';
import {ramp,blendV,type V3} from '../characters/performance';
import {updateBackWings} from './Characters';
import {CHAMBER_Z,storyTime} from './motion';
const steel='#687882',dark='#16232c',amber='#edaa67';
/** Gripper placement is evaluated AFTER the actual character rig has updated. */
export function RetrievalMechanism({time,rig}:{time:number;rig:THREE.Group|null}){
 const rail=useRef<THREE.Group>(null),upper=useRef<THREE.Group>(null),lower=useRef<THREE.Group>(null),claw=useRef<THREE.Group>(null),elbow=useRef<THREE.Group>(null);
 const t=storyTime(time),closing=ramp(t,45.8,46.85),active=t>=42;
 useLayoutEffect(()=>{
  if(!rig||!rail.current||!upper.current||!lower.current||!claw.current||!elbow.current)return;
  rig.updateMatrixWorld(true);const kit=rig.getObjectByName('WangdooBackWingRoot')!,emitter=rig.getObjectByName('BackCoreEmitter')!;
  const q=kit.getWorldQuaternion(new THREE.Quaternion()),back=new THREE.Vector3(0,0,-1).applyQuaternion(q),core=emitter.getWorldPosition(new THREE.Vector3());
  const attachment=core.clone().addScaledVector(back,.105),rest=new THREE.Vector3(-.85,2.62,CHAMBER_Z-.04),reach=ramp(t,42.45,45.9);
  const tip=rest.clone().lerp(attachment,reach),base=new THREE.Vector3(-1.02,2.91,CHAMBER_Z-.30),joint=new THREE.Vector3(-1.75,2.00,CHAMBER_Z-.08).lerp(new THREE.Vector3(-1.48,1.53,CHAMBER_Z-.17),reach);
  rail.current.position.copy(base);elbow.current.position.copy(joint);
  const beam=(root:THREE.Group,a:THREE.Vector3,b:THREE.Vector3)=>{root.position.copy(a).lerp(b,.5);root.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());root.scale.set(1,a.distanceTo(b),1);};
  beam(upper.current,base,joint);beam(lower.current,joint,tip);claw.current.position.copy(tip);claw.current.quaternion.copy(q);
 },[rig,time,t]);
 if(!active)return null;
 return <group name="WingRetrievalAssembly">
  <Box p={[-1.02,3.0,CHAMBER_Z]} s={[.40,.16,2.7]} color={dark} metal={.7}/><Box p={[-1.02,2.89,CHAMBER_Z]} s={[.10,.055,2.5]} color={steel}/>
  <group ref={rail}><Orb s={[.13,.13,.13]} color={steel} metal={.75}/><Ring radius={.105} tube={.012} color={amber} glow={.35}/></group>
  <group ref={upper}><Box s={[.12,1,.10]} color={steel} metal={.75}/><Box p={[.055,0,.065]} s={[.035,.87,.02]} color={dark}/></group>
  <group ref={elbow}><Orb s={[.15,.15,.15]} color={dark} metal={.6}/><Ring radius={.105} tube={.012} color={amber} glow={.6}/></group>
  <group ref={lower}><Box s={[.084,1,.085]} color="#8c999b" metal={.8}/><Box p={[-.06,0,0]} s={[.045,.9,.05]} color={dark}/></group>
  <group ref={claw} name="RetrievalClaw">
   <Ring radius={.179} tube={.017} color={dark}/><Ring p={[0,0,-.025]} radius={.183} tube={.005} color={amber} glow={.65}/>
   {[0,1,2].map(i=>{const a=i*Math.PI*2/3+Math.PI/2,r=THREE.MathUtils.lerp(.28,.165,closing);return <group key={i} position={[Math.cos(a)*r,Math.sin(a)*r,0]} rotation={[0,0,a-Math.PI/2]}><Box name="ConnectedRadialClawSlide" p={[0,(.17-r)/2,-.003]} s={[.027,Math.abs(r-.17)+.065,.025]} color={steel} metal={.75}/><Box p={[0,.018,.042]} s={[.060,.10,.13]} color={steel} metal={.65}/><Box p={[0,-.025,.105]} s={[.068,.037,.065]} color={dark}/><Box p={[0,.04,.10]} s={[.025,.024,.012]} color={amber} emissive="#b35c34" glow={.5}/></group>;})}
  </group>
  <pointLight position={[-1.25,1.22,CHAMBER_Z-.30]} color="#ed9b70" intensity={.7+.7*Math.sin(t*7)**2} distance={2.1}/>
 </group>;
}
/** Lightweight original archive props: 420 modules with four distinct silhouettes.
 * The hero remains the fully articulated model; the vault uses instanced LOD geometry.
 */
export const COLLECTION_COUNT=420;
export function WingCollection({time=59}:{time?:number}){
 const group=useMemo(()=>{
  const g=new THREE.Group();g.name='FourHundredTwentyCollectedWingModules';
  const materials=[new THREE.MeshStandardMaterial({color:'#364652',roughness:.56,metalness:.48}),new THREE.MeshStandardMaterial({color:'#8b9aa0',roughness:.6,metalness:.65}),new THREE.MeshStandardMaterial({color:'#46a6be',emissive:'#3bafcb',emissiveIntensity:.44,roughness:.4})];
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
    if(!geometry)throw Error('Archive LOD merge failed');const inst=new THREE.InstancedMesh(geometry,material,matching.length),m=new THREE.Matrix4();matching.forEach((s,i)=>{m.compose(new THREE.Vector3(...s.p),new THREE.Quaternion().setFromEuler(new THREE.Euler(0,s.yaw,s.damage?.08:0)),new THREE.Vector3(.84,.84,.84));inst.setMatrixAt(i,m);});inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();g.add(inst);
   }
  }
  g.userData.moduleCount=slots.length;return g;
 },[]);
 const wake=ramp(time,59.25,59.85),outline='#c0a66c';
 return <><Box p={[0,18.2,-16.3]} s={[16,.15,16.6]} color="#16212a"/>
 {[-1,1].map(side=><Box key={side} p={[side*8.15,10.2,-16.3]} s={[.18,15.8,16.6]} color="#182731"/>)}<Box p={[0,10.2,-24.3]} s={[16.2,15.8,.16]} color="#26323a"/>
 {Array.from({length:12},(_,i)=>3.65+i*1.12).map(y=><group key={y}><Box p={[0,y,-23.8]} s={[15.9,.055,.65]} color="#61696a"/>{[-1,1].map(s=><group key={s}><Box p={[s*7.78,y,-16]} s={[.6,.055,16.6]} color="#536066"/><Box p={[s*7.45,y+.05,-16]} s={[.018,.018,16.4]} color="#aa9672" emissive="#aa9672" glow={.22}/></group>)}</group>)}
 <primitive object={group}/>
 {/* A lit, visibly empty destination has the exact two-sided swept shape of this Wing. */}
 <group name="ActivatedEmptyMatchingCradle" position={[-.60,4.85,-11.77]} rotation={[0,Math.PI,0]}>
  <Box s={[1.85,1.17,.09]} color="#131d25"/><Box p={[0,-.63,0]} s={[1.95,.08,.44]} color="#68777a"/>
  <Ring p={[0,0,-.064]} radius={.087} tube={.006} color={outline} glow={wake*.9}/>
  {[-1,1].map(side=><group key={side}><Line3D points={[[side*.12,.06,-.07],[side*.26,.20,-.07],[side*.46,.26,-.07],[side*.70,.13,-.07],[side*.76,.01,-.07],[side*.48,-.16,-.07],[side*.24,-.13,-.07]]} radius={.009} color={wake>.05?'#45d9ff':'#657077'} glow={wake*.95}/><Orb p={[side*.13,.065,-.075]} s={[.032,.032,.012]} color={outline}/></group>)}
  <Box p={[0,-.45,-.07]} s={[.32,.025,.012]} color={wake>.1?'#ffc47b':'#39434b'} emissive="#ffa65e" glow={wake*1.6}/>
 </group>
 <ambientLight intensity={.38} color="#b8c8d4"/><pointLight position={[0,9,-16]} color="#d5d9d1" intensity={140} distance={22}/><pointLight position={[-4,13,-20]} color="#68abc4" intensity={90} distance={22}/><pointLight position={[4,6,-10]} color="#f4d0a3" intensity={55} distance={17}/>
 </>;
}
