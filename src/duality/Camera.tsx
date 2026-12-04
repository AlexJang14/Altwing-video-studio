import React,{useLayoutEffect} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {ramp,blendV,type V3} from '../characters/performance';
import {blocking} from './motion';
import {offeringPoint} from './creatureMotion';
export type Shot={p:V3;look:V3;fov:number};
export function camera(t:number):Shot{
 const b=blocking(t),w=b.w.p,a=b.a.p;
 if(t<1.45)return{p:[-.15,.88,31.80],look:[-1.10,.61,33.6],fov:46};
 if(t<4)return{p:[-1.9,.83,32.65],look:[-.50,.96,31.10],fov:65};
 if(t<7.3)return{p:[1.95,1.35,a[2]+3.2],look:[-.12,.90,a[2]-.6],fov:68};
 if(t<11)return{p:[-1.9,1.2,a[2]-2.1],look:[-.05,.95,a[2]+1.5],fov:68};
 if(t<15.8)return{p:[w[0]+.58,.76,w[2]+1.47],look:[w[0],.51,w[2]],fov:43};
 if(t<19)return{p:[w[0]+.88,.93,w[2]+1.6],look:[w[0]+.09,.73,w[2]-.05],fov:50};
 if(t<24.7){const u=ramp(t,19.3,24.4),angle=.12-2.74*u,dist=1.65+.85*u;return{p:[w[0]+1.86*Math.tanh(Math.sin(angle)*dist/1.86),.76+.19*u,w[2]+Math.cos(angle)*dist],look:[w[0],.48,w[2]-.07],fov:48+9*u};}
 if(t<28)return{p:[-1.95,1.13,w[2]-2.1],look:[.35,.82,w[2]+2.8],fov:69};
 if(t<30.6)return{p:[a[0]+1.38,1.18,a[2]+3.5],look:[a[0]-.35,.9,a[2]-1.25],fov:73};
 if(t<33)return{p:[a[0]-1.25,1.85,a[2]+2.4],look:[a[0]-.25,.80,a[2]-.7],fov:73};
 if(t<35.7)return{p:[a[0]-1.25,1.65,a[2]+2.4],look:[a[0]-.25,.80,a[2]-.7],fov:73};
 if(t<39)return{p:[-2.04,1.20,a[2]+2.6],look:[a[0]-.15,.88,a[2]-1.5],fov:72};
 if(t<42.4)return{p:[-1.85,1.36,30.1],look:[.65,1.0,32.10],fov:61};
 if(t<45.3)return{p:[.55,.88,32.65],look:[-1.05,.62,31.1],fov:51};
 if(t<48)return{p:[-1.85,1.35,32.40],look:[-.55,1.0,29.35],fov:67};
 if(t<51)return{p:[-.02,.88,33.15],look:[-1.05,.55,31.1],fov:50};
 if(t<54.6)return{p:[-2.30,2.30,26.20],look:[.65,.80,31.20],fov:103};
 if(t<56)return{p:[-1.65,1.0,31.65],look:[-.85,.90,29.9],fov:71};
 if(t<58.2)return{p:[.62,1.00,32.70],look:[-1.15,.65,33.8],fov:50};
 if(t<60.3)return{p:[-1.90,.85,33.20],look:[-.7,1.30,31.95],fov:55};
 if(t<62.3){const p=offeringPoint(t);return{p:[p[0]-.30,p[1]+.33,p[2]+.94],look:[p[0],p[1]+.04,p[2]],fov:44};}
 if(t<63.0)return{p:[-1.62,.76,34.62],look:[-1.10,.49,33.98],fov:45};
 if(t<64)return{p:[-.72,.68,32.15],look:[-1.06,.12,32.92],fov:52};
 const u=ramp(t,64,69.8);return{p:blendV([.30,1.15,31.90],[-.24,.84,32.23],u),look:[-1.07,.44,33.35],fov:57-5*u};
}
export const FilmCamera:React.FC<{time:number}>=({time})=>{const{camera:c}=useThree();useLayoutEffect(()=>{const s=camera(time);c.position.set(...s.p);c.up.set(0,1,0);c.lookAt(...s.look);(c as THREE.PerspectiveCamera).fov=s.fov;c.near=.045;c.far=110;c.updateProjectionMatrix();},[c,time]);return null;};
