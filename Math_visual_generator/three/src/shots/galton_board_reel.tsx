/** galton_board reel hero (vertical 1080x1920): "3,000 random balls: what shape?" (REELS_PLANS #66, standalone; Reel v4).
 * A tall walnut-and-glass probability machine in a warm, dim science-museum gallery (look museum_board): 3,000 chrome
 * ball bearings (8 mm) wait in a glass hopper behind a brass gate, above 12 rows of brass pegs and 13 empty bins.
 * Every ball's side at every peg is a seeded coin (p = 0.5), its arcs are ballistic under real g, and it settles on its
 * bin's pile in arrival order: all baked in reels/galton_board/make_spec.py -> data/galton_board_reel.json; this file
 * only plays it back.
 * Reel v4: three lead balls drop one at a time, each leaving a strobe trail (ghost copies at fixed time steps) of its
 * zig-zag; the gate opens and the flood fills the pegs; the colour drains toward mono as the pile builds; the formula
 * curve (3000 C(12,k)/2^12, the same packing rule as the pile) traces in silver and locks, and the colour floods back
 * from it (gold brass, red velvet, blue curve) while the brass plaque flips to the answer. Text lives on that engraved
 * plaque (frame.json form "scene"); the prop `notext` hides it for the no-text test.
 * World units: one ball diameter = 1 (8 mm); bin floor y = 0; balls run in the plane z = 0 between back panel and glass;
 * the camera looks toward -z on a long lens. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {useThree} from '@react-three/fiber';
import {canvasTex, useWalnut} from './pizza_table';
import D from './data/galton_board_reel.json';

const GEO = D.geo;
const EV = D.ev as Record<string, number>;
const N = D.N, ROWS = D.rows, DUR = D.dur;
const BALLS = D.balls as number[][];          // [t0, bin, bits, slot, jxNoz, jxBin, C0..C12, land, theta0..theta11 (crad), z in flight]
const HOP = D.hopper as number[][];           // each ball's resting place in the hopper until it is released
const LEADS = D.leads as number[];            // the three lone balls with strobe trails
const FR = D.frame as unknown as {header: [number, string][]; counter: {keys: [number, string][]}};
const PERMS = D.perms as number[][];
const CURVE = D.curve as number[][];
const {G, BR, P, RS, RC, H_BIN, Y_ROW_LAST, Y_TOP, Y_NOZ, V_NOZ, LH, PAIR, LANES, EVEN} = GEO;
const BLUE = '#5CCBFF', SILVER = '#EEF2F6';
const PLAQUE_FONT = "'Bodoni MT Condensed', 'Bodoni MT', 'Times New Roman', serif";
const HEAD_PX = 112, LABEL_PX = 46, DIGIT_PX = 76;   // header >= 90 px (REEL_CARD); counter label >= 42 px
const HALF_IN = (ROWS + 1) * P / 2;           // inner half width of the board (outer bin walls)
const FRAME_W = 8;                            // walnut side rails
const Z_BACK = -1.1, Z_GLASS = 1.1;          // a channel two balls deep
const {Y_PANEL, THROAT, RUN} = D.hop_geo;     // the hopper: a 30-degree V-funnel on the throat, closed by a brass gate
const Y_VTOP = Y_PANEL + (HALF_IN - THROAT) / RUN;
const Y_TOPRAIL = Y_PANEL + 40;
const Y_BASE = -22;
const FOV = 12;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const yRow = (r: number) => Y_ROW_LAST + (ROWS - 1 - r) * RS;
const binX = (b: number) => (b - ROWS / 2) * P;

const slotXY = (bin: number, s: number, i: number): [number, number, number] => {
  const q = PERMS[bin][s % PAIR], even = q < EVEN, j = even ? q : q - EVEN;
  const layer = 2 * Math.floor(s / PAIR) + (even ? 0 : 1);
  const x = Math.floor(j / LANES) - (even ? 3 : 2.5), z = (j % LANES) - (LANES - 1) / 2;
  return [binX(bin) + x + 0.26 * (hash(i) - 0.5), BR + layer * LH + 0.2 * (hash(i + 0.5) - 0.5), z + 0.08 * (hash(i + 0.25) - 0.5)];   // loose packing (no moire)
};
/** The gate under the throat: 0 shut .. 1 open. It ticks open for each lead ball, then slides wide for the flood. */
const gateAt = (t: number) => {
  let g = smoother((t - EV.gate) / 0.22);
  for (const i of LEADS) { const t0 = BALLS[i][0]; g = Math.max(g, 0.55 * smooth((t - t0 + 0.08) / 0.05) * (1 - smooth((t - t0 - 0.06) / 0.07))); }
  return g;
};

