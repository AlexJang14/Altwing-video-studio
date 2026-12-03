import{ramp}from'../characters/performance';
export{updateWingControls,SLOT,type WingKind,type WingControls}from'../wingReveal/wingRig';
import{type WingControls}from'../wingReveal/wingRig';
export const SCOUT_SPENT=19.65;
export function realWingControls(t:number):WingControls{return{kind:t>=12.9&&t<39.4?'scout':null,lid:ramp(t,13.0,13.4)*(1-ramp(t,39.0,39.45)),carriage:ramp(t,13.35,13.95)*(1-ramp(t,38.6,39.0)),unfold:ramp(t,14.0,15.5)*(1-ramp(t,38.05,38.65)),energy:ramp(t,15.25,15.8)*(1-ramp(t,19.35,19.7)),charges:t<SCOUT_SPENT?2:1,flow:t};}
export function simulationControls(kind:'shield'|'boost',s:number):WingControls{return{kind,lid:ramp(s,0,.2),carriage:ramp(s,.12,.4),unfold:ramp(s,.3,.70),energy:ramp(s,.65,.9),charges:s<.8?1:0,flow:s};}
export const chargeState=(t:number)=>({charges:t<SCOUT_SPENT?2:1,spent:t<SCOUT_SPENT?0:1});
