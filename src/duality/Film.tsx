import React from 'react';
import {AbsoluteFill,Audio,Img,staticFile,useCurrentFrame,useVideoConfig,usePixelDensity,getInputProps} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {FilmFonts} from '../cinematic/Overlays';
import {FilmCamera} from './Camera';
import {Stage} from './Stage';
import data from '../../public/duality/captions.json';
const pearl='#f7f2e6',gold='#e6bb65',cyan='#45d9ff';
const captions=data as {at:number;end:number;text:string}[];
const small:React.CSSProperties={fontSize:27,letterSpacing:2,fontWeight:700};
export const DualityFilm:React.FC=()=>{
 const t=useCurrentFrame()/30,{width,height}=useVideoConfig(),dpr=usePixelDensity(),line=captions.find(c=>t>=c.at&&t<c.end),visible=t<69.8;
 return<AbsoluteFill style={{background:'#020407',color:pearl,fontFamily:'Studio Sans'}}><FilmFonts/>
  {visible&&<ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.045,far:110}} gl={{antialias:true,alpha:false,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.13}}><FilmCamera time={t}/><Stage time={t}/></ThreeCanvas>}
  {visible&&<AbsoluteFill style={{pointerEvents:'none',background:'linear-gradient(180deg,#03080e55,transparent 20%,transparent 78%,#03080e88)'}}/>}
  {t<3.2&&<div style={{position:'absolute',top:145,left:65,...small,color:gold}}>AN ALTWING ORIGINAL</div>}
  {t>=4&&t<11&&<div style={{position:'absolute',top:150,left:65,right:85}}><div style={{...small,color:gold}}>RESCUE MISSION</div><div style={{fontSize:55,fontWeight:700,lineHeight:1.12,marginTop:15}}>ONE PERSON MISSING.</div></div>}
  {t>=11.1&&t<15.5&&<div style={{position:'absolute',top:150,left:65,right:85}}><div style={{...small,color:gold}}>YOUR EXPLORATION COMPANION</div><div style={{fontSize:71,fontWeight:700,marginTop:10}}>WANGDOO</div></div>}
  {t>=19.2&&t<28&&<div style={{position:'absolute',top:150,left:65,right:85}}><div style={{...small,color:cyan}}>SCOUT WING</div><div style={{fontSize:29,marginTop:12,color:'#e1dccf'}}>Curiosity reveals a path.</div></div>}
  {t>=24.5&&t<26.4&&<div style={{position:'absolute',top:245,left:65,fontSize:25,fontWeight:700,letterSpacing:1.2,color:'#ffbc79'}}>BOOST MODULE · STOWED</div>}
  {t>=24.8&&t<26.5&&<div style={{position:'absolute',top:1360,left:65,right:85,fontSize:29,color:cyan,textAlign:'center',fontWeight:700}}>RESCUE ROUTE FOUND · MOVEMENT NEARBY</div>}
  {t>=56.3&&t<58&&<div style={{position:'absolute',top:150,left:65,...small,color:gold}}>SCOUT ENERGY LOW</div>}
  {t>=62.3&&t<64.4&&<div style={{position:'absolute',top:150,left:65,...small,color:cyan}}>THE SAME MARK.</div>}
  {t>=64.8&&t<69.8&&<>
   <div style={{position:'absolute',top:145,left:65,right:85}}><div style={{...small,color:gold}}>WHICH PATH WOULD YOU CHOOSE?</div></div>
   <div style={{position:'absolute',left:65,right:85,top:1260,padding:'25px 24px',background:'linear-gradient(180deg,#040a10bb,#040a10f0)'}}>
    <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:25}}>
     <div style={{borderTop:'2px solid '+cyan,paddingTop:15}}><div style={{fontSize:62,fontWeight:700,color:cyan}}>A</div><div style={{fontSize:35,lineHeight:1.1,fontWeight:700}}>INVESTIGATE<br/>THE WING</div><div style={{fontSize:27,marginTop:14}}>Why does it have one?</div></div>
     <div style={{borderTop:'2px solid #ffb578',paddingTop:15}}><div style={{fontSize:62,fontWeight:700,color:'#ffb578'}}>B</div><div style={{fontSize:35,lineHeight:1.1,fontWeight:700}}>BOOST<br/>AWAY</div><div style={{fontSize:27,marginTop:14}}>Return to the astronaut.</div></div>
    </div>
    <div style={{fontSize:44,fontWeight:700,textAlign:'center',color:gold,marginTop:24}}>COMMENT A OR B</div><div style={{...small,textAlign:'center',marginTop:11}}>YOU DECIDE EPISODE 2</div>
   </div>
   <div style={{position:'absolute',left:65,right:85,top:1765,display:'flex',alignItems:'center',gap:17}}><Img src={staticFile('brand/official-penguin.png')} style={{width:39,height:46,objectFit:'contain'}}/><div><div style={{fontSize:24,letterSpacing:1.3,fontWeight:700}}>DISCOVER YOUR OWN WING</div><div style={{fontSize:29,color:cyan,fontWeight:700,letterSpacing:2}}>ALTWING.ORG</div></div></div>
  </>}
  {line&&visible&&<div style={{position:'absolute',top:t>=64.8?385:1570,left:65,right:85,fontSize:44,fontWeight:700,lineHeight:1.22,textAlign:'center',textWrap:'balance',textShadow:'0 3px 10px #000,0 2px 3px #000',background:'#071018cd',padding:'12px 17px',borderRadius:6}}>{line.text}</div>}
  {!(getInputProps() as {still?:boolean}).still&&<Audio src={staticFile('duality/master.mp3')}/>}
 </AbsoluteFill>;
};
