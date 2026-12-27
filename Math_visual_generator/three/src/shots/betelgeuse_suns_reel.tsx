/** betelgeuse_suns reel hero (vertical 1080x1920): "Put Betelgeuse where the Sun is: does it swallow Earth?"
 * (REELS_PLANS #63, standalone winner sibling of orange_stack: reels/betelgeuse_suns).
 *  0-2 s    Orion in the night sky (main stars at their real J2000 positions and magnitudes), Betelgeuse glowing red
 *  2-4      the camera tilts down into a true-scale inner solar system; Betelgeuse flies down into the Sun's place
 *  4-13.5   it grows on the beats to its measured size (764 solar radii, Joyce et al. 2020), swallowing Mercury (6 s),
 *           Venus (8 s), Earth (12 s, the payoff) and Mars (12.7 s); 16-17.5 a pull-out to Jupiter's orbit, just outside.
 * Radius table, camera scale, orbits and the sky: reels/betelgeuse_suns/make_spec.py (-> data/betelgeuse_suns_tl.json).
 * The star: a boiling convection-cell shader (a few giant cells, as interferometry shows) with strong limb darkening.
 * Orbits are true scale (circles at each semi-major axis); planets are enlarged to a fixed screen size and say so. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {HeroCtx} from '../kit/heroes';
import TLraw from './data/betelgeuse_suns_tl.json';

type Orbit = {a: number; e: number; phase: number};
type Star = {n: string; ra: number; dec: number; v: number; bv: number};
const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; au_rsun: number; r_final: number; t_mars: number;
  radius: number[][]; scale: number[][]; orbits: Record<string, Orbit>; sky: Star[]; figure: [string, string][]};
const EV = TL.ev;
const DW = 1080, DH = 1920;
const CX = 495, CY = 1010;                         // where the star sits on screen (centre of the safe band)
const RED = '#FF5A36', INK = '#FFF1E6', EARTH_C = '#7CC4FF', RING_C = 'rgba(226,236,255,0.62)';
const FONT = "'Agency FB', 'Bahnschrift Condensed', sans-serif";
const TILT = 1.15;                                 // s: the tilt from the sky to the orrery
const FOV_SKY = 34, FOV_ORR = 26, ELEV = 55 * Math.PI / 180;
export const BS_FOOT = 'counted by volume · size estimates vary';   // near the counter (Watch: estimates vary, by volume)
export const BS_NOTE = 'ORBITS TO SCALE · PLANETS ENLARGED';         // the honest-scale note (Watch: true-scale orbits)
const FOOT_Y = 516;                                // just under the counter (frame.tsx: counter top 423, 72 px digits)

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rng = (seed: number) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };
const table = (tb: number[][], t: number) => {
  if (t <= tb[0][0]) return tb[0][1];
  const f = (t - tb[0][0]) * 60, i = Math.max(0, Math.min(tb.length - 2, Math.floor(f))), u = clamp01(f - i);
  return lerp(tb[i][1], tb[i + 1][1], u);
};
/** star radius in au at reel time t (1 R_sun = the Sun before the swap) */
export const starAU = (t: number) => (t < EV.swap ? 1 : table(TL.radius, t)) / TL.au_rsun;
const scaleAt = (t: number) => table(TL.scale, t);    // design px per au at the star

