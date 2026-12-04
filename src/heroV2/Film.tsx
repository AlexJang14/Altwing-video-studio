import React from 'react';
import {AbsoluteFill,Audio,Img,OffthreadVideo,Sequence,staticFile,useCurrentFrame,useVideoConfig,usePixelDensity,getInputProps} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {FilmFonts} from '../cinematic/Overlays';
import {FilmCamera} from './Camera';
import {Stage} from './Stage';
import {type SimKind} from './motion';
import {BLACK_AT} from '../lastLight/worldState';
import data from '../../public/last-light/captions.json';

const pearl='#f7f2e6',gold='#e6bb65',blue='#45d9ff';
const captions=data as {at:number;end:number;text:string}[];
const small:React.CSSProperties={fontSize:28,letterSpacing:1.4,fontWeight:700};
const settings={antialias:true,alpha:false,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.15};

const Choice:React.FC=()=><div style={{position:'absolute',left:65,right:85,top:1260,padding:'24px 22px',background:'linear-gradient(180deg,#070b10ac,#070b10ef)'}}>
 <div style={{...small,color:gold,textAlign:'center'}}>ONE CHARGE. TWO POSSIBILITIES.</div>
 <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:28,marginTop:26}}>
  {[{key:'A',wing:'SHIELD WING',line:'STAY AND HELP',risk:'Temporary protection.',c:gold},{key:'B',wing:'BOOST WING',line:'RUN FOR YOUR SHIP',risk:'Wangdoo opens the way.',c:'#ffb578'}].map(x=><div key={x.key} style={{borderTop:'1px solid #b9bdb647',paddingTop:18}}><div style={{fontSize:68,lineHeight:1,color:x.c,fontWeight:700}}>{x.key}</div><div style={{fontSize:31,fontWeight:700,color:x.c,marginTop:14}}>{x.wing}</div><div style={{fontSize:33,fontWeight:700,lineHeight:1.15,marginTop:14}}>{x.line}</div><div style={{fontSize:26,color:'#d4ccbb',marginTop:15,lineHeight:1.25}}>{x.risk}</div></div>)}
 </div>
 <div style={{fontSize:46,fontWeight:700,textAlign:'center',color:gold,marginTop:34}}>COMMENT A OR B</div>
 <div style={{...small,textAlign:'center',marginTop:14}}>YOU DECIDE EPISODE 2</div>
</div>;

const Branding:React.FC<{tagline?:boolean}>=({tagline=false})=><div style={{position:'absolute',left:65,right:85,top:tagline?185:1710,textAlign:tagline?'center':'left',padding:tagline?'20px 22px':'10px 0',background:tagline?'#080d13dc':undefined}}>
 {tagline&&<><div style={{fontSize:43,fontWeight:700,lineHeight:1.18}}>Wangdoo has Wings.<br/>What could yours be?</div><div style={{fontSize:29,marginTop:16}}>Explore engineering. Build real projects.</div></>}
 <div style={{display:'flex',alignItems:'center',gap:14,justifyContent:tagline?'center':'flex-start',marginTop:tagline?20:0}}><Img src={staticFile('brand/official-penguin.png')} style={{width:39,height:46,objectFit:'contain'}}/><span style={{fontSize:tagline?38:29,fontWeight:700,letterSpacing:2,color:blue}}>ALTWING.ORG</span></div>
</div>;

