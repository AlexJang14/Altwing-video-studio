import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, usePixelDensity} from 'remotion';
import {FilmFonts} from '../cinematic/Overlays';
import {Wangdoo, type HeroPose} from './Rig';
const views = ['FRONT', 'SIDE', 'BACK', 'THREE-QUARTER', 'SCOUT DEPLOYED', 'BOOST FLIGHT', 'NEUTRAL · LIGHTS OFF'];
function Camera({index}: {index: number}) {
  const {camera} = useThree();
  useLayoutEffect(() => {
    const angle = [0, Math.PI / 2, Math.PI, -.65, Math.PI - .55, -.65, Math.PI / 2][index];
    camera.position.set(Math.sin(angle) * 3.55, 1.32, Math.cos(angle) * 3.55);
    (camera as THREE.PerspectiveCamera).fov = 35; camera.lookAt(0, .66, 0); camera.updateProjectionMatrix();
  }, [camera, index]);return null;
}
export function MoonModelViews() {
  const f = useCurrentFrame(), index = Math.min(6, Math.floor(f / 60)), {width, height} = useVideoConfig(), dpr = usePixelDensity();
  const pose: HeroPose = {p: [0, index === 5 ? .18 : 0, 0], yaw: 0, emotion: index === 5 ? 'determined' : 'happy', deploy: index >= 4 && index <= 5 ? 1 : 0, mode: index === 5 ? 'boost' : index === 4 ? 'scout' : 'none', power: index === 6 ? 0 : index >= 4 ? .8 : .2};
  if (index === 5) pose.q = new THREE.Quaternion().setFromEuler(new THREE.Euler(.22, -.15, -.12));
  return <AbsoluteFill style={{background: '#e6e3df', fontFamily: 'Studio Sans'}}><FilmFonts/>
    <ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near: .03, far: 25}} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.03}}>
      <Camera index={index}/><color attach="background" args={['#e6e3df']}/><ambientLight intensity={.55}/><hemisphereLight args={['#ffffff', '#b1a6a0', 1.1]}/>
      <spotLight position={[-3, 5, 4]} intensity={80} angle={.65} penumbra={.9} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-.0001}/>
      <directionalLight position={[3, 3, -2]} intensity={2} color="#d9e8ff"/>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, -.002, 0]}><planeGeometry args={[30, 30]}/><meshStandardMaterial color="#e0dad3" roughness={.95}/></mesh>
      <Wangdoo pose={pose} time={8}/>
    </ThreeCanvas>
    <div style={{position: 'absolute', top: 64, left: 58, right: 58, color: '#27232a', fontSize: 28, fontWeight: 700, letterSpacing: 2}}>WANGDOO · THE MOON OPENED</div>
    <div style={{position: 'absolute', bottom: 95, left: 58, right: 58, color: '#27232a', fontSize: 36, fontWeight: 700}}>{views[index]}</div>
    <div style={{position: 'absolute', bottom: 51, left: 58, right: 58, color: '#48424c', fontSize: 21}}>Actual skinned model · neutral studio lighting · original WebP binary unavailable</div>
  </AbsoluteFill>;
}
