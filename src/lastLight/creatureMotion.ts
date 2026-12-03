import *as THREE from'three';import{ramp,blendV,type V3,smooth}from'../characters/performance';import{travel}from'../fakeSOS/motion';import{CHASE_C}from'./worldState';
export type CreaturePose={p:V3;yaw:number;phase:number;speed:number;fear:number;feet?:V3[]};
const Y=new THREE.Vector3(0,1,0);
const paths=new Map<string,THREE.CatmullRomCurve3>();
function route(t:number,path:V3[],start:number,end:number,fixedYaw?:number):CreaturePose{const a=travel(t,path,start,end,'run'),key=JSON.stringify(path);if(!paths.has(key))paths.set(key,new THREE.CatmullRomCurve3(path.map(p=>new THREE.Vector3(...p))));const curve=paths.get(key)!,length=curve.getLength(),oldCycle=length/Math.max(1,Math.round(length/1.20)),distance=a.phase/(Math.PI*2)*oldCycle,cycle=length/Math.max(1,Math.round(length/.85));const point=(d:number)=>{const u=THREE.MathUtils.clamp(d/length,0,1),p=curve.getPointAt(u),v=curve.getTangentAt(u);if(d<0)p.addScaledVector(v,d);if(d>length)p.addScaledVector(v,d-length);return{p,yaw:fixedYaw??Math.atan2(v.x,v.z)};};const feet=Array.from({length:4},(_,i)=>{const side=i%2?-1:1,front=i<2?1:-1,offset=i===0||i===3?0:.5,phase=distance/cycle+offset,k=Math.floor(phase),q=phase-k,swing=q>.54,u=(q-.54)/.46,stamp=point((k-offset+.23)*cycle+(swing?smooth(u)*cycle:0)),v=stamp.p.clone().add(new THREE.Vector3(side*.52,0,front*.45).applyAxisAngle(Y,stamp.yaw));v.y+=swing?.15*Math.sin(Math.PI*u)**2:0;return v.toArray()as V3;});return{p:a.p,yaw:fixedYaw??a.yaw,phase:distance/cycle*Math.PI*2,speed:a.gait,fear:0,feet};}

export function creatureBlocking(t:number):CreaturePose{
 if(t<1.05)return{p:[3.9,0,-2.6],yaw:-Math.PI/2,phase:0,speed:0,fear:0};
 if(t<3.5){const a=route(t,[[3.9,0,-2.6],[1.1,0,-1.6],[2.65,0,-2.5]],1.05,3.5);a.fear=ramp(t,2.13,2.30)*(1-ramp(t,3.1,3.5));return a;}
 if(t<19.0)return route(t,[[2.65,0,-2.5],[4.0,0,-2.6],[4.0,0,7.8],[4.1,0,8.5]],3.5,19);
 if(t<22.85)return route(t,[[4.1,0,8.5],[3.0,0,8.5],[1.85,0,8.3]],19.0,22.85);
 if(t<24.5){const a=route(t,[[1.85,0,8.3],[3.35,0,8.5],[4.25,0,8.5]],23.02,24.5,-Math.PI/2);a.fear=ramp(t,23.0,23.15);return a;}
 if(t<27)return route(t,[[4.25,0,8.5],[3.2,0,8.5]],24.5,27);
 if(t<39)return route(t,CHASE_C,27,39);
 if(t<45.8)return{p:[-.15,0,28.9],yaw:.02,phase:0,speed:0,fear:.6};
 const a=route(t,[[-.15,0,28.9],[-1.35,0,31.0],[-1.4,0,31.65],[-1.4,0,32.7]],45.8,69.84);a.yaw=.25;a.fear=0;return a;
}
export function simulationCreature(kind:'shield'|'boost',s:number):CreaturePose{if(kind==='shield'){const a=s<.75?route(s,[[-.65,0,31.25],[-.65,0,31.63]],0,.75,0):route(s,[[-.65,0,31.63],[-.65,0,30.80]],.75,1.30,0);a.fear=ramp(s,.8,1.15);return a;}return route(s,[[-1.4,0,32.0],[-1.4,0,32.2]],0,2.4,.10);}
/** Four planted feet, two articulated segments per limb, all driven by traveled distance. */
export function applyCreature(root:THREE.Group,c:CreaturePose){root.position.set(...c.p);root.rotation.set(0,c.yaw,0);const body=root.getObjectByName('CreatureBody')!;body.position.y=.025*Math.sin(c.phase*2)*c.speed+.07*c.fear;body.rotation.x=-.07*c.fear;body.rotation.z=.035*Math.sin(c.phase)*c.speed;
 for(let i=0;i<4;i++){const side=i%2?-1:1,front=i<2?1:-1,phase=c.phase/(Math.PI*2)+(i===0||i===3?0:.5),q=phase-Math.floor(phase),swing=q>.53,u=(q-.53)/.47,z=.52*front+(.27-q*.52)*c.speed+(swing?.52*smooth(u)*c.speed:0),y=swing?.16*Math.sin(Math.PI*u)**2:0,hip=new THREE.Vector3(side*.29,1.09,front*.40).applyEuler(body.rotation).add(body.position),toe=c.feet?new THREE.Vector3(...c.feet[i]).sub(new THREE.Vector3(...c.p)).applyAxisAngle(Y,-c.yaw):new THREE.Vector3(side*.52,y,z),v=toe.clone().sub(hip),distance=Math.min(1.3399,Math.max(.03,v.length())),axis=v.clone().normalize(),pole=new THREE.Vector3(side,.15,front*.30);pole.addScaledVector(axis,-pole.dot(axis)).normalize();const L=.67,cos=distance/(2*L),knee=hip.clone().addScaledVector(axis,distance*.5).addScaledVector(pole,L*Math.sqrt(Math.max(0,1-cos*cos)));const upper=root.getObjectByName('CreatureUpper'+i)!,lower=root.getObjectByName('CreatureLower'+i)!,foot=root.getObjectByName('CreatureToe'+i)!;const aim=(o:THREE.Object3D,a:THREE.Vector3,b:THREE.Vector3)=>{const d=b.clone().sub(a);o.position.copy(a).add(b).multiplyScalar(.5);o.quaternion.setFromUnitVectors(Y,d.normalize());o.scale.set(1,a.distanceTo(b),1);};aim(upper,hip,knee);aim(lower,knee,toe.clone().add(new THREE.Vector3(0,.055,0)));foot.position.copy(toe).add(new THREE.Vector3(0,.03,0));foot.rotation.x=.12*Math.sin(c.phase+i)*c.speed*Math.min(1,toe.y/.08);}
 root.updateMatrixWorld(true);
}
