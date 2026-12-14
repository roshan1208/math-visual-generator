/** lagrange_points kit: the rotating-frame landscape (gravity + spin) as a lit, glowing surface, exact Lagrange points,
 * a real CR3BP integrator (RK4, with or without the Coriolis term), beacons, craft, marble, Jupiter, HUD helpers.
 *
 * Units: G = M1 + M2 = a = 1, n = 1, barycentric. Sun at (-mu, 0), planet at (1 - mu, 0).
 * Landscape height ("Phi"): Phi = -(1-mu)/r1 - mu/r2 - (x²+y²)/2. L4/L5 are its global maxima, L1-L3 saddles.
 * Drawn height h = -A·ln(1 + (Phi_L4 - Phi)/D0): monotone in Phi, so the flat spots of the drawing are exactly the
 * Lagrange points. Near the two masses r is softened (r + e·exp(-r/e), e ≈ 0.03) so the wells read as a crater and a
 * dent instead of spikes; that changes Phi by < 1e-4 at the Lagrange points (they're computed from the true Phi).
 * Scene: CR3BP (x, y) -> scene (x·S, h, -y·S), y up. Seen from +z (south), x runs right and +y away. */
import React from 'react';
import * as THREE from 'three';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import {Line2} from 'three/examples/jsm/lines/Line2.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
import {LineGeometry} from 'three/examples/jsm/lines/LineGeometry.js';
import {Cam, DEG, Glow, orbitCam, project} from '../lib';

import {Sun as SunBase} from './why_three_common';
export {Earth, DeepStars, useDeepStars, Env} from './why_three_common';

let _sg: THREE.Texture | null = null;
const sgTex = () => {
  if (_sg) return _sg;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); _sg = new THREE.CanvasTexture(c); return _sg;
};
/** The Sun sunk in its crater: the base Sun with its big glows dimmed (their quads would slice the crater walls into a
 *  wedge), plus a bloom drawn without depth test so it lights the rim the way a camera's bloom would. */
export const Sun: React.FC<{pos: THREE.Vector3; r?: number; amber: string; t?: number; light?: number; bloom?: number}> = ({pos, r = 0.36, amber, t = 0, bloom = 1}) => (
  <>
    <SunBase pos={pos} r={r} amber={amber} o={0.22} t={t} light={0} />
    <sprite position={pos} scale={[r * 7, r * 7, 1]} renderOrder={10}>
      <spriteMaterial map={sgTex()} color={amber} transparent opacity={0.55 * bloom} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} />
    </sprite>
  </>
);

export const S = 3.0;                       // scene units per a (Sun–planet distance)
export const SERIF = "'Book Antiqua', 'Palatino Linotype', Palatino, serif";
export const MONOF = "'Lucida Sans Unicode', 'Lucida Sans', 'Lucida Grande', sans-serif";
export const SUNC = '#FFB04A';

export type Pal = {BG: string; INK: string; DIM: string; CYAN: string; ICE: string; ROSE: string; LIME: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#0B1220', INK: p.INK ?? '#E8ECF4', DIM: p.DIM ?? '#7F8BA3', CYAN: p.AMBER ?? '#4FD1FF',
  ICE: p.ICE ?? '#9FB7FF', ROSE: p.ROSE ?? '#FF6B8B', LIME: p.LIME ?? '#B5F06A',
});

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const a = clamp01(x); return a * a * (3 - 2 * a); };
export const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------------- physics ----------------
export const phi = (mu: number, x: number, y: number) => {
  const r1 = Math.hypot(x + mu, y), r2 = Math.hypot(x - 1 + mu, y);
  return -(1 - mu) / r1 - mu / r2 - 0.5 * (x * x + y * y);
};
const soft = (r: number, e: number) => r + e * Math.exp(-r / e);
export const phiVis = (mu: number, x: number, y: number) => {
  const r1 = soft(Math.hypot(x + mu, y), 0.12), r2 = soft(Math.hypot(x - 1 + mu, y), 0.03);
  return -(1 - mu) / r1 - mu / r2 - 0.5 * (x * x + y * y);
};

