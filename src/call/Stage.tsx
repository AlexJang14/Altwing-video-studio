import React,{useMemo} from 'react';import * as THREE from 'three';
import {Box,Orb,Ring,Line3D} from '../geometry';import {Plate} from '../rescue/World';import {StaticBatch} from '../rescue/StaticBatch';
import {TargetSpot} from '../emptyRoom/Stage';import {RoomSet} from '../emptyRoom/Environment';import {SoftEnvironment} from '../episode2/Lighting';
import {ramp,between,type V3} from '../characters/performance';import {Wangdoo,Astronaut} from './Characters';import {blocking} from './motion';import {CallSpace} from './Space';
const metal='#29343e',edge='#65747b',warm='#f2d6ad',cyan='#75cfe5';
const floorTexture=()=>{if(typeof document==='undefined')return null;const c=document.createElement('canvas');c.width=c.height=256;const ctx=c.getContext('2d')!;ctx.fillStyle='#404950';ctx.fillRect(0,0,256,256);let seed=28;for(let i=0;i<11000;i++){seed=seed*16807%2147483647;ctx.fillStyle=`rgba(185,192,195,${(seed%40)/400})`;ctx.fillRect(seed%256,Math.floor(seed/257)%256,1+(i%5),1);}ctx.fillStyle='#1c2429';ctx.fillRect(0,0,256,3);ctx.fillRect(0,0,3,256);for(let i=0;i<4;i++){ctx.fillRect(i*64,17,1,220);}const m=new THREE.CanvasTexture(c);m.colorSpace=THREE.SRGBColorSpace;m.wrapS=m.wrapT=THREE.RepeatWrapping;m.repeat.set(5,9);return m;};
const Floor:React.FC<{ship?:boolean;lab?:boolean}>=({ship,lab})=>{const map=useMemo(floorTexture,[]);return<mesh receiveShadow rotation={[-Math.PI/2,0,0]} position={[0,-.003,ship?.2:lab?0:-3]}><planeGeometry args={[5,ship?7:lab?7:13]}/><meshStandardMaterial map={map} color={ship?'#9a8b77':'#78848f'} roughness={.66} metalness={.30}/></mesh>;};
const Fixtures:React.FC<{ship?:boolean;lab?:boolean}>=({ship,lab})=><StaticBatch cacheKey={ship?'call-cockpit':lab?'call-lab':'call-security'}>
 {[-1,1].map(side=><group key={side}>
  <Box p={[side*2.4,1.50,-1.7]} s={[.12,3,10]} color="#18232e" rough={.81}/>
  {Array.from({length:5},(_,i)=><group key={i} position={[side*2.30,0,1.5-i*2]}><Box p={[0,1.52,0]} s={[.09,2.85,.11]} color={edge}/><Box p={[-side*.05,.25,-.60]} s={[.035,.07,.94]} color="#8f714e"/><Box p={[-side*.03,2.55,-.6]} s={[.04,.045,1.25]} color="#c3dce5" emissive="#8bb5c7" glow={.8}/></group>)}
  <Box p={[side*1.91,2.97,-1.5]} r={[0,0,-side*.50]} s={[1.2,.12,9.6]} color="#36414a"/>
  <Box p={[side*1.75,.08,-2.4]} s={[.035,.018,9]} color="#ad9470"/>
 </group>)}
 <Box p={[0,3.14,-1.4]} s={[3.2,.12,9.8]} color="#17212c"/>
 {Array.from({length:6},(_,i)=><group key={i} position={[0,0,1.8-i*1.7]}><Box p={[0,3.05,0]} s={[3.8,.09,.08]} color="#4f5c66"/><Box p={[0,3.0,-.20]} s={[1.1,.025,.20]} color="#bdd1de" emissive="#9cbacb" glow={.5}/></group>)}
 {ship&&<><Box p={[0,1.30,-1.72]} s={[3.8,2.6,.2]} color="#1b2833"/><Box p={[.0,.35,-1.22]} r={[-.20,0,0]} s={[2.6,.70,.65]} color="#35404a"/><Box p={[1.45,.5,.7]} s={[.55,1.0,.8]} color="#263540"/><Box p={[-1.5,.32,.0]} s={[.55,.64,.75]} color="#394550"/>
  <Ring p={[0,2.0,-1.58]} radius={.75} tube={.025} color="#8b8b84" glow={0}/><Box p={[0,1.65,-1.50]} s={[2.42,.65,.06]} color="#0c1822"/>
  {[-1,1].map(s=><group key={s} position={[s*1.16,.80,-.86]}><Box s={[.45,.06,.28]} color="#a3a59e"/>{Array.from({length:4},(_,i)=><Box key={i} p={[-.15+i*.10,.04,.04]} s={[.055,.02,.10]} color={i===2?'#e2ad68':'#5c7e86'}/>)}</group>)}</>}
 {!ship&&!lab&&<>
  <Box p={[-1.35,.47,-2.30]} s={[.80,.94,.60]} color="#3a4650"/>
  <Box p={[-1.35,.95,-2.30]} s={[.87,.07,.67]} color="#6f7c82"/>
  {[-1,1].map(s=><Box key={s} p={[-1.35+s*.25,.43,-1.983]} s={[.06,.70,.02]} color="#b5a17f"/>)}
  <Box p={[1.91,1.1,-3.8]} s={[.45,2.2,1.25]} color="#323d47"/>
  {Array.from({length:7},(_,i)=><Box key={i} p={[1.66,.6+i*.15,-3.8]} s={[.02,.026,1.0]} color="#141d26"/>)}
  {[-1,1].map(side=><Box key={side} p={[side*1.65,1.5,-7.5]} s={[.14,3,.30]} color="#68767f"/>)}
  <Box p={[0,2.99,-7.5]} s={[3.45,.16,.30]} color="#68767f"/>
 </>}
 {lab&&<>
  <Box p={[0,2.7,-.8]} s={[.11,.16,4.4]} color="#869194"/>
  {[-1].map(side=><group key={side}><Box p={[0,1.4,side*1.28]} s={[.10,2.75,.11]} color="#73848f"/><Box p={[side*1.75,.35,-.95]} s={[.6,.70,1.0]} color="#293742"/></group>)}
  <Box p={[0,.13,0]} s={[.11,.18,2.6]} color="#8e999c"/>
  <Box p={[1.65,1.50,-1.9]} s={[1.35,3,.15]} color="#1e2b36"/>
  {Array.from({length:8},(_,i)=><Box key={i} p={[1.65,.5+i*.23,-1.80]} s={[1.02,.035,.02]} color="#405461"/>)}
 </>}
 </StaticBatch>;
