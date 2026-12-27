/** all_gold reel hero (vertical 1080x1920): "All mined gold: fill a stadium?" (REELS_PLANS #29, standalone: reels/all_gold).
 *  0-1.5 s   a drone dives with one gold bar over an empty floodlit stadium at night; the bar lands on the centre spot
 *  2-12.5    every tonne ever mined lands there as one solid cube at true scale, era by era (before 1848, by 1950, today):
 *            bars rain onto it, the camera settles into a low slow orbit
 *  12.5      it stops at 22.6 m: it covers just the centre circle (low, near camera; the stadium behind for scale)
 *  15.5-21   the camera tilts down and dives through the cube and the pitch to Earth cut open at night: the core glows gold
 * Timeline (cube side per frame, the bar's fall): reels/all_gold/make_spec.py -> data/all_gold_tl.json.
 * Everything is at real size in metres: pitch 105 x 68 m (FIFA), centre circle r 9.15 m, goals 7.32 x 2.44 m; the Earth
 * scene is in km (R 6,371, outer core 3,480, inner core 1,221). The stadium is procedural (no real venue, no logos). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import type {HeroCtx} from '../kit/heroes';
import TLraw from './data/all_gold_tl.json';

const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; fps: number; rho: number; total_t: number; side_final: number;
  bar: {h0: number; v0: number; g: number}; side: number[]; tonnes: number[]};
const EV = TL.ev;
const DW = 1080, DH = 1920;
const GOLD_UI = '#FFD54A', INK = '#F6D58A';
const FONT = "'AG Copperplate', 'Copperplate Gothic', serif";   // Copperplate Gothic Bold, loaded from three/public/all_gold (DirectWrite won't match it by name)
const PL = 105, PW = 68;                        // pitch (m)
const R_E = 6371, R_OC = 3480, R_IC = 1221;      // km

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rng = (seed: number) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };

const tab = (arr: number[], t: number) => { const f = clamp01(t / TL.dur) * (arr.length - 1), i = Math.min(arr.length - 2, Math.floor(f)); return lerp(arr[i], arr[i + 1], f - i); };
const sideAt = (t: number) => (t < EV.rain ? 0 : tab(TL.side, t));
const barY = (t: number) => Math.max(0, TL.bar.h0 - TL.bar.v0 * t - 0.5 * TL.bar.g * t * t);
const barV = (t: number) => (barY(t) > 0 ? -(TL.bar.v0 + TL.bar.g * t) : 0);

// ---------- camera ----------
type Key = {t: number; p: THREE.Vector3; m?: THREE.Vector3};
/** Hermite through keys; tangents from neighbours (time-scaled), zero at the ends unless given */
const hermite = (keys: Key[], t: number) => {
  if (t <= keys[0].t) return keys[0].p.clone();
  const n = keys.length;
  if (t >= keys[n - 1].t) return keys[n - 1].p.clone();
  let i = 0; while (keys[i + 1].t < t) i++;
  const tan = (j: number) => keys[j].m ?? (j === 0 || j === n - 1 ? v3(0, 0, 0) : keys[j + 1].p.clone().sub(keys[j - 1].p).divideScalar(keys[j + 1].t - keys[j - 1].t));
  const a = keys[i], b = keys[i + 1], h = b.t - a.t, u = (t - a.t) / h, u2 = u * u, u3 = u2 * u;
  return a.p.clone().multiplyScalar(2 * u3 - 3 * u2 + 1).addScaledVector(tan(i), h * (u3 - 2 * u2 + u))
    .addScaledVector(b.p, -2 * u3 + 3 * u2).addScaledVector(tan(i + 1), h * (u3 - u2));
};
const FOLLOW = v3(0, 1.2, 0.65);                        // camera offset from the falling bar (m): the bar sits just below centre
const FDIR = v3(0, -Math.sin(1.01), -Math.cos(1.01));   // 58 deg down: the pitch fills the frame under the bar
const orbit = (t: number) => {
  // polar from the +x end. Build: the camera arcs in and sinks to pitch level, so in the surge the cube grows out of the top of
  // the frame (will it fill the stadium?). Payoff: it pulls back and up into a lower-tier seat behind the goal (d ~10 m, ~2 m
  // above the seat slope), the only place inside the bowl far enough for the whole cube to fill about a third of the frame.
  const u1 = smooth((t - EV.arrive) / (PULL0 - EV.arrive)), u2 = smooth((t - PULL0) / (PULL1 - PULL0));
  const s = sideAt(t);
  // final seat: a corner of the lower tier (34-38 deg off the long axis, the stand front is at R ~69 there; d ~11 m, ~1.6 m
  // above the seat slope), so two faces of the cube catch the light and it reads as a block
  const ph = lerp(lerp(0.55, 0.42, u1), 0.62, u2) + 0.02 * Math.max(0, t - PULL1);
  const R = lerp(lerp(50, 40, u1), 80, u2), y = lerp(lerp(6, 2.4, u1), 10.9, u2);
  const ly = lerp(lerp(s * 0.5 + 1.0, Math.min(14, s * 0.62 + 1), u1), s * 0.5 + 1.0, u2);
  return {pos: v3(R * Math.cos(ph), y, R * Math.sin(ph)), look: v3(0, ly, 0)};
};
const PULL0 = EV.payoff - 1.5, PULL1 = EV.payoff + 0.05;
const orbitTan = (t: number, w: 'pos' | 'look') => orbit(t + 0.01)[w].clone().sub(orbit(t - 0.01)[w]).divideScalar(0.02);
const T5 = 0.5;
const POSK: Key[] = [
  {t: T5, p: v3(0, barY(T5), 0).add(FOLLOW), m: v3(0, barV(T5), 0)},
  {t: 1.5, p: v3(8, 30, 26)}, {t: 2.5, p: v3(14, 15, 30)}, {t: 4.5, p: v3(30, 8.5, 31)},
  {t: EV.arrive, p: orbit(EV.arrive).pos, m: orbitTan(EV.arrive, 'pos')},
];
const LOOKK: Key[] = [
  {t: T5, p: v3(0, barY(T5), 0).addScaledVector(FDIR, 3), m: v3(0, barV(T5) * 0.85, 0)},
  {t: 1.5, p: v3(0, 0.3, 0)}, {t: 2.5, p: v3(0, 1.8, 0)}, {t: 4.5, p: v3(0, 4.5, 0)},
  {t: EV.arrive, p: orbit(EV.arrive).look, m: orbitTan(EV.arrive, 'look')},
];
type CamS = {pos: THREE.Vector3; q: THREE.Quaternion; fov: number; earth: boolean};
const lookQ = (pos: THREE.Vector3, look: THREE.Vector3, up = v3(0, 1, 0)) => {
  const m = new THREE.Matrix4().lookAt(pos, look, up);
  return new THREE.Quaternion().setFromRotationMatrix(m);
};
const T_TOP = EV.dive + 0.6, T_IN = EV.dive + 1.0, T_EARTH = EV.dive + 1.05;
// a high three-quarter view (32 deg up, 48 deg round from +z) into the removed octant: three quarter-disc faces meet at the centre
const EARTHK: Key[] = [
  {t: T_EARTH, p: v3(1800, 9800, 1600)}, {t: EV.dive + 1.8, p: v3(11000, 13000, 9500)},
  {t: EV.core + 0.5, p: v3(19500, 16800, 17500)}, {t: TL.dur, p: v3(21500, 17800, 19200)},
];
const EARTHL: Key[] = [
  {t: T_EARTH, p: v3(0, 1500, 0)}, {t: EV.dive + 1.8, p: v3(0, 300, 0)}, {t: EV.core + 0.5, p: v3(0, -600, 0)}, {t: TL.dur, p: v3(0, -600, 0)},
];
const camAt = (t: number): CamS => {
  if (t >= T_EARTH) {
    const pos = hermite(EARTHK, t), look = hermite(EARTHL, t);
    return {pos, q: lookQ(pos, look), fov: 40, earth: true};
  }
  let pos: THREE.Vector3, look: THREE.Vector3;
  if (t <= T5) { pos = v3(0, barY(t), 0).add(FOLLOW); look = v3(0, barY(t), 0).addScaledVector(FDIR, 3); }
  else if (t < EV.arrive) { pos = hermite(POSK, t); look = hermite(LOOKK, t); }
  else { const o = orbit(Math.min(t, EV.dive)); pos = o.pos; look = o.look; }
  const fov = t < EV.arrive ? 50 : lerp(lerp(50, 58, smooth((t - EV.arrive) / (PULL0 - EV.arrive))), 64, smooth((t - PULL0) / (PULL1 - PULL0))) - 4 * smooth((t - PULL1) / 2.5);
  let q = lookQ(pos, look);
  if (t > EV.dive) {   // tilt to straight down while rising, then plunge into the cube's top
    const o = orbit(EV.dive), u = smooth((t - EV.dive) / (T_TOP - EV.dive));
    const top = v3(0, 78, 0), qTop = lookQ(top, v3(0, 0, 0), v3(-o.pos.x, 0, -o.pos.z).normalize());
    q = lookQ(o.pos, o.look).slerp(qTop, u);
    pos = o.pos.clone().lerp(top, u);
    const w = clamp01((t - T_TOP) / (T_IN - T_TOP));
    pos.y = lerp(top.y, 14, w * w * w);
    return {pos, q, fov: lerp(56, 52, u), earth: false};
  }
  // beat jolts: era beats and the thunk
  const jolt = [EV.rush, EV.surge, EV.payoff].reduce((a, e) => { const d = t - e; return a + (d > 0 && d < 0.6 ? (e === EV.payoff ? 0.09 : 0.035) * Math.exp(-d * 9) * Math.sin(d * 52) : 0); }, 0);
  pos = pos.clone(); pos.y += jolt * Math.max(1, pos.length() * 0.06);
  return {pos, q, fov, earth: false};
};
const makeCamera = (c: CamS, W: number, H: number) => {
  const k = new THREE.PerspectiveCamera(c.fov, W / H, c.earth ? 50 : 0.03, c.earth ? 2e5 : 6000);
  k.position.copy(c.pos); k.quaternion.copy(c.q); k.updateMatrixWorld(); k.updateProjectionMatrix();
  return k;
};
const Rig: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => {
  const {camera} = useThree();
  const k = camera as THREE.PerspectiveCamera;
  k.fov = c.fov; k.aspect = c.aspect; k.near = c.near; k.far = c.far; k.position.copy(c.position); k.quaternion.copy(c.quaternion);
  k.updateProjectionMatrix(); k.updateMatrixWorld();
  return null;
};

