/** Actual exported expression geometry must survive both default hiding and activation. */
import fs from 'node:fs';import assert from 'node:assert/strict';import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {loadImage} from '@napi-rs/canvas';
import {applyPlush,type Emotion} from '../../src/duality/face';
Object.assign(globalThis,{self:globalThis,createImageBitmap:async(b:Blob)=>loadImage(Buffer.from(await b.arrayBuffer()))});
const b=fs.readFileSync('public/duality/wangdoo-duality.glb');
const root=(await new Promise<any>((r,j)=>new GLTFLoader().parse(new Uint8Array(b).buffer,'',r,j))).scene as THREE.Group;
const samples:any[]=[];
for(const emotion of ['happy','curious','surprised','afraid','determined','relieved'] as Emotion[]){
 applyPlush(root,{p:[0,0,0],yaw:0,pose:{headPitch:-.18,headYaw:.35,headRoll:.04},expression:emotion},69.5,emotion);
 const opened=!['happy','relieved'].includes(emotion);
 for(const side of ['L','R']){
  const open=root.getObjectByName('WangEyeOpen'+side)!,smile=root.getObjectByName('WangEyeSmile'+side)!,brow=root.getObjectByName('WangBrow'+side)!;
  assert.equal(open.visible,opened);assert.equal(smile.visible,!opened);assert.equal(brow.visible,opened);
  const mesh=root.getObjectByName(opened?'WangEyeButton'+side:'WangEyeCrescent'+side) as THREE.Mesh;
  const size=new THREE.Box3().setFromObject(mesh,true).getSize(new THREE.Vector3());
  assert(size.toArray().every(Number.isFinite));
  assert(size.x>.015&&size.y>.010&&size.z>.001,`Collapsed ${emotion}/${side} eye: ${size.toArray()}`);
  assert(mesh.scale.toArray().every(s=>s>.0001),`Export flattened ${mesh.name} child transform`);
  if(opened){const s=new THREE.Box3().setFromObject(brow,true).getSize(new THREE.Vector3());assert(s.length()>.025,'Collapsed brow geometry');}
  samples.push({emotion,side,visibleGeometry:mesh.name,worldExtentMetres:size.toArray()});
 }
}
const report={status:'PASS',method:'Actual exported glTF loaded through Three.js, six activated expressions, both eyes, finite nonzero rendered-mesh bounds; catches flattened child transforms',samples};
fs.mkdirSync('work/duality',{recursive:true});fs.writeFileSync('work/duality/face-validation.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