export const LastLightFilm:React.FC=()=>{
 const t=useCurrentFrame()/30,{width,height}=useVideoConfig(),dpr=usePixelDensity();
 const live=t>=5&&t<9.2,simA=t>=55.8&&t<58.2,simB=t>=59&&t<61.4,sim=simA||simB;
 const line=captions.find(c=>t>=c.at&&t<c.end),visible=t<BLACK_AT;
 return <AbsoluteFill style={{background:'#020407',fontFamily:'Studio Sans',color:pearl}}><FilmFonts/>
  {visible&&<ThreeCanvas width={width} height={live?930:sim?850:height} style={live?{position:'absolute',top:990}:sim?{position:'absolute',top:1070}:undefined} dpr={dpr} shadows camera={{near:.045,far:180,fov:60}} gl={settings}><FilmCamera time={t} split={sim}/><Stage time={t}/></ThreeCanvas>}
  {visible&&<AbsoluteFill style={{pointerEvents:'none',background:'linear-gradient(180deg,#02040744,transparent 17%,transparent 80%,#02040766)'}}/>}
  {live&&<div style={{position:'absolute',top:140,left:65,right:85,background:'#101923f5',border:'1px solid #bec8cd44',overflow:'hidden',borderRadius:5}}><div style={{padding:'15px 22px',...small,color:'#e6bb65'}}>MEDICAL SHELTER <span style={{float:'right',color:'#e6b49a'}}>● LIVE</span></div><div style={{height:697}}><Sequence from={150} durationInFrames={126} layout="none"><OffthreadVideo src={staticFile('last-light/medical-live.mp4')} muted style={{width:'100%',height:'100%',objectFit:'contain'}}/></Sequence></div><div style={{padding:'17px 22px',fontSize:36,fontWeight:700,textAlign:'center',color:'#f0c190'}}>HELP. THE POWER IS FAILING.</div></div>}
  {t>=9.2&&t<11.8&&<div style={{position:'absolute',left:65,right:85,top:165,...small,color:gold}}>ONE RESERVE. TWO SECTIONS.</div>}
  {t>=12&&t<13.3&&<div style={{position:'absolute',left:65,top:165}}><div style={{...small,color:gold}}>YOUR EXPLORATION COMPANION</div><div style={{fontSize:73,fontWeight:700,marginTop:10}}>WANGDOO</div></div>}
  {t>=13.3&&t<14.2&&<div style={{position:'absolute',left:65,top:165,...small,color:gold}}>TWO CHARGES · ONE WING SLOT</div>}
  {t>=14.2&&t<19.7&&<div style={{position:'absolute',left:65,top:165,...small,color:blue}}>SCOUT WING · CURIOSITY</div>}
  {t>=18&&t<19.4&&<div style={{position:'absolute',left:65,right:85,top:1350,fontSize:29,fontWeight:700,color:blue,textAlign:'center'}}>MOVEMENT · SIDE PASSAGE</div>}
  {t>=39&&t<39.7&&<div style={{position:'absolute',left:65,top:165,...small,color:gold}}>ONE CHARGE LEFT</div>}
  {sim&&<div style={{position:'absolute',left:65,right:85,top:200,height:775,border:'1px solid #c1d2df66',overflow:'hidden'}}><Sequence from={simA?1674:1770} durationInFrames={72} layout="none"><OffthreadVideo src={staticFile(simA?'hero-v2/possibility-shield.mp4':'hero-v2/possibility-boost.mp4')} muted style={{width:'100%',height:'100%',objectFit:'contain'}}/></Sequence></div>}
  {sim&&<div style={{position:'absolute',left:65,top:1100,...small,color:'#d5cdbc',padding:'7px 12px',background:'#090e14cf'}}>NOW · YOUR LAST LIGHT IS FAILING</div>}
  {t>=55.8&&t<61.4&&<Branding/>}
  {t>=61.4&&t<63&&<Branding tagline/>}
  {t>=63&&t<68.2&&<Choice/>}
  {line&&visible&&<div style={{position:'absolute',top:sim?990:live?1510:t>=63?1650:1570,left:65,right:85,fontSize:sim?39:45,fontWeight:700,lineHeight:1.22,textAlign:'center',textWrap:'balance',textShadow:'0 3px 10px #000,0 2px 3px #000',background:'#071018cb',padding:'11px 15px',borderRadius:7}}>{line.text}</div>}
  {!(getInputProps() as {still?:boolean}).still&&<Audio src={staticFile('last-light/master.mp3')}/>}
 </AbsoluteFill>;
};

export const MedicalLive:React.FC=()=>{const s=useCurrentFrame()/30,{width,height}=useVideoConfig(),dpr=usePixelDensity();return<ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.045,far:180}} gl={settings}><FilmCamera time={s} live/><Stage time={8+s*.1} live/></ThreeCanvas>;};
export const LastLightPossibility:React.FC<{kind:SimKind}>=({kind})=>{const s=useCurrentFrame()/30,{width,height}=useVideoConfig(),dpr=usePixelDensity(),shield=kind==='shield';return<AbsoluteFill style={{background:'#030609',color:pearl,fontFamily:'Studio Sans'}}><FilmFonts/><ThreeCanvas width={width} height={height} dpr={dpr} shadows camera={{near:.045,far:180}} gl={settings}><FilmCamera time={s} simulation={kind}/><Stage time={s} simulation={kind}/></ThreeCanvas><div style={{position:'absolute',left:38,right:38,top:24,padding:'12px 16px',background:'#080e16dc'}}><div style={{fontSize:26,letterSpacing:1.3,fontWeight:700,color:shield?gold:'#ffc08e'}}>{shield?'A':'B'} · POSSIBLE OUTCOME</div><div style={{fontSize:37,fontWeight:700,marginTop:6}}>{shield?'SHIELD — STAY AND HELP':'BOOST — RUN FOR YOUR SHIP'}</div></div><div style={{position:'absolute',left:40,right:40,bottom:26,padding:'10px 14px',background:'#080e16dc',fontSize:28,fontWeight:700,textAlign:'center'}}>{shield?'Temporary light. Try the shelter door.':s<1.8?'Wangdoo flies to the escape release.':'Route open. You still have to run.'}</div></AbsoluteFill>;};
export const ShieldPossibility:React.FC=()=><LastLightPossibility kind="shield"/>;
export const BoostPossibility:React.FC=()=><LastLightPossibility kind="boost"/>;