export type LP = {x: number; y: number}[];  // L1..L5
export const lagrange = (mu: number): LP => {
  const fx = (x: number) => {
    const r1 = x + mu, r2 = x - 1 + mu;
    return x - (1 - mu) * r1 / Math.abs(r1) ** 3 - mu * r2 / Math.abs(r2) ** 3;
  };
  const bis = (a: number, b: number) => {
    let fa = fx(a);
    for (let i = 0; i < 200; i++) { const m = 0.5 * (a + b), fm = fx(m); if ((fm > 0) === (fa > 0)) { a = m; fa = fm; } else b = m; }
    return 0.5 * (a + b);
  };
  const e = 1 - mu;
  return [
    {x: bis(-mu + 1e-6, e - 1e-9), y: 0}, {x: bis(e + 1e-9, 2), y: 0}, {x: bis(-2, -mu - 1e-6), y: 0},
    {x: 0.5 - mu, y: Math.sqrt(3) / 2}, {x: 0.5 - mu, y: -Math.sqrt(3) / 2},
  ];
};

export const H_A = 0.5, H_D0 = 0.025;
export type Land = {mu: number; L: LP; top: number; h: (x: number, y: number) => number; dL: number[]};
export const makeLand = (mu: number): Land => {
  const L = lagrange(mu);
  const top = phi(mu, L[3].x, L[3].y);
  const h = (x: number, y: number) => {
    const d = Math.min(0, phiVis(mu, x, y) - top);
    return -H_A * Math.log(1 - d / H_D0);
  };
  return {mu, L, top, h, dL: L.map((q) => phi(mu, q.x, q.y) - top)};
};

/** CR3BP point -> scene. rise scales the heights (0 = the flat map, 1 = the landscape). */
export const V = (land: Land, x: number, y: number, rise = 1, lift = 0) => new THREE.Vector3(x * S, land.h(x, y) * rise + lift, -y * S);

export type Sim = {T: number; dt: number; xs: Float32Array; ys: Float32Array; n: number; at: (s: number) => [number, number]};
/** RK4 in the rotating frame. coriolis=false drops the 2v terms (the "no spin" ghost). Stops at the masses / the edge. */
export const simulate = (mu: number, s0: [number, number, number, number], T: number, coriolis = true, dt = 0.002): Sim => {
  const N = Math.ceil(T / dt);
  const xs = new Float32Array(N + 1), ys = new Float32Array(N + 1);
  const c = coriolis ? 2 : 0;
  const f = (s: number[]) => {
    const [x, y, vx, vy] = s;
    const r1 = Math.hypot(x + mu, y) ** 3, r2 = Math.hypot(x - 1 + mu, y) ** 3;
    return [vx, vy, c * vy + x - (1 - mu) * (x + mu) / r1 - mu * (x - 1 + mu) / r2, -c * vx + y - (1 - mu) * y / r1 - mu * y / r2];
  };
  let s = [...s0]; let n = 0;
  xs[0] = s[0]; ys[0] = s[1];
  for (let i = 1; i <= N; i++) {
    const k1 = f(s), k2 = f(s.map((v, j) => v + 0.5 * dt * k1[j])), k3 = f(s.map((v, j) => v + 0.5 * dt * k2[j])), k4 = f(s.map((v, j) => v + dt * k3[j]));
    s = s.map((v, j) => v + dt / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]));
    const r1 = Math.hypot(s[0] + mu, s[1]), r2 = Math.hypot(s[0] - 1 + mu, s[1]), r = Math.hypot(s[0], s[1]);
    if (r1 < 0.07 || r2 < 0.035 || r > 2.05) break;
    xs[i] = s[0]; ys[i] = s[1]; n = i;
  }
  const at = (q: number): [number, number] => {
    const u = Math.min(Math.max(q / dt, 0), n), i = Math.floor(u), k = u - i, j = Math.min(i + 1, n);
    return [xs[i] + (xs[j] - xs[i]) * k, ys[i] + (ys[j] - ys[i]) * k];
  };
  return {T: n * dt, dt, xs, ys, n, at};
};

/** Long-period (libration) mode at L4 from linear theory: returns the slow frequency and the unit displacement of
 *  the mode in (radial, tangential·a) components, complex as [re, im] pairs. Exact for small amplitudes. */