// ---------- textures (drawn once, synchronously) ----------
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true, repeat = false) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 16; t.needsUpdate = true;
  return t;
};
const GX = 128, GZ = 92, PPM = 32;                // ground texture: 128 x 92 m at 32 px/m
const pitchTex = () => canvasTex(GX * PPM, GZ * PPM, (g) => {
  const X = (m: number) => (m + GX / 2) * PPM, Y = (m: number) => (m + GZ / 2) * PPM;
  g.fillStyle = '#142c16'; g.fillRect(0, 0, GX * PPM, GZ * PPM);
  for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? '#22501f' : '#2c6127'; g.fillRect(X(-PL / 2 + i * PL / 20), Y(-PW / 2 - 2), PL / 20 * PPM + 1, (PW + 4) * PPM); }
  const R = rng(3);
  for (let i = 0; i < 90000; i++) { g.fillStyle = R() > 0.5 ? 'rgba(255,255,220,0.05)' : 'rgba(0,20,0,0.07)'; g.fillRect(R() * GX * PPM, R() * GZ * PPM, 2, 2); }
  // grass grain: short blades leaning with the mowing direction of each stripe
  g.lineWidth = 1;
  for (let i = 0; i < 260000; i++) {
    const x = R() * GX * PPM, y = R() * GZ * PPM, stripe = Math.floor((x / PPM - GX / 2 + PL / 2) / (PL / 20)), dir = stripe % 2 ? 1 : -1;
    g.strokeStyle = R() > 0.55 ? `rgba(150,200,120,${0.05 + 0.07 * R()})` : `rgba(0,15,0,${0.08 + 0.08 * R()})`;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + dir * (2 + 3 * R()), y - 3 - 4 * R()); g.stroke();
  }
  g.strokeStyle = 'rgba(244,244,236,0.93)'; g.fillStyle = 'rgba(244,244,236,0.93)'; g.lineWidth = 0.12 * PPM;
  const rect = (x0: number, z0: number, x1: number, z1: number) => g.strokeRect(X(x0), Y(z0), (x1 - x0) * PPM, (z1 - z0) * PPM);
  const arc = (x: number, z: number, r: number, a0 = 0, a1 = Math.PI * 2) => { g.beginPath(); g.arc(X(x), Y(z), r * PPM, a0, a1); g.stroke(); };
  const dot = (x: number, z: number) => { g.beginPath(); g.arc(X(x), Y(z), 0.12 * PPM, 0, Math.PI * 2); g.fill(); };
  rect(-PL / 2, -PW / 2, PL / 2, PW / 2);
  g.beginPath(); g.moveTo(X(0), Y(-PW / 2)); g.lineTo(X(0), Y(PW / 2)); g.stroke();
  arc(0, 0, 9.15); dot(0, 0);
  for (const s of [-1, 1]) {
    const gx = s * PL / 2;
    rect(Math.min(gx, gx - s * 16.5), -20.16, Math.max(gx, gx - s * 16.5), 20.16);
    rect(Math.min(gx, gx - s * 5.5), -9.16, Math.max(gx, gx - s * 5.5), 9.16);
    dot(gx - s * 11, 0);
    const a = Math.acos(5.5 / 9.15);    // the arc outside the box: the box edge is 5.5 m from the spot
    if (s > 0) arc(gx - 11, 0, 9.15, Math.PI - a, Math.PI + a); else arc(gx + 11, 0, 9.15, -a, a);
    for (const zz of [-1, 1]) arc(gx, zz * PW / 2, 1, 0, Math.PI * 2);
  }
});
/** corner arcs are drawn as full circles above; mask the outside halves with run-off colour is unnecessary at this scale */
const seatTex = () => canvasTex(1024, 512, (g) => {   // 16 seats x 8 rows (8 m x 7.64 m along the slope), one stair aisle
  g.fillStyle = '#34363c'; g.fillRect(0, 0, 1024, 512);
  const R = rng(9);
  for (let r = 0; r < 8; r++) {
    const y = r * 64, row = 0.9 + 0.2 * R();
    g.fillStyle = '#1d1f24'; g.fillRect(0, y + 50, 1024, 14);
    for (let s = 0; s < 15; s++) {
      const x = s * 64 + 4, shade = row * (0.9 + 0.2 * R());
      g.fillStyle = `rgb(${Math.round(52 * shade)},${Math.round(76 * shade)},${Math.round(128 * shade)})`; g.fillRect(x, y + 10, 56, 34);
      g.fillStyle = `rgba(170,190,230,${0.28 * shade})`; g.fillRect(x, y + 10, 56, 4);
      g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(x, y + 44, 56, 6);
    }
    g.fillStyle = '#5a5c62'; g.fillRect(964, y, 60, 64); g.fillStyle = '#2a2c31'; g.fillRect(964, y + 56, 60, 8);   // stairs
  }
}, true, true);
const fasciaTex = () => canvasTex(512, 128, (g) => {
  g.fillStyle = '#000000'; g.fillRect(0, 0, 512, 128);
  const gr = g.createLinearGradient(0, 40, 0, 88); gr.addColorStop(0, 'rgba(255,214,140,0)'); gr.addColorStop(0.5, 'rgba(255,226,170,1)'); gr.addColorStop(1, 'rgba(255,214,140,0)');
  g.fillStyle = gr; g.fillRect(0, 40, 512, 48);
}, true, true);
const edgeTex = () => canvasTex(512, 64, (g) => {
  g.fillStyle = '#000'; g.fillRect(0, 0, 512, 64);
  for (let i = 0; i < 16; i++) { const gr = g.createRadialGradient(i * 32 + 16, 32, 0, i * 32 + 16, 32, 16); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.4, 'rgba(240,244,255,0.8)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(i * 32, 0, 32, 64); }
}, true, true);
const boardTex = () => canvasTex(1024, 64, (g) => {
  const gr = g.createLinearGradient(0, 0, 1024, 0);
  gr.addColorStop(0, '#0b2a6b'); gr.addColorStop(0.35, '#1a64c8'); gr.addColorStop(0.5, '#e8b23a'); gr.addColorStop(0.65, '#1a64c8'); gr.addColorStop(1, '#0b2a6b');
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 64);
  g.fillStyle = 'rgba(0,0,0,0.35)'; for (let x = 0; x < 1024; x += 4) g.fillRect(x, 0, 1, 64);
}, true, true);
const lampTex = () => canvasTex(512, 256, (g) => {
  g.fillStyle = '#0c0d10'; g.fillRect(0, 0, 512, 256);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 8; c++) {
    const x = 32 + c * 64, y = 32 + r * 64, gr = g.createRadialGradient(x, y, 0, x, y, 28);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.55, '#f2f4ff'); gr.addColorStop(0.8, 'rgba(180,190,220,0.4)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x - 30, y - 30, 60, 60);
  }
});
/** gold bars in running bond seen from the side (0.255 x 0.045 m): tangent-space normal map tile of 2.04 x 2.025 m */
const BAR_TILE_U = 2.04, BAR_TILE_V = 2.025;
const barsNormal = () => canvasTex(1024, 1024, (g) => {
  g.fillStyle = 'rgb(128,128,255)'; g.fillRect(0, 0, 1024, 1024);
  const bw = 128, bh = 1024 / 45;
  for (let r = 0; r < 45; r++) for (let c = -1; c < 9; c++) {
    const x = c * bw + (r % 2 ? bw / 2 : 0), y = r * bh;
    g.fillStyle = 'rgb(128,190,235)'; g.fillRect(x, y, bw, 3);
    g.fillStyle = 'rgb(128,66,235)'; g.fillRect(x, y + bh - 3, bw, 3);
    g.fillStyle = 'rgb(70,128,235)'; g.fillRect(x, y, 4, bh);
    g.fillStyle = 'rgb(186,128,235)'; g.fillRect(x + bw - 4, y, 4, bh);
  }
}, false, true);

