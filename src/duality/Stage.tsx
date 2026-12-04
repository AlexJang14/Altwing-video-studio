import React,{useLayoutEffect,useRef,useState} from 'react';
import * as THREE from 'three';
import {useModel,Wangdoo,Astronaut} from './Characters';
import {blocking} from './motion';
import {World,scanZ} from './World';
import {creatureBlocking,applyPresence,offeringPoint} from './creatureMotion';
import {scanPower,controlsAt} from './wingRig';
import {ramp} from '../characters/performance';
const Creature:React.FC<{time:number}>=({time:t})=>{const root=useModel('last-light/original-shadow-creature.glb');useLayoutEffect(()=>{if(root)applyPresence(root,creatureBlocking(t),t);},[root,t]);return root?<primitive object={root}/>:null;};
const Scan:React.FC<{time:number;rig:THREE.Group|null}>=({time:t,rig})=>{
 const ref=useRef<THREE.Group>(null),power=scanPower(t),z=scanZ(t),w=blocking(t).w.p;
 useLayoutEffect(()=>{if(!rig||!ref.current)return;for(let i=0;i<2;i++){const emit=rig.getObjectByName('ScoutEmitter'+(i?'R':'L'));if(!emit)continue;const start=emit.getWorldPosition(new THREE.Vector3()),end=new THREE.Vector3(w[0]+(i?.75:-.75),.05,z),d=end.clone().sub(start),m=ref.current.children[i];m.position.copy(start).add(end).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());m.scale.set(.002,d.length(),.002);}},[rig,t,z,w[0]]);
 return<><group ref={ref} visible={power>.01}>{[0,1].map(i=><mesh key={i}><cylinderGeometry args={[1,1,1,7,1,true]}/><meshBasicMaterial color="#75dafa" transparent opacity={power*.45} depthWrite={false}/></mesh>)}</group>
 {power>.01&&<><mesh position={[0,1.30,z]}><planeGeometry args={[5.2,2.5]}/><meshBasicMaterial color="#45d9ff" transparent opacity={.035*power} side={THREE.DoubleSide} depthWrite={false}/></mesh><pointLight position={[w[0],.55,w[2]-.25]} color="#45d9ff" intensity={3*power} distance={2.5}/></>}
 {t>=24.3&&t<28&&[6,7.5,9,10.5,12].map((a,i)=><mesh key={a} rotation={[-Math.PI/2,0,0]} position={[-.55+.04*i,.013,a]}><coneGeometry args={[.10,.25,3]}/><meshBasicMaterial color="#45d9ff" transparent opacity={.6*ramp(t,24.3,25)}/></mesh>)}
 </>;
};
/** Physical, damaged circular module. Its three-slot mark matches the back core. */
export const OldWing:React.FC<{time:number}>=({time:t})=>{
 const p=offeringPoint(Math.min(t,63.4)),pulse=t<65.1?.04:.14+.60*Math.sin((t-65.1)*4)**6;
 // Slide beyond the fingers before the short gravity-driven drop. The hand
 // remains behind the module, rather than letting it fall through the palm.
 const position:[number,number,number]=[p[0],t<63.4?p[1]+.068:Math.max(.020,p[1]+.068-4.9*(t-63.4)**2),p[2]+.40*ramp(t,62.5,63.25)];
 const rotation:[number,number,number]=[.35*(1-ramp(t,62,63.5)),0,-.20*(1-ramp(t,62,63.5))];
 return<group position={position} rotation={rotation} scale={.87}>
  <mesh castShadow><cylinderGeometry args={[.145,.16,.044,64]}/><meshStandardMaterial color="#233244" metalness={.55} roughness={.52}/></mesh>
  <group rotation={[-Math.PI/2,0,0]} position={[0,.026,0]}>
   <mesh><torusGeometry args={[.113,.006,12,64]}/><meshStandardMaterial color="#8d6742" roughness={.6} metalness={.5}/></mesh>
   <mesh><circleGeometry args={[.086,48]}/><meshStandardMaterial color="#101d29" roughness={.46}/></mesh>
   <mesh position={[0,0,.002]}><torusGeometry args={[.040,.004,12,48]}/><meshStandardMaterial color="#73d6ed" emissive="#45d9ff" emissiveIntensity={pulse} roughness={.4}/></mesh>
   {[0,1,2].map(i=><mesh key={i} rotation={[0,0,i*Math.PI*2/3-Math.PI/2]} position={[Math.cos(i*Math.PI*2/3)*.060,Math.sin(i*Math.PI*2/3)*.060,.003]}><capsuleGeometry args={[.003,.020,6,12]}/><meshStandardMaterial color="#75daef" emissive="#45d9ff" emissiveIntensity={pulse}/></mesh>)}
   <mesh position={[.074,-.012,.005]} rotation={[0,0,.32]}><boxGeometry args={[.012,.13,.006]}/><meshStandardMaterial color="#070d12"/></mesh>
  </group>
  {[-1,1].map(side=><group key={side} position={[side*.140,0,0]} rotation={[0,side*.28,0]}><mesh castShadow scale={[.145,.018,.052]}><sphereGeometry args={[1,32,20]}/><meshStandardMaterial color="#1b2a3e" roughness={.6} metalness={.35}/></mesh></group>)}
 </group>;
};
export const Stage:React.FC<{time:number}>=({time:t})=>{const b=blocking(t),[rig,setRig]=useState<THREE.Group|null>(null);return<><World time={t}/>{b.showAstronaut&&<Astronaut actor={b.a}/>}<Wangdoo actor={b.w} time={t} controls={controlsAt(t)} onRig={setRig}/>{b.showMissing&&<Astronaut actor={b.missing} missing/>}{b.showCreature&&<Creature time={t}/>}<Scan time={t} rig={rig}/>{t>=60.3&&<OldWing time={t}/>}</>;};
