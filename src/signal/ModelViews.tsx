import React,{useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill,useCurrentFrame,useVideoConfig,usePixelDensity} from 'remotion';
import {FilmFonts} from '../cinematic/Overlays';
import {Wangdoo,Astronaut} from './Characters';
import {Wangdoo as PreviousWangdoo,Astronaut as PreviousAstronaut} from './PreviousCharacters';
const views=['PREVIOUS · FRONT','DIRECTOR’S CUT · FRONT','SIDE · FOLDED','REAR · FOLDED','REAR · DEPLOYED','THREE-QUARTER · DEPLOYED','FLIGHT · NATURAL FLIPPERS INTACT','PREVIOUS · REAR DEPLOYED','PREVIOUS · ASTRONAUT','REFINED · ASTRONAUT','REFINED · THREE-QUARTER','REFINED · CROUCH / CONTACT'];
function Camera({i}:{i:number}){const {camera}=useThree();useLayoutEffect(()=>{const a=[0,0,Math.PI/2,Math.PI,Math.PI,Math.PI*.22,Math.PI*.77,Math.PI,0,0,Math.PI*.24,Math.PI*.27][i];camera.position.set(Math.sin(a)*(i>=8?4.4:2.7),i>=8?1.34:1.02,Math.cos(a)*(i>=8?4.4:2.7));camera.lookAt(0,i>=8?.94:.49,0);(camera as THREE.PerspectiveCamera).fov=i>=4?48:38;camera.updateProjectionMatrix();},[camera,i]);return null;}
export function SignalModelViews(){const i=Math.min(11,Math.floor(useCurrentFrame()/30)),{width,height}=useVideoConfig(),dpr=usePixelDensity();return <AbsoluteFill style={{background:'#e8e5df',fontFamily:'Studio Sans'}}><FilmFonts/>
 <ThreeCanvas width={width} height={height} dpr={dpr} shadows gl={{antialias:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.04}}>
  <Camera i={i}/><color attach="background" args={['#e8e5df']}/><ambientLight intensity={.55}/><hemisphereLight args={['#ffffff','#b8aaa0',1.15]}/><spotLight position={[-3,5,4]} intensity={80} angle={.65} penumbra={.9} castShadow shadow-mapSize={[1536,1536]}/><directionalLight position={[3,3,-3]} intensity={2.1} color="#d7e9ff"/>
  <mesh rotation={[-Math.PI/2,0,0]} receiveShadow position={[0,-.002,0]}><planeGeometry args={[20,20]}/><meshStandardMaterial color="#d9d4cc" roughness={.94}/></mesh>
  {i>=8?(i===8?<PreviousAstronaut actor={{p:[0,0,0],yaw:0,pose:{}}}/>:<Astronaut actor={{p:[0,0,0],yaw:0,pose:i===11?{crouch:.8,rightTarget:[.35,.65,.30],leftTarget:[-.35,.60,.30]}:{}}}/>):i===0||i===7?<PreviousWangdoo actor={{p:[0,0,0],yaw:0,pose:{wingL:.025,wingR:.025},expression:'happy'}} time={8} controls={{deploy:i===7?1:0,power:.6,core:.4}}/>:<Wangdoo actor={{p:[0,i===6?.19:0,0],yaw:0,pose:{wingL:.025,wingR:.025},expression:'happy',bodyPitch:i===6?.13:0}} time={8} controls={{deploy:i>=4?1:0,power:i>=4?.8:.1,core:i>=4?.8:.2,flight:i===6?1:0}}/>}

 </ThreeCanvas><div style={{position:'absolute',top:48,left:48,fontSize:24,fontWeight:700,color:'#302b31',letterSpacing:1.5}}>THE WING TRAP · DIRECTOR’S CUT</div><div style={{position:'absolute',bottom:64,left:48,right:48,fontSize:26,fontWeight:700,color:'#302b31'}}>{views[i]}</div><div style={{position:'absolute',bottom:28,left:48,fontSize:18,color:'#514b52'}}>Preferred body + facial rig unchanged · separate back-only machine</div>
 </AbsoluteFill>;}