export const l4Mode = (mu: number) => {
  const w2 = (1 - Math.sqrt(1 - 27 * mu * (1 - mu))) / 2, w = Math.sqrt(w2);
  const Oxx = 0.75, Oyy = 2.25, Oxy = (3 * Math.sqrt(3) / 4) * (1 - 2 * mu);
  // (-w² - Oxx) a + (-2iw - Oxy) b = 0, a = 1 -> b = (-w² - Oxx) / (2iw + Oxy)
  const nr = -w2 - Oxx, dr = Oxy, di = 2 * w, den = dr * dr + di * di;
  const b = [nr * dr / den, -nr * di / den];
  return {w, a: [1, 0], b};
};

// ---------------- the landscape surface ----------------
const SURF_VS = `
  attribute float aH; attribute float aR; attribute float aD;
  uniform float uRise;
  varying vec3 vW; varying vec3 vN; varying float vH; varying float vR; varying float vD; varying vec2 vXY;
  void main(){
    vec3 p = position; p.y = aH * uRise;
    vec3 n = normalize(vec3(normal.x * uRise, normal.y, normal.z * uRise));
    vec4 w = modelMatrix * vec4(p, 1.0);
    vW = w.xyz; vN = normalize(mat3(modelMatrix) * n); vH = aH; vR = aR; vD = aD; vXY = vec2(position.x, -position.z) / ${S.toFixed(1)};
    gl_Position = projectionMatrix * viewMatrix * w;
  }`;
const SURF_FS = `
  uniform vec3 uLight; uniform vec3 uCamPos; uniform float uO; uniform float uMu;
  uniform vec3 uBase; uniform vec3 uLine; uniform vec3 uCyan; uniform vec3 uWarm; uniform vec3 uLime;
  uniform float uLines; uniform float uLane; uniform float uCrit; uniform vec3 uCritLv;
  uniform vec4 uSpots[5]; uniform vec3 uSpotC[5]; uniform float uSun; uniform float uFadeR;
  varying vec3 vW; varying vec3 vN; varying float vH; varying float vR; varying float vD; varying vec2 vXY;
  float iso(float v, float step, float w){ float x = v / step; float f = abs(fract(x - 0.5) - 0.5) / (fwidth(x) + 1e-5); return 1.0 - clamp(f / w, 0.0, 1.0); }
  float lv(float v, float target, float w){ float f = abs(v - target) / (fwidth(v) + 1e-6); return 1.0 - clamp(f / w, 0.0, 1.0); }
  void main(){
    vec3 n = normalize(vN); vec3 V = normalize(uCamPos - vW); if (dot(n, V) < 0.0) n = -n;
    vec3 L = normalize(uLight - vW);
    float dif = max(dot(n, L), 0.0);
    float spec = pow(max(dot(reflect(-L, n), V), 0.0), 40.0);
    float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
    float r1 = length(vXY - vec2(-uMu, 0.0));
    float hemi = 0.5 + 0.5 * n.y;
    vec3 col = uBase * (0.22 + 0.25 * hemi + 0.9 * dif) + vec3(1.0, 0.88, 0.7) * spec * 0.18 + uLine * fres * 0.22;
    col += uWarm * (0.55 * exp(-r1 * 4.2) + 0.12 * exp(-r1 * 1.6)) * uSun;
    float contour = iso(vH, 0.14, 1.0);
    float spokes = iso(atan(vXY.y, vXY.x) * 57.2958 + 180.0, 15.0, 0.8) * smoothstep(0.15, 0.6, vR) * 0.5;
    col += uLine * (contour * 0.42 + spokes * 0.22) * uLines * (0.55 + 0.45 * dif);
    float crit = max(lv(vD, uCritLv.x, 1.3), max(lv(vD, uCritLv.y, 1.3), lv(vD, uCritLv.z, 1.3)));
    col += uCyan * crit * uCrit * 0.9;
    col += uCyan * uLane * exp(-pow((vR - (1.0 - uMu)) / 0.006, 2.0)) * 0.85;
    for (int i = 0; i < 5; i++) {
      vec4 s = uSpots[i];
      float d2 = dot(vXY - s.xy, vXY - s.xy);
      col += uSpotC[i] * s.z * exp(-d2 / (s.w * s.w));
    }
    float a = uO * smoothstep(uFadeR, uFadeR - 0.4, vR);
    gl_FragColor = vec4(col * a, a);
  }`;

