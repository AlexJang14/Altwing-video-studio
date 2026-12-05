import fs from 'node:fs';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {applyHero} from '../../src/moon/Rig';
import {wangdooPose, astronautPose, cameraState, heroQuaternion, gripTarget, TETHER, GRIP, moonOpening} from '../../src/moon/motion';
const out = 'work/moon';fs.mkdirSync(out, {recursive: true});
const bytes = fs.readFileSync('public/moon/wangdoo-moon-hero.glb');
const gltf = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
const root = gltf.scene, names = new Set<string>();root.traverse(o => names.add(o.name));
assert(gltf.animations.some(a => a.name === 'ScoutWingDeploy'));assert(gltf.animations.some(a => a.name === 'BoostWingDeploy'));
for (const n of ['Body','Head','FlipperL','FlipperR','ScoutJointL0','ScoutJointL1','ScoutJointL2','ScoutJointR0','ScoutJointR1','ScoutJointR2','TetherSocket','RepairGripperTip','HeadPatContact']) assert(names.has(n), n);
let skinned = 0;root.traverse(o => {if ((o as THREE.SkinnedMesh).isSkinnedMesh) skinned++;});assert(skinned > 10);
const faults: string[] = [];let maxStep = 0, maxRotation = 0, maxGripError = 0, maxAnchorError = 0, maxTether = 0, minEVAUpDot = 1;
let previous: THREE.Vector3 | null = null, previousQ: THREE.Quaternion | null = null;
const measurements: unknown[] = [];
for (let f = 0; f < 2220; f++) {
  const t = f / 30, w = wangdooPose(t), a = astronautPose(t), camera = cameraState(t);
  assert([...w.p, ...a.p, ...camera.p, ...camera.target, camera.fov, moonOpening(t)].every(Number.isFinite), 'Finite inputs at ' + t);
  assert(['none','scout','boost'].includes(w.mode ?? 'none'));
  if (t >= 36.65 && t < 46.5) assert.equal(w.mode, 'boost');
  if (w.mode === 'scout') assert(t >= 12 && t < 22);
  const p = new THREE.Vector3(...w.p), q = heroQuaternion(w);
  if (t >= 37.65 && t < 46.5) minEVAUpDot = Math.min(minEVAUpDot, new THREE.Vector3(0,1,0).applyQuaternion(q).y);
  if (previous) maxStep = Math.max(maxStep, p.distanceTo(previous));
  if (previousQ) maxRotation = Math.max(maxRotation, q.angleTo(previousQ));
  previous = p;previousQ = q;
  if (f % 3 === 0 || t >= 41.2 && t < 43.7) {
    applyHero(root, w, t);
    const tether = root.getObjectByName('TetherSocket')!.getWorldPosition(new THREE.Vector3());
    const expected = new THREE.Vector3(...TETHER).applyQuaternion(q).add(p);maxAnchorError = Math.max(maxAnchorError, tether.distanceTo(expected));
    if (t >= 41.2 && t < 43.7) {
      const tip = root.getObjectByName('RepairGripperTip')!.getWorldPosition(new THREE.Vector3());
      const error = tip.distanceTo(gripTarget(t));maxGripError = Math.max(maxGripError, error);
      if (f % 6 === 0) measurements.push({t, actualTip: tip.toArray(), connectorNeck: gripTarget(t).toArray(), error});
    }
    if (t >= 35.8 && t < 46.5) maxTether = Math.max(maxTether, tether.distanceTo(new THREE.Vector3(3.42,.62,1.2)));
  }
}
if (maxStep > .24) faults.push('Unexpected Wangdoo per-frame translation: ' + maxStep);
if (maxRotation > .35) faults.push('Abrupt Wangdoo orientation: ' + maxRotation);
if (minEVAUpDot < .9) faults.push('Unwanted EVA inversion: ' + minEVAUpDot);
if (maxGripError > .003) faults.push('Actual skinned gripper does not reach the connector neck: ' + maxGripError);
if (maxAnchorError > .003) faults.push('Tether anchor does not follow actual rig: ' + maxAnchorError);
if (maxTether > 6.5) faults.push('Tether direct span exceeds the planned reel length: ' + maxTether);
const c = JSON.parse(fs.readFileSync('public/moon/voice-timing.json','utf8'));for (let i=0;i<c.length;i++){assert(c[i].at<c[i].end);if(i<c.length-1)assert(c[i].end<c[i+1].at);}
const report = {status: faults.length ? 'FAIL' : 'PASS within sampled/analytic scope', framesChecked:2220, conventionalSkinnedMeshes:skinned, embeddedClips:gltf.animations.map(a=>({name:a.name,duration:a.duration,tracks:a.tracks.length})), modelSHA256:crypto.createHash('sha256').update(bytes).digest('hex'), maxRootStepMetres:maxStep,maxRootRotationRadians:maxRotation,minEVAUpDot,maxActualGripContactErrorMetres:maxGripError,maxActualTetherAnchorErrorMetres:maxAnchorError,maxDirectTetherSpanMetres:maxTether,measurements,faults,scope:'Finite camera/actor inputs at all frames, one Wing mode at a time, actual exported marker motion and repair contact, finite movement continuity and no EVA root inversion. This is not an exhaustive arbitrary-mesh collision or visible-foot-slip proof; those require rendered-frame review.',referenceBinaryAvailable:false};
fs.writeFileSync(out+'/motion-and-contact-validation.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));assert.equal(faults.length,0);
