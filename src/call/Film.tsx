import React from 'react';import {AbsoluteFill,Audio,staticFile,useCurrentFrame,useVideoConfig,usePixelDensity,getInputProps} from 'remotion';import {ThreeCanvas} from '@remotion/three';import * as THREE from 'three';
import {FilmFonts} from '../cinematic/Overlays';import {FilmCamera} from './Camera';import {Stage} from './Stage';import data from '../../public/call/captions.json';
const pearl='#f7f2e6',gold='#e6bb65',cyan='#45d9ff';const captions=data as {at:number;end:number;text:string}[];
const label:React.CSSProperties={fontSize:27,letterSpacing:2.4,fontWeight:700};
export const CallFilm:React.FC=()=>{
 const t=useCurrentFrame()/30,{width,height}=useVideoConfig(),dpr=usePixelDensity(),line=captions.find(c=>t>=c.at&&t<c.end),visible=t<69.8;
 return <AbsoluteFill style={{background:'#020407',color:pearl,fontFamily:'Studio Sans'}}><FilmFonts/>
 {visible&&<ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.045,far:180}} gl={{antialias:true,alpha:false,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.13}}><FilmCamera time={t}/><Stage time={t}/></ThreeCanvas>}
 {visible&&<AbsoluteFill style={{pointerEvents:'none',background:'linear-gradient(180deg,#03070c66,transparent 22%,transparent 77%,#03070c99)'}}/>}
 {t<3.5&&<div style={{position:'absolute',left:62,top:118,...label,color:gold}}>AN ALTWING ORIGINAL</div>}
 {t>=1.45&&t<4&&<div style={{position:'absolute',left:62,right:62,top:255,fontSize:55,fontWeight:700,textAlign:'center',textShadow:'0 3px 10px #000'}}>“HELP ME, WANGDOO.”</div>}
 {t>=4&&t<7.8&&<div style={{position:'absolute',left:62,right:62,top:160}}><div style={{...label,color:gold}}>THE SIGNAL’S SOURCE</div><div style={{fontSize:58,marginTop:12,fontWeight:700}}>AN ABANDONED STATION.</div></div>}
 {t>=19.4&&t<24.2&&<div style={{position:'absolute',left:62,top:145,...label,color:cyan}}>SCOUT WING</div>}
 {t>=29.35&&t<31.7&&<div style={{position:'absolute',left:62,right:62,top:160,fontSize:38,fontWeight:700,color:'#ffc8ae',textAlign:'center'}}>UNKNOWN WING DETECTED</div>}
 {t>=49.2&&t<52&&<div style={{position:'absolute',left:62,right:62,top:175,...label,color:gold,textAlign:'center'}}>THE SAME FACE. THE SAME WING.</div>}
 {t>=54&&t<58.3&&<div style={{position:'absolute',left:62,right:62,top:170,textAlign:'center',background:'#071018d9',padding:'18px 0'}}><div style={{...label,color:gold}}>{t<56?'INSIDE THE CHAMBER':'YOUR COMPANION'}</div><div style={{fontSize:86,fontWeight:700,marginTop:12}}>WANGDOO {t<56?'01':'02'}</div></div>}
 {t>=61&&t<66&&<>
 <div style={{position:'absolute',left:62,right:62,top:152,...label,color:'#ffc89e',textAlign:'center'}}>LOCKDOWN · THE EXIT IS CLOSING</div>
 <div style={{position:'absolute',left:62,right:62,top:1360,background:'#071019df',padding:'20px 25px'}}>
  <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:30}}><div style={{borderTop:`2px solid ${cyan}`,paddingTop:15}}><span style={{fontSize:48,fontWeight:700,color:cyan}}>A</span><div style={{fontSize:34,lineHeight:1.12,fontWeight:700,marginTop:10}}>OPEN THE<br/>CHAMBER</div><div style={{fontSize:25,marginTop:10}}>Rescue him. Risk the exit.</div></div><div style={{borderTop:`2px solid ${gold}`,paddingTop:15}}><span style={{fontSize:48,fontWeight:700,color:gold}}>B</span><div style={{fontSize:34,lineHeight:1.12,fontWeight:700,marginTop:10}}>RETURN TO<br/>THE SHIP</div><div style={{fontSize:25,marginTop:10}}>Escape. Leave him behind.</div></div></div>
  <div style={{fontSize:43,fontWeight:700,textAlign:'center',marginTop:23,color:gold}}>COMMENT A OR B</div><div style={{fontSize:26,letterSpacing:1.5,textAlign:'center',marginTop:7}}>YOU DECIDE EPISODE 2</div>
 </div>
 <div style={{position:'absolute',left:62,right:62,top:1775,fontSize:25,letterSpacing:1.5,textAlign:'center',fontWeight:700}}>FIND YOUR OWN WING <span style={{color:cyan,marginLeft:24}}>ALTWING.ORG</span></div>
 </>}
 {line&&visible&&<div style={{position:'absolute',top:1570,left:62,right:62,fontSize:43,fontWeight:700,lineHeight:1.23,textAlign:'center',textWrap:'balance',textShadow:'0 3px 9px #000,0 2px 3px #000',background:'#071018cf',padding:'12px 18px',borderRadius:5}}>{line.text}</div>}
 {!(getInputProps() as {still?:boolean}).still&&<Audio src={staticFile('call/master.mp3')}/>}
 </AbsoluteFill>;
};
