import React, {useEffect, useLayoutEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {staticFile, delayRender, continueRender, cancelRender} from 'remotion';
import {ramp, between} from '../characters/performance';
import {moonOpening, orbitalPoint, antennaImpact, shipPoint} from './motion';

const textures = new Map<string, Promise<THREE.Texture>>();
export function useMoonTexture(file: string, color = true) {
  const {gl, scene, camera} = useThree();
  const [texture, setTexture] = useState<THREE.Texture | null>(null), [handle] = useState(() => delayRender('Load verified texture ' + file));
  useEffect(() => {
    let alive = true;
    if (!textures.has(file)) textures.set(file, new THREE.TextureLoader().loadAsync(staticFile('moon/' + file)).then(t => {t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; return t;}));
    textures.get(file)!.then(t => {if (alive) setTexture(t);}).catch(cancelRender);return () => {alive = false;};
  }, [file, color]);
  useLayoutEffect(() => {
    if (!texture) return;
    let second = 0;const first = requestAnimationFrame(() => {texture.needsUpdate = true;scene.updateMatrixWorld(true);gl.render(scene, camera);second = requestAnimationFrame(() => {gl.render(scene, camera);continueRender(handle);});});
    return () => {cancelAnimationFrame(first);cancelAnimationFrame(second);};
  }, [texture, handle, gl, scene, camera]);return texture;
}
export const MOON_R = 800, CAP = 1.02, PETALS = 12;
const spherePoint = (r: number, theta: number, phi: number) => new THREE.Vector3(r * Math.sin(theta) * Math.cos(phi), r * Math.sin(theta) * Math.sin(phi), r * Math.cos(theta));
export function lunarPatch(r: number, theta0: number, theta1: number, phi0: number, phi1: number, pivot = new THREE.Vector3(), rows = 56, columns = 32) {
  const positions: number[] = [], normals: number[] = [], uv: number[] = [], indices: number[] = [];
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= columns; i++) {
    const theta = theta0 + (theta1 - theta0) * j / rows, phi = phi0 + (phi1 - phi0) * i / columns;
    const p = spherePoint(r, theta, phi), n = p.clone().normalize();
    positions.push(p.x - pivot.x, p.y - pivot.y, p.z - pivot.z); normals.push(n.x, n.y, n.z);
    uv.push(.5 + Math.atan2(n.x, n.z) / (2 * Math.PI), .5 + Math.asin(n.y) / Math.PI);
  }
  for (let j = 0; j < rows; j++) for (let i = 0; i < columns; i++) {const a = j * (columns + 1) + i, b = a + columns + 1; indices.push(a, b, a + 1, a + 1, b, b + 1);}
  const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));g.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));g.setIndex(indices);g.computeBoundingSphere();return g;
}
function crustEdge(phi: number, pivot: THREE.Vector3) {
  const vs: number[] = [], ids: number[] = [];
  for (let j = 0; j <= 64; j++) for (const r of [MOON_R, MOON_R - 19]) {const p = spherePoint(r, .002 + (CAP - .002) * j / 64, phi).sub(pivot);vs.push(...p.toArray());}
  for (let j = 0; j < 64; j++) {const a = j * 2;ids.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);}
  const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3));g.setIndex(ids);g.computeVertexNormals();return g;
}
function Petal({i, opening, material}: {i: number; opening: number; material: THREE.Material}) {
  const innerMaterial = useMemo(() => {const m = material.clone() as THREE.MeshStandardMaterial;m.side = THREE.BackSide;m.color.set('#a4a5a3');return m;}, [material]);
  const parts = useMemo(() => {
    const phi = (i + .5) * 2 * Math.PI / PETALS, a = i * 2 * Math.PI / PETALS + .000002, b = (i + 1) * 2 * Math.PI / PETALS - .000002;
    const pivot = spherePoint(MOON_R, CAP, phi), axis = new THREE.Vector3(-Math.sin(phi), Math.cos(phi), 0);
    return {pivot, axis, outer: lunarPatch(MOON_R, .002, CAP, a, b, pivot), inner: lunarPatch(MOON_R - 19, .002, CAP, a, b, pivot), edges: [crustEdge(a, pivot), crustEdge(b, pivot)]};
  }, [i]);
  const q = new THREE.Quaternion().setFromAxisAngle(parts.axis, opening * (1 + .025 * Math.sin(i * 2.1)));
  return <group position={parts.pivot} quaternion={q} name={'LunarCrustHinge' + i}>
    <mesh geometry={parts.outer} material={material}/>
    <mesh geometry={parts.inner} material={innerMaterial}/>
    {parts.edges.map((g, k) => <mesh key={k} geometry={g}><meshStandardMaterial color="#48433d" roughness={.9} side={THREE.DoubleSide}/></mesh>)}
  </group>;
}
function Beam({from, to, radius = .65, startRadius, color = '#45d9ff', opacity = .8}: {from: THREE.Vector3; to: THREE.Vector3; radius?: number; startRadius?: number; color?: string; opacity?: number}) {
  const delta = to.clone().sub(from), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), delta.clone().normalize());
  return <mesh position={from.clone().add(to).multiplyScalar(.5)} quaternion={q}><cylinderGeometry args={[radius, startRadius ?? radius, delta.length(), 10]}/><meshBasicMaterial color={color} transparent opacity={opacity} depthWrite={startRadius === undefined}/></mesh>;
}
export {Beam};
function InternalLock({t}: {t: number}) {
  const opening = moonOpening(t), reveal = ramp(t, 20, 48), push = ramp(t, 56.8, 62.6), escape = ramp(t, 70, 73.8);
  const shadowReveal = ramp(t, 55.5, 57.5);
  const hardware = useMemo(() => Array.from({length: 48}, (_, i) => ({angle: i * 2 * Math.PI / 48, radius: i % 3 === 0 ? 587 : 536})), []);
  const membrane = useMemo(() => {
    const positions: number[] = [], ids: number[] = [], n = 64;
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
      const x = -335 + 670 * i / n, y = -335 + 670 * j / n, r = Math.hypot(x, y), side = x < 0 ? -1 : 1;
      const z = -340 + Math.exp(-((r / 350) ** 2)) * (140 * push + 145 * escape);
      positions.push(x + side * 330 * escape, y, z);
    }
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = -335 + 670 * (i + .5) / n, y = -335 + 670 * (j + .5) / n;
      if (Math.hypot(x, y) > 335 || i === n / 2 - 1) continue;
      const a = j * (n + 1) + i, b = a + n + 1;ids.push(a, a + 1, b, a + 1, b + 1, b);
    }
    const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));g.setIndex(ids);g.computeVertexNormals();return g;
  }, [push, escape]);
  return <group name="Original ancient lunar containment mechanism">
    {[620, 567, 475, 368].map((r, i) => <group key={r} rotation={[0, 0, (i % 2 ? 1 : -1) * opening * .075]}>
      <mesh position={[0, 0, 270 - i * 185]}><torusGeometry args={[r, 13 + i * 3, 12, 128]}/><meshStandardMaterial color={i % 2 ? '#615d51' : '#333b42'} roughness={.55} metalness={.72}/></mesh>
      <mesh position={[0, 0, 282 - i * 185]}><torusGeometry args={[r - 10, 1.4, 5, 128]}/><meshBasicMaterial color={i % 2 ? '#b59b72' : '#4aa4b3'}/></mesh>
    </group>)}
    <mesh position={[0, 0, -100]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[620, 340, 800, 96, 8, true]}/><meshStandardMaterial color="#25303a" roughness={.64} metalness={.65} side={THREE.BackSide}/></mesh>
    {Array.from({length: 24}, (_, i) => {
      const a = i * Math.PI / 12, from = new THREE.Vector3(600 * Math.cos(a), 600 * Math.sin(a), 260), to = new THREE.Vector3(340 * Math.cos(a), 340 * Math.sin(a), -440), delta = to.clone().sub(from);
      return <mesh key={'rib' + i} position={from.clone().add(to).multiplyScalar(.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), delta.clone().normalize())}><cylinderGeometry args={[5.5, 5.5, delta.length(), 10]}/><meshStandardMaterial color="#657079" metalness={.75} roughness={.47}/></mesh>;
    })}
    {hardware.map(({angle, radius}, i) => <group key={i} position={[Math.cos(angle) * radius, Math.sin(angle) * radius, 200]} rotation={[0, 0, angle]}>
      <mesh position={[0, 0, 0]}><boxGeometry args={[114, 29, 115]}/><meshStandardMaterial color={i % 3 ? '#30373c' : '#797060'} metalness={.68} roughness={.6}/></mesh>
      <mesh position={[0, 0, 58]}><boxGeometry args={[83, 2.2, 1.8]}/><meshBasicMaterial color={i % 4 ? '#60737c' : '#e4ad60'}/></mesh>
      <mesh position={[-47 * opening, 0, 45]}><boxGeometry args={[17, 23, 62]}/><meshStandardMaterial color="#a09a82" metalness={.8} roughness={.4}/></mesh>
    </group>)}
    <mesh position={[0, 0, -760]}><circleGeometry args={[360, 96]}/><meshBasicMaterial color={new THREE.Color('#030508').lerp(new THREE.Color('#435568'), shadowReveal)}/></mesh>
    <mesh geometry={membrane}><meshStandardMaterial color="#6b7c8a" transparent opacity={.56 - .32 * shadowReveal} roughness={.38} metalness={.55} side={THREE.DoubleSide} depthWrite={false}/></mesh>
    {Array.from({length: 13}, (_, i) => {
      const y = (i - 6) * 47, width = Math.sqrt(Math.max(10, 335 ** 2 - y ** 2)) * 2;
      const bulge = Math.exp(-((y / 350) ** 2)) * (140 * push + 145 * escape);
      return <group key={i} position={[0, y, -325 + bulge]} rotation={[.035 * push * Math.sin(i), .02 * push * Math.cos(i), .015 * push * Math.sin(t * .7 + i)]}>
        {[-1, 1].map(side => <group key={side} position={[side * (width / 4 + 330 * escape), 0, 0]} rotation={[0, side * escape * .32, side * escape * .08]}><mesh><boxGeometry args={[width / 2 - 2, 19, 22]}/><meshStandardMaterial color="#414b53" metalness={.68} roughness={.5}/></mesh><mesh position={[0, 0, 12]}><boxGeometry args={[width / 2 - 14, 1.2, 1.4]}/><meshBasicMaterial color={push > .3 ? '#c18a50' : '#566a72'}/></mesh></group>)}
      </group>;
    })}
    {/* A huge partial appendage, never a revealed full creature. Actual geometry advances. */}
    <group position={[35 * Math.sin(t * .36), 16 + 38 * push, -610 + 210 * push + 1100 * ramp(t, 71.15, 73.8)]} scale={[.95, .78, 1]} rotation={[.12 * escape, .10 * Math.sin(t * .23), .08 * Math.sin(t * .35)]}>
      <mesh scale={[1.6, 1.0, .42]}><sphereGeometry args={[110, 48, 32]}/><meshStandardMaterial color="#070b13" metalness={.42} roughness={.4}/></mesh>
      {[-1, 0, 1].map((side, i) => {
        const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(side * 70, 0, 0), new THREE.Vector3(side * 99, 85, 30), new THREE.Vector3(side * 108 + 20, 170, 76 + 24 * i), new THREE.Vector3(side * 110 + 28, 218, 35)]);
        return <mesh key={i} geometry={new THREE.TubeGeometry(curve, 30, 27 - 3 * i, 14, false)}><meshStandardMaterial color="#0c111c" metalness={.51} roughness={.38}/></mesh>;
      })}
    </group>
    <pointLight position={[0, 100, 300]} intensity={1800000 * reveal} color="#e8bf82" distance={1400} decay={2}/>
    <pointLight position={[300, -220, 60]} intensity={600000 * reveal} color="#4ba5c8" distance={900} decay={2}/>
    <pointLight position={[130, 180, -650]} intensity={1700000 * ramp(t, 55.5, 57)} color="#a7b6c9" distance={650} decay={2}/>
  </group>;
}
function Rock({p, radius, index, time}: {p: THREE.Vector3; radius: number; index: number; time: number}) {
  const geometry = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(1, 2), pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {const v = new THREE.Vector3().fromBufferAttribute(pos, i), n = .11 * Math.sin(v.x * 8 + index) * Math.cos(v.z * 9) + .06 * Math.sin(v.y * 19);v.multiplyScalar(1 + n);pos.setXYZ(i, v.x, v.y, v.z);}g.computeVertexNormals();return g;
  }, [index]);
  return <mesh geometry={geometry} position={p} scale={radius} rotation={[time * .08 + index, time * -.11 + index * 3, time * .13]}><meshStandardMaterial color={index % 2 ? '#69635b' : '#8b847a'} roughness={.96}/></mesh>;
}
export function Debris({t}: {t: number}) {
  const p = ramp(t, 24, 28), impact = antennaImpact(), hit = ramp(t, 30.3, 31.12);
  const small = hit < 1 ? impact.clone().add(new THREE.Vector3(-10 * (1 - hit), 5 * (1 - hit), -8 * (1 - hit))) : impact.clone().add(new THREE.Vector3((t - 31.12) * 9, (t - 31.12) * 4, (t - 31.12) * 10));
  return <>
    {t >= 22 && t < 31 && <Rock p={orbitalPoint(new THREE.Vector3(-21 + 42 * p, 4.4, -3.5))} radius={2.35} index={2} time={t}/>}
    {t >= 30.3 && t < 34 && <Rock p={small} radius={.21} index={3} time={t}/>}
    {t >= 38 && t < 42 && <Rock p={orbitalPoint(new THREE.Vector3(9.5 - (t - 38) * 2, 4.0, 3.4 - (t - 38) * .7))} radius={.32} index={5} time={t}/>}
    {t >= 22 && Array.from({length: 26}, (_, i) => {
      const phi = i * 2.39996, theta = .54 + (i % 5) * .08, initial = spherePoint(MOON_R + 6, theta, phi), elapsed = Math.max(0, t - 21.7 - (i % 6) * .2);
      const direction = initial.clone().normalize().add(new THREE.Vector3(Math.sin(i * 3) * .15, Math.cos(i * 2) * .12, .25));
      return <Rock key={i} p={initial.addScaledVector(direction, elapsed * (8 + i % 7 * 2))} radius={6 + (i % 4) * 4.8} index={i + 8} time={t}/>;
    })}
  </>;
}
export function Universe({t}: {t: number}) {
  const color = useMoonTexture('moon-color.jpg'), normal = useMoonTexture('moon-normal.png', false), height = useMoonTexture('moon-height.png', false), earth = useMoonTexture('earth-color.jpg');
  const outer = useMemo(() => lunarPatch(MOON_R, CAP, Math.PI - .001, 0, Math.PI * 2, new THREE.Vector3(), 120, 192), []);
  const material = useMemo(() => new THREE.MeshStandardMaterial({color: '#c4c0b8', map: color, normalMap: normal, normalScale: new THREE.Vector2(.8, .8), bumpMap: height, bumpScale: 3.2, roughness: .98}), [color, normal, height]);
  const star = useMemo(() => {
    const positions: number[] = [], colors: number[] = [];
    for (let i = 0; i < 1800; i++) {const u = ((Math.sin(i * 78.233 + 1) * 43758.5453) % 1 + 1) % 1, v = ((Math.sin(i * 12.9898 + 2) * 14371.14) % 1 + 1) % 1, a = u * Math.PI * 2, z = v * 2 - 1, r = Math.sqrt(1 - z * z);positions.push(90000 * r * Math.cos(a), 90000 * z, 90000 * r * Math.sin(a));const c = new THREE.Color().setHSL(.55 + .14 * Math.sin(i), .1, .38 + .40 * ((i * 17 % 29) / 29));colors.push(c.r, c.g, c.b);}
    const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));g.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));return g;
  }, []);
  const open = moonOpening(t), signal = ramp(t, 17.8, 19.3), beam = between(t, 17, 21.05, .25);
  if (!color || !normal || !height || !earth) return null;
  return <>
    <color attach="background" args={['#020408']}/><ambientLight intensity={.19}/><directionalLight position={[-5500, 3300, 8500]} intensity={3.5} color="#fff1d8"/><directionalLight position={[4500, -800, 0]} intensity={.11} color="#5b80af"/>
    <points geometry={star}><pointsMaterial size={75} vertexColors sizeAttenuation transparent opacity={.85}/></points>
    <group name="MoonMechanicalEnvironment">
    <mesh geometry={outer} material={material}/>
    {Array.from({length: PETALS}, (_, i) => <Petal key={i} i={i} opening={open} material={material}/>)}
    <InternalLock t={t}/>
    </group>
    {signal > .001 && <>
      <mesh position={[0, 0, Math.cos(CAP) * MOON_R + 1]}><torusGeometry args={[Math.sin(CAP) * MOON_R, 2.8, 6, 256]}/><meshBasicMaterial color="#52d9f4" transparent opacity={.9 * signal}/></mesh>
      {[.30, .52, .72].map((theta, i) => <mesh key={i} position={[0, 0, Math.cos(theta) * (MOON_R + 2)]} rotation={[0, 0, i * .26]}><torusGeometry args={[Math.sin(theta) * (MOON_R + 2), 1.1, 6, i % 2 ? 12 : 96]}/><meshBasicMaterial color="#45b9d4" transparent opacity={signal * (1 - ramp(t, 22, 24))}/></mesh>)}
    </>}
    {beam > 0 && <>
      <Beam from={shipPoint([1.15, .95, -.9], t)} to={new THREE.Vector3(0, 0, MOON_R + 4)} radius={.60} startRadius={.018} opacity={beam * .7}/>
      <mesh position={[0, 0, Math.sqrt(MOON_R ** 2 - (Math.sin(ramp(t, 17, 19) * .75) * MOON_R) ** 2) + 3]}><torusGeometry args={[Math.max(2, Math.sin(ramp(t, 17, 19) * .75) * MOON_R), 1.6, 5, 128]}/><meshBasicMaterial color="#6ff4ff" transparent opacity={beam * .9}/></mesh>
    </>}
    <mesh position={[2300, 10800, -30000]} rotation={[.10, .6 + t * .0004, -.12]}><sphereGeometry args={[2930, 128, 64]}/><meshStandardMaterial key={earth.uuid} map={earth} roughness={.92} metalness={0}/></mesh>
    <mesh position={[2300, 10800, -30000]}><sphereGeometry args={[2968, 64, 32]}/><shaderMaterial transparent depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.BackSide} vertexShader={'varying vec3 n; varying vec3 v; void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}'} fragmentShader={'varying vec3 n;varying vec3 v;void main(){float a=pow(1.-abs(dot(normalize(n),normalize(v))),3.);gl_FragColor=vec4(.16,.45,1.,a*.28);}'}/></mesh>
    <Debris t={t}/>
  </>;
}
