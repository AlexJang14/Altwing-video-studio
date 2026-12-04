import React,{useLayoutEffect} from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig,usePixelDensity} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Wangdoo,Astronaut} from './Characters';
import {FilmFonts} from '../cinematic/Overlays';
import {plushWalk} from '../fakeSOS/motion';
import type {Plush} from './face';
import type {WingControls} from './wingRig';
const labels=['FRONT · HAPPY','FRONT · SURPRISED','THREE-QUARTER · SOFT SILHOUETTE','REAR · INTEGRATED CYBERNETICS','REAR THREE-QUARTER · SCOUT DEPLOYED','WALK · PLANTED FEET','FLIGHT · BOOST MODULE','COMPANION · BLACK ASTRONAUT'];
const placements=[[0,.70,2.2],[0,.72,2.2],[1.25,.78,1.9],[0,.80,-1.75],[-1.70,.90,-2.25],[1.2,.78,1.9],[1.45,1.0,1.9],[2.1,1.4,3.1]];
const Camera:React.FC<{view:number}>=({view})=>{const{camera}=useThree();useLayoutEffect(()=>{camera.position.set(...placements[view] as [number,number,number]);camera.lookAt(view===7?.35:0,view===7?.9:.45,0);(camera as THREE.PerspectiveCamera).fov=view===7?40:view===6?43:36;camera.updateProjectionMatrix();},[camera,view]);return null;};
export const DualityModelViews:React.FC=()=>{
 const f=useCurrentFrame(),view=Math.min(7,Math.floor(f/60)),t=f%60/30,{width,height}=useVideoConfig(),dpr=usePixelDensity();
 let actor:Plush={p:[0,0,0],yaw:0,pose:{headRoll:view===2?.04:0},expression:view===1?'surprised':'happy'};
 if(view===5){actor={...plushWalk(t,[[-.3,0,0],[.3,0,0]],0,2),p:[0,0,0],yaw:0,expression:'happy'};}
 if(view===6)actor={p:[0,.28,0],yaw:0,bodyPitch:.18,pose:{wingL:.10,wingR:.10},expression:'happy'};
 const control:WingControls={kind:view===4?'scout':view===6?'boost':null,lid:1,carriage:1,unfold:1,energy:1,charges:1,flow:t};
 return<AbsoluteFill style={{background:'#121c28',fontFamily:'Studio Sans',color:'#f7f2e6'}}><FilmFonts/><ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.04,far:30}} gl={{antialias:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.13}}>
  <color attach="background" args={['#121c28']}/><Camera view={view}/><hemisphereLight args={['#d6e8ff','#71665d',1.0]}/>
  <directionalLight position={[3,5,4]} intensity={2.8} color="#fff0d5" castShadow shadow-mapSize={[1024,1024]} shadow-bias={-.0002}/><directionalLight position={[-3,2,-3]} intensity={2.6} color="#a6d4f2"/><directionalLight position={[-2,1,3]} intensity={.45} color="#d9e7ef"/>
  <Wangdoo actor={actor} time={view===4?24:12} controls={control}/>{view===7&&<Astronaut actor={{p:[.85,0,-.12],yaw:0,pose:{headPitch:.22}}}/>}
  <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.002,0]} receiveShadow><planeGeometry args={[40,40]}/><meshStandardMaterial color="#26303d" roughness={.64}/></mesh>
 </ThreeCanvas><div style={{position:'absolute',left:50,right:50,top:45,fontSize:26,letterSpacing:2,color:'#e6bb65'}}>WANGDOO · CUTE / CYBERNETIC</div><div style={{position:'absolute',left:50,right:50,bottom:50,fontSize:25,fontWeight:700}}>{labels[view]}</div></AbsoluteFill>;
};
