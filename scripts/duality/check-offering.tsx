/** Inspect actual rendered React/Three geometry, not a duplicate prop formula. */
import React from 'react';import fs from 'node:fs';import assert from 'node:assert/strict';import * as THREE from 'three';
import Renderer from '@react-three/test-renderer';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OldWing} from '../../src/duality/Stage';
import {applyPresence,creatureBlocking} from '../../src/duality/creatureMotion';
Object.assign(globalThis,{IS_REACT_ACT_ENVIRONMENT:true});
const bytes=fs.readFileSync('public/last-light/original-shadow-creature.glb');
const creature=(await new Promise<any>((r,j)=>new GLTFLoader().parse(new Uint8Array(bytes).buffer,'',r,j))).scene as THREE.Group;
const renderer=await Renderer.create(<OldWing time={60.3}/>),samples:any[]=[],errors:any[]=[];let checks=0,minFloor=Infinity;
for(let f=1809;f<=1995;f+=2){
 const t=f/30;await renderer.update(<OldWing time={t}/>);const scene=renderer.scene.instance as THREE.Scene;scene.updateMatrixWorld(true);applyPresence(creature,creatureBlocking(t),t);
 const prop=scene.children[0]!,inv=prop.matrixWorld.clone().invert();
 for(const name of ['OfferingUpper','OfferingFore']){
  const m=creature.getObjectByName(name) as THREE.Mesh,p=m.geometry.attributes.position as THREE.BufferAttribute,v=new THREE.Vector3();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld).applyMatrix4(inv);checks++;if(Math.hypot(v.x,v.z)<.145&&Math.abs(v.y)<.023)errors.push({at:t,name,point:v.toArray()});}
 }
 if(t>=63.7){const box=new THREE.Box3().setFromObject(prop,true);minFloor=Math.min(minFloor,box.min.y);if(box.min.y<-.002)errors.push({at:t,kind:'prop below floor',minY:box.min.y});}
 if(f%6===3)samples.push({at:t,prop:prop.position.toArray()});
}
await renderer.unmount();
const report={status:errors.length?'FAIL':'PASS',method:'Actual React/Three old-Wing prop and actual loaded creature arm geometry. Sampled forearm/upper-arm vertices checked against the circular module volume; settled prop full mesh bounds checked against floor. Palm/finger support contact is intentional and excluded. This is not arbitrary triangle collision proof.',checks,minimumSettledPropY:minFloor,errors:errors.slice(0,30),samples};
fs.writeFileSync('work/duality/offering-validation.json',JSON.stringify(report,null,2));console.log(JSON.stringify({...report,samples:samples.length}));assert.equal(errors.length,0,'Visible offering geometry requires correction');
