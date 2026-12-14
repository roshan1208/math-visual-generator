/** paper_fold: a 28 s vertical reel. A sheet of paper (0.1 mm) is folded 42 times on the beat; the camera rides the top
 * of the stack while the world drops away: desk, ceiling, Paris roofs, the Eiffel Tower, clouds, jets, space, the
 * Space Station, Earth's night side; then a to-scale side view of Earth and Moon where folds 38-41 jump 7%, 14%, 29%,
 * 57% of the way and fold 42 passes the Moon (0.1 mm x 2^42 = 439,805 km). The camera then dives into the top sheet,
 * whose paper is frame 0's sheet: the loop. Timing from data/paper_fold_reel_tl.json (videos/paper_fold/reel/timeline.py).
 * Heights are exact (H = 0.1 mm x 2^n, eased inside each fold). Drawn wider than real: after fold 4 the footprint stays
 * A8 (really it keeps halving). The window Moon is drawn ~8x its real apparent size (a telephoto look). */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {ShotProps, useT, rng} from '../lib';
import {FONT_LBL, clamp01, lerp, smooth, smoother, softTex} from './screen_yellow_common';
import TLJ from './data/paper_fold_reel_tl.json';
import {Beam, CEIL, CITY, E2W, EARTH_C, EIFFEL, GROUND, Glow, MOON_C, MOON_D, R_E, R_M, ROOF, RigPF, SkyEarth, SUN_DIR, beamMat,
  cloudDeckMat, groundMat, moonMat, seineGeo, skyEarthMat, updateSkyEarth, useCity, useEiffel, useISS, useTex} from './paper_fold_reel_world';

// ------------------------------------------------------------------------------------------------ timeline
const TL = TLJ as typeof TLJ;
const DUR = TL.dur;
const FOLDS = TL.folds as {n: number; t: number; a: number; b: number}[];
const T0 = TL.t0;
const Hn = (n: number) => T0 * 2 ** n;
const ezH = (s: number) => { const a = clamp01(s); return a * a * (3 - 2 * a); };
const SWAP = 27.56;                       // under full white: the space dive hands over to the desk (at t - DUR)
const RED = '#FF3B30', INK = '#F5F5F5', DIM = '#9A9A9A';

/** Stack height (m) at clock time tc (tc may be negative: the desk scene during the loop's last half second). */
export const height = (tc: number) => {
  if (tc >= TL.dive[0]) return Hn(42);
  for (const f of FOLDS) {
    if (tc < f.a) return Hn(f.n - 1);
    if (tc < f.b) return Hn(f.n - 1) + (Hn(f.n) - Hn(f.n - 1)) * ezH((tc - f.a) / (f.b - f.a));
  }
  return Hn(42);
};
/** Continuous fold count for the odometer: each fold rolls the counter on as its motion starts. */
const count = (tc: number) => Math.max(1, FOLDS.reduce((s, f) => s + smooth((tc - f.a) / 0.1), 0));

const fmtLen = (m: number) => {
  const sig = (x: number) => Number(x.toPrecision(3)).toString();
  if (m < 0.01) return `${(m * 1000).toFixed(1)} mm`;
  if (m < 1) return `${sig(m * 100)} cm`;
  if (m < 1000) return `${sig(m)} m`;
  const km = m / 1000;
  return km < 100 ? `${sig(km)} km` : `${Number(km.toPrecision(3)).toLocaleString('en-US')} km`;
};

// ------------------------------------------------------------------------------------------------ the flaps (folds 1-4)
// A4 (210 x 297 mm) on the desk, long side running away from the camera. Fold 1 lifts the far half toward the camera;
// fold 2 the right half over to the left; and so on, ending on an A8 footprint centred on the column's axis.
type FlapSpec = {axis: 'z' | 'x'; crease: number; lo: number; hi: number; sLo: number; sHi: number; flapLo: number; flapHi: number; sign: number};
const mm = 1e-3;
// for each fold: the static half (sLo..sHi along the folding axis), the flap (flapLo..flapHi), the other axis (lo..hi)
const FLAPS: FlapSpec[] = [
  {axis: 'z', crease: -111.375 * mm, sLo: -111.375 * mm, sHi: 37.125 * mm, flapLo: -259.875 * mm, flapHi: -111.375 * mm, lo: -26.25 * mm, hi: 183.75 * mm, sign: 1},
  {axis: 'x', crease: 78.75 * mm, sLo: -26.25 * mm, sHi: 78.75 * mm, flapLo: 78.75 * mm, flapHi: 183.75 * mm, lo: -111.375 * mm, hi: 37.125 * mm, sign: -1},
  {axis: 'z', crease: -37.125 * mm, sLo: -37.125 * mm, sHi: 37.125 * mm, flapLo: -111.375 * mm, flapHi: -37.125 * mm, lo: -26.25 * mm, hi: 78.75 * mm, sign: 1},
  {axis: 'x', crease: 26.25 * mm, sLo: -26.25 * mm, sHi: 26.25 * mm, flapLo: 26.25 * mm, flapHi: 78.75 * mm, lo: -37.125 * mm, hi: 37.125 * mm, sign: -1},
];
const A8 = {w: 52.5 * mm, d: 74.25 * mm};

/** Flap angle (0 = flat open, PI = folded over) over the fold's step: a quick lift to vertical, then a fall that
 * speeds up into the crease (the slap lands on the beat). */
const flapAngle = (s: number) => {
  const a = clamp01(s);
  return a < 0.42 ? (Math.PI / 2) * (1 - (1 - a / 0.42) ** 2) : Math.PI / 2 + (Math.PI / 2) * ((a - 0.42) / 0.58) ** 1.8;
};

