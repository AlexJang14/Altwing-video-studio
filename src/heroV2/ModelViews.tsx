import React,{useLayoutEffect,useState} from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig,usePixelDensity} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {BoostEffects} from '../lastLight/Effects';
import {Wangdoo} from './Characters';
import {FilmFonts} from '../cinematic/Overlays';
import {plushWalk} from '../fakeSOS/motion';
import type {Plush} from './face';
import {simulationControls,type WingControls} from './wingRig';

const labels=['FRONT · HAPPY','THREE-QUARTER · NEUTRAL','SIDE · PROFILE','REAR · CIRCULAR WING HUB','WALK · PLANTED FEET','FLIGHT · BOOST WING'];
const placements=[[0,.72,2.10],[1.28,.78,1.76],[2.08,.73,.08],[-1.13,.81,-1.85],[1.1,.73,1.9],[1.28,1.05,1.8]];
const Camera:React.FC<{view:number}>=({view})=>{const{camera}=useThree();useLayoutEffect(()=>{camera.position.set(...placements[view] as [number,number,number]);camera.lookAt(0,view===5?.63:.43,0);(camera as THREE.PerspectiveCamera).fov=view===5?43:36;camera.updateProjectionMatrix();},[camera,view]);return null;};
export const HeroModelViews:React.FC=()=>{
  const [rig,setRig]=useState<THREE.Group|null>(null);
  const frame=useCurrentFrame(),view=Math.min(5,Math.floor(frame/60)),t=(frame%60)/30,{width,height}=useVideoConfig(),dpr=usePixelDensity();
  const noWing:WingControls={kind:null,lid:0,carriage:0,unfold:0,energy:0,charges:2,flow:0};
  let actor:Plush={p:[0,0,0],yaw:0,pose:{headRoll:view===1?.04:0},expression:view===1?'curious':'happy'};
  if(view===4){const a=plushWalk(t,[[-.25,0,0],[.25,0,0]],0,2);actor={...a,p:[0,0,0],yaw:0,expression:'happy'};}
  if(view===5)actor={p:[0,.27,0],yaw:0,bodyPitch:.17,pose:{wingL:.15,wingR:.15,headPitch:-.04},expression:'happy'};
  return <AbsoluteFill style={{background:'#18212c',fontFamily:'Studio Sans',color:'#f7f2e6'}}><FilmFonts/>
    <ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.04,far:30}} gl={{antialias:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.2}}>
      <color attach="background" args={['#18212c']}/><Camera view={view}/>
      <hemisphereLight args={['#dceaff','#7e7372',1.2]}/>
      <directionalLight position={[3,5,4]} intensity={3.2} color="#fff2dc" castShadow shadow-mapSize={[1024,1024]} shadow-bias={-.0002}/>
      <directionalLight position={[-3,2,-2]} intensity={2.5} color="#b9d8ff"/>
      <directionalLight position={[-2,1,3]} intensity={.45} color="#cbdfff"/>
      <Wangdoo actor={actor} time={10} onRig={setRig} controls={view===5?simulationControls('boost',1.4):noWing}/>{view===5&&<BoostEffects time={1.4} rig={rig}/>}
      <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.002,0]} receiveShadow><planeGeometry args={[40,40]}/><meshStandardMaterial color="#26303d" roughness={.61}/></mesh>
    </ThreeCanvas>
    <div style={{position:'absolute',left:55,right:55,top:50,letterSpacing:2,fontSize:29,color:'#e6bb65'}}>WANGDOO · HERO MODEL V2</div>
    <div style={{position:'absolute',left:55,bottom:55,fontSize:28,fontWeight:700}}>{labels[view]}</div>
  </AbsoluteFill>;
};
