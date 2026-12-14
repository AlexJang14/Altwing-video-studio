import React,{useMemo} from 'react';import * as THREE from 'three';
import {Box,Orb,Ring}from'../geometry';import{Plate}from'../rescue/World';import{StaticBatch}from'../rescue/StaticBatch';import{ramp,type V3}from'../characters/performance';import{Collection,Standard}from'./Factory';
const colors=['#f4c85b','#70ccbb','#bd9be2','#ee8d76','#7fb5ed','#a6cc69'];
function Citizen({t,index}:{t:number;index:number}){const side=index%2?1:-1,walk=ramp((t+index*.6)%12,0,11),x=side*(1.05+(index%3)*.70),z=9.0-(index%4)*1.25-walk*2.1,phase=t*4+index;
 return <group name={'OriginalBlockVisitor'+index} position={[x,0,z]} rotation={[0,Math.PI,0]}>
 <Box p={[0,.57,0]} s={[.32,.39,.22]} color={colors[index%colors.length]}/><Box p={[0,.92,0]} s={[.27,.28,.27]} color={['#c9956a','#d9b795','#7b5345'][index%3]}/>
 {[-1,1].map(s=><group key={s}><group position={[s*.23,.69,0]} rotation={[Math.sin(phase+s)*.14,0,0]}><Box p={[0,-.14,0]} s={[.12,.31,.14]} color={colors[index%colors.length]}/></group><group position={[s*.09,.38,0]} rotation={[Math.sin(phase+s)*.13,0,0]}><Box p={[0,-.17,0]} s={[.13,.35,.15]} color="#24364f"/></group><Box p={[s*.09,.045,.015]} s={[.16,.09,.22]} color="#273848"/></group>)}
 <Standard p={[0,.66,-.19]} scale={.52}/></group>;}
function Shops(){return <StaticBatch cacheKey="wing-city-original-colorful-architecture">
 <Box p={[0,-.38,10]} s={[23,.65,31]} color="#4b698a"/><Box p={[0,-.10,10]} s={[21,.20,29]} color="#78ad67"/><Box p={[0,.001,8]} s={[5.8,.002,23]} color="#f4df94"/>
 {[-1,1].map(side=>[0,1,2,3].map(i=><group key={side+':'+i} position={[side*(5.9+(i%2)*1.5),0,3.6+i*5]}>
 <Box p={[0,1.45,0]} s={[3.7,2.9,3.7]} color={colors[(i+(side+1)*2)%colors.length]}/><Box p={[0,3.0,0]} s={[3.95,.20,3.95]} color="#fff1c5"/><Box p={[-side*1.88,1.25,0]} s={[.07,1.35,2.0]} color="#234b68"/>
 <Box p={[-side*1.92,2.25,0]} s={[.08,.10,2.2]} color="#f8d16d"/>{[-1,1].map(s=><Box key={s} p={[s*.8,2.1,1.87]} s={[.95,.75,.04]} color="#87c8dc"/>)}
 </group>))}
 {[-1,1].map(s=><Box key={'tower'+s} p={[s*2.7,1.8,-2.4]} s={[1.10,3.6,1.7]} color="#eac86a"/>)}<Box p={[0,3.35,-2.4]} s={[6.5,.5,1.7]} color="#eac86a"/><Box p={[0,4.8,-2.8]} s={[3.8,2.5,2.5]} color="#7bc7b7"/><Box p={[0,7.1,-2.8]} s={[2.4,2.1,2.2]} color="#efcf71"/><Box p={[0,8.3,-2.8]} s={[2.8,.30,2.5]} color="#faf1ce"/>
 {[-1,1].map(s=><group key={s}><Box p={[s*2.5,1.7,-1.4]} s={[1.1,3.4,.35]} color="#76beb5"/><Box p={[s*10.0,.4,8]} s={[.18,.8,27]} color="#fbdf9b"/></group>)}
 <Box p={[0,3.55,-1.45]} s={[4,.3,.35]} color="#fff1c1"/>
 {[3,8,13,18].map(z=>[-1,1].map(s=><group key={z+':'+s}><Box p={[s*3.6,.30,z]} s={[1.2,.6,1.2]} color="#e8cf87"/><Box p={[s*3.6,1.15,z]} s={[.19,1.3,.19]} color="#806440"/><Orb p={[s*3.6,1.95,z]} s={[.82,.90,.82]} color="#67a56b" rough={1}/></group>))}
 <Box p={[-8,-.40,29]} s={[7,.8,5]} color="#94bd73"/><Box p={[8,-.40,29]} s={[7,.8,5]} color="#e8ba66"/>
 </StaticBatch>;}
function Planet(){return <group position={[-23,-8,-43]}><mesh><icosahedronGeometry args={[21,3]}/><meshStandardMaterial color="#458cce" roughness={1} flatShading/></mesh>{[-1,1].map((s,i)=><mesh key={s} position={[s*6,6+i*3,19.4-i*.8]} scale={[1.25,.70,.065]} rotation={[0,0,s*.3]}><icosahedronGeometry args={[5.8,1]}/><meshStandardMaterial color="#92c574" flatShading roughness={1}/></mesh>)}<Ring p={[0,0,0]} radius={23} tube={.13} color="#93d9f0" glow={.15}/></group>;}
export function City({t}:{t:number}){return <group name="OriginalWingCityBrightDistrict"><Shops/><Planet/>
 <Plate text="WING CITY" position={[0,7.15,-1.64]} size={[2.25,.48]} color="#243c55" bg="#f6d581"/>
 <Plate text="FIND YOUR PERFECT WING" position={[0,4.65,-1.46]} size={[4.8,.42]} color="#183c54" bg="#fbefbd"/>
 <Plate text="ONCE MATCHED, NEVER CHANGE YOUR WING." position={[0,2.65,-1.27]} size={[4.05,.38]} color="#172b49" bg="#f8d673"/>
 <group position={[0,0,9]} scale={.85}><Collection welcome/></group>
 {[0,1,2,3,4,5,6,7,8,9].map(i=><Citizen key={i} t={t} index={i}/>)}
 <group name="OriginalExplorationCraft" position={[2.8,.40,2.7]} rotation={[0,-.5,0]}><Box s={[1.25,.55,2.1]} color="#e8dec5"/><Box p={[0,.40,-.1]} s={[.92,.45,.85]} color="#244f6b"/><Box p={[0,.65,-.1]} s={[1.04,.12,1.0]} color="#f6d77e"/>{[-1,1].map(s=><Box key={s} p={[s*.95,-.10,.3]} s={[.8,.2,1.0]} color="#70b8b5"/>)}</group>
 </group>;}