/** Paper state for folds 1-4 at clock tc: the static stack box and the moving flap (null when no flap moves). */
const paperState = (tc: number) => {
  let k = 0;                                   // folds completed
  while (k < 4 && tc >= FOLDS[k].b) k++;
  const moving = k < 4 && tc >= FOLDS[k].a ? k : -1;
  // footprint before fold k (or after the 4th): x0..x1, z0..z1
  const fp = (j: number) => {
    if (j >= 4) return {x0: -A8.w / 2, x1: A8.w / 2, z0: -A8.d / 2, z1: A8.d / 2};
    const f = FLAPS[j];
    const a = Math.min(f.sLo, f.flapLo), b = Math.max(f.sHi, f.flapHi);
    return f.axis === 'z' ? {x0: f.lo, x1: f.hi, z0: a, z1: b} : {x0: a, x1: b, z0: f.lo, z1: f.hi};
  };
  const layers = 2 ** k;
  if (moving < 0) return {k, base: fp(k), layers, flap: null as null | {f: FlapSpec; ang: number; layers: number}};
  const f = FLAPS[moving];
  const s = (tc - FOLDS[moving].a) / (FOLDS[moving].b - FOLDS[moving].a);
  const st = f.axis === 'z' ? {x0: f.lo, x1: f.hi, z0: f.sLo, z1: f.sHi} : {x0: f.sLo, x1: f.sHi, z0: f.lo, z1: f.hi};
  return {k, base: st, layers, flap: {f, ang: flapAngle(s), layers}};
};

const FLAP_SEG = 28;
/** The flap as a bent strip: it pivots on the crease (at the top of the static stack) and its free end lags in the air. */
const flapGeo = () => {
  const g = new THREE.BufferGeometry();
  const n = (FLAP_SEG + 1) * 2;
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
  const idx: number[] = [];
  for (let i = 0; i < FLAP_SEG; i++) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  g.setIndex(idx);
  return g;
};
const setFlap = (g: THREE.BufferGeometry, f: FlapSpec, ang: number, y0: number) => {
  const pos = g.getAttribute('position') as THREE.BufferAttribute, uv = g.getAttribute('uv') as THREE.BufferAttribute;
  const L = f.flapHi - f.flapLo;
  const dir = f.flapLo < f.crease - 1e-9 ? -1 : 1;     // the flap lies on this side of the crease
  const lag = 0.32 * Math.sin(ang);                     // extra bend at the free end while it swings
  let u = 0, v = 0;                                     // running position in the fold plane: u along the axis (away from crease), v up
  const step = L / FLAP_SEG;
  for (let i = 0; i <= FLAP_SEG; i++) {
    const k = i / FLAP_SEG;
    if (i > 0) {
      const a = ang - lag * k * k * (ang < Math.PI / 2 ? 1 : -0.6);
      u += Math.cos(a) * step; v += Math.sin(a) * step;
    }
    const along = f.crease + dir * u, h = y0 + v + 0.00004;
    for (let s = 0; s < 2; s++) {
      const o = s === 0 ? f.lo : f.hi;
      const p = f.axis === 'z' ? [o, h, along] : [along, h, o];
      pos.setXYZ(2 * i + s, p[0], p[1], p[2]);
      uv.setXY(2 * i + s, s, k);
    }
  }
  pos.needsUpdate = true; uv.needsUpdate = true;
  g.computeVertexNormals(); g.computeBoundingSphere();
};

// ------------------------------------------------------------------------------------------------ camera
const DEG = Math.PI / 180;
type Pose = {D: number; el: number; az: number; pitch: number; fov: number};
const lerpPose = (a: Pose, b: Pose, k: number): Pose => ({D: Math.exp(lerp(Math.log(a.D), Math.log(b.D), k)), el: lerp(a.el, b.el, k), az: lerp(a.az, b.az, k),
  pitch: lerp(a.pitch, b.pitch, k), fov: lerp(a.fov, b.fov, k)});
/** Camera at the target + D in direction (az, el); looking horizontally away (az + 180) with its own pitch. */
const fromPose = (target: THREE.Vector3, p: Pose) => {
  const pos = target.clone().add(new THREE.Vector3(Math.cos(p.el * DEG) * Math.cos(p.az * DEG), Math.sin(p.el * DEG), Math.cos(p.el * DEG) * Math.sin(p.az * DEG)).multiplyScalar(p.D));
  const look = pos.clone().add(new THREE.Vector3(-Math.cos(p.az * DEG) * Math.cos(p.pitch * DEG), Math.sin(p.pitch * DEG), -Math.sin(p.az * DEG) * Math.cos(p.pitch * DEG)));
  return {pos, look, fov: p.fov};
};

