import * as THREE from 'three';
import fs from 'node:fs';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {updateWingControls,type WingKind} from '../../src/duality/wingRig';
class FileReaderNode{result:any=null;onloadend:any=null;readAsArrayBuffer(b:Blob){b.arrayBuffer().then(v=>{this.result=v;this.onloadend?.();});}readAsDataURL(b:Blob){b.arrayBuffer().then(v=>{this.result=`data:${b.type};base64,${Buffer.from(v).toString('base64')}`;this.onloadend?.();});}}
Object.assign(globalThis,{FileReader:FileReaderNode});
const mat=(name:string,color:string,metalness=.4,roughness=.38,emissive='#000000')=>new THREE.MeshStandardMaterial({name,color,metalness,roughness,emissive,emissiveIntensity:.6});
const navy=mat('Duality sculpted navy shell','#1e3047'),dark=mat('Recessed graphite mechanism','#111a24'),steel=mat('Machined titanium','#71869a',.72,.32),edge=mat('Selected warm bevel','#e6ad70',.55,.4,'#6a3510');
const cyan=mat('Scout Inlay','#75d9f0',.2,.4,'#45b9d6'),orange=mat('Boost Inlay','#ffbd76',.3,.4,'#ff873a'),gold=mat('Shield Inlay','#e6bb65',.3,.4,'#b88837');
function group(n:string,p:THREE.Object3D,v:number[]=[0,0,0]){const o=new THREE.Group();o.name=n;o.position.set(...v as [number,number,number]);p.add(o);return o;}
function mesh(n:string,g:THREE.BufferGeometry,m:THREE.Material,p:THREE.Object3D,v:number[]=[0,0,0]){const o=new THREE.Mesh(g,m);o.name=n;o.position.set(...v as [number,number,number]);o.castShadow=o.receiveShadow=true;p.add(o);return o;}
function tube(n:string,pts:number[][],m:THREE.Material,p:THREE.Object3D,r=.002){return mesh(n,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(v=>new THREE.Vector3(...v))),32,r,8,false),m,p);}
function panel(L:number,W:number,side:number){
 const p:number[]=[],idx:number[]=[],rows=40,around=32;
 for(let j=0;j<=rows;j++){const u=j/rows,w=W*Math.sin(Math.PI*u)**.7+.001,t=.022*Math.sin(Math.PI*u)**.7+.001;
  for(let i=0;i<=around;i++){const a=i/around*Math.PI*2;p.push(side*L*u,-.070*u*u+w*Math.cos(a),-.020*u+t*Math.sin(a));}}
 for(let j=0;j<rows;j++)for(let i=0;i<around;i++){const a=j*(around+1)+i;if(side>0)idx.push(a,a+around+1,a+1,a+1,a+around+1,a+around+2);else idx.push(a,a+1,a+around+1,a+1,a+around+2,a+around+1);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();return g;
}
const rig=new THREE.Group();rig.name='WingAttachmentRig';
for(const kind of ['scout','boost','shield'] as WingKind[]){
 const mod=group(kind+'Module',rig),accent=kind==='scout'?cyan:kind==='boost'?orange:gold;
 for(const side of [-1,1]){
  const s=side<0?'L':'R',carrier=group(kind+'Carrier'+s,mod);
  mesh(kind+'CurvedCarriage'+s,new THREE.CapsuleGeometry(.026,.065,8,28),navy,carrier,[0,-.015,0]).rotation.z=side*.3;
  mesh(kind+'VisibleCaptivePin'+s,new THREE.CylinderGeometry(.025,.025,.052,28),steel,carrier).rotation.x=Math.PI/2;
  mesh(kind+'PinInset'+s,new THREE.CylinderGeometry(.016,.016,.056,28),dark,carrier).rotation.x=Math.PI/2;
  const latch=mesh(kind+'Latch'+s,new THREE.CapsuleGeometry(.006,.025,6,16),steel,carrier,[0,.024,-.031]);latch.rotation.z=Math.PI/2;
  const hinge=group(kind+'Hinge'+s,carrier);
  for(let j=0;j<(kind==='boost'?2:3);j++){
   const f=group(kind+'Leaf'+s+j,hinge,[0,j*.010,-j*.015]);
   const L=.335-j*.039,W=kind==='shield'?.080:.059;
   mesh(kind+'VolumetricSegment'+s+j,panel(L,W,side),navy,f);
   const track=(u:number,perimeter=false)=>[side*L*u,-.070*u*u+(perimeter?-W*Math.sin(Math.PI*u)**.7:0),-.020*u-.023*Math.sin(Math.PI*u)**.7];
   tube(kind+'Edge'+s+j,Array.from({length:33},(_,i)=>track(.06+.87*i/32,true)),edge,f,.0021);
   tube(kind+'EnergyInlay'+s+j,Array.from({length:33},(_,i)=>track(.14+.67*i/32)),accent,f,.0022);
   for(let k=0;k<2;k++)tube(kind+'PanelGroove'+s+j+k,Array.from({length:15},(_,i)=>{const u=.28+k*.25;return[side*L*(u+(i/14-.5)*.05),-.070*u*u+(i/14-.5)*W*1.4,-.020*u-.024*Math.sin(Math.PI*u)**.7];}),dark,f,.0014);
   if(j===0){const p=track(.83),e=group(kind==='scout'?'ScoutEmitter'+s:kind==='boost'?'BoostEmitter'+s:'ShieldEmitter'+s,f,p);
    mesh(kind+'TipLensRing'+s,new THREE.TorusGeometry(.015,.003,10,32),accent,e);
    mesh(kind+'TipLens'+s,new THREE.SphereGeometry(.011,24,16),accent,e).scale.z=.4;}
  }
  if(kind==='boost'){
   const pod=group('BoostEngine'+s,hinge,[side*.21,-.055,-.04]);
   mesh('BoostNozzleShell'+s,new THREE.CapsuleGeometry(.034,.072,8,28),navy,pod).rotation.x=Math.PI/2;
   mesh('BoostNozzleLip'+s,new THREE.TorusGeometry(.025,.005,10,32),orange,pod,[0,0,-.064]);
  }
 }
}
const clips:THREE.AnimationClip[]=[];
for(const kind of ['scout','boost','shield'] as WingKind[]){
 const samples=new Map<string,{times:number[];positions:number[];quats:number[]}>();
 for(let f=0;f<=120;f++){const t=f/30,u=THREE.MathUtils.smoothstep(t,.6,3.0);updateWingControls(rig,{kind,lid:Math.min(1,t/.5),carriage:u,unfold:u,energy:1,charges:1,flow:t});rig.traverse(o=>{const a=samples.get(o.name)??{times:[],positions:[],quats:[]};a.times.push(t);a.positions.push(...o.position.toArray());a.quats.push(...o.quaternion.toArray());samples.set(o.name,a);});}
 const tracks:THREE.KeyframeTrack[]=[];
 for(const[n,a]of samples){if(a.positions.some((v,i)=>Math.abs(v-a.positions[i%3])>1e-8))tracks.push(new THREE.VectorKeyframeTrack(n+'.position',a.times,a.positions));if(a.quats.some((v,i)=>Math.abs(v-a.quats[i%4])>1e-8))tracks.push(new THREE.QuaternionKeyframeTrack(n+'.quaternion',a.times,a.quats));}
 clips.push(new THREE.AnimationClip(kind+'-physical-deploy',4,tracks));
}
updateWingControls(rig,{kind:null,lid:0,carriage:0,unfold:0,energy:0,charges:2,flow:0});
const ex=new GLTFExporter();fs.mkdirSync('public/duality',{recursive:true});
fs.writeFileSync('public/duality/wing-system.glb',Buffer.from(await ex.parseAsync(rig,{binary:true,onlyVisible:false,animations:clips}) as ArrayBuffer));
for(const kind of ['scout','boost','shield'] as WingKind[]){const copy=rig.clone(true);for(const other of ['scout','boost','shield'])if(other!==kind)copy.getObjectByName(other+'Module')!.removeFromParent();fs.writeFileSync(`public/duality/${kind}-wing.glb`,Buffer.from(await ex.parseAsync(copy,{binary:true,onlyVisible:false,animations:clips.filter(c=>c.name.startsWith(kind)).map(c=>new THREE.AnimationClip(c.name,c.duration,c.tracks.filter(t=>!!copy.getObjectByName(t.name.split('.')[0]))))}) as ArrayBuffer));}
console.log('Actual curved segmented Wing assemblies exported, fixed-scale physical deployment clips included.');
