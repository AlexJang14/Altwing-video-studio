import fs from 'node:fs';import assert from 'node:assert/strict';import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {loadImage} from '@napi-rs/canvas';
import {applyPlush} from '../../src/call/face';import {applyPerson} from '../../src/reset/rig';import {blocking} from '../../src/call/motion';
Object.assign(globalThis,{self:globalThis,createImageBitmap:async(b:Blob)=>loadImage(Buffer.from(await b.arrayBuffer()))});
async function load(path:string){const b=fs.readFileSync(path);return(await new Promise<any>((r,j)=>new GLTFLoader().parse(new Uint8Array(b).buffer,'',r,j))).scene as THREE.Group;}
const w=await load('public/call/wangdoo-coherent.glb'),a=await load('public/last-light/astronaut-tailored.glb');const samples:any[]=[];
for(const t of [12.8,13.22,17.6,26.7,27.2,66.9,67.1,67.52,68.9]){
 const b=blocking(t);applyPerson(a,b.a);applyPlush(w,t>=66?b.other:b.w,t);
 const item:any={at:t};
 if(b.contact){const n=a.getObjectByName('AstroGrip'+b.contact.side);item.kind=b.contact.kind;item.gripExists=!!n;if(n){const p=n.getWorldPosition(new THREE.Vector3());item.grip=p.toArray();item.target=b.contact.target;item.error=p.distanceTo(new THREE.Vector3(...b.contact.target));}}
 if(t>=66){let minX=Infinity,maxX=-Infinity;const p=new THREE.Vector3();w.traverse(o=>{if(!(o as THREE.Mesh).isMesh||!o.visible)return;const m=o as THREE.Mesh;const pos=m.geometry.attributes.position;for(let i=0;i<pos.count;i+=3){p.fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld);minX=Math.min(minX,p.x);maxX=Math.max(maxX,p.x);}});item.glassSideMinimumX=minX;item.tip=w.getObjectByName('GreetingTipR')!.getWorldPosition(new THREE.Vector3()).toArray();}
 samples.push(item);
}
const failures=samples.filter(x=>(x.kind&&(!x.gripExists||x.error>.008))||(x.glassSideMinimumX!==undefined&&x.glassSideMinimumX<-.003));
assert.equal(failures.length,0,JSON.stringify(failures));
for(const t of [67.1,67.52]){const x=samples.find(x=>x.at===t);assert(x.glassSideMinimumX>=-.003&&x.glassSideMinimumX<.008,'Actual flipper surface must approach glass at both taps');assert(Math.abs(x.tip[0])<.005,'Rig marker must meet glass');}
fs.writeFileSync('work/call/contact-measurements.json',JSON.stringify({status:'PASS',method:'Actual GLB world positions for grips and visible mesh vertices; sampled frames, not full arbitrary mesh collision proof',samples},null,2));console.log(JSON.stringify(samples));