// key poses of the ride (relative to the top of the stack)
const P0: Pose = {D: 0.62, el: 8, az: 90, pitch: 2, fov: 46};
const lg = (H: number, H0: number) => Math.log2(Math.max(1, H / H0));
const ridePose = (t: number, H: number): Pose => {
  // room: the camera keeps 1.1 m off the stack, a little above its top, the window ahead; it tips up to the ceiling
  const dPad = smooth((t - 1.75) / 0.5) * (1 - smooth((t - 3.0) / 1.0));       // closer while the pad is small
  let p: Pose = {...P0, D: 0.62 - 0.17 * dPad + 0.95 * Math.min(H, 1.7), pitch: 2 + 2 * smooth((t - 4.4) / 1.0), el: 8 - 8 * smooth((t - 4.4) / 1.0)};
  // the crash: drop under the top so it hits the ceiling in view, then come out above the roof
  const cr = smooth((t - 5.55) / 0.4) * (1 - smooth((t - 6.02) / 0.16));
  p = {...p, el: lerp(p.el, 0, cr), pitch: lerp(p.pitch, 0, cr)};
  if (t >= 6.02) {
    const city: Pose = {D: 1.3 + 0.55 * lg(H, 3.2), el: 14 + 6 * smooth((t - 6.3) / 3), az: lerp(90, 84, smooth((t - 6.3) / 2.5)),
      pitch: -6 - 10 * smooth((t - 6.2) / 3.5), fov: 50};
    p = lerpPose(p, city, smooth((t - 6.02) / 0.2));
    const cloud: Pose = {...city, el: 26, pitch: -34, az: 80};
    p = lerpPose(p, cloud, smooth((t - 10.2) / 1.6));
    const space: Pose = {...cloud, D: 1.3 + 0.55 * lg(H, 3.2), el: 34, pitch: -50, az: 72};
    p = lerpPose(p, space, smooth((t - 12.3) / 2.2));
    const orbit: Pose = {...space, el: 42, pitch: -62, az: 64};
    p = lerpPose(p, orbit, smooth((t - 14.6) / 2.4));
  }
  return p;
};

/** The side view of Earth and Moon (camera far out, looking at the Earth-Moon line, 48 deg round from +x so the
 * column passes the Moon's limb on screen). frameK shifts it up for fold 42's overshoot. */
const PHI = 48 * DEG;
const sideCam = (up: number) => {
  const yE = EARTH_C.y, yM = MOON_C.y;
  const look = new THREE.Vector3(0, lerp(yE, yM, 0.47 + up), 0);
  const D = 1.26e9;
  const pos = look.clone().add(new THREE.Vector3(Math.cos(PHI) * D, 0, Math.sin(PHI) * D));
  return {pos, look, fov: 30};
};

type CamOut = {pos: THREE.Vector3; look: THREE.Vector3; fov: number; near: number};
const cameraAt = (t: number, tc: number, H: number, stackC: THREE.Vector3): CamOut => {
  const top = new THREE.Vector3(stackC.x, H, stackC.z);
  // the desk scene inside the loop's last half second: pull back from the paper into frame 0
  if (tc < 0) {
    const k = smoother(1 + tc / 0.44);
    const close: Pose = {D: 0.07, el: 72, az: 90, pitch: -72, fov: 46};
    const c = fromPose(top, lerpPose(close, P0, k));
    return {...c, near: 0.004};
  }
  if (t < 18.0) {
    const p = ridePose(t, H);
    const c = fromPose(top, p);
    return {...c, near: Math.max(0.003, 0.02 * p.D)};
  }
  if (t < 24.0) {
    // fold 38 cuts to the side: Earth fills the bottom of the frame, then the frame zooms out until the Moon arrives
    const k = smoother((t - 18.0) / 1.15);
    const b = sideCam(0.04 * smooth((t - 19.2) / 4.5));
    const D = Math.exp(lerp(Math.log(3.2e7), Math.log(b.pos.distanceTo(b.look)), k));
    const lookY = lerp(EARTH_C.y + 0.62 * D * Math.tan(15 * DEG), b.look.y, clamp01(D / 1.26e9));
    const look = new THREE.Vector3(0, lookY, 0);
    const pos = look.clone().add(new THREE.Vector3(Math.cos(PHI) * D, 0, Math.sin(PHI) * D));
    return {pos, look, fov: 30, near: Math.max(1e3, D * 0.002)};
  }
  // fold 42: the frame rises with the overshoot, then pushes in on the Moon's limb where the column passes
  const s0 = sideCam(0.04 + 0.08 * smooth((t - 23.85) / 0.4));
  const limb = new THREE.Vector3(0, MOON_C.y + 0.62 * R_M, 0);
  const lookP = limb.clone();
  const kP = smoother((t - 24.25) / 1.7);
  const Dp = Math.exp(lerp(Math.log(s0.pos.distanceTo(s0.look)), Math.log(1.3e7), kP));
  lookP.x = MOON_C.x * 0.64;
  const look = s0.look.clone().lerp(lookP, smoother((t - 24.2) / 1.5));
  const dirP = new THREE.Vector3(Math.cos(PHI + 0.12), -0.16, Math.sin(PHI + 0.12)).normalize();
  const dir = new THREE.Vector3(Math.cos(PHI), 0, Math.sin(PHI)).lerp(dirP, kP).normalize();
  let pos = look.clone().add(dir.multiplyScalar(Dp));
  let fov = lerp(30, 38, kP);
  let lk = look;
  if (t >= TL.dive[0]) {
    // the dive: up the column to its top, swinging over it, down into the paper until it fills the frame
    const u = (t - TL.dive[0]) / (SWAP - TL.dive[0]);
    const tipT = new THREE.Vector3(0, Hn(42), 0);
    const D = Math.exp(lerp(Math.log(pos.distanceTo(tipT)), Math.log(0.045), smoother(clamp01(u * 1.04))));
    const el = lerp(-8, 86, smoother(clamp01((u - 0.25) / 0.7)));
    const az = lerp(PHI / DEG + 8, 90, smooth(u));
    const pv = {D, el, az, pitch: 0, fov: lerp(fov, 40, smooth(u))};
    const c = fromPose(tipT, pv);
    const kk = smoother(clamp01(u * 1.6));
    pos = pos.clone().lerp(c.pos, kk);
    lk = look.clone().lerp(tipT, smoother(clamp01((u - 0.28) / 0.5)));
    fov = pv.fov;
    return {pos, look: lk, fov, near: Math.max(0.002, 0.02 * Math.min(D, pos.distanceTo(tipT)))};
  }
  return {pos, look: lk, fov, near: 1e4};
};