/** Ball i at time t (seconds): [x, y, z]. Before its release it rests in the hopper (the throat stirs while it flows). */
const ballAt = (i: number, t: number): [number, number, number] | null => {
  const b = BALLS[i];
  const t0 = b[0];
  if (t < t0) {
    const [hx, hy, hz] = HOP[i];
    const flow = smooth((t - EV.gate) / 0.3) * (1 - smooth((t - D.pour.end) / 0.3)) * clamp01(1 - (hy - Y_PANEL) / 9);
    return flow > 0 ? [hx + 0.14 * flow * Math.sin(t * 41 + i * 2.3), hy - 0.12 * flow * (1 + Math.sin(t * 33 + i * 1.7)), hz] : [hx, hy, hz];
  }
  const tau = t - t0, bin = b[1], bits = b[2], land = b[19];
  const [sx, sy, sz] = slotXY(bin, b[3], i);
  const zf = b[32];
  if (t >= land) {                                                // resting on the pile (a tiny settle hop)
    let y = sy;
    const s = t - land;
    if (s < 0.25) y += 0.2 * Math.abs(Math.sin(s * Math.PI / 0.06)) * Math.exp(-s / 0.035);
    return [sx, y, sz];
  }
  const C = (r: number) => b[6 + r];
  const th = (r: number) => b[20 + r] / 100;
  if (tau < C(0)) {                                               // out of the spout, onto the top peg
    const cx0 = RC * Math.sin(th(0));
    return [lerp(b[4], cx0, tau / C(0)), Y_NOZ - V_NOZ * tau - 0.5 * G * tau * tau, zf];
  }
  let px = 0, cx = 0, cy = 0;
  for (let r = 0; r < ROWS; r++) {
    cx = px + RC * Math.sin(th(r)); cy = yRow(r) + RC * Math.cos(th(r));
    const pxn = px + (((bits >> r) & 1) ? 1 : -1) * P / 2;
    const T = C(r + 1) - C(r);
    let nx: number, ny: number;
    if (r < ROWS - 1) { nx = pxn + RC * Math.sin(th(r + 1)); ny = yRow(r + 1) + RC * Math.cos(th(r + 1)); }
    else { nx = binX(bin) + b[5]; ny = Y_TOP; }
    if (tau < C(r + 1)) {                                         // a ballistic arc from this peg to the next
      const s = tau - C(r), u = (ny - cy + 0.5 * G * T * T) / T;
      return [cx + (nx - cx) * s / T, cy + u * s - 0.5 * G * s * s, zf];
    }
    if (r === ROWS - 1) {                                         // into the bin: free fall onto its slot
      const u = (ny - cy + 0.5 * G * T * T) / T, vy = u - G * T;
      const s = tau - C(ROWS), tf = land - t0 - C(ROWS);
      return [lerp(nx, sx, smooth(s / tf)), Math.max(sy, Y_TOP + vy * s - 0.5 * G * s * s), lerp(zf, sz, smooth(s / tf))];
    }
    px = pxn;
  }
  return null;
};

// ---------- camera: a long lens (12 deg) seen from a 3/4 angle (yaw + a little pitch), squaring up for the payoff ----------
type CP = {x: number; y: number; s: number; az: number; el: number};   // look point, scale (design px per unit), yaw, pitch (deg)
const camOf = (k: CP): Cam => {
  const dist = (1920 / k.s) / (2 * Math.tan(FOV / 2 * Math.PI / 180));
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: v3(k.x + dist * Math.sin(az) * Math.cos(el), k.y + dist * Math.sin(el), dist * Math.cos(az) * Math.cos(el)), look: v3(k.x, k.y, 0), fov: FOV};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k),
  s: Math.exp(lerp(Math.log(a.s), Math.log(b.s), k)), az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k)});
const K0: CP = {x: 1, y: 150, s: 13.5, az: 26, el: 9};        // frame 0: the full hopper over the closed gate, the first peg rows
const KP: CP = {x: 2, y: 102, s: 10, az: 16, el: 5};           // 1.0 s: the whole peg field, so the three strobe trails fan out in it
const KG: CP = {x: 1, y: 126, s: 11.5, az: 21, el: 7};         // 2.9 s: up to the gate (the hopper's throat + the top rows) for the flood
const K1: CP = {x: 3.4, y: 36, s: 12.5, az: 22, el: 7};        // the flood reaches the bins: the pile and the rain into it
const K2: CP = {x: 3.4, y: 35, s: 12.8, az: 16, el: 6};        // slow drift through the pour, squaring up
const K3: CP = {x: 3.4, y: 34.3, s: 13.4, az: 7, el: 4};       // the curve draws: nearly square to the bins
const KW: CP = {x: 2.5, y: 72, s: 7.2, az: 12, el: 5};         // the resolution: the whole machine, emptied hopper to the glowing curve
const camAt = (t: number): CP => {
  let cp = mixCP(K0, KP, smoother((t + 0.05) / 1.25));            // off the hopper, down over the peg field as the lead balls zig-zag
  cp = mixCP(cp, KG, smoother((t - 1.85) / 1.15));                // back up to the gate: the flood is coming
  cp = mixCP(cp, K1, smoother((t - 3.2) / 1.5));                  // ride the flood's front down to the bins
  cp = mixCP(cp, K2, smooth((t - EV.bins) / 5.5));
  cp = mixCP(cp, K3, smoother((t - EV.curve) / 1.6));
  cp = {...cp, s: cp.s * (1 + 0.03 * smooth((t - EV.payoff) / 3))};
  cp = mixCP(cp, KW, smoother((t - EV.pull) / 2.2));              // the slow reveal of the whole machine, easing to rest
  const br = Math.sin(2 * Math.PI * t / DUR) * (1 - smoother((t - EV.pull) / 2.2));
  return {...cp, x: cp.x + 0.5 * br * 8.1 / cp.s, y: cp.y + 0.4 * Math.sin(4 * Math.PI * t / DUR) * 8.1 / cp.s * (1 - smoother((t - EV.pull) / 2.2)), az: cp.az + 1.2 * br};
};

/** One projector per frame (lib's project() builds a camera per call; the trails project hundreds of points). */
const projector = (cam: Cam, W: number, H: number) => {
  const c = new THREE.PerspectiveCamera(cam.fov, W / H, 1, 1e5);
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  const v = new THREE.Vector3();
  return (x: number, y: number, z: number) => { v.set(x, y, z).project(c); return {x: (v.x * 0.5 + 0.5) * W, y: (-v.y * 0.5 + 0.5) * H}; };
};

// ---------- textures ----------
const useVelvet = () => React.useMemo(() => canvasTex(1024, 2048, (g, r) => {
  // oxblood velvet lining (a scientific-instrument case): fine pile noise, faint crush marks
  g.fillStyle = '#44120E'; g.fillRect(0, 0, 1024, 2048);
  const im = g.getImageData(0, 0, 1024, 2048), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * 26; d[i] += n; d[i + 1] += n * 0.45; d[i + 2] += n * 0.35; }
  g.putImageData(im, 0, 0);
  for (let i = 0; i < 160; i++) {
    g.fillStyle = `rgba(${r() < 0.5 ? '150,60,48' : '40,10,8'},${0.04 + r() * 0.05})`;
    g.beginPath(); g.ellipse(r() * 1024, r() * 2048, 30 + r() * 120, 8 + r() * 40, r() * 3, 0, Math.PI * 2); g.fill();
  }
  const v = g.createRadialGradient(512, 1024, 250, 512, 1024, 1150);           // the lining darkens into the corners
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(12,2,1,0.55)');
  g.fillStyle = v; g.fillRect(0, 0, 1024, 2048);
}, 66), []);

