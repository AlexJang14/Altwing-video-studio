import * as THREE from 'three';
import {ramp, between, lerp, type V3} from '../characters/performance';
import {walk, restGripWorld, turnPerson, type Person} from '../reset/rig';
import type {HeroPose} from './Rig';
export const DURATION = 74;
export const ORBIT: V3 = [520, 220, 1450];
export const ORBIT_YAW = Math.atan2(ORBIT[0], ORBIT[2]);
export const PORT: V3 = [3.9, 2.4, 2.0];
export const HATCH: V3 = [3.42, .62, 1.2];
export const GRIP: V3 = [.47, .47, .385];
export const TETHER: V3 = [0, .47, -.365];
const Y = new THREE.Vector3(0, 1, 0);
export const storyTime = (t: number) => t < 4 ? 22.4 + t * 2.6 : t;
export function moonOpening(t: number) {
  return .015 * ramp(t, 19.4, 21.5) + .62 * ramp(t, 21.5, 34) + .40 * ramp(t, 39, 55) + .10 * ramp(t, 56, 74);
}
export function shipPose(t: number) {
  const dodge = between(t, 24.4, 30.4, 1.4);
  const position = new THREE.Vector3(.55 * dodge, -4.2 * dodge, .2 * dodge);
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-.055 * dodge, .035 * dodge, -.88 * dodge));
  return {position, q};
}
export function orbitalPoint(p: THREE.Vector3) {return p.clone().applyAxisAngle(Y, ORBIT_YAW).add(new THREE.Vector3(...ORBIT));}
export function shipPoint(p: V3 | THREE.Vector3, t: number) {
  const s = shipPose(t);return orbitalPoint((p instanceof THREE.Vector3 ? p.clone() : new THREE.Vector3(...p)).applyQuaternion(s.q).add(s.position));
}
export function shipQuaternion(t: number) {return new THREE.Quaternion().setFromAxisAngle(Y, ORBIT_YAW).multiply(shipPose(t).q);}
export function connector(t: number): THREE.Vector3 {
  const broken = ramp(t, 31.12, 31.5) * (1 - ramp(t, 42.2, 43.1));
  return new THREE.Vector3(PORT[0] + .22 * broken, PORT[1] + .08 * broken, PORT[2] + .05 * broken);
}
export function gripTarget(t: number) {return connector(t).add(new THREE.Vector3(.14, 0, 0));}
const outbound = new THREE.CubicBezierCurve3(new THREE.Vector3(2.8, 0, 1.2), new THREE.Vector3(7.5, .20, 1.2), new THREE.Vector3(7.0, 3.2, 1.60), new THREE.Vector3(4.645, 2.01, 1.58));
const inbound = new THREE.CubicBezierCurve3(new THREE.Vector3(4.425, 1.93, 1.53), new THREE.Vector3(6.0, 2.5, 1.8), new THREE.Vector3(5.8, 0, 1.3), new THREE.Vector3(2.8, 0, 1.2));
const repairQ = new THREE.Quaternion().setFromAxisAngle(Y, -Math.PI / 2);
const repairPoint = (t: number) => gripTarget(t).sub(new THREE.Vector3(...GRIP).applyQuaternion(repairQ));
function flightQ(direction: THREE.Vector3) {return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(direction, new THREE.Vector3(), Y));}
// Parallel-transport the flight frame. Rebuilding lookAt against world-up at
// every frame flips the character when a curved flight passes through vertical.
function transportedFlight(curve: THREE.Curve<THREE.Vector3>) {
  const frames: THREE.Quaternion[] = [], samples = 384;
  let direction = curve.getTangentAt(0).normalize(), q = flightQ(direction);
  frames.push(q.clone());
  for (let i = 1; i <= samples; i++) {
    const next = curve.getTangentAt(i / samples).normalize();
    q = new THREE.Quaternion().setFromUnitVectors(direction, next).multiply(q).normalize();
    frames.push(q.clone());direction = next;
  }
  return (u: number) => {
    const index = Math.min(samples - 1, Math.floor(u * samples));
    return frames[index].clone().slerp(frames[index + 1], u * samples - index);
  };
}
const outboundFrame = transportedFlight(outbound), inboundFrame = transportedFlight(inbound);
export function wangdooPose(t: number): HeroPose {
  const p: HeroPose = {p: [.32, 0, -.90], yaw: Math.PI, emotion: t < 7 ? 'curious' : t < 11 ? 'happy' : t < 22 ? 'determined' : t < 34 ? 'afraid' : t < 46 ? 'determined' : t < 56 ? 'curious' : 'afraid', headRoll: .055 * Math.sin(t * 1.5), mode: 'none', deploy: 0, power: .12};
  if (t >= 8.4 && t < 9.4) p.p[1] = .028 * Math.sin((t - 8.4) * Math.PI) ** 2;
  if (t >= 12 && t < 22) {
    p.yaw = Math.PI - .34 * ramp(t, 12.4, 16.1) * (1 - ramp(t, 21.05, 22));
    p.deploy = ramp(t, 13.4, 17) * (1 - ramp(t, 21.05, 22));
    p.mode = 'scout'; p.power = ramp(t, 12.7, 14.2); p.headRoll = -.06;
    p.headYaw = .15 * ramp(t, 16.5, 17.4) * (1 - ramp(t, 21.05, 22));
  }
  if (t >= 32.8 && t < 33.4) p.yaw = lerp(Math.PI, Math.atan2(1.33, 1.15), ramp(t, 32.8, 33.4));
  if (t >= 33.4 && t < 35.8) {
    const w = walk(t, [[.32, 0, -.9], [1.65, 0, .25], [2.35, 0, 1.2], [2.8, 0, 1.2]], 33.4, 35.8, true);
    p.p = w.p; p.yaw = w.yaw; p.feet = w.feet;
  }
  if (t >= 35.8 && t < 37.65) {p.p = [2.8, 0, 1.2]; p.yaw = Math.PI / 2;}
  if (t >= 36.65 && t < 46.5) {p.mode = 'boost'; p.deploy = ramp(t, 36.65, 37.45) * (1 - ramp(t, 45.8, 46.5)); p.power = .95 - .60 * ramp(t, 37.5, 46.4);}
  if (t >= 37.65 && t < 41.2) {
    const u = ramp(t, 37.65, 41.2), point = outbound.getPointAt(u);
    point.y -= .22 * between(t, 39.0, 40.2, .35);
    p.p = point.toArray() as V3; p.q = new THREE.Quaternion().setFromAxisAngle(Y, Math.PI / 2).slerp(outboundFrame(u), ramp(t, 37.65, 37.9)); p.q.slerp(repairQ, ramp(t, 40.1, 41.2));
    const end = repairPoint(41.2); point.lerp(end, ramp(t, 40.7, 41.2)); p.p = point.toArray() as V3;
    p.grip = ramp(t, 40.5, 41.3);
  }
  if (t >= 41.2 && t < 43.7) {p.p = repairPoint(t).toArray() as V3; p.q = repairQ.clone(); p.grip = 1; p.jaw = ramp(t, 41.5, 42);}
  if (t >= 43.7 && t < 46.5) {
    const u = ramp(t, 43.7, 46.5), point = inbound.getPointAt(u); p.p = point.toArray() as V3; p.q = repairQ.clone().slerp(inboundFrame(u), ramp(t, 43.7, 44.3)); p.grip = 1 - ramp(t, 43.7, 44.2); p.jaw = p.grip;
    if (t > 45.8) p.q.slerp(new THREE.Quaternion().setFromAxisAngle(Y, -Math.PI / 2), ramp(t, 45.8, 46.5));
  }
  if (t >= 43.15 && t < 46.5) p.emotion = 'relieved';
  if (t >= 46.5 && t < 49.2) {
    const w = walk(t, [[2.8, 0, 1.2], [2.35, 0, 1.2], [1.65, 0, .25], [.32, 0, -.4], [.32, 0, -.90]], 46.5, 49.2, true); p.p = w.p; p.yaw = w.yaw; p.feet = w.feet;
  }
  if (t >= 49.2) {p.p = [.32, 0, -.90]; p.yaw = Math.PI; p.headRoll = -.035;}
  if (t > 71.7) {p.power = .25 + .75 * Math.sin(t * 18) ** 2; p.emotion = 'surprised'; p.headYaw = .35 * ramp(t, 72.3, 73.5);}
  return p;
}
export function heroQuaternion(p: HeroPose) {return p.q?.clone() ?? new THREE.Quaternion().setFromAxisAngle(Y, p.yaw ?? 0);}
export function heroPoint(p: V3, t: number) {const w = wangdooPose(t); return new THREE.Vector3(...p).applyQuaternion(heroQuaternion(w)).add(new THREE.Vector3(...w.p));}
export function astronautPose(t: number): Person {
  const a: Person = {p: [-.48, 0, -.90], yaw: Math.PI, pose: {headPitch: .05, headYaw: t > 71.8 ? -.5 * ramp(t, 71.8, 73.2) : -.08}};
  if (t >= 7.1 && t < 8.4) {
    const w = wangdooPose(t), top = new THREE.Vector3(0, .414, -.012).applyEuler(new THREE.Euler(w.headPitch ?? 0, w.headYaw ?? 0, w.headRoll ?? 0)).add(new THREE.Vector3(0, .86, 0)).applyQuaternion(heroQuaternion(w)).add(new THREE.Vector3(...w.p));
    top.y += .009;a.pose.leftTarget = new THREE.Vector3(...restGripWorld(a, -1)).lerp(top, between(t, 7.1, 8.4, .4)).toArray() as V3; a.pose.leftPole = [-.2, -.2, 1];
  }
  if (t >= 20.1 && t < 23) a.pose.rightTarget = new THREE.Vector3(...restGripWorld(a, 1)).lerp(new THREE.Vector3(-.64, 1.10, -1.38), between(t, 20.1, 23, .4)).toArray() as V3;
  if (t >= 24.3 && t < 31.4) {a.pose.leftTarget = [-.10, 1.12, -1.30]; a.pose.rightTarget = [-.64, 1.10, -1.38]; a.pose.lean = .035; a.pose.headPitch = -.06;}
  if (t >= 32.8 && t < 33.4) a.yaw = lerp(Math.PI, Math.atan2(1.31, 1.15), ramp(t, 32.8, 33.4));
  if (t >= 33.4 && t < 35.8) {
    const w = walk(t, [[-.48, 0, -.9], [.83, 0, .25], [1.6, 0, 1.2], [2.08, 0, 1.2]], 33.4, 35.8); a.p = w.p; a.yaw = w.yaw; a.pose.feet = w.feet; a.pose.phase = w.phase; a.pose.gait = w.gait;
  }
  if (t >= 35.8 && t < 38) {
    a.p = [2.08, 0, 1.2]; a.yaw = 0; a.pose.crouch = .85 * ramp(t, 35.8, 36.15) * (1 - ramp(t, 37.0, 38));
    const turned = turnPerson(a, t, Math.PI / 2, 0, 35.8, 36.15);a.yaw = turned.yaw;a.pose.feet = turned.pose.feet;
    if (t >= 37) {const away = turnPerson(a, t, 0, Math.PI / 2, 37, 38);a.yaw = away.yaw;a.pose.feet = away.pose.feet;}
    if (t >= 36.05 && t < 36.95) a.pose.rightTarget = new THREE.Vector3(...restGripWorld(a, 1)).lerp(heroPoint(TETHER, t), between(t, 36.05, 36.95, .25)).toArray() as V3;
    a.pose.headYaw = .45; a.pose.headPitch = .2;
  }
  if (t >= 38 && t < 46.5) {a.p = [2.08, 0, 1.2]; a.yaw = Math.PI / 2 + Math.PI * ramp(t, 46.0, 46.5); a.pose.headPitch = -.2;}
  if (t >= 46.5 && t < 49.2) {
    const w = walk(t, [[2.08, 0, 1.2], [1.6, 0, 1.2], [.83, 0, .25], [-.48, 0, -.4], [-.48, 0, -.90]], 46.5, 49.2); a.p = w.p; a.yaw = w.yaw; a.pose.feet = w.feet; a.pose.phase = w.phase; a.pose.gait = w.gait;
  }
  return a;
}
export function antennaImpact() {return shipPoint([3.55, 3.4, 1.6], 31.12);}
export function cameraState(t: number): {p: V3; target: V3; fov: number} {
  const local = (p: V3, target: V3, fov: number) => ({p: shipPoint(p, t).toArray() as V3, target: shipPoint(target, t).toArray() as V3, fov});
  if (t < 4) return {p: [80 + 80 * t, 55, 3650 - 60 * t], target: [80, 150, 50], fov: 52};
  if (t < 7) return local([1.9, 1.9, -3.6], [-.10, 1.02, -.95], 48);
  if (t < 10) return local([1.45, 1.45, -2.45], [.32, .87, -.90], 53);
  if (t < 12) return local([2.3, 1.60, .75], [.25, .78, -.88], 43);
  if (t < 18) {
    const angle = Math.PI * (1 - ramp(t, 12, 15.2)) + 2.10 * ramp(t, 15.2, 17.8), radius = 2.65;
    return local([.32 + Math.sin(angle) * radius, lerp(1.55, 1.75, ramp(t, 15.8, 17.8)), -.90 + Math.cos(angle) * radius], [.32, lerp(.75, .90, ramp(t, 15.8, 17.8)), -.90], 62);
  }
  if (t < 21.7) return {p: shipPoint([14, 8, 15], t).toArray() as V3, target: [0, 0, 750], fov: 57};
  if (t < 24) return {p: [60, 90, 2850], target: [0, 30, 250], fov: 55};
  if (t < 29) return local([13 + .4 * (t - 24), 6, 17], [0, 1, 0], 50);
  if (t < 30.6) return local([1.5, 1.8, -3.2], [-.18, 1.13, -.92], 48);
  if (t < 33.4) return local([7.9, 4.7, 5.7], [3.55, 2.6, 1.7], 43);
  if (t < 37.2) return local([1.55, 1.45, 3.35], [2.45, .95, 1.2], 48);
  if (t < 41.2) {
    const w = wangdooPose(t), u = ramp(t, 37.2, 41.2), blend = ramp(t, 38.4, 39.1), side = new THREE.Vector3(7.5, 1.6, 1.2), moving = new THREE.Vector3(w.p[0] + lerp(3.7, 2.4, u), w.p[1] + 1.7, w.p[2] + 3.8);side.lerp(moving, blend);return local(side.toArray() as V3, [w.p[0], w.p[1] + .65, w.p[2]], 49);
  }
  if (t < 43.7) return local([4.05, 2.90, 4.80], [4.2, 2.5, 1.95], 38);
  if (t < 46) return local([9.5, 4.0, 7.7], [4.1, 1.3, 1.4], 48);
  if (t < 56) {
    const u = Math.pow(ramp(t, 46, 54.8), .65), start = shipPoint([9.5, 4.0, 7.7], 46), target = shipPoint([4.1, 1.3, 1.4], 46);
    return {p: start.lerp(new THREE.Vector3(350, -150, 4150), u).toArray() as V3, target: target.lerp(new THREE.Vector3(60, 100, 40), ramp(t, 46.4, 50.3)).toArray() as V3, fov: lerp(48, 52, u)};
  }
  if (t < 59) return local([1.85, 1.8, -3.3], [-.1, 1.05, -.9], 47);
  if (t < 63) return {p: [700, 140, 2300 - (t - 59) * 45], target: [0, 0, 80], fov: 51};
  if (t < 70) return {p: [90 + 12 * (t - 63), 55, 3650], target: [90, 140, 50], fov: 53};
  if (t < 72.75) return {p: [150, 40, 3050 - (t - 70) * 70], target: [40, 110, 280], fov: 54};
  return local([1.8, 1.15, 1.05], [.16, .86, -.85], 46);
}