// ------------------------------------------------------------------------------------------------ the shot
export const PaperFoldReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const u = p.width / 1080;
  const tex = useTex(['pf_night.jpg', 'pf_paris.jpg', 'pf_day.jpg', 'pf_moon.jpg', 'pf_desk.jpg', 'pf_paper.jpg', 'pf_cloud.png']);
  const sky = useMemo(() => skyEarthMat(), []);
  const city = useCity();
  const eiffel = useEiffel();
  const decks = useMemo(() => [cloudDeckMat(1), cloudDeckMat(2)], []);
  const iss = useISS();
  const ground = useMemo(() => groundMat(), []);
  const seine = useMemo(() => seineGeo(), []);
  const colBeam = useMemo(() => beamMat('#e9ecf2'), []);
  const beacon = useMemo(() => [beamMat('#ffe7b0'), beamMat('#ffe7b0')], []);
  const trail = useMemo(() => beamMat('#b9c2d6', false), []);
  const fgeo = useMemo(() => flapGeo(), []);
  const segGeo = useMemo(() => { const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, -0.5, 0); return g; }, []);
  const moonLight = useMemo(() => new THREE.DirectionalLight('#c4d2ff', 1), []);
  const headLight = useMemo(() => new THREE.DirectionalLight('#e8ecf6', 0.7), []);
  const lamp = useMemo(() => { const l = new THREE.SpotLight('#fff0dc', 3.4, 0, 0.62, 0.85, 2); l.position.set(-0.42, 0.62, 0.42); l.target.position.set(0.06, 0, -0.06); return l; }, []);
  const cam = useMemo(() => new THREE.PerspectiveCamera(46, p.width / p.height, 0.01, 3e9), [p.width, p.height]);
  const mats = useMemo(() => {
    if (!tex) return null;
    const paper = tex['pf_paper.jpg'].clone(); paper.needsUpdate = true; paper.repeat.set(1, 1);
    return {
      paper: new THREE.MeshStandardMaterial({map: paper, color: '#ffffff', roughness: 0.82, side: THREE.DoubleSide, emissive: '#ffffff', emissiveIntensity: 0.04}),
      side: new THREE.MeshStandardMaterial({map: paper, color: '#f2f3f6', roughness: 0.9, emissive: '#ffffff', emissiveIntensity: 0.05}),
      desk: new THREE.MeshStandardMaterial({map: tex['pf_desk.jpg'], color: '#ffffff', roughness: 0.78, metalness: 0.0}),
      wall: new THREE.MeshStandardMaterial({color: '#20252f', roughness: 0.95}),
      jamb: new THREE.MeshStandardMaterial({color: '#4a4c52', roughness: 0.8}),
      frame: new THREE.MeshStandardMaterial({color: '#6d6e72', roughness: 0.6}),
      ceil: new THREE.MeshStandardMaterial({color: '#2a2e36', roughness: 0.95}),
      moonW: moonMat(tex['pf_moon.jpg']),
      moon: moonMat(tex['pf_moon.jpg']),
      debris: new THREE.MeshStandardMaterial({color: '#cfcac0', roughness: 0.9}),
      jet: new THREE.MeshStandardMaterial({color: '#9aa0ab', roughness: 0.6}),
    };
  }, [tex]);
  if (tex) { sky.uniforms.uNight.value = tex['pf_night.jpg']; sky.uniforms.uDay.value = tex['pf_day.jpg']; sky.uniforms.uParis.value = tex['pf_paris.jpg']; sky.uniforms.uE2W.value.copy(E2W); }

  // ---- state at this instant
  const inDesk = t >= SWAP;                         // the loop's last half second shows the desk at t - DUR
  const tc = inDesk ? t - DUR : t;
  const H = height(tc);
  const ps = tc < FOLDS[3].b ? paperState(tc) : null;
  // the paper's centre drifts from the A4's middle to the column's axis as the folds go on
  const stackC = ps ? new THREE.Vector3((ps.base.x0 + ps.base.x1) / 2 * 0.55, 0, (ps.base.z0 + ps.base.z1) / 2 * 0.55) : new THREE.Vector3();
  const c = cameraAt(t, tc, H, stackC);
  cam.fov = c.fov; cam.aspect = p.width / p.height; cam.near = c.near; cam.far = 3e9;
  cam.position.copy(c.pos); cam.up.set(0, 1, 0); cam.lookAt(c.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const alt = c.pos.y + GROUND;

  // phases (visibility)
  const room = tc < 6.12;
  const outside = !room && tc < 17.6;
  const cityO = outside ? 1 - smooth((alt - 25e3) / 25e3) : room ? 1 : 0;
  // the deck is drawn from 0:09.4 (it would hide the window Moon over the roofs before that)
  const cloudsO = tc > 9.4 && tc < 17.5 ? smooth((tc - 9.4) / 1.0) * (1 - smooth((alt - 30e3) / 70e3)) : 0;
  const windowMoonO = tc < 10.6 ? 1 - smooth((tc - 9.6) / 1.0) : 0;
  const trueMoon = tc > 16.5 && !inDesk;
  const moonDir = tc < 11 ? new THREE.Vector3(0.12, 0.2, -0.97).normalize() : new THREE.Vector3(0, 1, 0);
  const starO = room ? 0.25 : lerp(0.25, 1.0, smooth((alt - 3e3) / 60e3));
  if (tex) updateSkyEarth(sky, cam, c.pos, {earthO: 1, starO, moonDir: moonDir, cityK: 1});
  moonLight.position.copy(c.pos).add(moonDir.clone().multiplyScalar(10)); moonLight.target.position.copy(c.pos);
  moonLight.intensity = room ? 0.32 : 1.1;
  moonLight.color.set(t > 26.4 ? '#fff1e2' : '#d6def0');
  headLight.intensity = t > 26.4 ? 2.2 : 0.7; headLight.color.set(t > 26.4 ? '#fff4e6' : '#e8ecf6'); moonLight.updateMatrixWorld(); moonLight.target.updateMatrixWorld();
  { const camUp = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), camR = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion);
    headLight.position.copy(c.pos).add(camUp.multiplyScalar(6)).add(camR.multiplyScalar(4)).add(cam.getWorldDirection(new THREE.Vector3()).multiplyScalar(-3));
    headLight.target.position.copy(c.pos).add(cam.getWorldDirection(new THREE.Vector3()).multiplyScalar(10));
    headLight.updateMatrixWorld(); headLight.target.updateMatrixWorld(); }
  lamp.updateMatrixWorld(); lamp.target.updateMatrixWorld();
  (city.mesh.material as THREE.ShaderMaterial).uniforms.uMoon.value.copy(moonDir);
  if (mats) { mats.moonW.uniforms.uFull.value = 1; mats.moonW.uniforms.uGain.value = 2.0; mats.moon.uniforms.uFull.value = 0.04; mats.moon.uniforms.uGain.value = 2.4; }

  // the window Moon: ~8x its real apparent size, low over the roofs across the street (frame 0's goal)
  const WM_DIR = new THREE.Vector3(0.122, 0.205, -0.971).normalize();
  const wmPos = WM_DIR.clone().multiplyScalar(30000);
  // the column, drawn as a stack of segments that shrink toward the camera (float32-safe at any height)
  const colSegs: {y0: number; y1: number}[] = [];
  if (!ps) {
    const D = Math.max(0.05, c.pos.distanceTo(new THREE.Vector3(0, H, 0)));
    let hi = H, len = D * 0.5;
    while (hi > 0 && colSegs.length < 60) { const lo = Math.max(0, hi - len); colSegs.push({y0: lo, y1: hi}); hi = lo; len *= 2; }
  }
  // how wide the column is on screen near its top (px): when it gets thin, a glowing line keeps it visible
  const dTop = c.pos.distanceTo(new THREE.Vector3(0, H, 0));
  const pxPerRad = p.height / (c.fov * DEG);
  const colPx = A8.w / Math.max(dTop, 1e-6) * pxPerRad;
  const lineO = ps ? 0 : smooth((3.0 - colPx) / 2.5);

  // crash debris (fold 15 through the ceiling and the roof)
  const debris = useMemo(() => {
    const r = rng(15); const n = 70;
    const g = new THREE.BoxGeometry(1, 1, 1);
    const mesh = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({color: '#d8d2c6', roughness: 0.9, emissive: '#2a2622'}), n);
    mesh.frustumCulled = false;
    const seeds = Array.from({length: n}, () => ({v: new THREE.Vector3((r() - 0.5) * 2.4, 1.5 + r() * 4.5, (r() - 0.5) * 2.4), s: 0.004 + r() * 0.016,
      y0: ROOF - 0.05 + r() * 0.1, spin: new THREE.Vector3(r() * 9, r() * 9, r() * 9)}));
    return {mesh, seeds};
  }, []);
  const dt = tc - TL.crash;
  if (dt > -0.02 && dt < 2.5) {
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), ps2 = new THREE.Vector3();
    debris.seeds.forEach((s, i) => {
      const k = Math.max(0, dt);
      ps2.set(s.v.x * k, s.y0 + s.v.y * k - 4.9 * k * k, s.v.z * k);
      e.set(s.spin.x * k, s.spin.y * k, s.spin.z * k); q.setFromEuler(e); sc.setScalar(dt < 0 ? 0 : s.s);
      m.compose(ps2, q, sc); debris.mesh.setMatrixAt(i, m);
    });
    debris.mesh.instanceMatrix.needsUpdate = true;
  }

  // the flap geometry
  if (ps && ps.flap) setFlap(fgeo, ps.flap.f, ps.flap.ang, ps.layers * T0);

  // jet at 11 km, passing under the camera around 0:13; the Space Station 4 km below and 10 km out around 0:15
  const camFwdH = new THREE.Vector3(c.look.x - c.pos.x, 0, c.look.z - c.pos.z).normalize();
  const jetT = tc - 13.0;
  const jetPos = new THREE.Vector3(250 * jetT * 1.0, 11000 - GROUND, 0).add(camFwdH.clone().multiplyScalar(2600));
  const issT = tc - 15.0;
  const issPos = new THREE.Vector3(0, 416e3 - GROUND, 0).add(camFwdH.clone().multiplyScalar(9000)).add(new THREE.Vector3(camFwdH.z, 0, -camFwdH.x).multiplyScalar(7660 * issT));

  // ---- HUD
  const hookO = tc < 0 ? smooth((tc + 0.36) / 0.3) : 1 - smooth((tc - TL.hook[1] + 0.3) / 0.3);
  const rolling = t >= TL.roll[0] && t < SWAP + 0.3;
  const rollK = smoother((t - TL.roll[0]) / (TL.roll[1] - TL.roll[0]));
  const cntV = rolling ? lerp(42, 1, rollK) : (inDesk ? count(tc) : t >= TL.dive[0] ? 42 : count(tc));
  const shownH = rolling ? T0 * 2 ** lerp(42, 0, rollK) : H;
  const counterO = 1 - smooth((t - TL.payoff[0]) / 0.2) + smooth((t - TL.roll[0] + 0.2) / 0.25);
  const sub = (() => {
    const list: [number, number, string][] = [
      [6.0, 7.4, 'THROUGH THE ROOF'], [10.0, 11.4, 'PAST THE EIFFEL TOWER · 330 m'], [12.0, 12.95, 'ABOVE THE CLOUDS'],
      [13.0, 13.95, 'ABOVE THE JETS · 11 km'], [14.0, 14.95, 'SPACE BEGINS · 100 km'], [15.0, 16.45, 'PAST THE SPACE STATION · 420 km'],
      [17.0, 17.95, 'TALLER THAN EARTH IS WIDE'], [18.0, 18.95, '7% OF THE WAY TO THE MOON'], [19.0, 19.95, '14% OF THE WAY'],
      [20.0, 21.95, '29% OF THE WAY'], [22.0, 23.9, '57% OF THE WAY'],
    ];
    for (const [a, b, s] of list) if (tc >= a && tc < b) return {s, o: smooth((tc - a) / 0.12) * (1 - smooth((tc - b + 0.15) / 0.15))};
    return null;
  })();
  const moonTagO = smooth((tc - TL.moon_tag[0]) / 0.3) * (1 - smooth((tc - TL.moon_tag[1] + 0.3) / 0.3));
  const sideTagO = smooth((t - 18.0) / 0.4) * (1 - smooth((t - 23.85) / 0.3));
  const suspO = smooth((t - TL.suspense[0]) / 0.25) * (1 - smooth((t - TL.suspense[1] + 0.12) / 0.12));
  const payO = smooth((t - TL.payoff[0]) / 0.25) * (1 - smooth((t - TL.payoff[1] + 0.2) / 0.2));
  const ctaO = smooth((t - TL.cta[0]) / 0.3) * (1 - smooth((t - TL.cta[1] + 0.2) / 0.2));
  // full-screen washes: the crash dust, inside the cloud deck, the Moon flash, the loop's white
  const dust = smooth((tc - 5.995) / 0.025) * (1 - smooth((tc - 6.04) / 0.16));
  const inCloud = (tc > 10 && tc < 12.6) ? clamp01(1 - Math.abs((alt - 2250) / 650)) ** 0.7 : 0;
  const flash = 0;
  const burst = t >= TL.moon - 0.02 && t < TL.moon + 1.2 ? Math.exp(-(t - TL.moon) / 0.25) : 0;
  const white = t < SWAP ? smooth((t - 27.30) / 0.26) : 1 - smoother((t - SWAP) / (DUR - SWAP));

  // projected anchors for tags
  const proj = (v: THREE.Vector3) => { const q = v.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * p.width, y: (-q.y * 0.5 + 0.5) * p.height, vis: q.z < 1}; };
  const wmS = proj(wmPos);
  const moonS = proj(MOON_C), earthS = proj(EARTH_C), tipS = proj(new THREE.Vector3(0, H, 0));

  const lampPos = new THREE.Vector3(-0.55, 0.48, 0.22);
  const beaconA = tc * 1.7;
  const eTop = EIFFEL.clone().add(new THREE.Vector3(0, 324, 0));
  const beamEnd = (a: number) => eTop.clone().add(new THREE.Vector3(Math.cos(a) * 7000, -150, Math.sin(a) * 7000));

  const odo = (v: number, size: number) => {
    // a two-wheel odometer: the ones wheel turns with v, the tens wheel turns while the ones pass 9 -> 0
    const ones = ((v % 10) + 10) % 10, tens = Math.floor(v / 10) + Math.max(0, ones - 9);
    const wheel = (d: number, o: number) => (
      <div style={{height: size, overflow: 'hidden', display: 'inline-block', width: size * 0.58, opacity: o}}>
        <div style={{transform: `translateY(${-d * size}px)`}}>
          {Array.from({length: 11}, (_, i) => <div key={i} style={{height: size, lineHeight: `${size}px`, textAlign: 'center'}}>{i % 10}</div>)}
        </div>
      </div>);
    const tensO = clamp01(v - 9);
    return <span style={{display: 'inline-flex'}}>{tensO > 0.01 && wheel(tens % 10, tensO)}{wheel(ones, 1)}</span>;
  };

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {tex && mats && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, logarithmicDepthBuffer: true, toneMapping: THREE.NoToneMapping}}>
        <RigPF pos={cam.position} look={c.look} fov={c.fov} near={c.near} />
        <SkyEarth mat={sky} />
        <ambientLight intensity={room ? 0.10 : 0.12} color="#8ea0c8" />
        <primitive object={moonLight} />
        {!room && <><primitive object={headLight} /><primitive object={headLight.target} /></>}
        <primitive object={moonLight.target} />

        {/* ---- the room */}
        {room && <>
          <primitive object={lamp} />
          <primitive object={lamp.target} />
          <pointLight position={[0.2, 1.9, 0.9]} intensity={0.25 + 1.2 * smooth((tc - 4.6) / 1.2)} distance={0} decay={2} color="#ffd2a0" />
          <mesh position={[0.04, -0.02, 0.4]} material={mats.desk}><boxGeometry args={[2.4, 0.04, 1.7]} /></mesh>
          {/* back wall with the window (x -0.62..0.70, y 0.06..1.40), 0.45 m deep reveal */}
          <mesh position={[-1.56, 0.6, -0.675]} material={mats.wall}><boxGeometry args={[1.88, 3.6, 0.45]} /></mesh>
          <mesh position={[1.6, 0.6, -0.675]} material={mats.wall}><boxGeometry args={[1.8, 3.6, 0.45]} /></mesh>
          <mesh position={[0.04, -0.37, -0.675]} material={mats.wall}><boxGeometry args={[1.32, 0.86, 0.45]} /></mesh>
          <mesh position={[0.04, 1.825, -0.675]} material={mats.wall}><boxGeometry args={[1.32, 0.85, 0.45]} /></mesh>
          {/* casement frame: outer frame, one stile at the left third, a glazing bar above the Moon */}
          {[[-0.6, 0.73, 0.04, 1.34], [0.68, 0.73, 0.04, 1.34], [0.04, 0.08, 1.32, 0.04], [0.04, 1.38, 1.32, 0.04], [-0.27, 0.73, 0.05, 1.34],
            [-0.435, 0.86, 0.33, 0.03], [0.205, 0.98, 0.95, 0.03]].map(([x, y, w, h], i) => (
            <mesh key={i} position={[x, y, -0.78]} material={mats.frame}><boxGeometry args={[w, h, 0.05]} /></mesh>))}
          <mesh position={[0.04, 0.03, -0.62]} material={mats.jamb}><boxGeometry args={[1.32, 0.03, 0.34]} /></mesh>
          <mesh position={[0, CEIL + 0.3, 0.6]} material={mats.ceil}><boxGeometry args={[6, 0.6, 3.4]} /></mesh>
          <mesh position={[0, -0.76, 0.6]} material={mats.wall}><boxGeometry args={[6, 0.02, 3.4]} /></mesh>
          <mesh position={[-2.6, 0.75, 0.6]} material={mats.wall}><boxGeometry args={[0.1, 3.0, 3.4]} /></mesh>
          <mesh position={[2.6, 0.75, 0.6]} material={mats.wall}><boxGeometry args={[0.1, 3.0, 3.4]} /></mesh>
          {/* a soft contact shadow under the paper */}
          <mesh position={[stackC.x, 0.0003, stackC.z]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[ps ? (ps.base.x1 - ps.base.x0) * 1.25 : A8.w * 1.6, ps ? (ps.base.z1 - ps.base.z0) * 1.25 : A8.d * 1.6]} />
            <meshBasicMaterial color="#000000" map={softTex()} transparent opacity={0.55} depthWrite={false} />
          </mesh>
        </>}

        {/* ---- the paper: flaps, then the column */}
        {ps && <>
          <mesh material={mats.paper} position={[(ps.base.x0 + ps.base.x1) / 2, ps.layers * T0 / 2, (ps.base.z0 + ps.base.z1) / 2]}>
            <boxGeometry args={[ps.base.x1 - ps.base.x0, Math.max(ps.layers * T0, 1e-4), ps.base.z1 - ps.base.z0]} />
          </mesh>
          {ps.flap && <mesh geometry={fgeo} material={mats.paper} />}
        </>}
        {!ps && colSegs.map((s, i) => (
          <mesh key={i} geometry={segGeo} position={[0, s.y1, 0]} scale={[A8.w, s.y1 - s.y0, A8.d]} material={i === 0 ? [mats.side, mats.side, mats.paper, mats.side, mats.side, mats.side] : mats.side}>
          </mesh>))}
        {!ps && <Beam mat={colBeam} a={new THREE.Vector3(0, 0, 0)} b={new THREE.Vector3(0, H, 0)} cam={cam} px={(t > 24 ? 2.8 : 2.2) * u} o={(t > 24 ? 0.95 : 0.75) * lineO} w={p.width} h={p.height} />}
        {!ps && <Glow pos={new THREE.Vector3(0, H, 0)} size={dTop * 0.05} color="#ffffff" o={0.5 * lineO} />}

        {/* ---- the crash */}
        {dt > 0.0 && dt < 2.5 && !room && <primitive object={debris.mesh} />}

        {/* ---- the window Moon (a backdrop, exaggerated) */}
        {windowMoonO > 0.01 && <>
          <mesh position={wmPos} scale={1048} material={mats.moonW}>
            <sphereGeometry args={[1, 64, 32]} />
          </mesh>
          <Glow pos={wmPos} size={1048 * 7} color="#c9d6ff" o={0.22 * windowMoonO} order={-50} />
        </>}

        {/* ---- Paris */}
        {cityO > 0.01 && <>
          <primitive object={city.mesh} />
          <primitive object={city.lamps} />
          <mesh position={[0, -GROUND, 0]} rotation={[-Math.PI / 2, 0, 0]} material={ground}><planeGeometry args={[24000, 24000]} /></mesh>
          <mesh geometry={seine}><meshBasicMaterial color="#05070b" /></mesh>
          <primitive object={eiffel} />
          {!room && alt < 900 && beacon.map((m, i) => <Beam key={i} mat={m} a={eTop} b={beamEnd(beaconA + i * Math.PI)} cam={cam} px={10 * u} o={0.18} w={p.width} h={p.height} />)}
        </>}

        {/* ---- clouds, the jet, the Space Station */}
        {cloudsO > 0.01 && decks.map((m, i) => {
          const y = (i === 0 ? 2200 : 2650) - GROUND;
          m.uniforms.uO.value = cloudsO; m.uniforms.uAbove.value = smooth((c.pos.y - y) / 150); m.uniforms.uCov.value = i === 0 ? 0.52 : 0.6;
          return <mesh key={i} position={[c.pos.x, y, c.pos.z]} rotation={[-Math.PI / 2, 0, 0]} material={m} renderOrder={5 + i}><planeGeometry args={[600000, 600000]} /></mesh>;
        })}
        {jetT > -1.6 && jetT < 1.6 && <>
          <mesh position={jetPos} material={mats.jet}><boxGeometry args={[38, 4, 4]} /></mesh>
          <mesh position={jetPos} material={mats.jet}><boxGeometry args={[8, 0.8, 36]} /></mesh>
          <Glow pos={jetPos.clone().add(new THREE.Vector3(0, 0, -18))} size={60} color="#ff3030" o={0.9} />
          <Glow pos={jetPos.clone().add(new THREE.Vector3(0, 0, 18))} size={60} color="#30ff60" o={0.9} />
          <Glow pos={jetPos} size={110} color="#ffffff" o={(Math.floor(tc * 1.6) % 2 === 0 && (tc * 1.6) % 1 < 0.12) ? 1 : 0.05} />
        </>}
        {issT > -2 && issT < 2 && <primitive object={iss} position={issPos} rotation={[0.2, Math.atan2(camFwdH.x, camFwdH.z), 0]} />}

        {/* ---- the Moon */}
        {trueMoon && <>
          <mesh position={MOON_C} scale={R_M} material={mats.moon}>
            <sphereGeometry args={[1, 128, 64]} />
          </mesh>
          <Glow pos={MOON_C} size={R_M * 9} color="#cfd8ff" o={0.16} order={-60} />
          <Glow pos={new THREE.Vector3(0, MOON_C.y, 0)} size={R_M * 6} color="#ffffff" o={burst} />
        </>}
      </ThreeCanvas>}

      {/* ---- washes */}
      {dust > 0.01 && <AbsoluteFill style={{background: '#d9d3c8', opacity: dust * 0.92}} />}
      {inCloud > 0.01 && <AbsoluteFill style={{background: '#46505f', opacity: inCloud * 0.9}} />}
      {flash > 0.01 && <AbsoluteFill style={{background: '#ffffff', opacity: flash}} />}
      {white > 0.001 && <AbsoluteFill style={{background: '#f6f4ef', opacity: white}} />}

      {/* ---- HUD */}
      {hookO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 236 * u, textAlign: 'center', opacity: hookO}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 92 * u, letterSpacing: 6 * u, color: INK, textShadow: '0 0 24px rgba(0,0,0,0.85)'}}>
            GUESS THE <span style={{color: RED}}>FOLD</span>
          </div>
        </div>)}
      {moonTagO > 0.01 && wmS.vis && (
        <div style={{position: 'absolute', left: wmS.x - 92 * u, top: wmS.y + 86 * u, opacity: moonTagO, transform: 'translateX(-50%)', fontFamily: FONT_LBL, fontSize: 30 * u, letterSpacing: 3 * u, color: INK,
          textShadow: '0 0 12px rgba(0,0,0,0.9)', whiteSpace: 'nowrap'}}>
          MOON <span style={{color: DIM}}>384,400 km</span>
        </div>)}
      {counterO > 0.01 && (
        <div style={{position: 'absolute', left: 70 * u, top: 380 * u, opacity: Math.min(1, counterO), color: INK, textShadow: '0 0 20px rgba(0,0,0,0.9)'}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 28 * u, letterSpacing: 6 * u, color: DIM}}>FOLD</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 128 * u, lineHeight: 1, color: RED}}>{odo(cntV, 128 * u)}</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 44 * u, marginTop: 6 * u, color: INK}}>{fmtLen(shownH)}</div>
          {sub && <div style={{fontFamily: FONT_LBL, fontSize: 27 * u, letterSpacing: 3 * u, color: INK, marginTop: 10 * u, opacity: sub.o}}>{sub.s}</div>}
        </div>)}
      {sideTagO > 0.01 && moonS.vis && (
        <div style={{position: 'absolute', left: moonS.x + 40 * u, top: moonS.y - 16 * u, opacity: sideTagO, fontFamily: FONT_LBL, fontSize: 28 * u, letterSpacing: 3 * u, color: INK, whiteSpace: 'nowrap'}}>
          MOON <span style={{color: DIM}}>384,400 km</span></div>)}
      {sideTagO > 0.01 && earthS.vis && (
        <div style={{position: 'absolute', left: earthS.x + 46 * u, top: earthS.y - 16 * u, opacity: sideTagO, fontFamily: FONT_LBL, fontSize: 28 * u, letterSpacing: 3 * u, color: INK}}>
          EARTH</div>)}
      {suspO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 760 * u, textAlign: 'center', opacity: suspO, fontFamily: FONT_LBL, fontSize: 70 * u, letterSpacing: 4 * u, color: INK,
          textShadow: '0 0 20px rgba(0,0,0,0.9)'}}>ONE MORE FOLD?</div>)}
      {payO > 0.01 && (
        <div style={{position: 'absolute', left: 70 * u, top: 250 * u, textAlign: 'left', opacity: payO, color: INK, textShadow: '0 0 26px rgba(0,0,0,0.9)',
          transform: `translateY(${(1 - payO) * 14 * u}px)`}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 40 * u, letterSpacing: 8 * u, color: DIM}}>FOLD</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 190 * u, lineHeight: 1, color: RED}}>42</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 64 * u, marginTop: 8 * u}}>440,000 km</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 40 * u, letterSpacing: 6 * u, marginTop: 8 * u}}>PAST THE MOON</div>
        </div>)}
      {ctaO > 0.01 && (
        <div style={{position: 'absolute', left: 70 * u, top: 640 * u, textAlign: 'left', opacity: ctaO, color: INK, textShadow: '0 0 20px rgba(0,0,0,0.9)'}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 46 * u, lineHeight: 1.2}}>0.1 mm to the Moon<br />in 42 steps?</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 42 * u, letterSpacing: 5 * u, color: RED, marginTop: 18 * u}}>→ FULL VIDEO</div>
        </div>)}
      {p.debug === true && <div style={{position: 'absolute', left: 10, top: 10, color: '#0f0', fontSize: 22, fontFamily: 'monospace'}}>
        t {t.toFixed(2)} H {fmtLen(H)} alt {fmtLen(Math.max(alt, 0))} px {colPx.toFixed(1)} tip {tipS.x.toFixed(0)},{tipS.y.toFixed(0)}</div>}
    </AbsoluteFill>
  );
};
