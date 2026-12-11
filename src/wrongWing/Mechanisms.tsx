import React,{useLayoutEffect,useRef} from 'react';
import * as THREE from 'three';
import {Box,Orb,Ring,Line3D} from '../geometry';
import {useModel} from '../lastLight/Characters';
import {ramp,blendV,type V3} from '../characters/performance';
import {blocking,storyTime,CHAMBER_Z,priorTime} from './motion';
import {replacementPose,bodyQuaternion} from './rigMath';
import {prepareMaterials} from './Characters';
const steel='#66747c',dark='#1a252e';
function placeBeam(root:THREE.Group,a:THREE.Vector3,b:THREE.Vector3){root.position.copy(a).lerp(b,.5);root.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());root.scale.set(1,a.distanceTo(b),1);}
export function ArticulatedArm({base,joint,tip,orientation,children,name='ArticulatedStationArm'}:{base:V3;joint:V3;tip:V3;orientation?:THREE.Quaternion;children?:React.ReactNode;name?:string}){
 const upper=useRef<THREE.Group>(null),lower=useRef<THREE.Group>(null);
 useLayoutEffect(()=>{if(!upper.current||!lower.current)return;placeBeam(upper.current,new THREE.Vector3(...base),new THREE.Vector3(...joint));placeBeam(lower.current,new THREE.Vector3(...joint),new THREE.Vector3(...tip));},[base,joint,tip]);
 return <group name={name}><Box p={base} s={[.31,.11,.44]} color={dark}/><Orb p={base} s={[.105,.105,.105]} color={steel} metal={.7}/>
 <group ref={upper}><Box s={[.115,1,.095]} color={dark} metal={.6}/><Box p={[.055,0,0]} s={[.025,.85,.035]} color={steel}/></group>
 <Orb p={joint} s={[.118,.118,.118]} color={steel} metal={.7}/><Ring p={joint} r={[0,Math.PI/2,0]} radius={.084} tube={.009} color="#384853" glow={0}/>
 <group ref={lower}><Box s={[.077,1,.075]} color="#8b989e" metal={.75}/><Box p={[-.048,0,0]} s={[.033,.78,.043]} color={dark}/></group>
 <group position={tip} quaternion={orientation}>{children}</group></group>;
}
export function ExtractionClaw({close=0}:{close?:number}){const r=THREE.MathUtils.lerp(.265,.168,close);return <group name="ConnectedExtractionClaw"><Line3D points={Array.from({length:25},(_,i)=>{const a=Math.PI*.15+i/24*Math.PI*1.70;return[.181*Math.cos(a),.181*Math.sin(a),0]as V3;})} radius={.013} color={steel} glow={0}/><Box p={[0,.205,0]} s={[.065,.070,.060]} color={dark}/>
 {[-1,1].map(side=><group key={side}><Box p={[side*(.175+r)/2,0,.003]} s={[Math.abs(r-.175)+.060,.026,.025]} color={steel}/><Box p={[side*r,0,.045]} s={[.045,.081,.13]} color={steel} metal={.65}/><Box p={[side*(r-.015),0,.112]} s={[.025,.065,.032]} color="#18212a" rough={.85}/><Orb p={[side*.178,0,-.008]} s={[.022,.022,.015]} color={dark}/></group>)}
 </group>;}
