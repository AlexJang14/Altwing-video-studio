import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, useVideoConfig, usePixelDensity, getInputProps} from 'remotion';
import {FilmFonts} from '../cinematic/Overlays';
import {ramp} from '../characters/performance';
import {Universe} from './World';
import {Spacecraft} from './Ship';
import {cameraState, storyTime} from './motion';
import captions from '../../public/moon/captions.json';
import {MoonAssetExport} from './AssetExport';

const PEARL = '#f7f2e6', GOLD = '#e6bb65', BLUE = '#45d9ff';
function Camera({t}: {t: number}) {
  const {camera} = useThree();
  useLayoutEffect(() => {
    const state = cameraState(t);camera.position.set(...state.p);camera.up.set(0, 1, 0);camera.lookAt(...state.target);
    const c = camera as THREE.PerspectiveCamera;c.fov = state.fov;c.near = .035;c.far = 150000;c.updateProjectionMatrix();
  }, [camera, t]);return null;
}
const small = {fontSize: 29, letterSpacing: 2.1, fontWeight: 700};
export function MoonFilm() {
  const t = useCurrentFrame() / 30, event = storyTime(t), {width, height} = useVideoConfig(), dpr = usePixelDensity();
  const exportAsset = (getInputProps() as {exportAsset?: string}).exportAsset;
  const line = (captions as {at: number; end: number; text: string}[]).find(c => t >= c.at && t < c.end);
  const interior = t >= 4 && t < 18 || t >= 29 && t < 30.6 || t >= 33.4 && t < 37.2 || t >= 56 && t < 59 || t >= 72.75;
  const visible = t < 73.86, decision = t >= 63 && t < 70;
  return <AbsoluteFill style={{background: '#020408', color: PEARL, fontFamily: 'Studio Sans'}}><FilmFonts/>
    {visible && <ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near: .035, far: 150000}} gl={{antialias: true, logarithmicDepthBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
      <Camera t={t}/><Universe t={event}/>{!exportAsset && <Spacecraft t={event} interior={interior}/>}
      {exportAsset && <MoonAssetExport name={exportAsset}/>}
    </ThreeCanvas>}
    {visible && <AbsoluteFill style={{pointerEvents: 'none', background: 'linear-gradient(180deg,#02040744,transparent 21%,transparent 77%,#02040766)'}}/>}
    {t < 3.4 && <div style={{position: 'absolute', top: 105, left: 62, padding: '10px 20px', background: '#101216da', opacity: ramp(t, 0, .16) * (1 - ramp(t, 3.1, 3.4))}}>
      <Img src={staticFile('brand-integration/official-altwing-wordmark.png')} style={{width: 248, height: 'auto', display: 'block'}}/><div style={{fontSize: 25, letterSpacing: 1.1, color: GOLD, marginTop: 5, fontWeight: 700}}>AN ALTWING ORIGINAL</div>
    </div>}
    {t >= 4 && t < 6.9 && <div style={{position: 'absolute', top: 130, left: 62, right: 62, textShadow: '0 3px 8px #000'}}><div style={{...small, color: GOLD}}>BEFORE THE OPENING</div><div style={{fontSize: 44, fontWeight: 700, marginTop: 12}}>LUNAR MAPPING MISSION</div></div>}
    {t >= 8.0 && t < 11.1 && <div style={{position: 'absolute', left: 62, top: 1340, padding: '18px 24px', borderLeft: `3px solid ${GOLD}`, background: '#101216ed', opacity: ramp(t, 8, 8.2) * (1 - ramp(t, 10.8, 11.1))}}><div style={{fontSize: 56, fontWeight: 700}}>WANGDOO</div><div style={{fontSize: 31, fontWeight: 700, color: GOLD, marginTop: 7}}>YOUR ALTWING GUIDE</div></div>}
    {t >= 12.8 && t < 17.3 && <div style={{position: 'absolute', left: 62, top: 145, ...small, color: BLUE}}>SCOUT WING</div>}
    {t >= 19.35 && t < 20.9 && <div style={{position: 'absolute', top: 155, left: 62, right: 62, fontSize: 47, textAlign: 'center', fontWeight: 700, color: '#b9f4d0', textShadow: '0 3px 10px #000'}}>SIGNAL ACCEPTED</div>}
    {t >= 21.05 && t < 23.4 && <div style={{position: 'absolute', left: 62, right: 62, top: 160, ...small, color: GOLD, textAlign: 'center'}}>SCAN OFF · LINK HELD</div>}
    {t >= 31.3 && t < 33.5 && <div style={{position: 'absolute', top: 145, left: 62, right: 62, fontSize: 45, fontWeight: 700, color: '#ffc3ab', textAlign: 'center', textShadow: '0 3px 10px #000'}}>EARTH SIGNAL LOST</div>}
    {t >= 36.75 && t < 40.5 && <div style={{position: 'absolute', top: 145, left: 62, ...small, color: '#ffcb91'}}>BOOST WING</div>}
    {t >= 43.2 && t < 45.9 && <div style={{position: 'absolute', top: 155, left: 62, right: 62, fontSize: 40, fontWeight: 700, color: '#b9f4d0', textAlign: 'center', textShadow: '0 3px 10px #000'}}>EARTH LINK RESTORED</div>}
    {decision && <>
      <div style={{position: 'absolute', left: 62, right: 62, top: 140, ...small, color: '#ffc3ab', textAlign: 'center'}}>DEBRIS VECTOR · EARTH</div>
      <div style={{position: 'absolute', left: 62, right: 125, top: 270, background: '#101216da', padding: '17px 23px'}}><div style={{fontSize: 30, fontWeight: 700}}>WANGDOO HAS HIS WINGS.</div><div style={{fontSize: 40, fontWeight: 700, color: GOLD, marginTop: 7}}>WHAT COULD YOURS BE?</div><div style={{fontSize: 33, fontWeight: 700, color: BLUE, marginTop: 24}}>EXPLORE ENGINEERING AT ALTWING.ORG</div></div>
      <div style={{position: 'absolute', left: 62, right: 125, top: 1370, padding: '19px 22px', background: '#101216ec'}}>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 30}}>
          <div style={{borderTop: `3px solid ${BLUE}`, paddingTop: 13}}><span style={{fontSize: 56, color: BLUE, fontWeight: 700}}>A</span><span style={{fontSize: 35, fontWeight: 700, marginLeft: 13}}>CUT THE LINK</span><div style={{fontSize: 26, marginTop: 8}}>Risk his Wings.</div></div>
          <div style={{borderTop: `3px solid ${GOLD}`, paddingTop: 13}}><span style={{fontSize: 56, color: GOLD, fontWeight: 700}}>B</span><span style={{fontSize: 35, fontWeight: 700, marginLeft: 13}}>GO INSIDE</span><div style={{fontSize: 26, marginTop: 8}}>Risk getting trapped.</div></div>
        </div>
        <div style={{fontSize: 46, fontWeight: 700, color: GOLD, textAlign: 'center', marginTop: 23}}>COMMENT A OR B</div><div style={{fontSize: 25, fontWeight: 700, textAlign: 'center', marginTop: 8}}>YOUR CHOICE DECIDES EPISODE 2</div>
      </div>
    </>}
    {line && visible && <div style={{position: 'absolute', left: 62, right: 62, top: decision ? 1185 : 1570, padding: '12px 18px', background: '#071018d6', borderRadius: 5, fontSize: 42, lineHeight: 1.24, fontWeight: 700, textAlign: 'center', textWrap: 'balance', textShadow: '0 2px 5px #000'}}>{line.text}</div>}
    {!(getInputProps() as {still?: boolean}).still && <Audio src={staticFile('moon/master.m4a')}/>}
  </AbsoluteFill>;
}