// ---------- stadium geometry ----------
type PP = {x: number; z: number; nx: number; nz: number};
const AX = 62.5, BZ = 43, RC = 16;
const bowlPath = (): PP[] => {
  const pts: PP[] = [];
  const C: [number, number, number][] = [[AX - RC, BZ - RC, 0], [-(AX - RC), BZ - RC, Math.PI / 2], [-(AX - RC), -(BZ - RC), Math.PI], [AX - RC, -(BZ - RC), 1.5 * Math.PI]];
  for (let q = 0; q < 4; q++) {
    const [cx, cz, a0] = C[q];
    for (let i = 0; i <= 24; i++) { const a = a0 + (i / 24) * Math.PI / 2; pts.push({x: cx + RC * Math.cos(a), z: cz + RC * Math.sin(a), nx: Math.cos(a), nz: Math.sin(a)}); }
    const [dx, dz] = C[(q + 1) % 4], ae = a0 + Math.PI / 2, S = q % 2 ? 24 : 40;
    for (let i = 1; i < S; i++) { const u = i / S; pts.push({x: lerp(cx, dx, u) + RC * Math.cos(ae), z: lerp(cz, dz, u) + RC * Math.sin(ae), nx: Math.cos(ae), nz: Math.sin(ae)}); }
  }
  pts.push({...pts[0]});
  return pts;
};
/** a surface swept along the bowl path through profile points (d = outward offset from the stand front, y = height) */
const sweep = (path: PP[], prof: [number, number][], tileU: number, tileV: number) => {
  const N = path.length, P = prof.length, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  let vAcc = 0;
  for (let j = 0; j < P; j++) {
    if (j > 0) vAcc += Math.hypot(prof[j][0] - prof[j - 1][0], prof[j][1] - prof[j - 1][1]);
    const [d, y] = prof[j];
    let L = 0, px = 0, pz = 0;
    for (let i = 0; i < N; i++) {
      const p = path[i], x = p.x + p.nx * d, z = p.z + p.nz * d;
      if (i > 0) L += Math.hypot(x - px, z - pz);
      px = x; pz = z;
      pos.push(x, y, z); uv.push(L / tileU, vAcc / tileV);
    }
  }
  for (let j = 0; j < P - 1; j++) for (let i = 0; i < N - 1; i++) {
    const a = j * N + i, b = a + 1, c = a + N, e = c + 1;
    idx.push(a, c, b, b, c, e);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
};
const TAN33 = Math.tan(33 * Math.PI / 180), TAN37 = Math.tan(37 * Math.PI / 180);
const PROF = {
  wall: [[0, 0], [0, 2.2]] as [number, number][],
  low: [[0, 2.2], [24, 2.2 + 24 * TAN33]] as [number, number][],
  fascia: [[24, 2.2 + 24 * TAN33], [24, 21.8]] as [number, number][],
  up: [[24, 21.8], [48, 21.8 + 24 * TAN37]] as [number, number][],
  back: [[48, 21.8 + 24 * TAN37], [48, 44], [54, 44], [54, 0]] as [number, number][],
  roofTop: [[56, 47.6], [15, 46.3]] as [number, number][],
  roofUnder: [[56, 46.0], [15, 45.3]] as [number, number][],
  roofEdge: [[15, 45.3], [15, 46.3]] as [number, number][],
};
const TOWERS = [v3(88, 0, 68), v3(-88, 0, 68), v3(-88, 0, -68), v3(88, 0, -68)];
const HEAD_Y = 62;
const headPos = (b: THREE.Vector3) => v3(b.x * 0.97, HEAD_Y, b.z * 0.97);

// ---------- environment ----------
const NightEnv: React.FC = () => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const w = 256, h = 128, data = new Float32Array(w * h * 4);
    const heads = TOWERS.map((b) => headPos(b).normalize());
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const lon = (x / w) * 2 * Math.PI - Math.PI, lat = Math.PI / 2 - (y / h) * Math.PI;
      const d = v3(Math.cos(lat) * Math.sin(lon), Math.sin(lat), Math.cos(lat) * Math.cos(lon));
      // studio-style night: dark sky, dark ground, a warm ring of roof lights and four big warm light banks (the towers)
      let r = 0.03 + 0.16 * Math.max(0, Math.sin(lat)) ** 3, gg = r * 0.85, bb = r * 0.7;     // the lit haze overhead
      if (lat < 0) { r = 0.11; gg = 0.08; bb = 0.05; }                                         // a warm dark floor bounce
      const ring = Math.exp(-Math.pow((lat - 0.2) / 0.05, 2)) + 0.8 * Math.exp(-Math.pow((lat - 0.02) / 0.04, 2));
      r += 0.9 * ring; gg += 0.75 * ring; bb += 0.55 * ring;
      for (const hd of heads) { const s = Math.max(0, d.dot(hd)); const v = Math.pow(s, 300) * 60 + Math.pow(s, 40) * 1.2 + Math.pow(s, 6) * 0.08; r += v; gg += v * 0.9; bb += v * 0.72; }
      const i = (y * w + x) * 4; data[i] = r; data[i + 1] = gg; data[i + 2] = bb; data[i + 3] = 1;
    }
    const tex = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType);
    tex.mapping = THREE.EquirectangularReflectionMapping; tex.needsUpdate = true;
    const pm = new THREE.PMREMGenerator(gl); const rt = pm.fromEquirectangular(tex); pm.dispose();
    return rt.texture;
  }, [gl]);
  scene.environment = env; scene.environmentIntensity = 1;
  return null;
};
/** the gold's reflections: a live cube capture of the stadium from the cube's centre (the cube and the rain hidden) */
/** the probe sees the stadium as a photographer would light gold: the turf swapped for black, big warm light cards behind
 *  the towers switched on (they exist only for the probe), the beams hidden; so the gold mirrors floodlights and night, never green */