export type Spot = {x: number; y: number; i: number; r: number; color: string};
/** The landscape. Geometry is built once per mu (a polar mesh, dense near the rim). */
export const Landscape: React.FC<{land: Land; rise: number; o?: number; cam: Cam; P: Pal; lines?: number; lane?: number; crit?: number;
  spots?: Spot[]; sun?: number; base?: string; fadeR?: number}> =
  ({land, rise, o = 1, cam, P, lines = 1, lane = 0, crit = 0, spots = [], sun = 1, base = '#1B3656', fadeR = 2.25}) => {
  const mesh = React.useMemo(() => {
    const rings: number[] = [];
    const seg = (a: number, b: number, n: number, p = 1) => { for (let i = 0; i < n; i++) rings.push(a + (b - a) * Math.pow(i / n, p)); };
    seg(0.0, 0.7, 110, 1.2); seg(0.7, 1.3, 260); seg(1.3, 2.3, 110); rings.push(2.3);
    const NT = 960, NR = rings.length;
    const pos = new Float32Array(NR * (NT + 1) * 3), aH = new Float32Array(NR * (NT + 1)), aR = new Float32Array(NR * (NT + 1)), aD = new Float32Array(NR * (NT + 1));
    for (let i = 0; i < NR; i++) for (let j = 0; j <= NT; j++) {
      const th = (j / NT) * Math.PI * 2, r = Math.max(rings[i], 1e-4), x = r * Math.cos(th), y = r * Math.sin(th);
      const k = i * (NT + 1) + j, h = land.h(x, y);
      pos.set([x * S, h, -y * S], k * 3); aH[k] = h; aR[k] = r; aD[k] = Math.max(phi(land.mu, x, y) - land.top, -5);
    }
    const idx: number[] = [];
    for (let i = 0; i < NR - 1; i++) for (let j = 0; j < NT; j++) {
      const a = i * (NT + 1) + j, b = a + NT + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aH', new THREE.BufferAttribute(aH, 1)); g.setAttribute('aR', new THREE.BufferAttribute(aR, 1)); g.setAttribute('aD', new THREE.BufferAttribute(aD, 1));
    g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.ShaderMaterial({
      uniforms: {
        uRise: {value: 1}, uLight: {value: new THREE.Vector3()}, uCamPos: {value: new THREE.Vector3()}, uO: {value: 1}, uMu: {value: land.mu},
        uBase: {value: new THREE.Color()}, uLine: {value: new THREE.Color()}, uCyan: {value: new THREE.Color()}, uWarm: {value: new THREE.Color(SUNC)},
        uLime: {value: new THREE.Color()}, uLines: {value: 1}, uLane: {value: 0}, uCrit: {value: 0}, uCritLv: {value: new THREE.Vector3()},
        uSpots: {value: Array.from({length: 5}, () => new THREE.Vector4())}, uSpotC: {value: Array.from({length: 5}, () => new THREE.Color())},
        uSun: {value: 1}, uFadeR: {value: 2.25},
      },
      vertexShader: SURF_VS, fragmentShader: SURF_FS, transparent: true, side: THREE.DoubleSide, depthWrite: true,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    });
    const mm = new THREE.Mesh(g, m); mm.frustumCulled = false; mm.renderOrder = -1; return mm;
  }, [land]);
  const u = (mesh.material as THREE.ShaderMaterial).uniforms;
  u.uRise.value = Math.max(rise, 0.0005); u.uO.value = o; u.uCamPos.value.copy(cam.pos);
  u.uLight.value.set(-land.mu * S, 2.6, 0.4);
  u.uBase.value.set(base); u.uLine.value.set(P.ICE); u.uCyan.value.set(P.CYAN); u.uLime.value.set(P.LIME);
  u.uLines.value = lines; u.uLane.value = lane; u.uCrit.value = crit; u.uSun.value = sun; u.uFadeR.value = fadeR;
  u.uCritLv.value.set(land.dL[0], land.dL[1], land.dL[2]);
  for (let i = 0; i < 5; i++) {
    const s = spots[i];
    (u.uSpots.value as THREE.Vector4[])[i].set(s ? s.x : 9, s ? s.y : 9, s ? s.i : 0, s ? s.r : 0.1);
    (u.uSpotC.value as THREE.Color[])[i].set(s ? s.color : '#000000');
  }
  return <primitive object={mesh} />;
};

// ---------------- fat lines (trails, arrows, rings) ----------------
export const useFat = (width: number, w: number, h: number) => React.useMemo(() => {
  const g = new LineGeometry(); g.setPositions([0, 0, 0, 0, 0, 0.001]); g.setColors([0, 0, 0, 0, 0, 0]);
  const m = new LineMaterial({color: 0xffffff, linewidth: width, vertexColors: true, transparent: true, depthWrite: false,
    blending: THREE.AdditiveBlending, worldUnits: false});
  m.resolution.set(w, h);
  const l = new Line2(g, m); l.frustumCulled = false; l.renderOrder = 5; return l;
}, [width, w, h]);

/** Write points into a fat line; fade: brightness ramps from tail (0) to head (1) with this power (0 = flat). */
export const setFat = (l: Line2, pts: THREE.Vector3[], color: string, o = 1, fade = 1.4) => {
  const c = new THREE.Color(color);
  if (pts.length < 2) { pts = [new THREE.Vector3(0, -99, 0), new THREE.Vector3(0, -99, 0.001)]; o = 0; }
  const P: number[] = [], C: number[] = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = o * (fade > 0 ? Math.pow((i + 1) / n, fade) : 1);
    P.push(pts[i].x, pts[i].y, pts[i].z); C.push(c.r * a, c.g * a, c.b * a);
  }
  const g = new LineGeometry(); g.setPositions(P); g.setColors(C);
  l.geometry.dispose(); l.geometry = g;
};