const Lighting:React.FC<{time:number;ship:boolean;lab:boolean}>=({time:t,ship,lab})=>{
 const lit=lab?ramp(t,48.5,49.3):1;return <><SoftEnvironment/><ambientLight color="#b8ccdb" intensity={ship?.30:.20}/><hemisphereLight args={['#b9d0e0','#514d48',ship?.65:.40]}/>
 <TargetSpot p={[ship?-.8:-1.8,2.9,ship?1.6:lab?1.1:.2]} look={[ship?-.4:lab?-.5:0,.6,ship?.7:lab?0:-2.4]} color={warm} intensity={ship?38:lab?20:38} shadow/>
 <TargetSpot p={[1.85,2.75,ship?-1.3:lab?-.8:-5.5]} look={[ship?-.1:lab?.55:0,.5,ship?.8:lab?0:-3.0]} color="#9bcfe8" intensity={ship?27:lab?8+lit*30:40}/>
 <pointLight position={[-1.3,1.6,ship?-1.3:lab?-.8:-6.2]} color="#83bcd6" intensity={ship?4:lab?3:8} distance={7}/>
 {lab&&<><pointLight position={[1.2,1.0,.65]} intensity={lit*6} color="#f4cd9d" distance={3}/><pointLight position={[.5,2.3,0]} intensity={lit*4} color="#f0bd8a" distance={4}/></>}
 {!ship&&!lab&&t>=29&&<pointLight position={[0,2.3,-3.7]} color="#ed6557" intensity={1.8+Math.sin(t*6)**2*3} distance={7}/>}
 {lab&&t>=61&&<pointLight position={[-1.9,2.0,0]} color="#e86452" intensity={3+Math.sin(t*7)**2*2} distance={5}/>}
 </>;
};
function beamBetween(a:V3,b:V3,width:number){const aa=new THREE.Vector3(...a),bb=new THREE.Vector3(...b),d=bb.clone().sub(aa);return{p:aa.add(bb).multiplyScalar(.5),q:new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize()),length:d.length(),width};}
const Ray:React.FC<{a:V3;b:V3;color?:string;width?:number;opacity?:number}>=({a,b,color='#ed7765',width=.018,opacity=.7})=>{const v=beamBetween(a,b,width);return<mesh position={v.p} quaternion={v.q}><cylinderGeometry args={[width,width,v.length,8]}/><meshBasicMaterial color={color} transparent opacity={opacity} depthWrite={false}/></mesh>;};
const Security:React.FC<{time:number}>=({time:t})=>{
 const yaw=.58*Math.sin((t-29)*1.75),end:V3=[Math.sin(yaw)*2.6,.025,-1.35-.40*Math.cos(t)],fire=between(t,39.25,39.38,.025);
 const hit:V3=[2.345,1.06,-6.62];return<>
 <group position={[0,2.75,-4.0]}><Box s={[.50,.10,.42]} color="#65727b"/><group rotation={[.25,yaw,0]}><Orb p={[0,-.18,0]} s={[.28,.18,.23]} color="#27353f" metal={.7}/><Box p={[0,-.26,.19]} s={[.25,.09,.08]} color="#10161b"/><Orb p={[0,-.27,.245]} s={[.061,.029,.023]} color="#e76a59" emissive="#ed5544" glow={2}/></group></group>
 <Ray a={[0,2.50,-3.78]} b={end} width={.016}/><mesh position={end} rotation={[-Math.PI/2,0,0]}><circleGeometry args={[.39,48]}/><meshBasicMaterial color="#f0715b" transparent opacity={.19} depthWrite={false}/></mesh>
 <Plate text="UNKNOWN WING DETECTED" position={[0,2.16,-4.30]} size={[2.15,.25]} color="#ffd4be" bg="#471c18"/>
 {t>=34.5&&t<40&&Array.from({length:5},(_,i)=><group key={i} position={[-.3+Math.sin(i)*.18,.016,-3.5-i*.70]} rotation={[-Math.PI/2,0,0]}><mesh><ringGeometry args={[.13,.15,30,1,0,Math.PI*1.4]}/><meshBasicMaterial color={cyan}/></mesh><mesh position={[0,-.15,0]}><circleGeometry args={[.03,3]}/><meshBasicMaterial color={cyan}/></mesh></group>)}
 {fire>0&&<Ray a={[0,2.50,-3.78]} b={hit} color="#ffc382" width={.045} opacity={fire}/>}
 {t>=39.28&&t<40.50&&Array.from({length:24},(_,i)=>{const dt=t-39.28,dx=Math.sin(i*7.31)*.8,dy=.8+Math.cos(i*2.7)*.7,dz=Math.cos(i*4.1)*.6;return <mesh key={i} position={[hit[0]-Math.abs(dx)*dt,hit[1]+dy*dt-2.5*dt*dt,hit[2]+dz*dt]} rotation={[i+dt*6,i*.7,dt*8]}><boxGeometry args={[.010+(i%3)*.007,.010,.045]}/><meshBasicMaterial color={i%4?'#ffc580':'#9c9a90'}/></mesh>;})}
 </>;
};
const Gate:React.FC<{time:number;lab?:boolean}>=({time:t,lab=false})=>{
 const open=lab?1-ramp(t,61,68):ramp(t,27.55,28.6),z=lab?1.8:-1.55;return <group position={[lab?-1.65:0,0,z]}>
 <Box p={[0,1.5+open*2.86,0]} s={[lab?1.35:3.14,3,.16]} color="#35414b" rough={.72}/>
 <Box p={[0,.12+open*2.86,.09]} s={[lab?1.35:3.14,.065,.02]} color={t>=61?'#ed7c60':'#d5ad6e'} emissive={t>=61?'#c9523f':'#b18a50'} glow={.3}/>
 {!lab&&<><Plate text="SEALED" position={[0,1.57+open*2.86,.095]} size={[.85,.19]} color="#d8bb8e"/><Box p={[1.12,1.12,.38]} s={[.24,.40,.12]} color={t>=24?'#396676':'#293944'}/><Box p={[1.12,1.12+.09*Math.sin(Math.PI*ramp(t,26.5,27.3)),.43]} r={[0,0,-.55*ramp(t,26.5,27.3)]} s={[.04,.23,.07]} color="#e7bf7f"/>
 {t>=23.6&&t<27.6&&<Ring p={[1.12,1.12,.44]} radius={.26} tube={.006} color={cyan} glow={.7}/>}</>}
 </group>;
};
const ID:React.FC<{actor:ReturnType<typeof blocking>['w'];text:string}>=({actor,text})=><group position={actor.p} rotation={[0,actor.yaw,0]}><Plate text={text} position={[0,.382,-.303]} rotation={[0,Math.PI,0]} size={[.235,.042]} color="#f2d89d" bg="#15222b"/></group>;
const Wear:React.FC<{actor:ReturnType<typeof blocking>['w']}>=({actor})=><group position={actor.p} rotation={[0,actor.yaw,0]}>{Array.from({length:7},(_,i)=><Line3D key={i} points={[[.105+i*.011,.59-i*.018,-.270],[.125+i*.011,.60-i*.018,-.268]]} radius={.0009} color="#93a0a8" glow={0}/>)}</group>;
const Scan:React.FC<{time:number}>=({time:t})=>{const b=blocking(t),yaw=b.w.yaw,p=b.w.p;const ang=yaw+.45*Math.sin(t*2);return <><Ray a={[p[0]+.32*Math.cos(yaw),.40,p[2]-.25*Math.sin(yaw)]} b={[1.12,1.12,-1.12]} color={cyan} width={.004} opacity={.22}/><mesh position={[0,.02,2-(t-23)*1.4]} rotation={[-Math.PI/2,0,0]}><ringGeometry args={[.75,1.0,64,1,ang-.8,1.6]}/><meshBasicMaterial color={cyan} transparent opacity={.22} side={THREE.DoubleSide} depthWrite={false}/></mesh></>;};
export const Stage:React.FC<{time:number}>=({time:t})=>{
 const b=blocking(t);
 if(b.exterior)return<><CallSpace/><ambientLight intensity={.35}/><directionalLight position={[5,10,-20]} intensity={3.1} color="#dbe9f4"/><directionalLight position={[-10,3,8]} intensity={1.3} color="#7e9ab7"/><RoomSet name="orbital-station"/><group position={[0,.1,-11.8+1.1*ramp(t,4,7.8)]}><RoomSet name="rescue-craft"/></group></>;
 return <><color attach="background" args={['#0b1520']}/><fog attach="fog" args={['#101b27',7,22]}/><Floor ship={b.ship} lab={b.lab}/><Fixtures ship={b.ship} lab={b.lab}/><Lighting time={t} ship={b.ship} lab={b.lab}/>
 {b.ship&&<><Plate text={t<11?"HELP ME, WANGDOO.":"STATION 09 · DOCKED"} position={[0,1.68,-1.458]} size={[2.20,.44]} color="#fff1df" bg="#55261b"/><Plate text="EMERGENCY SIGNAL · STATION 09" position={[0,1.15,-1.455]} size={[1.8,.15]} color="#d8b08b" bg="#142430"/></>}
 {!b.ship&&!b.lab&&<><Gate time={t}/>{t>=29&&<Security time={t}/>}<Plate text="LABORATORY 01" position={[0,2.72,-7.64]} size={[1.6,.20]} color="#d7e0df"/>{t>=23&&t<25.5&&<Scan time={t}/>}</>}
 {b.lab&&<><Gate time={t} lab/>
  <mesh position={[0,1.37,0]} rotation={[0,Math.PI/2,0]} renderOrder={3}><planeGeometry args={[2.48,2.48]}/><meshPhysicalMaterial color="#b6d4e0" transparent opacity={.055} roughness={.14} metalness={.05} side={THREE.DoubleSide} depthWrite={false}/></mesh>
  <Line3D points={[[.003,.22,-1.15],[.003,2.6,-1.15],[.003,2.6,1.15]]} radius={.006} color="#7596aa" glow={.1}/>
  <Plate text="OBSERVATION 01" position={[.04,2.47,.04]} rotation={[0,Math.PI/2,0]} size={[1.4,.13]} color="#a3bdca"/>
  <Wangdoo actor={b.other} old time={t} controls={b.otherWing}/><ID actor={b.other} text="WANGDOO 01"/><Wear actor={b.other}/><ID actor={b.w} text="WANGDOO 02"/>
 </>}
 <Astronaut actor={b.a}/><Wangdoo actor={b.w} time={t} controls={b.wing}/>
 </>;
};