// ---------- camera ----------
const azAt = (t: number) => (24 - 0.9 * t) * Math.PI / 180;
const orrPos = (t: number, fov: number) => {
  const f = (DH / 2) / Math.tan((fov / 2) * Math.PI / 180), d = f / scaleAt(t), az = azAt(t);
  return v3(d * Math.cos(ELEV) * Math.sin(az), d * Math.sin(ELEV), d * Math.cos(ELEV) * Math.cos(az));
};
// the sky direction ahead at frame 0: horizontally toward the Sun, 17 deg above the plane (Orion's centre goes there)
const D0 = (() => { const p = orrPos(EV.tilt, FOV_ORR); const h = v3(-p.x, 0, -p.z).normalize(); return h.multiplyScalar(Math.cos(0.3)).add(v3(0, Math.sin(0.3), 0)).normalize(); })();
const lookQ = (pos: THREE.Vector3, dir: THREE.Vector3) => {
  const m = new THREE.Matrix4().lookAt(pos, pos.clone().add(dir), v3(0, 1, 0));
  return new THREE.Quaternion().setFromRotationMatrix(m);
};
const makeCam = (t: number, W: number, H: number, shake: [number, number]) => {
  const u = smoother((t - EV.tilt) / TILT);          // a quick whip-tilt down (sound: the whoosh); the flight lands later
  const fov = t < EV.tilt ? lerp(FOV_SKY, FOV_SKY - 4, t / EV.tilt) : lerp(FOV_SKY - 3, FOV_ORR, u);
  const pos = orrPos(Math.max(t, EV.tilt), FOV_ORR);
  const qs = lookQ(pos, D0), qo = lookQ(pos, pos.clone().negate().normalize());
  const c = new THREE.PerspectiveCamera(fov, W / H, 0.005, 5000);
  c.position.copy(pos);
  c.quaternion.copy(qs.clone().slerp(qo, u));
  const k = W / DW;
  c.setViewOffset(W, H, (DW / 2 - CX - shake[0]) * k, (DH / 2 - CY - shake[1]) * k, W, H);
  c.updateProjectionMatrix(); c.updateMatrixWorld();
  return c;
};
const Rig: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => {
  const {camera} = useThree();
  const k = camera as THREE.PerspectiveCamera;
  k.fov = c.fov; k.aspect = c.aspect; k.near = c.near; k.far = c.far; k.position.copy(c.position); k.quaternion.copy(c.quaternion);
  k.updateProjectionMatrix(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrixInverse.copy(c.projectionMatrixInverse); k.updateMatrixWorld();
  return null;
};
const proj = (p: THREE.Vector3, c: THREE.PerspectiveCamera) => {
  const depth = -p.clone().applyMatrix4(c.matrixWorldInverse).z;
  const s = p.clone().project(c);
  return {x: (s.x + 1) / 2 * DW, y: (1 - s.y) / 2 * DH, front: depth > 0, depth};
};

// ---------- the sky: equatorial -> world, Orion's centre (RA 84, Dec 0) on D0 with celestial north up ----------
const eq = (ra: number, dec: number) => { const a = ra * Math.PI / 180, d = dec * Math.PI / 180; return v3(Math.cos(d) * Math.cos(a), Math.cos(d) * Math.sin(a), Math.sin(d)); };
const SKY_C = [86.5, 2.0];                       // frame 0's centre (RA, Dec): between Betelgeuse and the belt
const SKY_M = (() => {
  const A0 = SKY_C[0] * Math.PI / 180, D0r = SKY_C[1] * Math.PI / 180;
  const c = eq(SKY_C[0], SKY_C[1]), e = v3(-Math.sin(A0), Math.cos(A0), 0), n = v3(-Math.sin(D0r) * Math.cos(A0), -Math.sin(D0r) * Math.sin(A0), Math.cos(D0r));
  const up = v3(0, 1, 0).sub(D0.clone().multiplyScalar(D0.y)).normalize();
  const right = D0.clone().cross(up).normalize();
  // world = [D0, -right, up] * [c, e, n]^T  (east is to the left when you look at the sky from inside)
  const A = new THREE.Matrix3().set(D0.x, -right.x, up.x, D0.y, -right.y, up.y, D0.z, -right.z, up.z);
  const B = new THREE.Matrix3().set(c.x, c.y, c.z, e.x, e.y, e.z, n.x, n.y, n.z);
  return A.multiply(B);
})();
const skyDir = (ra: number, dec: number) => eq(ra, dec).applyMatrix3(SKY_M).normalize();
const bvColor = (bv: number) => {
  const k: [number, number[]][] = [[-0.3, [165, 190, 255]], [0, [228, 236, 255]], [0.6, [255, 244, 232]], [1.0, [255, 222, 182]], [1.5, [255, 188, 122]], [1.9, [255, 146, 78]]];
  for (let i = 0; i < k.length - 1; i++) if (bv <= k[i + 1][0]) { const u = clamp01((bv - k[i][0]) / (k[i + 1][0] - k[i][0])); return k[i][1].map((c, j) => Math.round(lerp(c, k[i + 1][1][j], u))); }
  return k[k.length - 1][1];
};
const MAIN = TL.sky.map((s) => ({...s, d: skyDir(s.ra, s.dec), c: bvColor(s.bv)}));
const BYNAME = Object.fromEntries(MAIN.map((s) => [s.n, s]));
const FIELD = (() => {   // faint background stars (illustrative, not catalogued), denser toward the faint end
  const R = rng(63), out: {d: THREE.Vector3; v: number; c: number[]}[] = [];
  for (let i = 0; i < 3200; i++) {
    const z = R() * 2 - 1, a = R() * 6.283, s = Math.sqrt(1 - z * z);
    out.push({d: v3(s * Math.cos(a), z, s * Math.sin(a)), v: 4.6 + 2.6 * Math.pow(R(), 0.45), c: bvColor(-0.2 + R() * 1.6)});
  }
  return out;
})();
const M42 = skyDir(83.82, -5.39);
/** galactic (l, b) deg -> world direction (IAU J2000 rotation) */
const gal = (l: number, b: number) => {
  const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)];
  const R = [[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]];
  const e = [0, 1, 2].map((j) => R[0][j] * g[0] + R[1][j] * g[1] + R[2][j] * g[2]);
  return v3(e[0], e[1], e[2]).applyMatrix3(SKY_M).normalize();
};
const MILKY = (() => { const R = rng(7), out: {d: THREE.Vector3; a: number; r: number}[] = [];
  for (let l = 150; l <= 260; l += 1.6) for (const b of [-3.5, 0, 3.5]) out.push({d: gal(l + R() * 1.2, b + (R() - 0.5) * 2.5), a: 0.04 + 0.07 * R() * (b === 0 ? 1 : 0.6), r: 4.5 + 2.5 * R()});
  return out; })();
