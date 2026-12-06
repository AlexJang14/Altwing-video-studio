import React from 'react';import{AbsoluteFill,OffthreadVideo,Sequence,Img,Audio,staticFile,useCurrentFrame,getInputProps}from'remotion';import{FilmFonts}from'../cinematic/Overlays';
const pearl='#f7f2e6',gold='#e6bb65',cyan='#45d9ff';
export function WingPromo(){const t=useCurrentFrame()/30;return <AbsoluteFill style={{background:'#101216',fontFamily:'Studio Sans',color:pearl}}><FilmFonts/>
 <Sequence from={0} durationInFrames={180}><OffthreadVideo muted src={staticFile('wing-trap/promo-wangdoo-6s.mp4')} style={{width:'100%',height:'100%',objectFit:'cover'}}/></Sequence>
 {t<6&&<><AbsoluteFill style={{background:'linear-gradient(180deg,#02040799,transparent 46%)'}}/><div style={{position:'absolute',left:65,right:115,top:200,fontSize:73,lineHeight:1.05,fontWeight:700,color:t<3?pearl:gold}}>{t<3?<>WANGDOO HAS<br/>HIS WING.</>:<>WHAT COULD<br/>YOURS BE?</>}</div></>}
 {t>=6&&t<11&&<><div style={{position:'absolute',left:62,right:115,top:130}}><div style={{fontSize:26,fontWeight:700,color:cyan,letterSpacing:1.6}}>REAL ALTWING WEBSITE</div><div style={{fontSize:65,fontWeight:700,marginTop:18,lineHeight:1.1}}>{t<8.5?'EXPLORE ENGINEERING.':'TRY REAL CHALLENGES.'}</div></div>
 <div style={{position:'absolute',left:62,right:115,top:430,bottom:290,border:'1px solid #60543b',overflow:'hidden',background:'#1b1e24'}}>
 <Sequence from={180} durationInFrames={75}><OffthreadVideo muted src={staticFile('wing-trap/product/altwing-find-my-wing-action.mp4')} startFrom={8} style={{width:'100%',height:'100%',objectFit:'cover'}}/></Sequence>
 <Sequence from={255} durationInFrames={75}><OffthreadVideo muted src={staticFile('wing-trap/product/altwing-lost-sensor-capture.mp4')} startFrom={12} style={{width:'100%',height:'100%',objectFit:'contain'}}/></Sequence></div>
 <div style={{position:'absolute',left:62,right:115,top:1660,fontSize:30,fontWeight:700,color:gold,textAlign:'center'}}>{t<8.5?'FIND MY WING · MAKE YOUR OWN CHOICES':'LOST SENSOR LAB · TEST YOUR THINKING'}</div></>}
 <Sequence from={330} durationInFrames={120}><OffthreadVideo muted src={staticFile('wing-trap/promo-wangdoo-6s.mp4')} style={{width:'100%',height:'100%',objectFit:'cover'}}/><AbsoluteFill style={{background:'linear-gradient(180deg,#101216f5 0%,#101216ec 36%,#10121644 70%,#101216d9 100%)'}}/>
 <Img src={staticFile('wing-trap/product/official-altwing-wordmark.png')} style={{position:'absolute',left:288,top:170,width:460}}/>
 <div style={{position:'absolute',left:70,right:115,top:390,fontSize:68,lineHeight:1.08,fontWeight:700,textAlign:'center'}}>EVERYONE HAS<br/>THEIR OWN WINGS.</div>
 <div style={{position:'absolute',left:70,right:115,top:1470,textAlign:'center'}}><div style={{fontSize:54,fontWeight:700,color:cyan}}>START AT ALTWING.ORG</div><div style={{fontSize:33,fontWeight:700,color:gold,marginTop:22,letterSpacing:1.6}}>FREE TO EXPLORE</div></div></Sequence>
 {!(getInputProps() as {still?:boolean}).still&&<Audio src={staticFile('wing-trap/promo-master.m4a')}/>}
 </AbsoluteFill>;}
