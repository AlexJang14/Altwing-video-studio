import * as THREE from 'three';
import {ramp} from '../characters/performance';
export {realWingControls,simulationControls,chargeState,SCOUT_SPENT} from '../lastLight/wingRig';
export type {WingKind,WingControls} from '../lastLight/wingRig';
import type {WingKind,WingControls} from '../lastLight/wingRig';
export const SLOT:[number,number,number]=[0,.46,-.245];
export function updateWingControls(root:THREE.Group,c:WingControls){
  for(let i=0;i<4;i++){
    const iris=root.getObjectByName('HubIris'+i)!;
    iris.rotation.z=i*Math.PI/2+c.lid*.70;
    iris.position.set(.036*c.lid*Math.cos(i*Math.PI/2),.036*c.lid*Math.sin(i*Math.PI/2),-.071-.008*c.lid);
  }
  for(const kind of ['scout','boost','shield'] as WingKind[]){
    const module=root.getObjectByName(kind+'Module');if(!module)continue;
    module.visible=c.kind===kind;
    for(const side of [-1,1]){
      const label=side<0?'L':'R',hinge=root.getObjectByName(kind+'Hinge'+label)!;
      hinge.position.set(side*(.12+.145*c.unfold),.040+.025*c.carriage,-.081-.025*c.carriage);
      hinge.rotation.set(0,side*(1-c.unfold)*.55,side*(-.90*(1-c.unfold)+.10*c.unfold));
      hinge.scale.setScalar(.16+.84*c.unfold);
      if(kind==='boost'){
        const jet=root.getObjectByName('BoostJet'+label)!;
        const power=ramp(c.flow,.72,.94)*(1-ramp(c.flow,1.95,2.12));
        jet.visible=power>.01;jet.scale.set(1,1,.25+.35*power);
        jet.traverse(o=>{if((o as THREE.Mesh).isMesh){const m=(o as THREE.Mesh).material as THREE.MeshBasicMaterial;m.opacity=power*(o.name.includes('Core')?.75:.45);m.blending=THREE.AdditiveBlending;m.depthWrite=false;}});
      }
      const link=root.getObjectByName(kind+'CarrierLink'+label);
      if(link){link.scale.set((.12+.145*c.unfold)/.265,(.040+.025*c.carriage)/.065,1);link.position.z=.025*(1-c.carriage);}
      for(let j=0;j<(kind==='boost'?1:3);j++){
        const panel=root.getObjectByName(kind+'Leaf'+label+j);
        if(panel)panel.rotation.z=side*(j-1)*.27*c.unfold;
      }
    }
    module.traverse(o=>{
      if(!(o as THREE.Mesh).isMesh)return;
      const materials=Array.isArray((o as THREE.Mesh).material)?(o as THREE.Mesh).material:[(o as THREE.Mesh).material];
      for(const m of materials as THREE.MeshStandardMaterial[])if(/Trace|Lens|Inlay/.test(m.name))m.emissiveIntensity=.12+c.energy*(.75+.12*Math.sin(c.flow*11));
    });
  }
  for(let i=0;i<2;i++){
    const led=root.getObjectByName('ChargeLED'+i) as THREE.Mesh;
    if(led){const m=led.material as THREE.MeshStandardMaterial;m.color.set(i<c.charges?'#e6bb65':'#30343b');m.emissive.set(i<c.charges?'#a57932':'#000000');m.emissiveIntensity=i<c.charges?.8:0;}
  }
  root.updateMatrixWorld(true);return c;
}