// Barnard's Loop: the faint red hydrogen arc east of the belt (centre ~RA 85.5, Dec -1.5, radius ~7 deg)
const BARNARD = Array.from({length: 46}, (_, i) => { const th = (10 + i * 4.2) * Math.PI / 180, r = 7.2;
  return skyDir(85.5 + r * Math.sin(th) / Math.cos(-1.5 * Math.PI / 180), -1.5 + r * Math.cos(th)); });

// ---------- the star ----------
const STAR_VS = `
varying vec3 vObj; varying vec3 vN; varying vec3 vV;
void main() {
  vObj = position; vN = normalize(normalMatrix * normal);
  vec4 mv = modelViewMatrix * vec4(position, 1.0); vV = mv.xyz;
  gl_Position = projectionMatrix * mv;
}`;
const STAR_FS = `
uniform float uTime; uniform float uGain;
varying vec3 vObj; varying vec3 vN; varying vec3 vV;
vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }
vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }
float snoise(vec3 v) {
  const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0); const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i = floor(v + dot(v, C.yyy)); vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz); vec3 l = 1.0 - g; vec3 i1 = min(g.xyz, l.zxy); vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx; vec3 x2 = x0 - i2 + C.yyy; vec3 x3 = x0 - D.yyy;
  i = mod289(i);
  vec4 p = permute(permute(permute(i.z + vec4(0.0, i1.z, i2.z, 1.0)) + i.y + vec4(0.0, i1.y, i2.y, 1.0)) + i.x + vec4(0.0, i1.x, i2.x, 1.0));
  float n_ = 0.142857142857; vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z); vec4 x_ = floor(j * ns.z); vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy; vec4 y = y_ * ns.x + ns.yyyy; vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy); vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0) * 2.0 + 1.0; vec4 s1 = floor(b1) * 2.0 + 1.0; vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy; vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
  vec3 p0 = vec3(a0.xy, h.x); vec3 p1 = vec3(a0.zw, h.y); vec3 p2 = vec3(a1.xy, h.z); vec3 p3 = vec3(a1.zw, h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.6 - vec4(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), 0.0); m = m * m;
  return 42.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
}
vec3 hash3(vec3 p) {
  p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6)));
  return fract(sin(p) * 43758.5453123);
}
vec2 worley(vec3 x, float speed) {
  vec3 n = floor(x), f = fract(x); float d1 = 8.0, d2 = 8.0;
  for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    vec3 g = vec3(float(i), float(j), float(k)); vec3 o = hash3(n + g);
    o = 0.5 + 0.42 * sin(uTime * speed + 6.2831 * o);
    vec3 r = g + o - f; float d = dot(r, r);
    if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
  }
  return vec2(sqrt(d1), sqrt(d2));
}
void main() {
  vec3 p = normalize(vObj);
  float mu = clamp(dot(normalize(vN), normalize(-vV)), 0.0, 1.0);
  vec3 warp = vec3(snoise(p * 2.6 + vec3(0.0, uTime * 0.06, 0.0)), snoise(p * 2.6 + vec3(17.0, -uTime * 0.05, 3.0)), snoise(p * 2.6 + vec3(5.0, 9.0, uTime * 0.055)));
  vec2 w = worley(p * 1.7 + 0.32 * warp, 0.32);                      // a handful of giant convection cells
  float cell = smoothstep(0.02, 0.62, w.y - w.x);
  vec2 w2 = worley(p * 7.5 + 0.5 * warp + vec3(uTime * 0.03), 0.7);  // granules inside them
  float gran = smoothstep(0.0, 0.42, w2.y - w2.x);
  float boil = 0.5 + 0.5 * snoise(p * 16.0 + vec3(uTime * 0.22, -uTime * 0.17, uTime * 0.12));
  float h = 0.66 * cell + 0.2 * gran + 0.14 * boil;
  vec3 cDark = vec3(0.16, 0.016, 0.004), cMid = vec3(0.85, 0.15, 0.025), cHot = vec3(1.9, 0.62, 0.12);
  vec3 col = mix(cDark, cMid, smoothstep(0.18, 0.62, h));
  col = mix(col, cHot, smoothstep(0.66, 0.97, h));
  float ld = 0.22 + 0.78 * pow(mu, 0.75);                             // strong limb darkening (cool supergiant)
  col *= ld;
  col = mix(col * vec3(0.95, 0.45, 0.28), col, smoothstep(0.0, 0.55, mu)); // redder toward the limb
  gl_FragColor = vec4(col * uGain, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const PLANETS: {n: string; label: string; px: number; color: string; ring: string; ev: number}[] = [
  {n: 'mercury', label: 'MERCURY', px: 10, color: '#a39a90', ring: RING_C, ev: EV.mercury},
  {n: 'venus', label: 'VENUS', px: 13, color: '#ead6a6', ring: RING_C, ev: EV.venus},
  {n: 'earth', label: 'EARTH', px: 15, color: '#3f86e0', ring: EARTH_C, ev: EV.earth},
  {n: 'mars', label: 'MARS', px: 12, color: '#c8572f', ring: RING_C, ev: TL.t_mars},
  {n: 'jupiter', label: 'JUPITER', px: 24, color: '#d9b892', ring: RING_C, ev: 99},
];
const planetPos = (n: string) => { const o = TL.orbits[n], a = o.phase * Math.PI / 180; return v3(o.a * Math.cos(a), 0, -o.a * Math.sin(a)); };

/** is world point p hidden behind the sphere of radius r at the origin, seen from camera position o? */
const hidden = (o: THREE.Vector3, p: THREE.Vector3, r: number) => {
  const d = p.clone().sub(o), L = d.length(); d.divideScalar(L);
  const b = o.dot(d), c = o.lengthSq() - r * r, D = b * b - c;
  if (D <= 0) return false;
  const t1 = -b - Math.sqrt(D);
  return t1 > 0 && t1 < L;
};

// ---------- the hero ----------
export const BetelgeuseSunsReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const starMat = React.useMemo(() => new THREE.ShaderMaterial({vertexShader: STAR_VS, fragmentShader: STAR_FS,
    uniforms: {uTime: {value: 0}, uGain: {value: 1}}}), []);
  const planetMats = React.useMemo(() => Object.fromEntries(PLANETS.map((q) => [q.n, new THREE.MeshStandardMaterial({color: q.color, roughness: 0.85, metalness: 0,
    emissive: q.color, emissiveIntensity: 0.06})])), []);
  starMat.uniforms.uTime.value = 40 + t;
  // payoff: a short jolt as Earth goes under
  const pq = t - EV.earth;
  const shake: [number, number] = pq > 0 && pq < 0.7 ? [7 * Math.exp(-pq * 7) * Math.sin(pq * 70), 5 * Math.exp(-pq * 7) * Math.sin(pq * 53 + 1)] : [0, 0];
  const cam = makeCam(t, W, H, shake);
  const swapped = t >= EV.swap;
  const R = starAU(t);
  const S = scaleAt(t);
  const fpx = (DH / 2) / Math.tan((cam.fov / 2) * Math.PI / 180);
  const o0 = proj(v3(0, 0, 0), cam);
  const Rpx = R * fpx / cam.position.length();
  const orrO = smooth((t - EV.tilt - 0.35) / 0.6);                 // orbits, planets and the Sun appear during the tilt

  // ---- sky (SVG behind the transparent canvas) ----
  const skyEls: React.ReactNode[] = [];
  // diffraction spikes: [x, y, half-length, opacity] in the sky phase only
  const spikeO = 1 - smooth((t - EV.tilt) / 0.45);
  const spikes: [number, number, number, number][] = [];
  const sp = (d: THREE.Vector3) => proj(cam.position.clone().addScaledVector(d, 1000), cam);
  const flareK = 1 + 0.55 * Math.exp(-Math.pow((t - EV.flare - 0.15) / 0.35, 2));
  FIELD.forEach((s, i) => {
    const q = sp(s.d);
    if (!q.front || q.x < -10 || q.x > DW + 10 || q.y < -10 || q.y > DH + 10) return;
    const f = Math.pow(10, -0.4 * (s.v - 4.6));
    skyEls.push(<circle key={`f${i}`} cx={q.x * k} cy={q.y * k} r={(0.7 + 1.0 * f) * k} fill={`rgb(${s.c.join(',')})`} opacity={0.35 + 0.6 * f} />);
  });
  const m42 = sp(M42);
  const deg = (a: number) => fpx * Math.tan(a * Math.PI / 180);   // design px for a sky angle at the centre
  const glowEls: React.ReactNode[] = [];
  MILKY.forEach((m, i) => { const q = sp(m.d); if (q.front && q.x > -300 && q.x < DW + 300 && q.y > -300 && q.y < DH + 300)
    glowEls.push(<circle key={`mw${i}`} cx={q.x * k} cy={q.y * k} r={deg(m.r) * k} fill="#8c97d6" opacity={m.a} />); });
  const bl = BARNARD.map((d) => sp(d)).filter((q) => q.front);
  if (bl.length > 2) glowEls.push(<path key="barnard" d={bl.map((q, i) => `${i ? 'L' : 'M'}${(q.x * k).toFixed(1)} ${(q.y * k).toFixed(1)}`).join(' ')} fill="none"
    stroke="#d2443a" strokeWidth={deg(1.7) * k} opacity={0.3} strokeLinecap="round" />);
  if (m42.front) {
    glowEls.push(<ellipse key="m42b" cx={m42.x * k} cy={m42.y * k} rx={deg(1.6) * k} ry={deg(1.2) * k} fill="#c0507e" opacity={0.35} />);
    skyEls.push(<ellipse key="m42" cx={m42.x * k} cy={m42.y * k} rx={deg(0.75) * k} ry={deg(0.55) * k} fill="url(#bsneb)" opacity={0.95} />);
  }
  const lineO = 0.24 * (1 - smooth((t - 1.7) / 0.6));
  if (lineO > 0.01) TL.figure.forEach(([a, b], i) => {
    const qa = sp(BYNAME[a].d), qb = sp(BYNAME[b].d);
    if (qa.front && qb.front) skyEls.push(<line key={`l${i}`} x1={qa.x * k} y1={qa.y * k} x2={qb.x * k} y2={qb.y * k} stroke="#ffd9c8" strokeWidth={2 * k} opacity={lineO} />);
  });
  let betel = {x: 0, y: 0, front: false, depth: 0};
  MAIN.forEach((s, i) => {
    const q = sp(s.d);
    if (s.n === 'Betelgeuse') { betel = q; return; }
    if (!q.front || q.x < -60 || q.x > DW + 60 || q.y < -60 || q.y > DH + 60) return;
    const f = Math.pow(10, -0.4 * s.v), core = 1.1 + 3.4 * Math.pow(f, 0.33), col = `rgb(${s.c.join(',')})`;
    if (s.v < 1.9 && spikeO > 0.01) spikes.push([q.x, q.y, 40 + 90 * Math.pow(f, 0.5), 0.55 * spikeO]);
    if (s.v < 2.6) skyEls.push(<circle key={`h${i}`} cx={q.x * k} cy={q.y * k} r={(7 + 26 * Math.pow(f, 0.4)) * k} fill={`url(#bsh${i})`} />);
    skyEls.push(<circle key={`s${i}`} cx={q.x * k} cy={q.y * k} r={core * k} fill={col} />);
  });
  const halos = MAIN.map((s, i) => s.v < 2.6 && s.n !== 'Betelgeuse' && (
    <radialGradient key={`g${i}`} id={`bsh${i}`}><stop offset="0%" stopColor={`rgb(${s.c.join(',')})`} stopOpacity={0.55} /><stop offset="100%" stopColor={`rgb(${s.c.join(',')})`} stopOpacity={0} /></radialGradient>));

  // ---- Betelgeuse: in the sky (0-2 s), flying into the Sun's place (2-4 s), then the 3D star ----
  const fly = smoother((t - EV.tilt) / (EV.swap - EV.tilt));
  const b0 = t < EV.tilt ? betel : proj(makeCam(EV.tilt, W, H, [0, 0]).position.clone().addScaledVector(BYNAME['Betelgeuse'].d, 1000), makeCam(EV.tilt, W, H, [0, 0]));
  const bx = lerp(b0.x, o0.x, fly), by = lerp(b0.y, o0.y, fly);
  const showFly = !swapped && (b0.front || fly > 0);
  if (showFly && spikeO > 0.01) spikes.push([bx, by, 330 * (t < EV.tilt ? flareK : 1), spikeO]);
  const glowR = swapped ? Math.max(44, Rpx * 2.1) : lerp(165, 48, fly) * (t < EV.tilt ? flareK * (1 + 0.07 * Math.sin(t * 7.5)) : 1);
  const gx = swapped ? o0.x : bx, gy = swapped ? o0.y : by;

  // ---- orbits (SVG over the canvas): outside the star, hidden where the star covers them; inside, an x-ray dash ----
  const ringEls: React.ReactNode[] = [];
  PLANETS.forEach((q) => {
    const a = TL.orbits[q.n].a, inside = swapped && a < R;
    const segs: string[] = [];
    let cur = '';
    for (let j = 0; j <= 360; j++) {
      const th = (j / 360) * Math.PI * 2, P = v3(a * Math.cos(th), 0, -a * Math.sin(th));
      const pr = proj(P, cam);
      const vis = pr.front && (inside || !swapped || !hidden(cam.position, P, R));
      if (vis) cur += `${cur ? 'L' : 'M'}${(pr.x * k).toFixed(1)} ${(pr.y * k).toFixed(1)} `;
      else if (cur) { segs.push(cur); cur = ''; }
    }
    if (cur) segs.push(cur);
    const ringO = q.n === 'jupiter' ? smooth((t - EV.pullout + 0.6) / 0.6) : 1;
    const isE = q.n === 'earth', boost = isE ? 1 + 0.8 * win(t, EV.earth - 0.05, 99, 0.2) : 1;
    segs.forEach((d, i) => ringEls.push(<path key={`${q.n}${i}`} d={d} fill="none" stroke={q.ring} strokeWidth={(isE ? 4 : 3) * boost * k}
      strokeDasharray={inside ? `${14 * k} ${10 * k}` : undefined} opacity={orrO * ringO * (inside ? (isE ? 1 : 0.32) : 1)} />));
  });

  // ---- planets: fixed screen size (enlarged); ghost markers once inside the star; a burst as each goes under ----
  const planetMeshes: React.ReactNode[] = [];
  const marks: React.ReactNode[] = [];
  const labels: React.ReactNode[] = [];
  const label = (key: string, txt: React.ReactNode, x: number, y: number, o: number, color = INK, size = 66) => o > 0.01 && labels.push(
    <div key={key} style={{position: 'absolute', left: x * k, top: (y - size * 0.62) * k, opacity: o, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: 700,
      fontSize: size * k, letterSpacing: 3 * k, color, lineHeight: 1.1, padding: `${2 * k}px ${14 * k}px`, borderRadius: 10 * k, background: 'rgba(14,2,1,0.55)',
      textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95)`, transform: `translateY(${(1 - o) * 12 * k}px)`}}>{txt}</div>);
  const LAB: Record<string, [number, number]> = {mercury: [4.6, EV.mercury + 0.4], venus: [6.6, EV.venus + 0.4], earth: [9.0, EV.pullout + 0.2], jupiter: [EV.jupiter, 99]};
  PLANETS.forEach((q) => {
    const P = planetPos(q.n), pr = proj(P, cam);
    const dist = P.clone().sub(cam.position).length();
    const r = q.px * dist / fpx;
    planetMeshes.push(<mesh key={q.n} position={P} scale={r} material={planetMats[q.n]} visible={orrO > 0.02 && (q.n !== 'jupiter' || t > EV.pullout - 0.6)}><sphereGeometry args={[1, 48, 32]} /></mesh>);
    const under = swapped && t >= q.ev;
    const ghostO = q.n === 'earth' ? 1 : 0.75 * (1 - smooth((t - q.ev - 0.6) / 0.5));
    if (under && pr.front && ghostO > 0.01) {
      marks.push(<circle key={`gm${q.n}`} cx={pr.x * k} cy={pr.y * k} r={(q.px + 9) * k} fill="none" stroke={q.ring} strokeWidth={(q.n === 'earth' ? 4 : 3) * k}
        strokeDasharray={`${7 * k} ${5 * k}`} opacity={ghostO} />);
      if (q.n === 'earth') marks.push(<circle key="gme" cx={pr.x * k} cy={pr.y * k} r={6 * k} fill={EARTH_C} />);
    }
    const bq = t - q.ev;
    if (swapped && bq > -0.05 && bq < 0.9 && pr.front) {
      const e = 1 - Math.pow(1 - clamp01(bq / 0.9), 3), big = q.n === 'earth' ? 2.2 : q.n === 'mars' ? 0.8 : 1;
      marks.push(<circle key={`bu${q.n}`} cx={pr.x * k} cy={pr.y * k} r={(18 + 120 * big * e) * k} fill="none" stroke="#FFE2B8" strokeWidth={(10 * (1 - e) + 1.5) * k} opacity={0.95 * (1 - e)} />);
      marks.push(<circle key={`bf${q.n}`} cx={pr.x * k} cy={pr.y * k} r={(30 + 60 * big) * k} fill="url(#bsburst)" opacity={Math.exp(-Math.max(0, bq) * 4) * clamp01((bq + 0.05) / 0.05)} />);
    }
    const lw = LAB[q.n];
    if (lw && pr.front) {
      const o = win(t, lw[0], lw[1], 0.3) * orrO;
      const txt = q.n === 'jupiter' ? <>JUPITER: <span style={{color: '#FFE0A0'}}>JUST OUTSIDE</span></> : q.label;
      const wide = q.n === 'jupiter' ? 560 : q.label.length * 34 + 40;
      let lx = pr.x >= o0.x ? pr.x + q.px + 22 : pr.x - q.px - 22 - wide, ly = pr.y;
      if (lx + wide > 925) lx = pr.x - q.px - 22 - wide;
      if (q.n === 'jupiter') { lx = Math.max(55, Math.min(925 - wide, pr.x - wide / 2)); ly = pr.y + q.px + 58; }
      lx = Math.max(55, lx);
      ly = Math.max(640, Math.min(1400, ly));
      label(`lab${q.n}`, txt, lx, ly, o, q.n === 'earth' ? EARTH_C : INK);
    }
  });
  // the Sun before the swap: a yellow point with its name; Betelgeuse lands on it
  const sunO = orrO * (1 - smooth((t - EV.swap + 0.05) / 0.12));
  if (sunO > 0.01) label('sun', 'THE SUN', o0.x + 40, o0.y + 62, win(t, 2.9, EV.swap - 0.1, 0.25), '#FFE9A8');

  // ---- star glow + background light ----
  const lit = swapped ? clamp01(Rpx / 300) : 0;
  const swapFlash = Math.exp(-Math.pow((t - EV.swap) / 0.12, 2));
  const payFlash = pq > -0.04 ? Math.exp(-Math.max(0, pq) * 2.6) * clamp01((pq + 0.04) / 0.04) : 0;
  const noteO = smooth((t - 3.0) / 0.5);
  const footO = smooth((t - EV.swap - 0.2) / 0.4);
  const trail = !swapped && fly > 0.02 && fly < 0.999 ? [0.03, 0.06, 0.09, 0.13, 0.17, 0.21, 0.26, 0.31, 0.37, 0.44] : [];

  return (
    <AbsoluteFill style={{background: '#070102'}}>
      <div style={{position: 'absolute', inset: 0, opacity: 1 - 0.55 * smooth((t - EV.tilt) / 0.7) - 0.45 * smooth((t - EV.swap + 0.3) / 0.6),
        background: `radial-gradient(ellipse at ${betel.x / DW * 100}% ${betel.y / DH * 100}%, rgba(120,30,18,0.32) 0%, rgba(40,14,26,0.35) 35%, rgba(12,8,22,0.55) 70%, rgba(6,4,12,0.6) 100%)`}} />
      {/* deep space, lit red by the star once it's here */}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${o0.x / DW * 100}% ${o0.y / DH * 100}%, rgba(120,18,6,${0.55 * lit}) 0%, rgba(50,6,3,${0.5 * lit}) 38%, rgba(7,1,2,0) 75%)`}} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <filter id="bsblur" filterUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}><feGaussianBlur stdDeviation={26 * k} /></filter>
          <radialGradient id="bsneb"><stop offset="0%" stopColor="#ffe0ee" stopOpacity={0.9} /><stop offset="25%" stopColor="#ff9ec8" stopOpacity={0.6} /><stop offset="55%" stopColor="#b9577e" stopOpacity={0.22} /><stop offset="100%" stopColor="#6a2140" stopOpacity={0} /></radialGradient>
          {halos}
        </defs>
        <g opacity={(1 - 0.6 * lit) * 0.42} filter="url(#bsblur)">{glowEls}</g>
        <g opacity={1 - 0.6 * lit}>{skyEls}</g>
      </svg>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.95}}>
        <Rig c={cam} />
        <ambientLight intensity={0.05} />
        <pointLight position={[0, 0, 0]} intensity={swapped ? 2.6 : 2.2} decay={0} color={swapped ? '#FF8A50' : '#FFF2D8'} />
        {swapped && <mesh scale={R} material={starMat}><sphereGeometry args={[1, 192, 128]} /></mesh>}
        {!swapped && orrO > 0.01 && <mesh scale={1 / TL.au_rsun}><sphereGeometry args={[1, 32, 24]} /><meshBasicMaterial color={new THREE.Color(2.2, 1.9, 1.2)} /></mesh>}
        {planetMeshes}
      </ThreeCanvas>
      {/* the Sun's glow (before the swap) */}
      {sunO > 0.01 && <div style={{position: 'absolute', left: (o0.x - 46) * k, top: (o0.y - 46) * k, width: 92 * k, height: 92 * k, borderRadius: '50%', opacity: sunO,
        background: 'radial-gradient(circle, rgba(255,255,240,1) 0%, rgba(255,236,160,0.9) 14%, rgba(255,214,110,0.35) 34%, rgba(255,200,90,0) 70%)', mixBlendMode: 'screen'}} />}
      {/* Betelgeuse's glow: sky point, the flight (with a short trail), then the 3D star's corona */}
      {trail.map((d, i) => { const f2 = smoother((t - d - EV.tilt) / (EV.swap - EV.tilt)); const x = lerp(b0.x, o0.x, f2), y = lerp(b0.y, o0.y, f2), rr = glowR * (0.85 - i * 0.06);
        return <div key={`tr${i}`} style={{position: 'absolute', left: (x - rr) * k, top: (y - rr) * k, width: 2 * rr * k, height: 2 * rr * k, borderRadius: '50%', opacity: 0.5 - i * 0.045,
          background: 'radial-gradient(circle, rgba(255,140,70,0.8) 0%, rgba(255,70,30,0.25) 40%, rgba(255,40,10,0) 70%)', mixBlendMode: 'screen'}} />; })}
      {(showFly || swapped) && <div style={{position: 'absolute', left: (gx - glowR) * k, top: (gy - glowR) * k, width: 2 * glowR * k, height: 2 * glowR * k, borderRadius: '50%',
        background: swapped
          ? (() => { const f0 = Math.min(60, 100 * Rpx / glowR), st = (u: number) => f0 + (100 - f0) * u;
              return `radial-gradient(circle, rgba(255,120,60,${Rpx < 30 ? 1 : 0.5}) 0%, rgba(255,90,40,0.42) ${f0}%, rgba(240,60,20,0.2) ${st(0.18)}%, rgba(200,40,12,0.09) ${st(0.42)}%, rgba(150,20,6,0.03) ${st(0.7)}%, rgba(120,10,4,0) 100%)`; })()
          : 'radial-gradient(circle, rgba(255,252,240,1) 0%, rgba(255,214,150,1) 6%, rgba(255,140,70,0.95) 12%, rgba(255,90,40,0.55) 24%, rgba(255,60,25,0.22) 42%, rgba(200,30,10,0.07) 62%, rgba(160,20,8,0) 80%)',
        mixBlendMode: 'screen'}} />}
      {swapFlash > 0.01 && <div style={{position: 'absolute', left: (o0.x - 160) * k, top: (o0.y - 160) * k, width: 320 * k, height: 320 * k, borderRadius: '50%', opacity: swapFlash,
        background: 'radial-gradient(circle, rgba(255,240,220,1) 0%, rgba(255,130,70,0.6) 30%, rgba(255,60,20,0) 70%)', mixBlendMode: 'screen'}} />}
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs><radialGradient id="bsburst"><stop offset="0%" stopColor="#fff4e0" stopOpacity={1} /><stop offset="40%" stopColor="#ffb070" stopOpacity={0.6} /><stop offset="100%" stopColor="#ff5020" stopOpacity={0} /></radialGradient></defs>
        {ringEls}
        {marks}
        <linearGradient id="bsspkH" x1="0" x2="1" y1="0" y2="0"><stop offset="0%" stopColor="#ffb080" stopOpacity={0} /><stop offset="50%" stopColor="#fff2e0" stopOpacity={1} /><stop offset="100%" stopColor="#ffb080" stopOpacity={0} /></linearGradient>
        <linearGradient id="bsspkV" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#ffb080" stopOpacity={0} /><stop offset="50%" stopColor="#fff2e0" stopOpacity={1} /><stop offset="100%" stopColor="#ffb080" stopOpacity={0} /></linearGradient>
        {spikes.map(([x, y, L, o], i) => <g key={`spk${i}`} opacity={o} transform={`rotate(${(6 * Math.min(t, EV.tilt) / EV.tilt).toFixed(3)} ${(x * k).toFixed(1)} ${(y * k).toFixed(1)})`}>
          <rect x={(x - L) * k} y={(y - 5) * k} width={2 * L * k} height={10 * k} fill="url(#bsspkH)" opacity={0.25} />
          <rect x={(x - 5) * k} y={(y - L) * k} width={10 * k} height={2 * L * k} fill="url(#bsspkV)" opacity={0.25} />
          <rect x={(x - L) * k} y={(y - 1.6) * k} width={2 * L * k} height={3.2 * k} fill="url(#bsspkH)" />
          <rect x={(x - 1.6) * k} y={(y - L) * k} width={3.2 * k} height={2 * L * k} fill="url(#bsspkV)" />
        </g>)}
        {/* Betelgeuse picked out in the sky */}
        {t < EV.tilt + 0.3 && betel.front && <circle cx={betel.x * k} cy={betel.y * k} r={104 * k} fill="none" stroke={RED} strokeWidth={4 * k} strokeDasharray={`${12 * k} ${8 * k}`}
          opacity={win(t, EV.flare, EV.tilt, 0.25)} />}
      </svg>
      {/* payoff: the frame flushes warm as Earth goes under */}
      {payFlash > 0.01 && <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${o0.x / DW * 100}% ${o0.y / DH * 100}%, rgba(255,190,140,0.75), rgba(255,90,40,0.25) 45%, transparent 75%)`,
        opacity: payFlash * 0.85, mixBlendMode: 'screen'}} />}
      <div style={{position: 'absolute', inset: 0}}>
        {labels}
        {betel.front && (() => { const o = win(t, EV.flare, EV.tilt - 0.1, 0.3); let lx = betel.x + 70, ly = betel.y + 112; lx = Math.max(55, Math.min(590, lx));
          return o > 0.01 && <div style={{position: 'absolute', left: lx * k, top: ly * k, opacity: o, fontFamily: FONT, fontWeight: 700, fontSize: 70 * k, letterSpacing: 4 * k, color: '#FFB08A',
            whiteSpace: 'nowrap', padding: `${2 * k}px ${14 * k}px`, borderRadius: 10 * k, background: 'rgba(14,2,1,0.5)', textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95)`,
            transform: `translateY(${(1 - o) * 12 * k}px)`}}>BETELGEUSE</div>; })()}
        {/* honesty lines: by volume / estimates vary (near the counter); scale note */}
        {footO > 0.01 && <div style={{position: 'absolute', left: 50 * k, top: FOOT_Y * k, width: 870 * k, textAlign: 'center', opacity: footO * 0.92, fontFamily: FONT, fontWeight: 700,
          fontSize: 44 * k, letterSpacing: 2 * k, color: '#F3D9CC', textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.95)`}}>{BS_FOOT}</div>}
        {noteO > 0.01 && <div style={{position: 'absolute', left: 52 * k, top: 1428 * k, opacity: noteO * 0.88, fontFamily: FONT, fontWeight: 700, fontSize: 40 * k, letterSpacing: 2 * k,
          color: '#EAD8D0', whiteSpace: 'nowrap', background: 'rgba(12,2,1,0.5)', padding: `${3 * k}px ${14 * k}px`, borderRadius: 10 * k, textShadow: '0 2px 8px rgba(0,0,0,0.95)'}}>{BS_NOTE}</div>}
      </div>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 52%, transparent 58%, rgba(0,0,0,0.5) 100%)'}} />
    </AbsoluteFill>
  );
};
