import{ramp,between,type V3}from'../characters/performance';
export const POWER_SWITCH=45.8,DOOR_LOCK=46.1,BLACK_AT=69.84;
export const MED_FRONT=35.0;
export const ESCAPE_BUTTON:V3=[2.54,1.23,30.3];
export type SafeField={id:string;p:[number,number];r:[number,number];power:number};
export const reserveFlicker=(t:number)=>{if(t<POWER_SWITCH)return .8;const q=(Math.sin(t*18.2)+.5*Math.sin(t*41.7))>1.15?1:.035;return q*(.48+.22*Math.sin(t*7.1)**2);};
export function safetyFields(t:number):SafeField[]{return[
 {id:'Dock threshold',p:[0,-2.4],r:[1.9,1.8],power:1-ramp(t,.75,.95)},
 {id:'Entry',p:[0,1.3],r:[2.0,1.9],power:ramp(t,2.12,2.20)*(1-ramp(t,3.2,3.4))},
 {id:'Scout shelter',p:[0,4.2],r:[2.1,1.75],power:1-ramp(t,26.8,27.0)},
 {id:'First safe light',p:[-.7,8.7],r:[1.4,1.9],power:ramp(t,23.0,23.10)*(1-ramp(t,27.25,27.42))},
 {id:'Middle',p:[0,15.5],r:[2.05,1.9],power:1-ramp(t,30.0,30.18)},
 {id:'Far corridor',p:[0,23.0],r:[2.0,1.9],power:1-ramp(t,34.0,34.18)},
 {id:'Medical approach',p:[.3,32.7],r:[2.25,2.25],power:1-ramp(t,POWER_SWITCH,POWER_SWITCH+.12)},
 {id:'Last reserve bulb',p:[1.42,34.1],r:[.76,.70],power:reserveFlicker(t)},
 ];}
export function fieldClearance(x:number,z:number,t:number){let v=Infinity;for(const f of safetyFields(t)){if(f.power<.45)continue;const q=Math.hypot((x-f.p[0])/f.r[0],(z-f.p[1])/f.r[1])-1;v=Math.min(v,q*Math.min(...f.r));}return v;}
export const switchState=(t:number)=>ramp(t,44.35,POWER_SWITCH);
export const medicalPower=(t:number)=>.23+.77*ramp(t,POWER_SWITCH,POWER_SWITCH+.55);
export const scanState=(t:number)=>({power:between(t,15.8,19.75,.25),z:4.3+9.5*ramp(t,15.8,19.5),movement:between(t,17.8,19.4,.25)});
export const CHASE_A:V3[]=[[-.1,0,9.2],[.4,0,12],[1.05,0,14],[1.05,0,16.6],[-.25,0,18.6],[-.35,0,21.2],[-.05,0,24],[.55,0,27],[1.05,0,30],[.95,0,32.8]];
export const CHASE_W:V3[]=CHASE_A.map(p=>[p[0]-.9,0,p[2]-.7]);
export const CHASE_C:V3[]=[[3.2,0,8.5],[1.4,0,9.1],[.65,0,10.2],[1.15,0,13.3],[1.15,0,16.5],[-.65,0,18.7],[-.75,0,21],[-.35,0,23.8],[.25,0,27],[-.15,0,28.9]];
export type Solid={name:string;p:V3;s:V3};
export const SOLIDS:Solid[]=[];
const solid=(name:string,p:V3,s:V3)=>SOLIDS.push({name,p,s});
// Main corridor, physical gaps for both service passages and the escape hatch.
solid('Left wall',[-2.78,1.50,15.5],[.18,3.0,40]);
for(const [a,b]of[[.65,7.0],[10.1,27.6],[30.9,35.0]])solid('Right wall '+a,[2.78,1.5,(a+b)/2],[.18,3,b-a]);
solid('Ceiling',[0,3.15,15.5],[5.75,.15,40]);
solid('Utility outer wall',[5.65,1.5,13.5],[.14,3,36]);
solid('Equipment A',[-1.15,.76,14.8],[1.05,1.52,2.2]);
solid('Equipment B',[.95,.74,20.5],[1.10,1.48,1.3]);
solid('Fallen cabinet',[-1.72,.43,25.3],[.72,.86,1.20]);
solid('Med front left',[-2.50,1.5,35.0],[.40,3,.18]);
solid('Med window sill',[-1.02,.36,35.0],[2.55,.72,.18]);
solid('Med window header',[-1.02,2.73,35.0],[2.55,.54,.18]);
solid('Med window glass',[-1.02,1.59,35.025],[2.55,1.74,.025]);
solid('Med central jamb',[.35,1.5,35.0],[.18,3,.18]);
solid('Med door leaf',[1.2,1.22,35.02],[1.50,2.44,.07]);
solid('Med door top',[1.2,2.77,35.0],[1.70,.46,.18]);
solid('Med right jamb',[2.38,1.5,35.0],[.86,3,.18]);
solid('Med rear wall',[0,1.5,41.3],[5.7,3,.16]);
solid('Med left wall',[-2.78,1.5,38.1],[.18,3,6.4]);
solid('Med right wall',[2.78,1.5,38.1],[.18,3,6.4]);
solid('Medical bed',[1.10,.56,38.80],[1.18,.70,2.42]);
solid('Privacy screen',[.70,1.15,37.15],[.60,1.75,.045]);
solid('Medical cabinet',[-2.2,.67,39.2],[.65,1.34,1.15]);
