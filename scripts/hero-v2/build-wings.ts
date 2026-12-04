import * as THREE from 'three';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import fs from 'node:fs';
import {updateWingControls,type WingKind} from '../../src/heroV2/wingRig';
class FileReaderNode{result:any=null;onloadend:any=null;readAsArrayBuffer(b:Blob){b.arrayBuffer().then(v=>{this.result=v;this.onloadend?.();});}readAsDataURL(b:Blob){b.arrayBuffer().then(v=>{this.result=`data:${b.type};base64,${Buffer.from(v).toString('base64')}`;this.onloadend?.();});}}
Object.assign(globalThis,{FileReader:FileReaderNode});
const material=(name:string,color:string,metalness=.28,roughness=.38,emissive='#000000')=>new THREE.MeshStandardMaterial({name,color,metalness,roughness,emissive,emissiveIntensity:.45});
const navy=material('Satin navy modular shell','#26384d'),edge=material('Warm precision edge','#ebc083',.32,.38,'#ad631f'),dark=material('Circular hub graphite','#282e38',.35,.45);
const cyan=material('Scout cyan Trace','#75daf0',.12,.38,'#45b9d6'),orange=material('Boost orange Trace','#ffcc8c',.18,.35,'#ff9a49'),gold=material('Shield gold Trace','#e6bb65',.3,.4,'#ae8b47'),violet=material('Shield Light Lens','#adc2ff',.12,.35,'#809fff');
function group(n:string,p:THREE.Object3D,v:number[]=[0,0,0]){const g=new THREE.Group();g.name=n;g.position.set(...v as [number,number,number]);p.add(g);return g;}
function mesh(n:string,g:THREE.BufferGeometry,m:THREE.Material,p:THREE.Object3D,v:number[]=[0,0,0]){const a=new THREE.Mesh(g,m);a.name=n;a.position.set(...v as [number,number,number]);a.castShadow=true;a.receiveShadow=true;p.add(a);return a;}
function stroke(n:string,pts:number[][],m:THREE.Material,p:THREE.Object3D,r=.002){return mesh(n,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(v=>new THREE.Vector3(...v))),40,r,7,false),m,p);}
function leaf(length:number,width:number,side:number){
  const positions:number[]=[],indices:number[]=[],n=32,a=24;
  for(let j=0;j<=n;j++){
    const u=j/n,w=width*Math.sin(Math.PI*u)**.65+.0015,t=.018*Math.sin(Math.PI*u)**.65+.001;
    for(let i=0;i<=a;i++){const th=i/a*Math.PI*2;positions.push(side*(u*length),-.065*u*u+w*Math.cos(th),-.012*u+t*Math.sin(th));}
  }
  for(let j=0;j<n;j++)for(let i=0;i<a;i++){const v=j*(a+1)+i;if(side>0)indices.push(v,v+a+1,v+1,v+1,v+a+1,v+a+2);else indices.push(v,v+1,v+a+1,v+1,v+a+2,v+a+1);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));g.setIndex(indices);g.computeVertexNormals();return g;
}
const rig=new THREE.Group();rig.name='WingAttachmentRig';
const ring=mesh('Integrated circular deployment collar',new THREE.TorusGeometry(.102,.009,12,80),navy,rig,[0,0,-.066]);
for(let i=0;i<4;i++){
  const g=group('HubIris'+i,rig);
  const l=mesh('Rounded iris petal'+i,leaf(.065,.022,1),navy,g,[-.030,0,0]);
  l.rotation.z=0;
}
mesh('Circular centre lens',new THREE.SphereGeometry(.018,24,16),gold,rig,[0,0,-.086]).scale.z=.3;
for(let i=0;i<2;i++){
  const ledmat=material('Reserve charge indicator'+i,'#e6bb65',.2,.4,'#b07e36');
  mesh('ChargeLED'+i,new THREE.SphereGeometry(.013,20,14),ledmat,rig,[(i-.5)*.043,-.122,-.065]).scale.set(1,.72,.4);
}
for(const kind of ['scout','boost','shield'] as WingKind[]){
  const module=group(kind+'Module',rig),accent=kind==='scout'?cyan:kind==='boost'?orange:gold;
  for(const side of [-1,1]){
    const label=side<0?'L':'R',hinge=group(kind+'Hinge'+label,module);
    const link=group(kind+'CarrierLink'+label,module);
    stroke(kind+'CurvedCarrier'+label,[[side*.040,.018,-.070],[side*.135,.043,-.092],[side*.265,.065,-.106]],navy,link,.012);
    stroke(kind+'CarrierInlay'+label,[[side*.044,.023,-.080],[side*.135,.048,-.103],[side*.262,.069,-.116]],accent,link,.0017);
    mesh(kind+'RoundedJoint'+label,new THREE.SphereGeometry(.025,24,16),navy,hinge);
    const count=kind==='boost'?1:3;
    for(let j=0;j<count;j++){
      const f=group(kind+'Leaf'+label+j,hinge,[side*j*.014,j*.012,-j*.011]);
      const L=kind==='scout'?.31-j*.035:kind==='shield'?.285-j*.025:.295,W=kind==='shield'?.077:.051;
      mesh(kind+'SculptedPanel'+label+j,leaf(L,W,side),navy,f);
      stroke(kind+'WarmSeam'+label+j,Array.from({length:32},(_,i)=>{const u=.05+.90*i/31;return[side*u*L,-.065*u*u-W*Math.sin(Math.PI*u)**.65,-.012*u];}),edge,f,.0018);
      stroke(kind+'Inlay'+label+j,Array.from({length:26},(_,i)=>{const u=.15+.63*i/25;return[side*u*L,-.065*u*u,-.012*u-.020*Math.sin(Math.PI*u)**.65];}),accent,f,.0017);
      if(j===0){
        const e=group(kind==='scout'?'ScoutEmitter'+label:kind==='shield'?'ShieldEmitter'+label:'BoostEngineBase'+label,f,[side*(L*.86),-.065*.86*.86,-.012*.86-.020]);
        mesh(kind+'Lens'+label,new THREE.SphereGeometry(kind==='shield'?.025:.013,24,16),kind==='shield'?violet:accent,e).scale.z=.45;
      }
    }
    if(kind==='boost'){
      const pod=group('BoostPod'+label,hinge,[side*.22,-.070,-.023]);
      const engine=mesh('BoostRoundedEngine'+label,new THREE.CapsuleGeometry(.031,.080,8,28),navy,pod);engine.rotation.x=Math.PI/2;
      mesh('BoostNozzleRim'+label,new THREE.TorusGeometry(.026,.004,8,32),orange,pod,[0,0,-.070]);
      const emit=group('BoostEmitter'+label,pod,[0,0,-.073]);
      mesh('BoostCeramicNozzle'+label,new THREE.CylinderGeometry(.023,.028,.018,24),dark,emit).rotation.x=Math.PI/2;
      mesh('BoostNozzleInlay'+label,new THREE.SphereGeometry(.017,20,14),orange,emit,[0,0,-.012]).scale.z=.25;
      const jet=group('BoostJet'+label,emit,[0,0,-.014]);
      for(const [name,r1,r2,color,opacity] of [['Outer',.028,.002,'#ff8a37',.45],['Core',.012,.001,'#ffe8ba',.75]] as const){
        const m=new THREE.MeshBasicMaterial({name:'Boost jet '+name,color,transparent:true,opacity,depthWrite:false,toneMapped:false,side:THREE.DoubleSide});
        const flame=mesh('BoostJet'+name+label,new THREE.CylinderGeometry(r1,r2,1,24,1,true),m,jet,[0,0,-.5]);flame.rotation.x=Math.PI/2;
      }
    }
  }
}
const animations:THREE.AnimationClip[]=[];
for(const kind of ['scout','boost','shield'] as WingKind[]){
  const samples=new Map<string,{t:number[];p:number[];q:number[];s:number[]}>();
  for(let f=0;f<=90;f++){
    const t=f/30;updateWingControls(rig,{kind,lid:Math.min(1,t/.4),carriage:Math.min(1,Math.max(0,(t-.2)/.6)),unfold:Math.min(1,Math.max(0,(t-.6)/1.2)),energy:1,charges:1,flow:t});
    rig.traverse(o=>{if(!o.name)return;const a=samples.get(o.name)??{t:[],p:[],q:[],s:[]};a.t.push(t);a.p.push(...o.position.toArray());a.q.push(...o.quaternion.toArray());a.s.push(...o.scale.toArray());samples.set(o.name,a);});
  }
  const tracks:THREE.KeyframeTrack[]=[];
  for(const[n,a]of samples)for(const[key,width,Ctor,path]of[['p',3,THREE.VectorKeyframeTrack,'position'],['q',4,THREE.QuaternionKeyframeTrack,'quaternion'],['s',3,THREE.VectorKeyframeTrack,'scale']]as const)if(a[key].some((v,i)=>Math.abs(v-a[key][i%width])>1e-6))tracks.push(new Ctor(n+'.'+path,a.t,a[key]));
  animations.push(new THREE.AnimationClip(kind+'-deploy',3,tracks));
}
updateWingControls(rig,{kind:null,lid:0,carriage:0,unfold:0,energy:0,charges:2,flow:0});
const ex=new GLTFExporter();fs.mkdirSync('public/hero-v2',{recursive:true});
fs.writeFileSync('public/hero-v2/wing-system.glb',Buffer.from(await ex.parseAsync(rig,{binary:true,onlyVisible:false,animations}) as ArrayBuffer));
for(const kind of ['scout','boost','shield']){
  const copy=rig.clone(true);for(const other of ['scout','boost','shield'])if(other!==kind)copy.getObjectByName(other+'Module')!.removeFromParent();
  const clips=animations.filter(c=>c.name===kind+'-deploy').map(c=>new THREE.AnimationClip(c.name,c.duration,c.tracks.filter(t=>!!copy.getObjectByName(t.name.split('.')[0]))));
  fs.writeFileSync(`public/hero-v2/${kind}-wing.glb`,Buffer.from(await ex.parseAsync(copy,{binary:true,onlyVisible:false,animations:clips}) as ArrayBuffer));
}
console.log('Circular modular kit + Scout/Boost/Shield curved Wing assets exported');
