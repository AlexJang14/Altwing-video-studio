import React,{useLayoutEffect} from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig,usePixelDensity} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Wangdoo,Astronaut} from './Characters';
import {FilmFonts} from '../cinematic/Overlays';
import {plushWalk} from '../fakeSOS/motion';
import type {Plush} from './face';

const labels=['FRONT · HAPPY','FRONT THREE-QUARTER','SIDE · CONNECTED ANATOMY','REAR THREE-QUARTER','BACK · RECESSED CORE','SCOUT · BROAD CURVED PANELS','FLIGHT POSE · SAME COHERENT MODEL','GLOW OFF · GEOMETRY CHECK'];
const placements=[[0,.70,2.2],[1.25,.78,1.9],[2.2,.72,0],[-1.5,.8,-2.0],[0,.8,-2.2],[-1.5,.95,-2.3],[1.45,1.0,1.9],[-1.5,.8,-2.0]];
const Camera:React.FC<{view:number}>=({view})=>{const{camera}=useThree();useLayoutEffect(()=>{camera.position.set(...placements[view] as [number,number,number]);camera.lookAt(0,.45,0);(camera as THREE.PerspectiveCamera).fov=view===6?43:36;camera.updateProjectionMatrix();},[camera,view]);return null;};
export const CallModelViews:React.FC=()=>{
 const f=useCurrentFrame(),view=Math.min(7,Math.floor(f/60)),t=f%60/30,{width,height}=useVideoConfig(),dpr=usePixelDensity();
 let actor:Plush={p:[0,0,0],yaw:0,pose:{headRoll:view===2?.04:0},expression:'happy'};
 if(view===6)actor={p:[0,.18,0],yaw:0,bodyPitch:.23,pose:{wingL:.08,wingR:.08},expression:'happy'};
 const control={deploy:view===5||view===6?1:0,energy:view===7?0:1,core:view===7?0:1};
 return<AbsoluteFill style={{background:'#121c28',fontFamily:'Studio Sans',color:'#f7f2e6'}}><FilmFonts/><ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.04,far:30}} gl={{antialias:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.13}}>
  <color attach="background" args={['#121c28']}/><Camera view={view}/><hemisphereLight args={['#d6e8ff','#71665d',1.0]}/>
  <directionalLight position={[3,5,4]} intensity={2.8} color="#fff0d5" castShadow shadow-mapSize={[1024,1024]} shadow-bias={-.0002}/><directionalLight position={[-3,2,-3]} intensity={2.6} color="#a6d4f2"/><directionalLight position={[-2,1,3]} intensity={.45} color="#d9e7ef"/>
  <Wangdoo actor={actor} time={view===4?24:12} controls={control}/>{view===7&&<Astronaut actor={{p:[.85,0,-.12],yaw:0,pose:{headPitch:.22}}}/>}
  <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.002,0]} receiveShadow><planeGeometry args={[40,40]}/><meshStandardMaterial color="#26303d" roughness={.64}/></mesh>
 </ThreeCanvas><div style={{position:'absolute',left:50,right:50,top:45,fontSize:26,letterSpacing:2,color:'#e6bb65'}}>WANGDOO · ONE COHERENT CHARACTER</div><div style={{position:'absolute',left:50,right:50,bottom:50,fontSize:25,fontWeight:700}}>{labels[view]}</div></AbsoluteFill>;
};