const GoldProbe: React.FC<{rt: THREE.WebGLCubeRenderTarget; at: THREE.Vector3; hide: THREE.Object3D[]; show: THREE.Object3D[];
  swap: [THREE.Mesh, THREE.Material, THREE.Material]; on: boolean}> = ({rt, at, hide, show, swap, on}) => {
  const cam = React.useMemo(() => new THREE.CubeCamera(0.3, 4000, rt), [rt]);
  const done = React.useRef(false);
  // what the probe sees is static (the cube, bars and beams are hidden; the stands, lights and cards never move), so it is
  // captured once per browser tab from a fixed point at the finished cube's centre: identical in every tab and frame, and
  // it saves six stadium renders per frame
  useFrame(({gl, scene}) => {
    if (!on || done.current) return;
    done.current = true;
    cam.position.copy(at);
    const vis = hide.map((o) => o.visible);
    hide.forEach((o) => { o.visible = false; });
    show.forEach((o) => { o.visible = true; });
    swap[0].material = swap[2];
    cam.update(gl, scene);
    swap[0].material = swap[1];
    show.forEach((o) => { o.visible = false; });
    hide.forEach((o, i) => { o.visible = vis[i]; });
    (rt.texture as THREE.Texture & {needsPMREMUpdate?: boolean}).needsPMREMUpdate = true;
  });
  return null;
};