export function RetrievalMechanism({time,rig}:{time:number;rig:THREE.Group|null}){
 const claw=useRef<THREE.Group>(null),wrist=useRef<THREE.Group>(null),upper=useRef<THREE.Group>(null),lower=useRef<THREE.Group>(null),elbow=useRef<THREE.Group>(null),cable=useRef<THREE.Group>(null);
 const t=storyTime(time),reach=ramp(t,42.30,44.75),close=ramp(t,44.55,45.22);
 useLayoutEffect(()=>{if(!rig||!claw.current||!wrist.current||!upper.current||!lower.current||!elbow.current||!cable.current)return;
 rig.updateMatrixWorld(true);const kit=rig.getObjectByName('WangdooBackWingRoot')!,core=rig.getObjectByName('BackCoreEmitter')!.getWorldPosition(new THREE.Vector3()),q=kit.getWorldQuaternion(new THREE.Quaternion()),back=new THREE.Vector3(0,0,-1).applyQuaternion(q),up=new THREE.Vector3(0,1,0).applyQuaternion(q);
 const target=core.clone().addScaledVector(back,.080),rest=new THREE.Vector3(-.95,2.65,-9.49),center=rest.lerp(target,reach),tip=center.clone().addScaledVector(up,.22),base=new THREE.Vector3(-1.05,2.90,-9.73),joint=new THREE.Vector3(-1.80,2.25,-9.68).lerp(new THREE.Vector3(-1.65,1.72,-9.61),reach);
 placeBeam(upper.current,base,joint);placeBeam(lower.current,joint,tip);elbow.current.position.copy(joint);claw.current.position.copy(center);claw.current.quaternion.copy(q);wrist.current.position.copy(tip);placeBeam(cable.current,base.clone().add(new THREE.Vector3(.10,0,0)),tip.clone().add(new THREE.Vector3(.04,0,0)));
 },[rig,time,t,reach]);
 if(t<42)return null;
 return <group name="WingExtractionSystem"><Box p={[-1.05,3.0,-9.5]} s={[.40,.15,3.2]} color={dark}/><Box p={[-1.05,2.89,-9.5]} s={[.07,.035,3.0]} color={steel}/>
 <group ref={upper}><Box s={[.12,1,.095]} color={dark} metal={.65}/><Box p={[.055,0,0]} s={[.028,.86,.035]} color={steel}/></group>
 <group ref={elbow}><Orb s={[.13,.13,.13]} color={steel} metal={.72}/></group><group ref={lower}><Box s={[.080,1,.075]} color="#87959a" metal={.72}/><Box p={[-.045,0,0]} s={[.025,.8,.035]} color={dark}/></group><group ref={cable}><mesh><cylinderGeometry args={[.008,.008,1,10]}/><meshStandardMaterial color="#151d24" roughness={.91}/></mesh></group><group ref={wrist}><Orb s={[.055,.055,.055]} color={dark}/></group><group ref={claw}><ExtractionClaw close={close}/></group>
 </group>;
}
export function StandardWing({time,p,q,scale=1,onRig}:{time:number;p:V3;q:THREE.Quaternion;scale?:number;onRig?:(r:THREE.Group)=>void}){const root=useModel('wrong-wing/standard-wing.glb');useLayoutEffect(()=>{if(!root)return;prepareMaterials(root);root.position.set(...p);root.quaternion.copy(q);root.scale.setScalar(scale);root.getObjectByName('StandardDockingCarriage')!.position.z=.018*ramp(time,70.55,70.81);root.updateMatrixWorld(true);onRig?.(root);},[root,p,q,scale,time,onRig]);return root?<primitive object={root}/>:null;}
export function ReplacementMechanism({time}:{time:number}){const t=storyTime(time),b=blocking(time),m=replacementPose(b.w,t);if(t<46.6)return null;
 const base:V3=[-.95,2.93,-10.82],joint:V3=blendV([-1.35,2.47,-10.55],[-1.65,1.65,-10.00],ramp(t,47,70.5)),tip=m.carrier;
 return <group name="ForcedReplacementArm"><ArticulatedArm base={base} joint={joint} tip={tip} orientation={m.q} name="ReplacementCarrierLink"><Box p={[0,-.15,.015]} s={[.16,.30,.055]} color={dark}/><Box p={[0,-.20,.055]} s={[.15,.045,.16]} color={steel}/></ArticulatedArm>
 <StandardWing time={t} p={m.p} q={m.q}/>
 <group position={m.p} quaternion={m.q}><Line3D points={[[0,.20,-.12],[-.20,.20,-.12],[-.20,.30,-.06]]} radius={.011} color={steel} glow={0}/><Orb p={[-.20,.30,-.06]} s={[.022,.016,.016]} color={dark}/></group>
 </group>;
}
export function FollowingArm({time,rig}:{time:number;rig:THREE.Group|null}){const t=time,b=blocking(t),core=rig?.getObjectByName('BackCoreEmitter')?.getWorldPosition(new THREE.Vector3()),reach=ramp(t,26.15,27.48)*(1-ramp(t,27.65,28.45));if(!core||t<26||t>=28.55)return null;const target=core.clone().addScaledVector(new THREE.Vector3(0,0,-1).applyQuaternion(bodyQuaternion(b.w)),.12).add(new THREE.Vector3(0,.24,0)),tip=new THREE.Vector3(-.82,2.85,-2.45).lerp(target,reach).toArray()as V3;return <ArticulatedArm base={[-.82,3.02,-2.65]} joint={blendV([-1.00,2.75,-2.7],[-1.12,1.78,-2.35],reach)} tip={tip} orientation={bodyQuaternion(b.w)} name="QuietFollowingArm"><group position={[0,-.22,0]}><ExtractionClaw close={.15}/></group></ArticulatedArm>;}