/** Points of a CR3BP path (sim samples 0..s) on the surface. */
export const pathPts = (land: Land, sim: Sim, s0: number, s1: number, lift = 0.03, n = 600, rise = 1) => {
  const out: THREE.Vector3[] = [];
  if (s1 <= s0) return out;
  for (let i = 0; i <= n; i++) { const [x, y] = sim.at(s0 + (s1 - s0) * i / n); out.push(V(land, x, y, rise, lift)); }
  return out;
};

/** Arrow drawn on the surface from (x0,y0) toward (x1,y1) (CR3BP), as a fat polyline + a 3D cone head. */
export const surfArrow = (land: Land, x0: number, y0: number, x1: number, y1: number, k: number, lift = 0.05, n = 40) => {
  const pts: THREE.Vector3[] = [];
  const m = Math.max(2, Math.round(n * k));
  for (let i = 0; i <= m; i++) { const q = (i / n); pts.push(V(land, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 1, lift)); }
  return pts;
};
export const Cone: React.FC<{from: THREE.Vector3; to: THREE.Vector3; color: string; o: number; size?: number}> = ({from, to, color, o, size = 0.09}) => {
  const dir = to.clone().sub(from).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  return (
    <mesh position={to} quaternion={q} renderOrder={6}>
      <coneGeometry args={[size * 0.45, size, 20]} />
      <meshBasicMaterial color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

// ---------------- beacons, craft, marble ----------------
let _beam: THREE.ShaderMaterial | null = null;
const beamMat = () => {
  if (_beam) return _beam.clone();
  _beam = new THREE.ShaderMaterial({
    uniforms: {uC: {value: new THREE.Color()}, uO: {value: 1}},
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv = uv; vec4 mv = modelViewMatrix*vec4(position,1.0);
      vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uC; uniform float uO; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(abs(dot(normalize(vN), normalize(vV))), 1.5); float a = (1.0 - vUv.y); a = a*a; gl_FragColor = vec4(uC * f * a * uO, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  return _beam.clone();
};

/** A parking beacon on a flat spot: a pulsing ring on the ground, a soft glow and a faint light column. */
export const Beacon: React.FC<{pos: THREE.Vector3; color: string; o: number; t: number; size?: number; beam?: number}> = ({pos, color, o, t, size = 0.22, beam = 1}) => {
  const mat = React.useMemo(beamMat, []);
  mat.uniforms.uC.value.set(color); mat.uniforms.uO.value = 0.55 * o * beam;
  if (o <= 0.003) return null;
  const ph = (t * 0.7) % 1;
  return (
    <group position={pos}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} renderOrder={4}>
        <ringGeometry args={[size * 0.82, size, 64]} />
        <meshBasicMaterial color={color} transparent opacity={0.95 * o} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} scale={1 + ph * 1.6} renderOrder={4}>
        <ringGeometry args={[size * 0.9, size, 64]} />
        <meshBasicMaterial color={color} transparent opacity={0.6 * o * (1 - ph)} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, 0.55 * size * 4, 0]} material={mat} renderOrder={3}>
        <cylinderGeometry args={[size * 0.28, size * 0.42, size * 4.4, 32, 1, true]} />
      </mesh>
      <Glow pos={new THREE.Vector3(0, 0.03, 0)} scale={size * 3.4} color={color} opacity={0.75 * o} />
    </group>
  );
};

/** A small spacecraft: gold-foil body, two solar panels, a cyan running light. yaw in radians. */
export const Craft: React.FC<{pos: THREE.Vector3; o?: number; s?: number; yaw?: number; light: string; glow?: number}> = ({pos, o = 1, s = 1, yaw = 0, light, glow = 1}) => {
  if (o <= 0.003) return null;
  return (
    <group position={pos} rotation={[0, yaw, 0]} scale={s}>
      <mesh><boxGeometry args={[0.07, 0.06, 0.07]} /><meshStandardMaterial color={'#E2B35A'} metalness={0.85} roughness={0.32} emissive={'#5A3A08'} emissiveIntensity={0.5} transparent opacity={o} /></mesh>
      {[-1, 1].map((k) => (
        <mesh key={k} position={[k * 0.11, 0.005, 0]}>
          <boxGeometry args={[0.13, 0.006, 0.06]} />
          <meshStandardMaterial color={'#1B3B7A'} metalness={0.6} roughness={0.25} emissive={light} emissiveIntensity={0.35} transparent opacity={o} />
        </mesh>
      ))}
      <Glow pos={new THREE.Vector3(0, 0.05, 0)} scale={0.32 * glow} color={light} opacity={0.85 * o} />
    </group>
  );
};

export const Marble: React.FC<{pos: THREE.Vector3; color: string; o?: number; r?: number}> = ({pos, color, o = 1, r = 0.085}) => (
  o <= 0.003 ? null : <group position={pos}>
    <mesh><sphereGeometry args={[r, 40, 28]} /><meshStandardMaterial color={color} metalness={0.2} roughness={0.12} emissive={color} emissiveIntensity={0.25} transparent opacity={o} /></mesh>
    <Glow pos={new THREE.Vector3()} scale={r * 5} color={color} opacity={0.45 * o} />
  </group>
);

/** A nudge: a small white shock ring that expands once from t0. */
export const Nudge: React.FC<{pos: THREE.Vector3; t: number; t0: number; color?: string}> = ({pos, t, t0, color = '#FFFFFF'}) => {
  const k = (t - t0) / 0.9;
  if (k <= 0 || k >= 1) return null;
  return (
    <mesh position={pos} rotation={[-Math.PI / 2, 0, 0]} scale={0.3 + k * 2.4} renderOrder={6}>
      <ringGeometry args={[0.07, 0.085, 48]} />
      <meshBasicMaterial color={color} transparent opacity={(1 - k) * 0.9} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
    </mesh>
  );
};

// ---------------- Jupiter ----------------
let _jup: THREE.Texture | null = null;
const jupTex = () => {
  if (_jup) return _jup;
  const W = 1024, H = 512; const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!;
  const D = g.createImageData(W, H);
  let s = 77; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const bands = Array.from({length: 26}, () => [rnd(), rnd(), rnd()]);
  for (let j = 0; j < H; j++) {
    const lat = (j / H - 0.5) * 2;
    for (let i = 0; i < W; i++) {
      const lon = i / W * Math.PI * 2;
      const wob = 0.018 * Math.sin(lon * 3 + lat * 9) + 0.01 * Math.sin(lon * 11 + lat * 31);
      const L = lat + wob;
      const b = ((Math.floor((L + 1) * 13) % 26) + 26) % 26, f = bands[b];
      const zone = 0.5 + 0.5 * Math.cos(L * Math.PI * 7.0);
      let r = 196 + 40 * zone - 30 * f[0], gg = 168 + 36 * zone - 34 * f[1], bb = 128 + 30 * zone - 40 * f[2];
      const pole = Math.pow(Math.abs(lat), 3); r -= 60 * pole; gg -= 55 * pole; bb -= 40 * pole;
      // the Great Red Spot
      const dx = (lon - 4.2) / 0.32, dy = (lat - 0.36) / 0.085, e = dx * dx + dy * dy;
      if (e < 1) { const k = 1 - e; r = r * (1 - 0.6 * k) + 196 * 0.6 * k; gg = gg * (1 - 0.6 * k) + 98 * 0.6 * k; bb = bb * (1 - 0.6 * k) + 70 * 0.6 * k; }
      D.data.set([r, gg, bb, 255], (j * W + i) * 4);
    }
  }
  g.putImageData(D, 0, 0);
  _jup = new THREE.CanvasTexture(c); _jup.colorSpace = THREE.SRGBColorSpace; _jup.anisotropy = 4; return _jup;
};
export const Jupiter: React.FC<{pos: THREE.Vector3; r?: number; o?: number; spin?: number; rim: string}> = ({pos, r = 0.17, o = 1, spin = 0, rim}) => {
  const tx = jupTex();
  return (
    <group position={pos}>
      <mesh rotation={[0.05, spin, 0]}><sphereGeometry args={[r, 64, 48]} /><meshStandardMaterial map={tx} roughness={0.85} metalness={0} emissive={'#20160C'} emissiveIntensity={0.35} transparent={o < 1} opacity={o} /></mesh>
      <Glow pos={new THREE.Vector3()} scale={r * 3.4} color={rim} opacity={0.13 * o} />
    </group>
  );
};

// ---------------- camera ----------------
export type Key = {t: number; look: [number, number, number]; dist: number; az: number; el: number; fov?: number};
/** Camera through keyframes: each segment eases (smootherstep) from key i to key i+1 (holds when times repeat). */
export const camKeys = (keys: Key[], t: number): Cam => {
  let i = 0;
  while (i < keys.length - 1 && t > keys[i + 1].t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = b.t > a.t ? smoother((t - a.t) / (b.t - a.t)) : 1;
  const look = new THREE.Vector3(lerp(a.look[0], b.look[0], k), lerp(a.look[1], b.look[1], k), lerp(a.look[2], b.look[2], k));
  return orbitCam(look, lerp(a.dist, b.dist, k), lerp(a.az, b.az, k) * DEG, lerp(a.el, b.el, k) * DEG, lerp(a.fov ?? 40, b.fov ?? 40, k));
};
/** A tiny drift (degrees of azimuth) that never stops abruptly and is fully settled `settle` s before the end. */
export const drift = (t: number, dur: number, rate = 0.35, settle = 2.2) => {
  let s = 0; const dt = 0.05;
  for (let x = 0; x < t; x += dt) s += dt * (1 - smooth((x - (dur - settle - 2.5)) / 2.5));
  return rate * s;
};

// ---------------- HUD ----------------
/** Labels pinned to 3D points (serif, letter-spaced), never inside the caption band. */
export type LTag = {at: THREE.Vector3; text: string; sub?: string; color: string; o: number; side?: 'r' | 'l' | 'u'};
export const Labels: React.FC<{tags: LTag[]; cam: Cam; width: number; height: number; ink: string; size?: number}> = ({tags, cam, width, height, ink, size = 30}) => (
  <>
    {tags.map((l, i) => {
      const p = project(l.at, cam, width, height);
      if (!p.vis || l.o <= 0.01 || p.y > height * 0.76 || p.y < height * 0.04) return null;
      const side = l.side ?? (p.x > width * 0.62 ? 'l' : 'r');
      const tf = side === 'u' ? 'translate(-50%, calc(-100% - 14px))' : side === 'l' ? 'translate(calc(-100% - 16px),-50%)' : 'translate(16px,-50%)';
      return (
        <div key={i} style={{position: 'absolute', left: p.x, top: p.y, opacity: l.o, transform: tf, textAlign: side === 'l' ? 'right' : side === 'u' ? 'center' : 'left', pointerEvents: 'none'}}>
          <div style={{fontFamily: SERIF, fontSize: size, fontWeight: 700, letterSpacing: size * 0.06, color: l.color, whiteSpace: 'nowrap',
                       textShadow: `0 0 18px rgba(0,0,0,0.95), 0 0 6px rgba(0,0,0,0.9), 0 0 22px ${l.color}55`}}>{l.text}</div>
          {l.sub && <div style={{fontFamily: MONOF, fontSize: size * 0.56, letterSpacing: size * 0.1, color: ink, opacity: 0.8, whiteSpace: 'nowrap', marginTop: 2,
                       textShadow: '0 0 12px rgba(0,0,0,0.95)'}}>{l.sub}</div>}
        </div>
      );
    })}
  </>
);

/** Small honest note, top-right corner. */
export const Note: React.FC<{lines: string[]; o: number; P: Pal; u: number}> = ({lines, o, P, u}) => (
  <div style={{position: 'absolute', right: 46 * u, top: 38 * u, opacity: o, textAlign: 'right', fontFamily: MONOF, color: P.DIM,
               fontSize: 18 * u, letterSpacing: 2.6 * u, lineHeight: 1.55, textShadow: '0 0 10px rgba(0,0,0,0.9)'}}>
    {lines.map((l, i) => <div key={i}>{l}</div>)}
  </div>
);

/** A HUD card (top-left): a big line and a small sub-line. */
export const Card: React.FC<{big: string; sub?: string; color: string; o: number; P: Pal; u: number; x?: number; y?: number}> = ({big, sub, color, o, P, u, x = 64, y = 58}) => (
  o <= 0.01 ? null : <div style={{position: 'absolute', left: x * u, top: y * u, opacity: o, transform: `translateY(${(1 - o) * 10 * u}px)`,
    padding: `${16 * u}px ${24 * u}px`, borderLeft: `${3 * u}px solid ${color}`, background: 'linear-gradient(90deg, rgba(8,14,28,0.78), rgba(8,14,28,0))'}}>
    <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 44 * u, letterSpacing: 1.5 * u, color: P.INK, textShadow: `0 0 20px ${color}66`}}>{big}</div>
    {sub && <div style={{fontFamily: MONOF, fontSize: 18 * u, letterSpacing: 3 * u, color: P.DIM, marginTop: 6 * u}}>{sub}</div>}
  </div>
);