const LDV = '#include <common>\n#include <logdepthbuf_pars_vertex>\n', LDF = '#include <common>\n#include <logdepthbuf_pars_fragment>\n';
const SKY_V = `${LDV}varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
#include <logdepthbuf_vertex>
}`;
const SKY_F = `${LDF}varying vec3 vD;
float hash3(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void main(){
  #include <logdepthbuf_fragment>
  float h = vD.y;
  vec3 zen = vec3(0.003, 0.006, 0.020), hor = vec3(0.030, 0.034, 0.060), haze = vec3(0.10, 0.08, 0.075);
  vec3 c = mix(hor, zen, smoothstep(0.0, 0.55, h)) + haze * exp(-max(h, 0.0) * 9.0) * 0.6;
  vec3 q = floor(vD * 520.0); float s = hash3(q);
  if (s > 0.9978 && h > 0.12) c += vec3(0.9, 0.92, 1.0) * (s - 0.9978) * 300.0 * smoothstep(0.12, 0.4, h);
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const BEAM_V = `${LDV}varying float vY; varying vec3 vN; varying vec3 vV; uniform float uH;
void main(){ vY = position.y / uH + 0.5; vec4 w = modelMatrix * vec4(position, 1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz);
  gl_Position = projectionMatrix * viewMatrix * w;
#include <logdepthbuf_vertex>
}`;
const BEAM_F = `${LDF}varying float vY; varying vec3 vN; varying vec3 vV; uniform float uA;
void main(){
  #include <logdepthbuf_fragment>
  float edge = pow(abs(dot(normalize(vN), normalize(vV))), 2.0);
  float a = uA * edge * (0.25 + 0.75 * pow(vY, 1.6));
  gl_FragColor = vec4(vec3(1.0, 0.93, 0.82) * a, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const CUT_V = `${LDV}varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
#include <logdepthbuf_vertex>
}`;
const CUT_F = `${LDF}varying vec2 vP; uniform float uT; uniform float uShade;
float hash2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y); }
void main(){
  #include <logdepthbuf_fragment>
  float r = length(vP) / ${R_E.toFixed(1)};
  float n = noise2(vP / 300.0 + uT * 0.2);
  float ic = ${(R_IC / R_E).toFixed(4)}, oc = ${(R_OC / R_E).toFixed(4)}, um = ${(5711 / R_E).toFixed(4)}, cr = 0.9945;
  vec3 c;
  if (r < ic) c = mix(vec3(2.6, 1.85, 0.62), vec3(2.1, 1.4, 0.36), r / ic);                                  // inner core: white-gold glow
  else if (r < oc) c = mix(vec3(1.75, 1.08, 0.26), vec3(1.05, 0.52, 0.07), (r - ic) / (oc - ic)) * (0.92 + 0.16 * n);   // outer core: molten amber
  else if (r < um) c = mix(vec3(0.46, 0.12, 0.035), vec3(0.24, 0.055, 0.025), (r - oc) / (um - oc));      // lower mantle
  else if (r < cr) c = vec3(0.30, 0.085, 0.03);                                                           // upper mantle
  else c = vec3(0.30, 0.27, 0.24);                                                                         // crust
  float px = 9.0;   // crisp boundaries: a fine dark line between layers
  for (int j = 0; j < 4; j++) { float b = j == 0 ? ic : j == 1 ? oc : j == 2 ? um : cr; float q = (r - b) * ${R_E.toFixed(1)} / px / 4.0; c *= 1.0 - 0.55 * exp(-q * q); }
  c *= r < ic ? 1.0 : uShade;   // each cut plane its own light level, so the three faces read as planes (the inner core glows evenly)
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const ATM_V = `${LDV}varying vec3 vN; varying vec3 vV; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w;
#include <logdepthbuf_vertex>
}`;
const ATM_F = `${LDF}varying vec3 vN; varying vec3 vV; void main(){
#include <logdepthbuf_fragment>
  float f = pow(1.0 - abs(dot(vN, vV)), 4.0); gl_FragColor = vec4(vec3(0.25, 0.45, 1.0) * f * 0.9, f);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; setTex(t); }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// ---------- the bar rain (visual: bars land on the cube's top at the rate the volume grows) ----------
const RAIN_N = 1400;
type Drop = {tl: number; x: number; z: number; H: number; ax: THREE.Vector3; spin: number; a0: number};
const makeRain = (): Drop[] => {
  const R = rng(17), tn = TL.tonnes, out: Drop[] = [];
  const i0 = Math.round(EV.rain * TL.fps), i1 = Math.round(EV.payoff * TL.fps), tot = tn[i1] - tn[i0];
  for (let k = 0; k < RAIN_N; k++) {
    const target = tn[i0] + tot * Math.pow((k + R()) / RAIN_N, 0.9);
    let j = i0; while (j < i1 && tn[j] < target) j++;
    out.push({tl: j / TL.fps, x: R() - 0.5, z: R() - 0.5, H: 18 + 26 * R(), ax: v3(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), spin: 4 + 8 * R(), a0: R() * 6.28});
  }
  return out;
};

// ---------- the hero ----------
export const AllGoldReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const night = useTex('if_night.jpg');
  const [fontOk, setFontOk] = React.useState(false);
  const [fh] = React.useState(() => delayRender('ag_copper'));
  React.useEffect(() => {
    new FontFace('AG Copperplate', `url(${staticFile('all_gold/ag_copper.ttf')})`, {weight: '100 900'}).load()
      .then((f) => { document.fonts.add(f); setFontOk(true); continueRender(fh); }).catch((e) => cancelRender(e));
  }, [fh]);
  const tex = React.useMemo(() => ({pitch: pitchTex(), seat: seatTex(), fascia: fasciaTex(), edge: edgeTex(), board: boardTex(), lamp: lampTex(), bars: barsNormal()}), []);
  const path = React.useMemo(bowlPath, []);
  const geo = React.useMemo(() => ({
    wall: sweep(path, PROF.wall, 4, 2.2), low: sweep(path, PROF.low, 8, 7.64), fascia: sweep(path, PROF.fascia, 8, 4.0), up: sweep(path, PROF.up, 8, 7.64),
    back: sweep(path, PROF.back, 6, 6), roofTop: sweep(path, PROF.roofTop, 10, 10), roofUnder: sweep(path, PROF.roofUnder, 10, 10), roofEdge: sweep(path, PROF.roofEdge, 6, 1.0),
  }), [path]);
  const mats = React.useMemo(() => {
    tex.fascia.repeat.set(1, 1);
    return {
      grass: new THREE.MeshPhysicalMaterial({map: tex.pitch, roughness: 0.82, metalness: 0, envMapIntensity: 0.25, sheen: 0.5, sheenColor: new THREE.Color('#9ed890'), sheenRoughness: 0.35}),
      grassDark: new THREE.MeshBasicMaterial({color: new THREE.Color().setRGB(0.13, 0.09, 0.05, THREE.LinearSRGBColorSpace)}),
      seat: new THREE.MeshStandardMaterial({map: tex.seat, roughness: 0.75, metalness: 0, envMapIntensity: 0.3, side: THREE.DoubleSide}),
      concrete: new THREE.MeshStandardMaterial({color: '#62656c', roughness: 0.9, metalness: 0, envMapIntensity: 0.25, side: THREE.DoubleSide}),
      fascia: new THREE.MeshStandardMaterial({color: '#15171c', roughness: 0.6, emissive: '#ffffff', emissiveMap: tex.fascia, emissiveIntensity: 3.2, side: THREE.DoubleSide}),
      roof: new THREE.MeshStandardMaterial({color: '#23262d', roughness: 0.7, metalness: 0.2, envMapIntensity: 0.3, side: THREE.DoubleSide}),
      edge: new THREE.MeshStandardMaterial({color: '#000000', emissive: '#ffffff', emissiveMap: tex.edge, emissiveIntensity: 9, side: THREE.DoubleSide}),
      board: new THREE.MeshStandardMaterial({color: '#000000', emissive: '#ffffff', emissiveMap: tex.board, emissiveIntensity: 1.6, side: THREE.DoubleSide}),
      lamp: new THREE.MeshStandardMaterial({color: '#000000', emissive: '#ffffff', emissiveMap: tex.lamp, emissiveIntensity: 14}),
      mast: new THREE.MeshStandardMaterial({color: '#5b5f68', roughness: 0.55, metalness: 0.6, envMapIntensity: 0.6}),
      post: new THREE.MeshStandardMaterial({color: '#f4f4f0', roughness: 0.4, metalness: 0.1}),
    };
  }, [tex]);
  const rt = React.useMemo(() => new THREE.WebGLCubeRenderTarget(512, {type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter}), []);
  const gold = React.useMemo(() => {
    const m = new THREE.MeshPhysicalMaterial({metalness: 1, roughness: 0.2, envMap: rt.texture, envMapIntensity: 1.25, normalMap: tex.bars,
      normalScale: new THREE.Vector2(0.65, 0.65), anisotropy: 0.55, anisotropyRotation: 0});
    m.color.setRGB(1.0, 0.766, 0.336, THREE.LinearSRGBColorSpace);        // measured reflectance of gold (VISUAL_CARD 3)
    return m;
  }, [rt, tex]);
  const goldPlain = React.useMemo(() => { const m = gold.clone(); m.normalMap = null; m.anisotropy = 0.3; m.roughness = 0.3; m.envMap = null; m.envMapIntensity = 2.2; return m; }, [gold]);
  const goldTop = React.useMemo(() => { const m = gold.clone(); m.roughness = 0.34; m.anisotropy = 0.2; return m; }, [gold]);
  const cubeGeo = React.useMemo(() => new RoundedBoxGeometry(1, 1, 1, 5, 0.014), []);
  const barGeo = React.useMemo(() => {   // a cast bar's trapezoid: 255 x 80 mm base, 235 x 64 mm top, 45 mm tall
    const g = new RoundedBoxGeometry(0.255, 0.045, 0.08, 3, 0.006), a = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < a.count; i++) { const f = (a.getY(i) + 0.0225) / 0.045; a.setX(i, a.getX(i) * lerp(1, 0.92, f)); a.setZ(i, a.getZ(i) * lerp(1, 0.8, f)); }
    g.computeVertexNormals(); return g;
  }, []);
  const cube = React.useMemo(() => new THREE.Mesh(cubeGeo, [gold, gold, goldTop, gold, gold, gold]), [cubeGeo, gold, goldTop]);
  const rain = React.useMemo(makeRain, []);
  const rainMesh = React.useMemo(() => { const m = new THREE.InstancedMesh(barGeo, goldPlain, RAIN_N); m.frustumCulled = false; m.castShadow = false; return m; }, [barGeo, goldPlain]);
  const firstBar = React.useMemo(() => new THREE.Mesh(barGeo, goldPlain), [barGeo, goldPlain]);
  const spots = React.useMemo(() => TOWERS.map((b) => {
    const l = new THREE.SpotLight('#FFE7C8', 50000, 0, 0.4, 0.9, 2);   // 4000 K LED banks: each tower throws a pool across the centre
    l.position.copy(headPos(b)); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -0.00012; l.shadow.normalBias = 0.03;
    l.shadow.camera.near = 30; l.shadow.camera.far = 320; l.target.position.set(-0.3 * b.x, 0, -0.3 * b.z);
    return l;
  }), []);

  const grassMesh = React.useMemo(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(GX, GZ), mats.grass); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m; }, [mats]);
  const cards = React.useMemo(() => {
    const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({color: new THREE.Color(6.5, 5.4, 4.0), side: THREE.DoubleSide});
    TOWERS.forEach((b) => { const c = new THREE.Mesh(new THREE.PlaneGeometry(46, 22), mat), at = v3(b.x * 1.6, 72, b.z * 1.6); c.position.copy(at); c.lookAt(0, 10, 0); g.add(c); });
    const ringMat = new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.35, 1.0), side: THREE.DoubleSide});
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(150, 150, 8, 96, 1, true), ringMat); ring.position.y = 48; g.add(ring);
    const low = new THREE.Mesh(new THREE.CylinderGeometry(118, 118, 9, 96, 1, true), new THREE.MeshBasicMaterial({color: new THREE.Color(1.1, 0.9, 0.62), side: THREE.DoubleSide}));
    low.position.y = 6; g.add(low);                                              // the lit lower tiers and boards
    const haze = new THREE.Mesh(new THREE.CircleGeometry(260, 64), new THREE.MeshBasicMaterial({color: new THREE.Color(0.32, 0.27, 0.21), side: THREE.DoubleSide}));
    haze.position.y = 220; haze.rotation.x = Math.PI / 2; g.add(haze);          // the glowing haze over the bowl
    g.visible = false; return g;
  }, []);
  const beams = React.useMemo(() => {
    const g = new THREE.Group();
    TOWERS.forEach((b) => {
      const hp = headPos(b), tg = v3(-0.3 * b.x, 0, -0.3 * b.z), d = hp.distanceTo(tg);
      const m = new THREE.Mesh(new THREE.ConeGeometry(d * Math.tan(0.4), d, 48, 1, true),
        new THREE.ShaderMaterial({vertexShader: BEAM_V, fragmentShader: BEAM_F, uniforms: {uH: {value: d}, uA: {value: 0.05}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}));
      m.position.copy(hp.clone().add(tg).multiplyScalar(0.5));
      m.quaternion.setFromUnitVectors(v3(0, 1, 0), hp.clone().sub(tg).normalize());
      g.add(m);
    });
    return g;
  }, []);
  const cs = camAt(t);
  const cam = makeCamera(cs, W, H);
  const s = sideAt(t);
  const earth = cs.earth;

  // the cube grows on the centre spot; the bar texture keeps its real size
  cube.visible = !earth && s > 0.02;
  cube.scale.setScalar(Math.max(0.001, s)); cube.position.set(0, s / 2, 0);
  cube.castShadow = true; cube.receiveShadow = true;
  tex.bars.repeat.set(Math.max(0.01, s / BAR_TILE_U), Math.max(0.01, s / BAR_TILE_V));
  // first bar: falls, lands, then the cube swallows it
  firstBar.visible = !earth && t < EV.rain + 0.3;
  firstBar.position.set(0, barY(t) + 0.0225, 0); firstBar.rotation.set(barY(t) > 0 ? -0.35 + 0.05 * t : 0, 0.6 + (barY(t) > 0 ? 0.25 * t : 0.25 * EV.land), barY(t) > 0 ? 0.12 * Math.sin(t * 3) : 0);
  firstBar.castShadow = true;
  // rain
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), zero = new THREE.Vector3(0, 0, 0), one = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3();
    rain.forEach((d, i) => {
      const tau = Math.sqrt(2 * d.H / TL.bar.g), dt = d.tl - t;
      if (earth || dt < 0 || dt > tau) { m4.compose(zero, q.identity(), zero); rainMesh.setMatrixAt(i, m4); return; }
      const sl = sideAt(d.tl);
      p.set(d.x * sl * 0.9, sl + 0.5 * TL.bar.g * dt * dt + 0.05, d.z * sl * 0.9);
      q.setFromAxisAngle(d.ax, d.a0 + d.spin * dt);
      m4.compose(p, q, one); rainMesh.setMatrixAt(i, m4);
    });
    rainMesh.instanceMatrix.needsUpdate = true;
  }
  const probeAt = React.useMemo(() => v3(0, TL.side_final * 0.5, 0), []);

  // ---- projections and overlays ----
  const proj = (pp: THREE.Vector3) => { const dd = -pp.clone().applyMatrix4(cam.matrixWorldInverse).z; const q = pp.clone().project(cam); return {x: (q.x + 1) / 2 * DW, y: (1 - q.y) / 2 * DH, front: dd > 0}; };
  const ov: React.ReactNode[] = [];
  const label = (key: string, txt: React.ReactNode, top: number, o: number, size = 62) => o > 0.01 && ov.push(
    <div key={key} style={{position: 'absolute', left: 50 * k, top: top * k, width: 870 * k, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 14 * k}px)`,
      fontFamily: FONT, fontWeight: 400, fontSize: size * k, lineHeight: 1.14, color: INK, letterSpacing: 1 * k}}>
      <span style={{background: 'rgba(0,0,0,0.5)', padding: `${8 * k}px ${22 * k}px`, borderRadius: 14 * k, boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone',
        textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95)`}}>{txt}</span></div>);
  // floodlight glare (true positions; hidden behind the cube)
  const glare: React.ReactNode[] = [];
  if (!earth) TOWERS.forEach((b, i) => {
    const hp = headPos(b), pp = proj(hp);
    if (!pp.front || pp.x < -300 || pp.x > DW + 300 || pp.y < -300 || pp.y > DH + 300) return;
    const ray = new THREE.Ray(cam.position.clone(), hp.clone().sub(cam.position).normalize());
    const box = new THREE.Box3(v3(-s / 2, 0, -s / 2), v3(s / 2, s, s / 2));
    const hit = s > 0.1 ? ray.intersectBox(box, new THREE.Vector3()) : null;
    if (hit && hit.distanceTo(cam.position) < hp.distanceTo(cam.position)) return;
    const face = clamp01(v3(0, 5, 0).sub(hp).normalize().dot(cam.position.clone().sub(hp).normalize()) * 1.4);
    const sz = 420 * (0.6 + 0.6 * face);
    glare.push(<div key={`g${i}`} style={{position: 'absolute', left: (pp.x - sz) * k, top: (pp.y - sz) * k, width: 2 * sz * k, height: 2 * sz * k, borderRadius: '50%',
      background: 'radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(240,244,255,0.55) 6%, rgba(200,214,255,0.14) 24%, transparent 60%)', mixBlendMode: 'screen', opacity: 0.55 + 0.45 * face}} />);
    glare.push(<svg key={`r${i}`} width={W} height={H} style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: 0.45 + 0.45 * face}}>
      <g transform={`translate(${pp.x * k},${pp.y * k}) rotate(${12 + i * 7})`} stroke="#fff4e0" strokeLinecap="round">
        {[0, 30, 60, 90, 120, 150].map((a, j) => <line key={a} x1={-(110 + 60 * (j % 2)) * k} y1={0} x2={(110 + 60 * (j % 2)) * k} y2={0} strokeWidth={(j % 2 ? 1.5 : 2.5) * k} opacity={0.55} transform={`rotate(${a})`} />)}
      </g></svg>);
    glare.push(<div key={`a${i}`} style={{position: 'absolute', left: -200 * k, top: (pp.y - 3) * k, width: (DW + 400) * k, height: 6 * k,
      background: 'linear-gradient(90deg, transparent, rgba(120,170,255,0.25) 30%, rgba(170,205,255,0.6) 50%, rgba(120,170,255,0.25) 70%, transparent)', mixBlendMode: 'screen', opacity: 0.6 * face, filter: `blur(${1.5 * k}px)`}} />);
    glare.push(<div key={`s${i}`} style={{position: 'absolute', left: (pp.x - 700) * k, top: (pp.y - 5) * k, width: 1400 * k, height: 10 * k,
      background: 'linear-gradient(90deg, transparent, rgba(210,225,255,0.35) 35%, rgba(255,255,255,0.8) 50%, rgba(210,225,255,0.35) 65%, transparent)', mixBlendMode: 'screen', opacity: 0.35 + 0.5 * face, filter: `blur(${2 * k}px)`}} />);
  });
  if (!earth && s > 1) {
    const beat = [EV.rush, EV.surge, EV.payoff, EV.glint].reduce((a, e) => a + Math.exp(-Math.abs(t - e) * 5) * (t >= e ? 1 : 0.2), 0);
    const pts = [v3(s / 2, s, s / 2), v3(-s / 2, s, s / 2), v3(s / 2, s, -s / 2), v3(-s / 2, s, -s / 2), v3(s / 2, s * 0.35, s / 2), v3(s / 2, s, 0)];
    pts.forEach((q, j) => {
      const pp = proj(q); if (!pp.front || pp.x < 0 || pp.x > DW || pp.y < 0 || pp.y > DH) return;
      const tw = Math.max(0, Math.sin(t * (1.7 + 0.37 * j) + j * 2.1)) ** 3 * 0.8 + 0.6 * beat;
      if (tw < 0.05) return;
      const sz = (50 + 40 * tw) * Math.min(1.4, 0.6 + s / 20);
      ov.push(<svg key={`cg${j}`} width={W} height={H} style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: Math.min(1, tw)}}>
        <defs><radialGradient id={`cgg${j}`}><stop offset="0" stopColor="#fffbe8" stopOpacity="0.95" /><stop offset="1" stopColor="#ffd27a" stopOpacity="0" /></radialGradient></defs>
        <circle cx={pp.x * k} cy={pp.y * k} r={sz * 0.45 * k} fill={`url(#cgg${j})`} />
        <g transform={`translate(${pp.x * k},${pp.y * k}) rotate(${20 + j * 9})`} fill="#fff6dc">
          <polygon points={`0,${-sz * k} ${3 * k},0 0,${sz * k} ${-3 * k},0`} /><polygon points={`${-sz * 0.7 * k},0 0,${2.5 * k} ${sz * 0.7 * k},0 0,${-2.5 * k}`} />
        </g></svg>);
    });
  }
  // the first bar's glint while it falls, a spark where it lands
  if (t < EV.rain) {
    const bp = proj(v3(0, barY(t) + 0.03, 0));
    const tw = 0.6 + 0.4 * Math.sin(t * 23), sz = (t < 0.6 ? 90 : 60) * tw, o = win(t, 0.05, EV.land + 0.05, 0.12);
    if (bp.front && o > 0.01) ov.push(<svg key="glint" width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>
      <g transform={`translate(${bp.x * k},${bp.y * k}) rotate(${15 + t * 40})`} fill="#fff6d6">
        <polygon points={`0,${-sz * k} ${4 * k},0 0,${sz * k} ${-4 * k},0`} /><polygon points={`${-sz * k},0 0,${4 * k} ${sz * k},0 0,${-4 * k}`} />
      </g></svg>);
    const q = t - EV.land;
    if (q > 0 && bp.front) ov.push(<svg key="spark" width={W} height={H} style={{position: 'absolute', inset: 0}}>
      <circle cx={bp.x * k} cy={bp.y * k} r={(10 + 220 * (1 - Math.exp(-q * 6))) * k} fill="none" stroke={GOLD_UI} strokeWidth={(6 * Math.exp(-q * 4) + 1) * k} opacity={Math.exp(-q * 4)} />
    </svg>);
  }
  // payoff: the cube's height, as a bracket and in storeys
  const lo = win(t, EV.glint - 0.2, EV.dive - 0.05, 0.25);
  if (lo > 0.01 && !earth) {
    const edges = [v3(s / 2, 0, s / 2), v3(-s / 2, 0, s / 2), v3(s / 2, 0, -s / 2), v3(-s / 2, 0, -s / 2)].map((e) => ({b: proj(e), t: proj(v3(e.x, s, e.z))}));
    const e = edges.reduce((a, c) => (c.b.x > a.b.x ? c : a));
    const x = Math.min(e.b.x + 34, 930);
    ov.push(<svg key="brk" width={W} height={H} style={{position: 'absolute', inset: 0, opacity: lo}}>
      <line x1={x * k} y1={e.b.y * k} x2={x * k} y2={e.t.y * k} stroke={GOLD_UI} strokeWidth={5 * k} />
      <line x1={(x - 18) * k} y1={e.b.y * k} x2={(x + 18) * k} y2={e.b.y * k} stroke={GOLD_UI} strokeWidth={5 * k} />
      <line x1={(x - 18) * k} y1={e.t.y * k} x2={(x + 18) * k} y2={e.t.y * k} stroke={GOLD_UI} strokeWidth={5 * k} />
    </svg>);
    label('storeys', <><span style={{color: GOLD_UI}}>7 STOREYS</span> TALL</>, 1330, lo, 64);
  }
  label('core', <>ESTIMATED: <span style={{color: GOLD_UI}}>OVER 99%</span><br />OF EARTH'S GOLD</>, 1300, win(t, EV.core + 0.3, TL.dur + 1, 0.35), 60);
  // source note (small print, not story)
  const note = t < EV.glint - 0.3 ? 'WORLD GOLD COUNCIL (2026) · ERAS ESTIMATED' : '';
  const no = win(t, EV.rain, EV.glint - 0.4, 0.3);
  if (note && no > 0.01) ov.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1440 * k, fontFamily: FONT, fontWeight: 400, fontSize: 26 * k, color: '#E8DFC8',
    opacity: 0.8 * no, letterSpacing: 1 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.95)', background: 'rgba(0,0,0,0.45)', padding: `${4 * k}px ${12 * k}px`, borderRadius: 8 * k}}>{note}</div>);

  // payoff flash on the cube's top
  const pq = t - EV.payoff, ctop = proj(v3(0, s, 0));
  const flash = pq > -0.02 && pq < 1.4 ? Math.exp(-Math.max(0, pq) * 2.6) * smooth((pq + 0.04) / 0.04) : 0;
  // dive: gold fills the frame as the camera enters the cube, then Earth
  const goldO = t < T_EARTH ? smooth((t - (T_IN - 0.2)) / 0.18) : 1 - smooth((t - T_EARTH - 0.05) / 0.35);
  const core = proj(v3(0, 0, 0));

  return (
    <AbsoluteFill style={{background: '#03050b'}}>
      {night && fontOk && <div style={{position: 'absolute', inset: 0, filter: 'saturate(1.12) contrast(1.1)'}}><ThreeCanvas width={W} height={H} gl={{antialias: true, logarithmicDepthBuffer: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: earth ? 1.0 : 1.05}} shadows="soft">
        <Rig c={cam} />
        <NightEnv />
        <GoldProbe rt={rt} at={probeAt} hide={[cube, rainMesh, firstBar, beams]} show={[cards]} swap={[grassMesh, mats.grass, mats.grassDark]} on={!earth} />
        {!earth && <>
          <mesh scale={2500} renderOrder={-1}><sphereGeometry args={[1, 64, 32]} /><shaderMaterial vertexShader={SKY_V} fragmentShader={SKY_F} side={THREE.BackSide} depthWrite={false} /></mesh>
          <primitive object={grassMesh} />
          <primitive object={cards} />
          <primitive object={beams} />
          <mesh geometry={geo.wall} material={mats.concrete} receiveShadow />
          <mesh geometry={geo.low} material={mats.seat} receiveShadow />
          <mesh geometry={geo.fascia} material={mats.fascia} />
          <mesh geometry={geo.up} material={mats.seat} receiveShadow />
          <mesh geometry={geo.back} material={mats.concrete} receiveShadow />
          <mesh geometry={geo.roofTop} material={mats.roof} />
          <mesh geometry={geo.roofUnder} material={mats.roof} />
          <mesh geometry={geo.roofEdge} material={mats.edge} />
          {/* LED boards around the pitch (abstract colour, no logos) */}
          {([[0, 38.5, PL + 6, 0], [0, -38.5, PL + 6, 0], [57.5, 0, 72, Math.PI / 2], [-57.5, 0, 72, Math.PI / 2]] as number[][]).map(([x, z, len, ry], i) =>
            <mesh key={`bd${i}`} position={[x, 0.45, z]} rotation={[0, ry, 0]} material={mats.board}><planeGeometry args={[len, 0.9]} /></mesh>)}
          {/* goals (7.32 x 2.44 m) */}
          {[-1, 1].map((sg) => <group key={`goal${sg}`} position={[sg * PL / 2, 0, 0]}>
            {[-3.66, 3.66].map((z) => <mesh key={z} position={[0, 1.22, z]} material={mats.post} castShadow><cylinderGeometry args={[0.06, 0.06, 2.44, 12]} /></mesh>)}
            <mesh position={[0, 2.44, 0]} rotation={[Math.PI / 2, 0, 0]} material={mats.post} castShadow><cylinderGeometry args={[0.06, 0.06, 7.44, 12]} /></mesh>
          </group>)}
          {/* floodlight towers */}
          {TOWERS.map((b, i) => { const hp = headPos(b), look = new THREE.Matrix4().lookAt(hp, v3(0, 0, 0), v3(0, 1, 0)), q = new THREE.Quaternion().setFromRotationMatrix(look);
            return <group key={`tw${i}`}>
              <mesh position={[b.x, HEAD_Y / 2 - 2, b.z]} material={mats.mast}><cylinderGeometry args={[0.7, 1.3, HEAD_Y - 4, 16]} /></mesh>
              <group position={hp} quaternion={q}>
                <mesh material={mats.mast} position={[0, 0, 0.4]}><boxGeometry args={[15, 7.5, 0.6]} /></mesh>
                <mesh material={mats.lamp} position={[0, 0, -0.02]} rotation={[0, Math.PI, 0]}><planeGeometry args={[14.4, 7.0]} /></mesh>
              </group>
            </group>; })}
          {spots.map((l, i) => <React.Fragment key={`sp${i}`}><primitive object={l} /><primitive object={l.target} /></React.Fragment>)}
          <hemisphereLight args={['#1c2640', '#08120a', 0.28]} />
          <primitive object={cube} />
          <primitive object={firstBar} />
          <primitive object={rainMesh} />
        </>}
        {earth && <>
          <color attach="background" args={['#020308']} />
          {/* the Earth with one octant removed (x, y, z > 0): three-quarters of the sphere plus the lower half of the cut quarter */}
          {([[Math.PI, 1.5 * Math.PI, 0, Math.PI], [Math.PI / 2, Math.PI / 2, Math.PI / 2, Math.PI / 2]] as number[][]).map(([p0, pl, t0, tl], i) =>
            <mesh key={`e${i}`}><sphereGeometry args={[R_E, 160, 96, p0, pl, t0, tl]} />
              <meshStandardMaterial color="#05070c" emissive="#ffffff" emissiveMap={night} emissiveIntensity={2.0} roughness={0.9} side={THREE.DoubleSide} /></mesh>)}
          {([[0, 0, 0], [0, -Math.PI / 2, 0], [Math.PI / 2, 0, 0]] as [number, number, number][]).map((r, i) =>
            <mesh key={`c${i}`} rotation={r}><circleGeometry args={[R_E, 160, 0, Math.PI / 2]} />
              <shaderMaterial vertexShader={CUT_V} fragmentShader={CUT_F} uniforms={{uT: {value: t}, uShade: {value: [1.0, 0.78, 0.6][i]}}} side={THREE.DoubleSide} /></mesh>)}
          <mesh scale={R_E * 1.025}><sphereGeometry args={[1, 96, 64]} />
            <shaderMaterial vertexShader={ATM_V} fragmentShader={ATM_F} transparent depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.BackSide} /></mesh>
          <directionalLight position={[3e4, 2.5e4, -0.5e4]} intensity={0.7} color="#9fb4ff" />
        </>}
      </ThreeCanvas></div>}
      {glare}
      {earth && <div style={{position: 'absolute', left: (core.x - 520) * k, top: (core.y - 520) * k, width: 1040 * k, height: 1040 * k, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(255,214,110,0.42) 0%, rgba(255,190,80,0.16) 30%, transparent 62%)', mixBlendMode: 'screen',
        opacity: 0.7 + 0.15 * Math.sin(t * 3)}} />}
      <div style={{position: 'absolute', inset: 0}}>{ov}</div>
      {flash > 0.01 && <>
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${ctop.x / DW * 100}% ${ctop.y / DH * 100}%, rgba(255,226,140,0.7), transparent 50%)`, opacity: flash * 0.75, mixBlendMode: 'screen'}} />
        <div style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: flash,
          background: `linear-gradient(115deg, transparent ${-30 + 160 * (1 - flash)}%, rgba(255,240,190,0.55) ${-18 + 160 * (1 - flash)}%, transparent ${-6 + 160 * (1 - flash)}%)`}} />
      </>}
      {goldO > 0.01 && <div style={{position: 'absolute', inset: 0, opacity: goldO,
        background: 'radial-gradient(ellipse at 50% 50%, #fff3c4 0%, #f5c94e 35%, #b07a16 75%, #5a3a06 100%)'}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(0,0,0,0.42) 100%)'}} />
    </AbsoluteFill>
  );
};
