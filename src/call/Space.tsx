import React,{useState,useEffect,useLayoutEffect} from 'react';import * as THREE from 'three';import {useThree} from '@react-three/fiber';import {staticFile,delayRender,continueRender,cancelRender} from 'remotion';
const stars=(()=>{let seed=481;const a=[];for(let i=0;i<1600;i++){seed=seed*16807%2147483647;const z=2*(seed/2147483647)-1;seed=seed*16807%2147483647;const a0=seed/2147483647*Math.PI*2,r=Math.sqrt(1-z*z);a.push(r*Math.cos(a0)*430,z*430,r*Math.sin(a0)*430);}return new Float32Array(a);})();
const vertex=`varying vec3 N;varying vec3 W;varying vec2 V;void main(){V=uv;N=normalize(mat3(modelMatrix)*normal);W=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(W,1.);}`;
const surface=`uniform sampler2D albedoMap;varying vec3 N;varying vec3 W;varying vec2 V;
void main(){vec3 n=normalize(N),sun=normalize(vec3(-.7,.8,-1.));float day=smoothstep(-.12,.45,dot(n,sun));vec3 albedo=texture2D(albedoMap,V).rgb;float rim=pow(1.-max(0.,dot(n,normalize(cameraPosition-W))),3.5);vec3 color=albedo*(.035+.90*day)+vec3(.04,.15,.25)*rim*day;gl_FragColor=vec4(color,1.);}`;
const Planet:React.FC=()=>{
 const [map,setMap]=useState<THREE.Texture|null>(null),[handle]=useState(()=>delayRender('Load original baked planetary albedo')),{gl,scene,camera}=useThree();
 useEffect(()=>{let active=true;new THREE.TextureLoader().load(staticFile('call/original-planet.png'),tex=>{tex.colorSpace=THREE.SRGBColorSpace;if(active)setMap(tex);},undefined,cancelRender);return()=>{active=false;};},[]);
 useLayoutEffect(()=>{if(!map)return;const id=requestAnimationFrame(()=>{gl.render(scene,camera);continueRender(handle);});return()=>cancelAnimationFrame(id);},[map,gl,scene,camera,handle]);
 return map?<mesh position={[-44,-56,44]}><sphereGeometry args={[68,96,64]}/><shaderMaterial vertexShader={vertex} fragmentShader={surface} uniforms={{albedoMap:{value:map}}}/></mesh>:null;
};
export const CallSpace:React.FC=()=> <><color attach="background" args={['#03070d']}/><points><bufferGeometry><bufferAttribute attach="attributes-position" args={[stars,3]}/></bufferGeometry><pointsMaterial size={.25} color="#b6c9dd" sizeAttenuation/></points><Planet/></>;
