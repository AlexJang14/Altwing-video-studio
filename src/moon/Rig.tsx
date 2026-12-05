import React, {useEffect, useLayoutEffect, useState} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
import {staticFile, delayRender, continueRender, cancelRender} from 'remotion';
import {faceParams, type Emotion} from '../lastLight/face';

export type V3 = [number, number, number];
export type WingMode = 'none' | 'scout' | 'boost';
export type HeroPose = {
  p: V3; q?: THREE.Quaternion; yaw?: number; emotion?: Emotion;
  headYaw?: number; headPitch?: number; headRoll?: number;
  flipperL?: number; flipperR?: number; deploy?: number;
  mode?: WingMode; power?: number; grip?: number; jaw?: number;
  feet?: {p: V3; yaw: number}[];
};
const models = new Map<string, Promise<THREE.Group>>();
function useHeroModel() {
  const [model, setModel] = useState<THREE.Group | null>(null);
  const [handle] = useState(() => delayRender('Load new conventionally skinned Moon Wangdoo'));
  const {gl, scene, camera} = useThree();
  useEffect(() => {
    let alive = true;
    const file = 'moon/wangdoo-moon-hero.glb';
    if (!models.has(file)) models.set(file, new GLTFLoader().loadAsync(staticFile(file)).then(g => g.scene));
    models.get(file)!.then(source => {if (alive) setModel(cloneSkeleton(source) as THREE.Group);}).catch(cancelRender);
    return () => {alive = false;};
  }, []);
  useLayoutEffect(() => {
    if (!model) return;
    const id = requestAnimationFrame(() => {scene.updateMatrixWorld(true); gl.render(scene, camera); continueRender(handle);});
    return () => cancelAnimationFrame(id);
  }, [model, gl, scene, camera, handle]);
  return model;
}
export function applyHero(root: THREE.Group, pose: HeroPose, time: number) {
  const node = (s: string) => {const n = root.getObjectByName(s); if (!n) throw Error('Missing Moon rig control: ' + s); return n;};
  if (!root.userData.moonInitialized) {
    root.traverse(o => {
      if ((o as THREE.Mesh).isMesh) {
        const mesh = o as THREE.Mesh;
        mesh.material = (mesh.material as THREE.MeshStandardMaterial).clone();
        mesh.castShadow = !/catchlight|energy|inlay/i.test(mesh.name);
        mesh.receiveShadow = !/pupil|eye|OrganicSkin/i.test(mesh.name);
      }
      if ((o as THREE.Bone).isBone) o.userData.restPosition = o.position.clone();
    });
    root.userData.moonInitialized = true;
  }
  root.position.set(...pose.p);
  if (pose.q) root.quaternion.copy(pose.q); else root.rotation.set(0, pose.yaw ?? 0, 0);
  node('Head').rotation.set(pose.headPitch ?? 0, pose.headYaw ?? 0, pose.headRoll ?? 0);
  const d = pose.deploy ?? 0;
  for (const [side, label, index] of [[-1, 'L', 0], [1, 'R', 1]] as const) {
    node('Flipper' + label).rotation.set(pose.mode === 'boost' ? -.13 : 0, 0, side * (pose[label === 'L' ? 'flipperL' : 'flipperR'] ?? .025));
    for (let i = 0; i < 3; i++) {
      node('ScoutJoint' + label + i).rotation.set(d * (pose.mode === 'boost' ? -.26 : -.10) * (i + 1), side * d * .10 * i, side * d * (.88 + .19 * i));
    }
    const foot = node('Foot' + label);
    foot.position.copy(foot.userData.restPosition);
    foot.rotation.set(0, pose.feet?.[index].yaw ?? 0, 0);
    if (pose.feet) {
      const p = pose.feet[index].p;
      foot.position.add(new THREE.Vector3(p[0] - side * .108, p[1], p[2] - .014));
    }
  }
  const face = faceParams(pose.emotion ?? 'curious');
  const blink = [6.1, 10.8, 14.2, 20.4, 35.8, 44.5, 58.8, 69.1].reduce((v, t) => Math.max(v, Math.max(0, 1 - Math.abs(time - t) / .085)), 0);
  for (const [i, label] of ['L', 'R'].entries()) {
    const open = node('MoonEyeOpen' + label), smile = node('MoonEyeSmile' + label), brow = node('MoonBrow' + label);
    open.visible = face.open; open.scale.set(face.x, face.y * (1 - .96 * blink), 1);
    smile.visible = !face.open; smile.scale.set(face.x, face.y, 1);
    brow.visible = face.open; brow.scale.set(1, 1, 1); brow.rotation.z = (i ? -1 : 1) * face.brow;
  }
  const grip = pose.grip ?? 0, jaw = pose.jaw ?? 0;
  node('RepairGripperSlide').position.z = -.05 + .21 * grip;
  node('RepairJawL').rotation.y = Math.PI * (1 - grip) + .20 * grip * (1 - jaw);
  node('RepairJawR').rotation.y = -Math.PI * (1 - grip) - .20 * grip * (1 - jaw);
  const power = pose.power ?? 0;
  root.traverse(o => {
    if (!(o as THREE.Mesh).isMesh) return;
    const mesh = o as THREE.Mesh, m = mesh.material as THREE.MeshStandardMaterial;
    if (!m.emissive) return;
    if (/cyan/i.test(m.name)) m.emissiveIntensity = .07 + power * (pose.mode === 'scout' ? 1.4 : .40);
    if (/amber/i.test(m.name)) m.emissiveIntensity = .12 + power * (pose.mode === 'boost' ? 2.1 : .55);
  });
  root.updateMatrixWorld(true);
  root.traverse(o => {if ((o as THREE.SkinnedMesh).isSkinnedMesh) (o as THREE.SkinnedMesh).skeleton.update();});
}
export const Wangdoo: React.FC<{pose: HeroPose; time: number; onRig?: (r: THREE.Group) => void}> = ({pose, time, onRig}) => {
  const root = useHeroModel();
  useLayoutEffect(() => {if (root) {applyHero(root, pose, time); onRig?.(root);}}, [root, pose, time, onRig]);
  return root ? <primitive object={root}/> : null;
};
