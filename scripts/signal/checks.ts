import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import{execFileSync}from'node:child_process';
import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {loadImage} from '@napi-rs/canvas';
import {applyPlush} from '../../src/call/face';import {applyPerson} from '../../src/reset/rig';import {prepareMaterials,updateBackWings,BACK_ANCHOR} from '../../src/signal/Characters';import{blocking,GREETING,REPEAT,CUTS,camera}from'../../src/signal/motion';
Object.assign(globalThis,{self:globalThis,createImageBitmap:async(b:Blob)=>loadImage(Buffer.from(await b.arrayBuffer()))});
const hash=(v:Uint8Array|string)=>crypto.createHash('sha256').update(v).digest('hex'),dir='work/signal';fs.mkdirSync(dir,{recursive:true});
async function load(path:string){const b=fs.readFileSync(path);return(await new Promise<any>((r,j)=>new GLTFLoader().parse(new Uint8Array(b).buffer,'',r,j))).scene as THREE.Group;}
const preferred='5ba43e446bac94e503bf54b9830c8c03a8f32e23',asset='public/call/wangdoo-coherent.glb';assert.equal(hash(fs.readFileSync(asset)),hash(execFileSync('git',['show',preferred+':'+asset],{maxBuffer:30e6})));
for(const path of['src/call/face.ts','src/reset/rig.ts'])assert.equal(hash(fs.readFileSync(path)),hash(execFileSync('git',['show',preferred+':'+path])),'Original animation implementation changed');
const original=await load(asset),body=await load('public/signal/wangdoo-preferred-organic-locked.glb'),kit=await load('public/signal/wangdoo-back-wings.glb'),a=await load('public/last-light/astronaut-tailored.glb');
kit.position.set(...BACK_ANCHOR);kit.name='WangdooBackWingRoot';body.getObjectByName('WangBody')!.add(kit);prepareMaterials(kit);const invariant=[];
for(const t of[0,13.1,13.52,16,18,23.6,24.8,38.2,39.5,57.1,57.52,59,68.7]){
 const b=blocking(t),pose=t>=55?b.other:b.w;applyPlush(original,pose,t);applyPlush(body,pose,t);
 const mesh0=original.getObjectByName('WangHeroSurface') as THREE.Mesh,mesh1=body.getObjectByName('WangHeroSurface') as THREE.Mesh;
 const before=hash(new Uint8Array(mesh1.geometry.attributes.position.array.buffer));updateBackWings(kit,{deploy:1,power:1,core:1});
 const position0=hash(new Uint8Array(mesh0.geometry.attributes.position.array.buffer)),position1=hash(new Uint8Array(mesh1.geometry.attributes.position.array.buffer));assert.equal(position0,position1);assert.equal(before,position1,'Back deployment changed organic mesh');
 for(const side of['L','R'])assert.deepEqual(body.getObjectByName('WangWing'+side)!.quaternion.toArray(),original.getObjectByName('WangWing'+side)!.quaternion.toArray());
 invariant.push({t,allOrganicVertexPositionsByteEqual:true,flipperControlQuaternionsIdentical:true,backDeploymentDidNotModifyOrganicGeometry:true});
}
for(const s of['L','R']){let n=kit.getObjectByName('BackShoulder'+s)!;while(n.parent){assert(!/^WangWing/.test(n.name));n=n.parent;}}
const contacts:any[]=[];
for(const t of[GREETING,GREETING+.42,26.8,27.2,REPEAT,REPEAT+.42]){
 const b=blocking(t);applyPerson(a,b.a);applyPlush(body,t>=55?b.other:b.w,t);updateBackWings(kit,t>=55?b.otherWing:b.wing);const x:any={t};
 if(b.contact){const p=a.getObjectByName('AstroGrip'+b.contact.side)!.getWorldPosition(new THREE.Vector3());x.kind=b.contact.kind;x.error=p.distanceTo(new THREE.Vector3(...b.contact.target));x.target=b.contact.target;x.actual=p.toArray();}
 if(t>=55){const skin=body.getObjectByName('WangHeroSurface') as THREE.Mesh,p=new THREE.Vector3();let min=Infinity;for(let i=0;i<skin.geometry.attributes.position.count;i++){p.fromBufferAttribute(skin.geometry.attributes.position,i).applyMatrix4(skin.matrixWorld);min=Math.min(min,p.x);}x.organicMinimumX=min;x.greetingMarker=body.getObjectByName('GreetingTipR')!.getWorldPosition(new THREE.Vector3()).toArray();}
 contacts.push(x);
}
const extents:any[]=[];for(const d of[0,.25,.5,.75,1]){applyPlush(body,{p:[0,0,0],yaw:0,pose:{wingL:.025,wingR:.025}},8);updateBackWings(kit,{deploy:d,power:0,core:0});const box=new THREE.Box3().setFromObject(kit);extents.push({deploy:d,min:box.min.toArray(),max:box.max.toArray(),width:box.max.x-box.min.x});}
let closestCrew={t:0,distance:Infinity};const steps:any[]=[];for(let frame=0;frame<2100;frame++){const t=frame/30,b=blocking(t);if(t>=10.5){const distance=Math.hypot(b.w.p[0]-b.a.p[0],b.w.p[2]-b.a.p[2]);if(distance<closestCrew.distance)closestCrew={t,distance};}for(const k of['w','a','other']as const){assert(b[k].p.every(Number.isFinite));assert(Number.isFinite(b[k].yaw));}assert(b.wing.deploy>=0&&b.wing.deploy<=1);if(t>=68.25)assert.equal(b.wing.core,b.otherWing.core);if(frame&&t>10.5){const prev=blocking((frame-1)/30);for(const k of['w','a']as const){const dist=new THREE.Vector3(...b[k].p).distanceTo(new THREE.Vector3(...prev[k].p));if(dist>.13)steps.push({frame,t,actor:k,jump:dist});}}const c=camera(t);assert(c.p.every(Number.isFinite));}
const report={preferredCommit:preferred,preferredSHA256:hash(fs.readFileSync(asset)),bodyAndFlippers:'Exact original buffers/material definitions; identical sampled deformed organic positions and flipper quaternions',invariant,contacts,backWingExtents:extents,unexpectedRootSteps:steps,closestCrewRootSeparation:closestCrew,scope:'Actual loaded GLB and runtime pose measurements, sampled geometry; not a continuous arbitrary-triangle collision certification'};
fs.writeFileSync(dir+'/model-motion-validation.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
assert(contacts.filter(x=>x.kind).every(x=>x.error<.008),'Hand contact error');assert(contacts.filter(x=>x.organicMinimumX!==undefined).every(x=>x.organicMinimumX>=-.003&&x.organicMinimumX<.008),'Natural flipper must touch, not cross, glass');assert.equal(steps.length,0,'Unexpected root step');assert(closestCrew.distance>.60,'Crew root separation too close; inspect and correct staging');assert(extents.at(-1).width>1.6,'Broad rear wing silhouette');