const useGallery = () => React.useMemo(() => canvasTex(2048, 1536, (g, r) => {
  const W = 2048, H = 1536;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const q = c.getContext('2d')!;
  const wall = q.createLinearGradient(0, 0, 0, H);
  wall.addColorStop(0, '#0E0906'); wall.addColorStop(0.45, '#2A1B11'); wall.addColorStop(0.66, '#22160E'); wall.addColorStop(0.67, '#140D08'); wall.addColorStop(1, '#0A0604');
  q.fillStyle = wall; q.fillRect(0, 0, W, H);
  // spot pools on the wall above each exhibit
  for (let i = 0; i < 6; i++) {
    const x = 120 + i * 360 + r() * 80, y = 380 + r() * 60;
    const gr = q.createRadialGradient(x, y - 140, 10, x, y, 360);
    gr.addColorStop(0, 'rgba(255,205,140,0.55)'); gr.addColorStop(0.45, 'rgba(255,170,90,0.16)'); gr.addColorStop(1, 'rgba(255,160,80,0)');
    q.fillStyle = gr; q.fillRect(x - 400, y - 500, 800, 900);
    // framed panel / display case
    const w = 150 + r() * 110, h = 190 + r() * 120;
    q.fillStyle = 'rgba(14,9,6,0.85)'; q.fillRect(x - w / 2 - 10, y - h / 2 - 10, w + 20, h + 20);
    const cg = q.createLinearGradient(0, y - h / 2, 0, y + h / 2);
    cg.addColorStop(0, `rgba(${200 + r() * 55},${150 + r() * 60},${90 + r() * 60},0.85)`); cg.addColorStop(1, 'rgba(60,40,24,0.9)');
    q.fillStyle = cg; q.fillRect(x - w / 2, y - h / 2, w, h);
  }
  // low display cases along the floor line, lit from inside
  for (let i = 0; i < 5; i++) {
    const x = 200 + i * 420 + r() * 60, y = 1010;
    q.fillStyle = 'rgba(255,214,160,0.35)'; q.fillRect(x - 150, y - 60, 300, 70);
    q.fillStyle = 'rgba(12,8,5,0.95)'; q.fillRect(x - 160, y + 10, 320, 120);
  }
  // bokeh: out-of-focus highlights
  for (let i = 0; i < 90; i++) {
    const x = r() * W, y = 250 + r() * 900, rad = 8 + r() * 34, warm = r() < 0.82;
    q.fillStyle = warm ? `rgba(255,${190 + r() * 40},${110 + r() * 60},${0.12 + r() * 0.35})` : `rgba(170,205,255,${0.1 + r() * 0.25})`;
    q.beginPath(); q.arc(x, y, rad, 0, Math.PI * 2); q.fill();
  }
  g.filter = 'blur(14px)'; g.drawImage(c, 0, 0); g.filter = 'none';
}, 7), []);

