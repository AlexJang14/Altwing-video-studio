import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ramp, between} from '../characters/performance';
import {Astronaut} from '../lastLight/Characters';
import {Wangdoo} from './Rig';
import {useMoonTexture, Beam} from './World';
import {wangdooPose, astronautPose, heroPoint, heroQuaternion, connector, HATCH, TETHER, ORBIT, ORBIT_YAW, shipPose} from './motion';
const Y = new THREE.Vector3(0, 1, 0);
const panelCache = new Map<string, THREE.CanvasTexture>();
function panelTexture(title: string, text: string, color = '#45d9ff') {
  const key = title + text + color;if (panelCache.has(key)) return panelCache.get(key)!;
  const canvas = document.createElement('canvas');canvas.width = 1024;canvas.height = 512;
  const c = canvas.getContext('2d')!;c.fillStyle = '#0b1219';c.fillRect(0, 0, 1024, 512);
  c.strokeStyle = '#243b45';c.lineWidth = 2;for (let x = 0; x < 1024; x += 64) {c.beginPath();c.moveTo(x, 0);c.lineTo(x, 512);c.stroke();}for (let y = 0; y < 512; y += 64) {c.beginPath();c.moveTo(0, y);c.lineTo(1024, y);c.stroke();}
  c.fillStyle = '#e6bb65';c.font = 'bold 38px sans-serif';c.fillText(title, 52, 76);
  c.fillStyle = color;c.font = 'bold 62px sans-serif';text.split('\n').forEach((line, i) => c.fillText(line, 52, 170 + i * 82));
  c.strokeStyle = color;c.lineWidth = 6;c.beginPath();c.arc(810, 355, 88, .15, Math.PI * 1.85);c.stroke();c.beginPath();c.moveTo(720, 355);c.lineTo(900, 355);c.moveTo(810, 265);c.lineTo(810, 445);c.stroke();
  c.fillStyle = '#a0b0b2';c.font = '22px monospace';c.fillText('A-01 / EXPLORATION SYSTEMS', 52, 461);
  const texture = new THREE.CanvasTexture(canvas);texture.colorSpace = THREE.SRGBColorSpace;panelCache.set(key, texture);return texture;
}
function hullGeometry() {
  const cross = [[-5.5, .15, .18], [-4.65, 2.1, 1.25], [-3.2, 3.25, 1.8], [-1.0, 3.55, 1.95], [2.6, 3.5, 1.9], [4.7, 2.3, 1.5], [5.5, .8, .7]];
  const p: number[] = [], uv: number[] = [], ids: number[] = [], n = 64;
  for (let j = 0; j < cross.length; j++) for (let i = 0; i <= n; i++) {const a = i * 2 * Math.PI / n;p.push(cross[j][1] * Math.sin(a), 1.35 + cross[j][2] * Math.cos(a), cross[j][0]);uv.push(i / n * 3, j / 2);}
  for (let j = 0; j < cross.length - 1; j++) for (let i = 0; i < n; i++) {
    const a = j * (n + 1) + i, b = a + n + 1, x = p[a * 3], h = p[a * 3 + 1], z = (cross[j][0] + cross[j + 1][0]) / 2;
    if (j < 2 || x > 2.8 && h > .0 && h < 2.3 && z > -.1 && z < 2.8) continue;
    ids.push(a, b, a + 1, a + 1, b, b + 1);
  }
  const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));g.setIndex(ids);g.computeVertexNormals();return g;
}
function dishGeometry() {
  const p: number[] = [], ids: number[] = [], n = 48, rows = 16;
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= n; i++) {const r = .72 * j / rows, a = i * 2 * Math.PI / n;p.push(r * Math.cos(a), .3 * r * r, r * Math.sin(a));}
  for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) {const a = j * (n + 1) + i, b = a + n + 1;ids.push(a, b, a + 1, a + 1, b, b + 1);}
  const g = new THREE.BufferGeometry();g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));g.setIndex(ids);g.computeVertexNormals();return g;
}
function Rod({a, b, r = .035, color = '#89929a'}: {a: THREE.Vector3; b: THREE.Vector3; r?: number; color?: string}) {
  const d = b.clone().sub(a);return <mesh position={a.clone().add(b).multiplyScalar(.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(Y, d.clone().normalize())}><cylinderGeometry args={[r, r, d.length(), 14]}/><meshStandardMaterial color={color} metalness={.6} roughness={.45}/></mesh>;
}
function Antenna({t}: {t: number}) {
  const dish = useMemo(dishGeometry, []), damage = ramp(t, 31.12, 31.5) * (1 - ramp(t, 42.5, 43.25)), p = connector(t), restored = t >= 43.15;
  return <group name="External communications antenna and repair connector">
    <Rod a={new THREE.Vector3(3.15, 1.55, 1.6)} b={new THREE.Vector3(3.55, 2.94, 1.6)} r={.065}/>
    <mesh position={[3.55, 2.94, 1.6]} rotation={[.28 + damage * .4, .1, damage * .82]} geometry={dish}><meshStandardMaterial color="#b0aaa0" roughness={.49} metalness={.77} side={THREE.DoubleSide}/></mesh>
    {[0, 1, 2].map(i => {const a = i * Math.PI * 2 / 3;return <Rod key={i} a={new THREE.Vector3(3.55 + .65 * Math.cos(a), 3.05, 1.6 + .65 * Math.sin(a))} b={new THREE.Vector3(3.55, 3.68, 1.6)} r={.016}/>;})}
    <mesh position={[3.55, 3.69, 1.6]}><sphereGeometry args={[.065, 20, 12]}/><meshStandardMaterial color="#d6b975" metalness={.7} roughness={.38}/></mesh>
    <mesh position={[3.71, 2.30, 1.98]}><boxGeometry args={[.28, .30, .35]}/><meshStandardMaterial color="#253342" metalness={.58} roughness={.46}/></mesh>
    <mesh position={p} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[.052, .052, .17, 24]}/><meshStandardMaterial color="#cfa75f" metalness={.7} roughness={.4}/></mesh>
    <mesh position={p.clone().add(new THREE.Vector3(.14, 0, 0))} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[.018, .018, .10, 20]}/><meshStandardMaterial color="#c2c5c1" metalness={.75} roughness={.36}/></mesh>
    <mesh position={p.clone().add(new THREE.Vector3(.095, 0, 0))}><torusGeometry args={[.046, .008, 8, 28]}/><meshBasicMaterial color={restored ? '#8ee3a6' : damage > .5 ? '#ef7058' : '#45d9ff'}/></mesh>
    <Rod a={new THREE.Vector3(3.72, 2.12, 1.97)} b={p.clone().add(new THREE.Vector3(-.07, 0, 0))} r={.020} color="#182331"/>
    {restored && <pointLight position={[4, 2.4, 2]} color="#7affb7" intensity={1.6} distance={1.8}/>}
  </group>;
}
function Tether({t}: {t: number}) {
  if (t < 35.8 || t > 46.8) return null;
  const w = wangdooPose(t), q = heroQuaternion(w), socket = heroPoint(TETHER, t), back = new THREE.Vector3(0, 0, -1).applyQuaternion(q), side = new THREE.Vector3(1, 0, 0).applyQuaternion(q);
  const start = new THREE.Vector3(...HATCH), b = start.clone().add(new THREE.Vector3(.40, .20, 0)).addScaledVector(side, .75), c = new THREE.Vector3(...w.p).add(new THREE.Vector3(0, .47, 0)).addScaledVector(back, .92).addScaledVector(side, .82), d = socket.clone().addScaledVector(back, .30).addScaledVector(side, .26);
  const path = new THREE.CatmullRomCurve3([start, b, c, d, socket], false, 'centripetal');
  return <group name="Actual ship-to-Wangdoo safety tether"><mesh geometry={new THREE.TubeGeometry(path, 56, .010, 8, false)}><meshStandardMaterial color="#e6c77e" metalness={.2} roughness={.8}/></mesh><mesh position={socket}><sphereGeometry args={[.018, 16, 10]}/><meshStandardMaterial color="#c1b6a0" metalness={.7} roughness={.45}/></mesh></group>;
}
export function Spacecraft({t, interior}: {t: number; interior: boolean}) {
  const panel = useMoonTexture('original-titanium-panels.jpg'), hull = useMemo(hullGeometry, []), s = shipPose(t), w = wangdooPose(t), a = astronautPose(t);
  const hatch = ramp(t, 36.4, 37.3) * (1 - ramp(t, 47.3, 49.3));
  const status = t < 17 ? ['LUNAR MAPPING', 'CRATER 07\nSCOUT STANDBY', '#45d9ff'] : t < 19.4 ? ['SCOUT WING', 'SCANNING\nCRATER 07', '#45d9ff'] : t < 21.05 ? ['LUNAR RESPONSE', 'SIGNAL\nACCEPTED', '#8ee3a6'] : t < 31.12 ? ['SCAN STOPPED', 'SCAN OFF\nLINK HELD', '#e6bb65'] : t < 43.15 ? ['EXTERNAL ANTENNA', 'EARTH SIGNAL\nLOST', '#ef8a75'] : t < 63 ? ['UPLINK ONLINE', 'EARTH SIGNAL\nRESTORED', '#8ee3a6'] : ['LUNAR DEBRIS', 'DEBRIS VECTOR\nEARTH', '#ef8a75'];
  const screen = panelTexture(status[0], status[1], status[2]);
  if (!panel) return null;
  const bodyMat = <meshStandardMaterial color="#858988" map={panel} roughness={.64} metalness={.52} side={interior ? THREE.BackSide : THREE.FrontSide}/>;
  return <group position={ORBIT} rotation={[0, ORBIT_YAW, 0]}><group position={s.position} quaternion={s.q} name="A-01 lunar exploration craft">
    <mesh geometry={hull}>{bodyMat}</mesh>
    {/* Panoramic front canopy and structural ribs, with a real interior behind it. */}
    <mesh position={[0, 1.8, -3.65]} scale={[3.28, 1.75, 1.68]}><sphereGeometry args={[1, 48, 28]}/><meshStandardMaterial color="#49717f" transparent opacity={interior ? .035 : .17} metalness={.65} roughness={.18} side={THREE.DoubleSide} depthWrite={false}/></mesh>
    {[-2.9, -1.45, 0, 1.45, 2.9].map((x, i) => <Rod key={i} a={new THREE.Vector3(x, .20, -3.10)} b={new THREE.Vector3(x * .78, 3.05 - Math.abs(x) * .12, -3.85)} r={.045} color="#596369"/>)}
    <mesh position={[0, -.09, .4]} receiveShadow><boxGeometry args={[6.65, .18, 7.8]}/><meshStandardMaterial color="#323a40" map={panel} roughness={.87} metalness={.35}/></mesh>
    {[-2.4, -.9, .9, 2.4].map(x => <mesh key={x} position={[x, .007, .4]}><boxGeometry args={[.024, .008, 6.6]}/><meshStandardMaterial color="#b39b65" roughness={.6} metalness={.6}/></mesh>)}
    {[-1, 1].map(side => <group key={side}>
      {[0, 1, 2].map(i => side === 1 && i === 1 ? null : <mesh key={i} position={[side * 3.02, 1.42, side === 1 && i === 2 ? 3.45 : -.5 + i * 1.55]} rotation={[0, 0, side * -.12]}><boxGeometry args={[.12, 2.25, 1.28]}/><meshStandardMaterial color="#29343d" map={panel} roughness={.7} metalness={.5}/></mesh>)}
      <Rod a={new THREE.Vector3(side * 2.85, 2.95, -1.8)} b={new THREE.Vector3(side * 2.85, 2.95, 4)} r={.025} color="#b69b62"/>
      <mesh position={[side * 2.87, 2.88, .5]}><boxGeometry args={[.05, .035, 5.5]}/><meshBasicMaterial color="#e8ca94"/></mesh>
      <mesh position={[side * 2.15, .68, 4.50]} rotation={[0, 0, side * .14]}><cylinderGeometry args={[.61, .75, 1.8, 48]}/><meshStandardMaterial color="#303c48" roughness={.47} metalness={.68}/></mesh>
      <mesh position={[side * 2.1, 1.28, 4.80]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[.44, .07, 12, 48]}/><meshBasicMaterial color="#dcb67c"/></mesh>
      <mesh position={[side * 3.35, 1.45, 2.9]} rotation={[0, 0, side * -.45]}><boxGeometry args={[1.8, .10, 2.8]}/><meshStandardMaterial color="#192c3a" roughness={.4} metalness={.7}/></mesh>
      <mesh position={[side * 1.65, 3.05, .5]} rotation={[0, 0, side * -.22]}><boxGeometry args={[1.15, .09, 3.8]}/><meshStandardMaterial color="#d5d0bf" roughness={.71} metalness={.20}/></mesh>
    </group>)}
    <mesh position={[-.78, .72, -1.68]} rotation={[-.28, 0, 0]}><boxGeometry args={[1.20, .48, .85]}/><meshStandardMaterial color="#36434c" roughness={.62} metalness={.55}/></mesh>
    <mesh position={[-.78, 1.08, -1.78]} rotation={[-.18, 0, 0]}><planeGeometry args={[1.17, .68]}/><meshBasicMaterial map={screen} toneMapped={false} side={THREE.DoubleSide}/></mesh>
    <mesh position={[-.64, 1.10, -1.38]}><sphereGeometry args={[.038, 20, 12]}/><meshStandardMaterial color={t < 21.05 ? '#4bd2e7' : '#606b70'} emissive={t < 21.05 ? '#45d9ff' : '#000000'} emissiveIntensity={.6}/></mesh>
    <Rod a={new THREE.Vector3(-.13, .88, -1.3)} b={new THREE.Vector3(-.13, 1.18, -1.3)} r={.027}/>
    <mesh position={[0, 2.35, 2.7]}><boxGeometry args={[2.6, .85, .16]}/><meshStandardMaterial color="#24303b" map={panel} roughness={.75}/></mesh>
    {/* Starboard service hatch. The opening remains large enough for deployed Wings. */}
    <group position={[3.46, 0, 1.2]}>
      {[-1, 1].map(side => <mesh key={side} position={[0, 1.0, side * 1.08]}><boxGeometry args={[.18, 2.08, .16]}/><meshStandardMaterial color="#a6aaa4" roughness={.5} metalness={.6}/></mesh>)}
      <mesh position={[0, 2.08, 0]}><boxGeometry args={[.18, .16, 2.3]}/><meshStandardMaterial color="#a6aaa4" roughness={.5} metalness={.6}/></mesh>
      {[-1, 1].map(side => <mesh key={side} position={[.025, 1.04, side * (.51 + 1.05 * hatch)]}><boxGeometry args={[.10, 1.93, 1.0]}/><meshStandardMaterial color="#667277" map={panel} metalness={.56} roughness={.59}/></mesh>)}
    </group>
    <mesh position={[3.46, 1.04, -.4]}><boxGeometry args={[.16, 2.08, 1.2]}/><meshStandardMaterial color="#647078" map={panel} roughness={.65} metalness={.5}/></mesh>
    <mesh position={[3.46, 1.04, 2.4]}><boxGeometry args={[.16, 2.08, .4]}/><meshStandardMaterial color="#647078" map={panel} roughness={.65} metalness={.5}/></mesh>
    <mesh position={HATCH} rotation={[0, Math.PI / 2, 0]}><torusGeometry args={[.047, .009, 8, 24]}/><meshStandardMaterial color="#e6bb65" roughness={.5} metalness={.6}/></mesh>
    <Antenna t={t}/>
    {(interior || t >= 33.4 && t < 46.5 || t >= 71.9) && <><Astronaut actor={a}/><Wangdoo pose={w} time={t}/><Tether t={t}/></>}
    {t >= 37.4 && t < 45.8 && (() => {
      const q = heroQuaternion(w), origin = new THREE.Vector3(...w.p).add(new THREE.Vector3(0, .72, -.37).applyQuaternion(q));
      const end = origin.clone().add(new THREE.Vector3(0, 0, -.46 - .12 * Math.sin(t * 26) ** 2).applyQuaternion(q));
      return <><Beam from={origin} to={end} startRadius={.047} radius={.001} color="#ffb04d" opacity={.28}/><Beam from={origin} to={origin.clone().lerp(end, .62)} startRadius={.022} radius={.001} color="#fff4d9" opacity={.78}/><pointLight position={origin} intensity={1.8} distance={1.3} color="#ffad54"/></>;
    })()}
    <spotLight position={[1.8, 3.6, -3.2]} intensity={37} angle={.75} penumbra={.8} color="#ffe4b8" castShadow={interior} shadow-mapSize={[1024, 1024]} shadow-camera-near={.08} shadow-camera-far={12} shadow-bias={-.0001}/>
    <pointLight position={[-2, 2.8, 1]} intensity={10} distance={9} color="#8cc8ed"/>
    {interior && <pointLight position={[.8, 1.6, -2.0]} intensity={8} distance={4.5} color="#e5e6ec"/>}
    <pointLight position={[2.6, 2, 1]} intensity={interior ? 7 : 2} distance={6} color="#e4ad6e"/>
    {t >= 34 && t < 44 && <pointLight position={[3.2, 1.8, 2.0]} intensity={8} distance={4} color="#e6e8df"/>}
  </group></group>;
}