// ---------------- backdrop ----------------
export const useBg = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('lp_bg'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('lp_bg.png'), (t) => { t.colorSpace = THREE.SRGBColorSpace; setTex(t); }, undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
export const SceneBg: React.FC<{tex: THREE.Texture}> = ({tex}) => { const {scene} = useThree(); scene.background = tex; return null; };

/** 0..1: how visible the Sun is from the camera (the crater rim can hide it): marches the camera→Sun segment over the
 *  landscape. Use it for the depth-test-free bloom. */
export const sunVis = (land: Land, cam: Cam, sPos: THREE.Vector3) => {
  let m = 9;
  for (let i = 1; i < 48; i++) {
    const q = cam.pos.clone().lerp(sPos, i / 48);
    const x = q.x / S, y = -q.z / S;
    if (Math.hypot(x, y) > 2.25) continue;
    m = Math.min(m, q.y - land.h(x, y));
  }
  return smooth((m + 0.02) / 0.18);
};

/** The Sun's light as the bodies on the rim see it: from the Sun's position, at their height (not from below). */
export const RimLight: React.FC<{x: number; y?: number; i?: number}> = ({x, y = -0.5, i = 1}) =>
  <pointLight position={[x, y, 0]} intensity={9 * i} distance={0} decay={0.6} color={'#FFE9C4'} />;