const useGlassStreak = () => React.useMemo(() => canvasTex(512, 1024, (g) => {
  g.clearRect(0, 0, 512, 1024);
  const band = (x0: number, w: number, a: number) => {
    const gr = g.createLinearGradient(x0, 0, x0 + w, 0);
    gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, `rgba(255,248,235,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.save(); g.translate(256, 512); g.rotate(-0.42); g.translate(-256, -512);
    g.fillStyle = gr; g.fillRect(x0, -400, w, 1900); g.restore();
  };
  band(40, 150, 0.55); band(230, 50, 0.35); band(380, 90, 0.25);
}, 3, false), []);

// ---------- static assets ----------
const PEGS: [number, number][] = [];
for (let r = 0; r < ROWS; r++) for (let j = -12; j <= ROWS + 12; j++) {
  const x = (j - r / 2) * P;
  if (Math.abs(x) <= HALF_IN - 0.32 * P) PEGS.push([x, yRow(r)]);
}
const makeAssets = () => {
  const ballGeo = new THREE.SphereGeometry(BR, 20, 14);
  const chrome = new THREE.MeshStandardMaterial({color: '#EEF0F4', metalness: 1, roughness: 0.07, envMapIntensity: 1.35});
  const balls = new THREE.InstancedMesh(ballGeo, chrome, N);
  balls.instanceMatrix.setUsage(THREE.DynamicDrawUsage); balls.castShadow = true; balls.receiveShadow = false; balls.frustumCulled = false;   // no ball-on-ball shadow-map moire in the pile
  const brass = new THREE.MeshStandardMaterial({color: '#E2B45C', metalness: 1, roughness: 0.2, envMapIntensity: 1.25});
  const Z_TIP = 0.8;                                                // pegs stop short of the glass, with a domed brass head
  const pegGeo = new THREE.CylinderGeometry(GEO.PEG_R, GEO.PEG_R, Z_TIP - Z_BACK, 28, 1, true).rotateX(Math.PI / 2).translate(0, 0, (Z_TIP + Z_BACK) / 2);
  const domeGeo = new THREE.SphereGeometry(GEO.PEG_R, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2).scale(1, 1, 0.5).translate(0, 0, Z_TIP);
  const pegs = new THREE.InstancedMesh(pegGeo, brass, PEGS.length);
  const domes = new THREE.InstancedMesh(domeGeo, brass, PEGS.length);
  const m = new THREE.Matrix4();
  PEGS.forEach(([x, y], j) => { pegs.setMatrixAt(j, m.makeTranslation(x, y, 0)); domes.setMatrixAt(j, m); });
  pegs.castShadow = true; pegs.receiveShadow = true; domes.castShadow = true;
  return {balls, pegs, domes, brass,
    brassDull: new THREE.MeshStandardMaterial({color: '#C99B4A', metalness: 1, roughness: 0.32, envMapIntensity: 1.0}),
    glass: new THREE.MeshPhysicalMaterial({color: '#F4FAFF', metalness: 0, roughness: 0.03, clearcoat: 1, clearcoatRoughness: 0.02,
      transparent: true, opacity: 0.12, depthWrite: false, envMapIntensity: 3.2, ior: 1.5}),
    glassEdge: new THREE.MeshPhysicalMaterial({color: '#D6E6EA', metalness: 0, roughness: 0.05, transmission: 0, transparent: true, opacity: 0.55, envMapIntensity: 2.5}),
    dark: new THREE.MeshStandardMaterial({color: '#0B0705', roughness: 0.8}),
  };
};

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _p = new THREE.Vector3(), _d = new THREE.Vector3();
const YAX = new THREE.Vector3(0, 1, 0);

export const GaltonBoardReel: React.FC<HeroCtx> = ({p, t, k}) => {
  const W = p.width, H = p.height;
  const notext = Boolean((p as {notext?: boolean}).notext);
  const A = React.useMemo(makeAssets, []);
  const walnut = useWalnut(), velvet = useVelvet(), gallery = useGallery(), streak = useGlassStreak();
  const cp = camAt(t);
  const cam = camOf(cp);
  const proj = projector(cam, W, H);
  const upx = cp.s * k;                                            // screen px per world unit at the look point

  // ---- balls (culled to the camera's view; motion-blurred along their own velocity over a 180-degree shutter)
  const hv = 1920 / cp.s, ylo = cp.y - 0.75 * hv - 4, yhi = cp.y + 0.75 * hv + 4;
  const dt = 1 / 240;
  let n = 0;
  for (let i = 0; i < N; i++) {
    const a = ballAt(i, t);
    if (!a || a[1] < ylo || a[1] > yhi) continue;
    const b0 = t >= BALLS[i][0] ? ballAt(i, t - dt) : null;
    _p.set(a[0], a[1], a[2]);
    if (b0) {
      _d.set(a[0] - b0[0], a[1] - b0[1], a[2] - b0[2]);
      const L = Math.min(0.5, _d.length());
      if (L > 0.05) {
        _d.setLength(L);
        _q.setFromUnitVectors(YAX, _d.clone().divideScalar(L));
        _p.addScaledVector(_d, -0.5);
        _m.compose(_p, _q, _s.set(1, 1 + L, 1));
        A.balls.setMatrixAt(n++, _m); continue;
      }
    }
    _m.makeTranslation(_p.x, _p.y, _p.z);
    A.balls.setMatrixAt(n++, _m);
  }
  A.balls.count = n;
  A.balls.instanceMatrix.needsUpdate = true;

  // ---- strobe trails: each lead ball's flight as ghost copies every 1/40 s (a strobe photograph), joined by its path
  const trailO = 1 - smooth((t - EV.gate - 0.3) / 0.9);
  const trails = trailO > 0.01 ? LEADS.map((i) => {
    const b = BALLS[i], t0 = b[0], land = b[19], tEnd = Math.min(t, land);
    const ghosts: {x: number; y: number; age: number}[] = [];
    for (let ts = t0 + 0.012; ts <= tEnd; ts += 1 / 40) { const q = ballAt(i, ts)!; ghosts.push({...proj(q[0], q[1], Z_GLASS - 0.4), age: t - ts}); }
    const path: string[] = [];
    for (let ts = t0; ts <= tEnd; ts += 1 / 240) { const q = ballAt(i, ts)!; const s2 = proj(q[0], q[1], Z_GLASS - 0.4); path.push(`${path.length ? 'L' : 'M'}${s2.x.toFixed(1)},${s2.y.toFixed(1)}`); }
    const live = t >= t0 && t < land + 0.4 ? (() => { const q = ballAt(i, t)!; return proj(q[0], q[1], Z_GLASS - 0.4); })() : null;
    return {ghosts, d: path.join(' '), live, landed: t >= land ? pulse(t, land, 0.35) : 0};
  }) : [];

  // ---- colour: drains toward mono as the pile builds; at the lock it floods back out of the curve
  const curveP = smoother((t - EV.curve) / 0.9);
  const lock = smooth((t - EV.payoff) / 0.25);
  const lockFlash = pulse(t, EV.payoff, 0.45);
  const mono = 0.9 * smooth((t - EV.wave + 0.7) / 7.0);
  const pileC = proj(0, 26, Z_GLASS);
  const floodR = t >= EV.payoff ? 2400 * k * smoother((t - EV.payoff) / 1.1) : 0;
  const dim = 1 - 0.25 * smooth((t - EV.curve) / 0.8) * (1 - smooth((t - EV.payoff) / 0.5));
  const warm = smooth((t - EV.payoff) / 1.5);

  // ---- curve overlay (on the glass): silver while it traces in the grey world, blue once it locks
  const pts = CURVE.map(([x, y]) => proj(x, y, Z_GLASS));
  let curveD = '';
  if (curveP > 0.001) {
    const m = Math.max(2, Math.round(pts.length * curveP));
    curveD = pts.slice(0, m).map((q, i) => `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`).join(' ');
  }
  const head = curveP > 0.001 && curveP < 0.999 ? pts[Math.max(0, Math.round(pts.length * curveP) - 1)] : null;
  const cCol = lock > 0.5 ? BLUE : SILVER;
  const curveLights = [-3, -1.5, 0, 1.5, 3].map((u) => {
    const x = u * P * 1.0, c = CURVE.reduce((best, q) => Math.abs(q[0] - x) < Math.abs(best[0] - x) ? q : best);
    return {x: c[0], y: c[1], on: smooth((curveP - (u + 6.5) / 13) / 0.08)};
  });
  const gate = gateAt(t);

  return (
    <AbsoluteFill style={{background: '#1E140D'}}>
      <div style={{position: 'absolute', inset: 0, filter: 'contrast(1.06) saturate(1.06)'}}>
        <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0 + 0.08 * warm}}>
          <color attach="background" args={['#1E140D']} />
          <GalleryEnv />
          <LongLensRig cam={cam} />
          <Lights dim={dim} warm={warm} />
          {curveLights.map((l, i) => l.on > 0.01 && <pointLight key={`cl${i}`} position={[l.x, l.y + 1.5, 3]} color={lock > 0.5 ? BLUE : '#DDE6F0'}
            intensity={(18 + 22 * lock + 40 * lockFlash) * l.on * curveP} distance={26} decay={2} />)}
          {/* the gallery behind (soft, out of focus on the long lens) and the floor */}
          <mesh position={[0, 120, -520]}><planeGeometry args={[1500, 1125]} /><meshBasicMaterial map={gallery} toneMapped={false} color={new THREE.Color(1, 1, 1).multiplyScalar(0.62 + 0.38 * dim + 0.12 * warm)} /></mesh>
          <mesh rotation-x={-Math.PI / 2} position={[0, Y_BASE - 24, 0]} receiveShadow><planeGeometry args={[1400, 1400]} />
            <meshStandardMaterial color="#2A1A10" roughness={0.35} metalness={0.1} /></mesh>
          {/* the board: velvet back panel (up through the hopper), walnut rails, the V-funnel, crown and base */}
          <mesh position={[0, Y_TOPRAIL / 2, Z_BACK]} receiveShadow><planeGeometry args={[2 * HALF_IN, Y_TOPRAIL]} />
            <meshPhysicalMaterial map={velvet} roughness={0.92} metalness={0} sheen={1} sheenColor="#D0705C" sheenRoughness={0.42} envMapIntensity={0.25} /></mesh>
          {[-1, 1].map((sx) => (
            <mesh key={`rail${sx}`} position={[sx * (HALF_IN + FRAME_W / 2), (Y_TOPRAIL + Y_BASE) / 2, -0.6]} castShadow receiveShadow>
              <boxGeometry args={[FRAME_W, Y_TOPRAIL - Y_BASE + 6, 7.0]} />
              <meshPhysicalMaterial map={walnut} roughness={0.38} clearcoat={0.7} clearcoatRoughness={0.18} envMapIntensity={0.6} /></mesh>))}
          {[-1, 1].map((sx) => (
            <mesh key={`inlay${sx}`} position={[sx * (HALF_IN + FRAME_W / 2), (Y_TOPRAIL + Y_BASE) / 2, 2.92]} material={A.brass}>
              <boxGeometry args={[0.5, Y_TOPRAIL - Y_BASE - 6, 0.06]} /></mesh>))}
          {[-1, 1].map((sx) => {
            // a walnut funnel wall: its inner face runs from the throat (THROAT, Y_PANEL) up at 30 degrees to the rail
            const L = Math.hypot(HALF_IN - THROAT, Y_VTOP - Y_PANEL), T = 2.4, a = Math.atan2(Y_VTOP - Y_PANEL, HALF_IN - THROAT);
            const mx = sx * (THROAT + HALF_IN) / 2 + sx * Math.sin(a) * T / 2, my = (Y_PANEL + Y_VTOP) / 2 - Math.cos(a) * T / 2;
            return <group key={`fun${sx}`}>
              <mesh position={[mx, my, 0]} rotation-z={sx * a} castShadow receiveShadow><boxGeometry args={[L + 2, T, Z_GLASS - Z_BACK]} />
                <meshPhysicalMaterial map={walnut} roughness={0.38} clearcoat={0.7} clearcoatRoughness={0.18} envMapIntensity={0.6} /></mesh>
              <mesh position={[mx - sx * Math.sin(a) * (T / 2 - 0.05), my + Math.cos(a) * (T / 2 - 0.05), 0]} rotation-z={sx * a} material={A.brassDull}>
                <boxGeometry args={[L, 0.12, Z_GLASS - Z_BACK]} /></mesh>
            </group>;
          })}
          <mesh position={[0, Y_TOPRAIL + 3, 0.4]} castShadow><boxGeometry args={[2 * HALF_IN + 2 * FRAME_W + 3, 6, 5.2]} />
            <meshPhysicalMaterial map={walnut} roughness={0.38} clearcoat={0.7} clearcoatRoughness={0.18} envMapIntensity={0.6} /></mesh>
          {/* the throat: brass gate plate (slides right to open), the spout below it */}
          <mesh position={[gate * 3.4, Y_PANEL - 0.25, 0]} material={A.brass} castShadow><boxGeometry args={[3.4, 0.5, Z_GLASS - Z_BACK - 0.1]} /></mesh>
          <mesh position={[0, Y_PANEL - 0.95, -0.25]} material={A.brass} castShadow><cylinderGeometry args={[1.5, 1.15, 1.0, 28, 1, true]} /></mesh>
          {[-1, 1].map((sx) => <mesh key={`cheek${sx}`} position={[sx * 2.3, Y_PANEL - 0.6, 0]} material={A.brass} castShadow><boxGeometry args={[1.2, 1.6, Z_GLASS - Z_BACK]} /></mesh>)}
          <mesh position={[0, Y_BASE / 2, 0.4]} castShadow receiveShadow><boxGeometry args={[2 * HALF_IN + 0.2, -Y_BASE, 4.0]} />
            <meshPhysicalMaterial map={walnut} roughness={0.38} clearcoat={0.7} clearcoatRoughness={0.18} envMapIntensity={0.6} /></mesh>
          <mesh position={[0, -1.4, 2.45]} material={A.brassDull}><boxGeometry args={[2 * HALF_IN, 1.0, 0.2]} /></mesh>
          <mesh position={[0, Y_BASE - 2, 0.4]} castShadow receiveShadow><boxGeometry args={[2 * HALF_IN + 2 * FRAME_W + 4, 4, 7]} />
            <meshPhysicalMaterial map={walnut} roughness={0.38} clearcoat={0.7} clearcoatRoughness={0.18} envMapIntensity={0.6} /></mesh>
          {/* brass bin dividers */}
          {Array.from({length: ROWS}, (_, j) => (
            <mesh key={`dv${j}`} position={[binX(j) + P / 2, H_BIN / 2, 0]} material={A.brassDull} castShadow receiveShadow>
              <boxGeometry args={[GEO.WALL, H_BIN, Z_GLASS - Z_BACK]} /></mesh>))}
          <primitive object={A.pegs} />
          <primitive object={A.domes} />
          <primitive object={A.balls} />
          {/* the glass front (bins to crown) and its reflection streaks */}
          <mesh position={[0, Y_TOPRAIL / 2, Z_GLASS]} material={A.glass}><planeGeometry args={[2 * HALF_IN, Y_TOPRAIL]} /></mesh>
          {[-1, 1].map((sx) => <mesh key={`ge${sx}`} position={[sx * (HALF_IN - 0.15), Y_TOPRAIL / 2, Z_GLASS - 0.1]} material={A.glassEdge}><boxGeometry args={[0.3, Y_TOPRAIL, 0.35]} /></mesh>)}
          <mesh position={[0, Y_TOPRAIL - 0.15, Z_GLASS - 0.1]} material={A.glassEdge}><boxGeometry args={[2 * HALF_IN, 0.3, 0.35]} /></mesh>
          <mesh position={[0, Y_TOPRAIL / 2, Z_GLASS + 0.02]}><planeGeometry args={[2 * HALF_IN, Y_TOPRAIL]} />
            <meshBasicMaterial map={streak} transparent opacity={0.16 * dim} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>
        </ThreeCanvas>
      </div>
      {/* strobe trails (warm, like a long-exposure flash photo), the live lead ball's halo, a ring where each lands */}
      {trails.length > 0 && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: trailO}}>
        <defs><radialGradient id="gbGhost"><stop offset="0%" stopColor="#FFFFFF" stopOpacity={1} /><stop offset="45%" stopColor="#FFE2A0" stopOpacity={0.85} />
          <stop offset="100%" stopColor="#FFB040" stopOpacity={0} /></radialGradient></defs>
        {trails.map((tr, j) => <g key={`tr${j}`}>
          <path d={tr.d} fill="none" stroke="#FFC860" strokeWidth={7 * k} opacity={0.32} style={{filter: `blur(${5 * k}px)`}} />
          <path d={tr.d} fill="none" stroke="#FFE6B0" strokeWidth={2.2 * k} opacity={0.55} />
          {tr.ghosts.map((g, m) => <circle key={m} cx={g.x} cy={g.y} r={Math.max(3 * k, 0.95 * upx)} fill="url(#gbGhost)" opacity={0.5 + 0.5 * Math.exp(-g.age / 1.2)} />)}
          {tr.live && <circle cx={tr.live.x} cy={tr.live.y} r={2.2 * upx} fill="none" stroke="#FFE2A0" strokeWidth={3 * k} opacity={0.8} style={{filter: `drop-shadow(0 0 ${8 * k}px #FFB040)`}} />}
          {tr.landed > 0.01 && tr.live && <circle cx={tr.live.x} cy={tr.live.y} r={(2 + 6 * (1 - tr.landed)) * upx} fill="none" stroke="#FFE2A0" strokeWidth={4 * k} opacity={tr.landed} />}
        </g>)}
      </svg>}
      {!notext && <Plaque t={t} k={k} az={cp.az} lockT={EV.payoff} />}
      {/* the colour drains (a grey veil over everything behind it, the plaque included) and floods back out of the curve */}
      {mono > 0.002 && floodR < 2390 * k && <div style={{position: 'absolute', inset: 0,
        backdropFilter: `grayscale(${mono}) contrast(${1 + 0.12 * mono}) brightness(${1 - 0.06 * mono})`,
        WebkitBackdropFilter: `grayscale(${mono}) contrast(${1 + 0.12 * mono}) brightness(${1 - 0.06 * mono})`,
        ...(floodR > 0 ? {maskImage: `radial-gradient(circle at ${pileC.x}px ${pileC.y}px, transparent ${Math.max(0, floodR - 220 * k)}px, black ${Math.max(1, floodR)}px)`,
          WebkitMaskImage: `radial-gradient(circle at ${pileC.x}px ${pileC.y}px, transparent ${Math.max(0, floodR - 220 * k)}px, black ${Math.max(1, floodR)}px)`} : {})}} />}
      {floodR > 0 && floodR < 2390 * k && <div style={{position: 'absolute', inset: 0, mixBlendMode: 'screen', opacity: 1 - smooth((t - EV.payoff - 0.6) / 0.6),
        background: `radial-gradient(circle at ${pileC.x}px ${pileC.y}px, transparent ${Math.max(0, floodR - 260 * k)}px, rgba(255,214,150,0.35) ${Math.max(1, floodR - 110 * k)}px, transparent ${floodR + 40 * k}px)`}} />}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {curveD && <g>
          <path d={curveD} fill="none" stroke="rgba(4,16,34,0.5)" strokeWidth={18 * k} strokeLinecap="round" strokeLinejoin="round" />
          <path d={curveD} fill="none" stroke={cCol} strokeWidth={(12 + 8 * lockFlash) * k} strokeLinecap="round" strokeLinejoin="round" opacity={0.55 + 0.2 * lock}
            style={{filter: `blur(${(6 + 10 * lockFlash) * k}px)`}} />
          <path d={curveD} fill="none" stroke={lock > 0.5 ? '#E9F9FF' : '#FFFFFF'} strokeWidth={(5 + 2 * lockFlash) * k} strokeLinecap="round" strokeLinejoin="round" />
        </g>}
        {head && <circle cx={head.x} cy={head.y} r={11 * k} fill="#FFFFFF" style={{filter: `drop-shadow(0 0 ${14 * k}px ${SILVER})`}} />}
      </svg>
      {/* payoff bloom (blue, from the curve), vignette */}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${(pileC.x / W) * 100}% ${(pileC.y / H) * 100}%, ${BLUE}88, transparent 45%)`,
        opacity: (0.45 * lockFlash + 0.12 * curveP) * lock, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 46% 52%, transparent 50%, rgba(12,7,3,0.5) 100%)'}} />
    </AbsoluteFill>
  );
};

// ---------- the plaque: the question engraved in a polished brass plate (black wax fill), a counter wheel set into it;
// at the payoff it flips on its long axis to the answer engraved on the back (BELL CURVE in blue enamel) ----------
const counterAt = (t: number) => {
  const K = FR.counter.keys;
  const val = (j: number) => Number(K[j][1].replace(/,/g, ''));
  if (t < K[0][0]) return 0;
  let j = 0;
  while (j + 1 < K.length && K[j + 1][0] <= t) j++;
  if (j + 1 >= K.length) return val(j);
  return val(j) + (val(j + 1) - val(j)) * clamp01((t - K[j][0]) / (K[j + 1][0] - K[j][0]));   // the drums roll between exact counts
};
const ENGRAVE = (k: number) => `0 ${2.2 * k}px 0 rgba(255,238,190,0.75), 0 ${-1.2 * k}px 0 rgba(70,40,8,0.55)`;
const Face: React.FC<{text: string; k: number; count: number; back?: boolean}> = ({text, k, count, back}) => {
  const lines = text.split('\n');
  const rich = (ln: string) => ln.split('*').map((s2, i) => i % 2
    ? <span key={i} style={{color: '#2B7FD8', textShadow: `0 ${2.2 * k}px 0 rgba(200,235,255,0.6), 0 0 ${10 * k}px rgba(60,160,255,0.35)`}}>{s2}</span> : s2);
  const digits = [3, 2, 1, 0].map((pw) => {
    const unit = 10 ** pw, base = Math.floor(count / unit) % 10, low = count % unit;
    const carry = pw === 0 ? count % 1 : clamp01(low - (unit - 1));
    return pw === 0 ? (count % 10) : base + carry;
  });
  const drum = (pos: number, i: number) => (
    <div key={i} style={{position: 'relative', width: 54 * k, height: 84 * k, overflow: 'hidden', borderRadius: 4 * k,
      background: 'linear-gradient(180deg, #050403 0%, #2B2520 45%, #3A332C 52%, #050403 100%)', boxShadow: `inset 0 0 ${6 * k}px rgba(0,0,0,0.9)`}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: -pos * 84 * k}}>
        {Array.from({length: 11}, (_, d) => <div key={d} style={{height: 84 * k, lineHeight: `${84 * k}px`, textAlign: 'center', fontFamily: PLAQUE_FONT,
          fontWeight: 700, fontSize: DIGIT_PX * k, color: '#F4EAD2'}}>{d % 10}</div>)}
      </div>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0) 30%, rgba(255,255,255,0.06) 50%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.75) 100%)'}} />
    </div>
  );
  return (
    <div style={{position: 'absolute', inset: 0, borderRadius: 16 * k, backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden',
      transform: back ? 'rotateX(180deg)' : undefined, overflow: 'hidden',
      background: 'linear-gradient(172deg, #F6DB94 0%, #D9AE57 22%, #B98A3A 48%, #E2BC68 63%, #A7792E 100%)',
      boxShadow: `inset 0 ${3 * k}px ${2 * k}px rgba(255,248,215,0.85), inset 0 ${-5 * k}px ${4 * k}px rgba(70,42,8,0.7), inset ${3 * k}px 0 ${3 * k}px rgba(255,240,200,0.4), inset ${-3 * k}px 0 ${3 * k}px rgba(80,50,10,0.5)`}}>
      {/* brushed grain */}
      <div style={{position: 'absolute', inset: 0, opacity: 0.35, background: `repeating-linear-gradient(180deg, rgba(255,255,255,0.10) 0px, rgba(0,0,0,0.06) ${1.5 * k}px, rgba(255,255,255,0.0) ${3 * k}px)`}} />
      {/* the engraved border line */}
      <div style={{position: 'absolute', inset: 16 * k, borderRadius: 8 * k, border: `${3 * k}px solid rgba(48,30,8,0.6)`, boxShadow: `0 ${2 * k}px 0 rgba(255,238,190,0.6), inset 0 ${2 * k}px 0 rgba(255,238,190,0.45)`}} />
      {/* screws */}
      {[[30, 30], [842, 30], [30, 362], [842, 362]].map(([x, y], i) => (
        <div key={i} style={{position: 'absolute', left: (x - 11) * k, top: (y - 11) * k, width: 22 * k, height: 22 * k, borderRadius: '50%',
          background: 'radial-gradient(circle at 35% 30%, #FFF2C8, #B88A3A 55%, #6B4A18)', boxShadow: `0 ${1 * k}px ${2 * k}px rgba(0,0,0,0.5)`}}>
          <div style={{position: 'absolute', left: 3 * k, right: 3 * k, top: 9.5 * k, height: 3 * k, background: 'rgba(50,30,6,0.85)', transform: `rotate(${[20, -35, 60, 5][i]}deg)`}} />
        </div>))}
      <div style={{position: 'absolute', left: 0, right: 0, top: 34 * k, height: 2 * HEAD_PX * k, display: 'flex', flexDirection: 'column', alignItems: 'center',
        justifyContent: 'center', fontFamily: PLAQUE_FONT, fontWeight: 700, fontSize: HEAD_PX * k, lineHeight: 1.0, letterSpacing: 1 * k, color: '#1C1209',
        textShadow: ENGRAVE(k), whiteSpace: 'nowrap'}}>
        {lines.map((ln, i) => <div key={i}>{rich(ln)}</div>)}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: (34 + 2 * HEAD_PX + 14) * k, height: 2 * k, display: 'flex', justifyContent: 'center'}}>
        <div style={{width: 620 * k, height: 2 * k, background: 'rgba(48,30,8,0.55)', boxShadow: `0 ${2 * k}px 0 rgba(255,238,190,0.55)`}} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: (34 + 2 * HEAD_PX + 30) * k, height: 96 * k, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22 * k}}>
        <div style={{fontFamily: PLAQUE_FONT, fontWeight: 700, fontSize: LABEL_PX * k, letterSpacing: 4 * k, color: '#1C1209', textShadow: ENGRAVE(k)}}>BALLS LANDED</div>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 5 * k, padding: `${6 * k}px ${8 * k}px`, borderRadius: 8 * k, background: '#120C07',
          boxShadow: `inset 0 ${3 * k}px ${5 * k}px rgba(0,0,0,0.9), 0 ${2 * k}px 0 rgba(255,238,190,0.6)`}}>
          {drum(digits[0], 0)}
          <div style={{color: '#F4EAD2', fontFamily: PLAQUE_FONT, fontWeight: 700, fontSize: 54 * k, lineHeight: `${60 * k}px`, width: 12 * k}}>,</div>
          {drum(digits[1], 1)}{drum(digits[2], 2)}{drum(digits[3], 3)}
        </div>
      </div>
    </div>
  );
};
const Plaque: React.FC<{t: number; k: number; az: number; lockT: number}> = ({t, k, az, lockT}) => {
  const steps = FR.header;
  const flip = t < lockT ? 0 : (() => { const x = clamp01((t - lockT) / 0.6), c = 1.4, y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; })();
  const count = counterAt(t);
  const sheen = ((t * 0.08 + az / 60) % 1.4) - 0.2;              // a slow specular band drifting across the brass
  return (
    <div style={{position: 'absolute', left: 64 * k, top: 236 * k, width: 872 * k, height: 392 * k, perspective: 2200 * k,
      filter: `drop-shadow(0 ${16 * k}px ${22 * k}px rgba(0,0,0,0.55))`}}>
      <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d', transform: `rotateX(${-180 * flip}deg)`}}>
        <Face text={steps[0][1]} k={k} count={count} />
        <Face text={steps[1][1]} k={k} count={count} back />
      </div>
      <div style={{position: 'absolute', inset: 0, borderRadius: 16 * k, pointerEvents: 'none', mixBlendMode: 'screen', opacity: 0.55 * (1 - 4 * flip * (1 - flip)),
        background: `linear-gradient(110deg, transparent ${(sheen - 0.12) * 100}%, rgba(255,250,225,0.55) ${sheen * 100}%, transparent ${(sheen + 0.12) * 100}%)`}} />
    </div>
  );
};

/** The gallery spots: warm keys from high above and a little in front, raking down the velvet (~55 deg from its
 * normal) so every brass peg gets a highlight and a long cast shadow; a cool rim from behind-right on the walnut. */
const Lights: React.FC<{dim: number; warm: number}> = ({dim, warm}) => {
  const mk = (y: number, ang: number) => {
    const l = new THREE.SpotLight('#FFD9A6', 1, 0, ang, 0.9, 0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.00015; l.shadow.normalBias = 0.02; l.shadow.radius = 5;
    l.shadow.camera.near = 200; l.shadow.camera.far = 1400;
    l.position.set(-70, y + 390, 280); l.target.position.set(0, y, 0);
    return l;
  };
  const [sp1, sp2] = React.useMemo(() => [mk(120, 0.2), mk(28, 0.15)], []);     // one pool on the pegs, one on the bins
  sp1.target.updateMatrixWorld(); sp2.target.updateMatrixWorld();
  sp1.intensity = (7.5 + 1.2 * warm) * dim; sp2.intensity = (7 + 1.2 * warm) * dim;
  sp1.color.set('#FFD9A6').lerp(new THREE.Color('#FFC27A'), 0.5 * warm); sp2.color.copy(sp1.color);
  return (
    <>
      <primitive object={sp1} />
      <primitive object={sp1.target} />
      <primitive object={sp2} />
      <primitive object={sp2.target} />
      <directionalLight color="#9FC4FF" intensity={0.3} position={[160, 260, -220]} />
      <directionalLight color="#FFE7C8" intensity={0.12 * dim} position={[120, 60, 500]} />
      <hemisphereLight args={['#4A3524', '#0C0805', 0.22 * dim]} />
    </>
  );
};

/** Reflections for the chrome and brass: a dim warm gallery (dark walls, the room behind the camera faintly lit) with
 * one big warm softbox where the spot is, a few small warm exhibit lights and a cool strip: chrome reads as polished
 * steel (dark body, crisp highlights) instead of RoomEnvironment's flat grey. */
const GalleryEnv: React.FC = () => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const sc = new THREE.Scene();
    const wall = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), new THREE.MeshBasicMaterial({side: THREE.BackSide, vertexColors: true}));
    const pos = wall.geometry.attributes.position as THREE.BufferAttribute;
    const cols: number[] = [];
    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i) / 100, z = pos.getZ(i) / 100;
      const front = Math.max(0, z);                               // the gallery behind the camera
      const v = 0.025 + 0.04 * Math.max(0, y) + 0.12 * front * (1 - Math.abs(y));   // dark room: chrome gets dark edges
      cols.push(v * 1.25, v * 0.9, v * 0.62);
    }
    wall.geometry.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    sc.add(wall);
    const panel = (w: number, h: number, c: THREE.Color, p: THREE.Vector3) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: c, side: THREE.DoubleSide}));
      m.position.copy(p); m.lookAt(0, 0, 0); sc.add(m);
    };
    panel(34, 22, new THREE.Color('#FFD9A6').multiplyScalar(9), v3(-22, 62, 70));     // the spot (high, front-left)
    panel(20, 14, new THREE.Color('#FFE2B8').multiplyScalar(4), v3(30, 40, 80));      // the second spot (front-right)
    panel(10, 6, new THREE.Color('#FFC58A').multiplyScalar(3), v3(60, 30, 60));
    panel(6, 6, new THREE.Color('#FFC58A').multiplyScalar(2.5), v3(-70, 18, 45));
    panel(4, 40, new THREE.Color('#A9C8FF').multiplyScalar(1.6), v3(80, 20, -40));    // cool strip behind-right
    panel(60, 8, new THREE.Color('#6A4028').multiplyScalar(0.9), v3(0, -40, 60));     // warm floor bounce
    for (let i = 0; i < 9; i++) {                                                     // a row of small gallery spots: speculars
      const a = -1.2 + i * 0.3;
      panel(3, 3, new THREE.Color('#FFD7A0').multiplyScalar(6), v3(90 * Math.sin(a), 55, 90 * Math.cos(a)));
    }
    const pm = new THREE.PMREMGenerator(gl);
    const t = pm.fromScene(sc, 0.02).texture; pm.dispose();
    return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 1.5;
  return null;
};

/** The shared Rig fixes near = 0.05, which at this long lens (camera ~1,400 units away) leaves ~2 units of depth
 * precision: the velvet z-fought through the balls in bands. Near/far follow the camera distance instead. */
const LongLensRig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  const d = cam.pos.distanceTo(cam.look);
  c.fov = cam.fov; c.near = Math.max(1, d * 0.4); c.far = d + 3000;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
