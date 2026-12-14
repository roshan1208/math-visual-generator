/** antipodes: shared 3D kit for the five shots (globe, turn, circles, seam, finale).
 *
 * World: Earth of radius R at the origin, north pole +y. geo(lat, lon) = (cos la cos lo, sin la, -cos la sin lo)·r, which
 * is field.py's math vector (cos la cos lo, cos la sin lo, sin la) relabelled, so dot products (and every number on a tag)
 * match field.py / verify.py exactly. The weather lives in data/antipodes_field.json and is evaluated identically in GLSL
 * (the skin, the isobars) and in TS (tags, root finding).
 * drift > 0 = "the weather moves": the weather bumps slide east by `drift` degrees and six extra travelling systems fade in
 * (w = min(1, drift/20)). drift = 0 is the static field every number in the video comes from.
 */
import React, {useMemo} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Cam, project} from '../lib';
import FIELD from './data/antipodes_field.json';

export const R = 1.6;
export const TIP = 1.3; // skewer ends stick out to TIP·R
export const tip = (u: THREE.Vector3) => u.clone().normalize().multiplyScalar(R * TIP);
export const D2R = Math.PI / 180;
export const NUM = "'Segoe UI Semibold', 'Segoe UI', sans-serif";
export const WORD = "Georgia, 'Times New Roman', serif";
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const sstep = (a: number, b: number, x: number) => { const k = clamp01((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const ez = (t: number, a: number, b: number) => { const k = clamp01((t - a) / (b - a)); return k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; };
export const fade = (t: number, a: number, b: number, f = 0.4) => clamp01(Math.min((t - a) / f, (b - t) / f));
export const bumpAt = (t: number, t0: number, life = 0.9) => (t < t0 ? 0 : Math.exp(-((t - t0) / (life * 0.35))) * clamp01((t - t0) / 0.06));

// ---------- geography ----------
export const geo = (lat: number, lon: number, r = 1) => {
  const la = lat * D2R, lo = lon * D2R;
  return new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo)).multiplyScalar(r);
};
export const latlon = (v: THREE.Vector3): [number, number] => {
  const n = v.clone().normalize();
  return [Math.asin(Math.max(-1, Math.min(1, n.y))) / D2R, Math.atan2(-n.z, n.x) / D2R];
};
export const CITY = {madrid: [40.4168, -3.7038], kansas: [39.8283, -98.5795], beijing: [39.9, 116.41], weber: [-40.4, 176.3167]} as const;

// ---------- the weather ----------
type Bump = [number, number, number, number];
const TB = FIELD.T_bumps as Bump[], PB = FIELD.P_bumps as Bump[];
const TW = new Set(FIELD.T_weather_idx as number[]);
const T_OFF = FIELD.T_offset as number;
// base(lat) = B0 - B2 s^2 - B1 s, parsed from the JSON's T_base text ("27 - 47 s^2 - 6 s, s = sin lat")
const _bm = /([\d.]+)\s*-\s*([\d.]+)\s*s\^2\s*([-+])\s*([\d.]+)\s*s\b/.exec(FIELD.T_base as string);
if (!_bm) throw new Error('antipodes: cannot parse T_base ' + FIELD.T_base);
export const TBASE = new THREE.Vector3(+_bm[1], -+_bm[2], (_bm[3] === '-' ? -1 : 1) * +_bm[4]); // (const, s^2 coef, s coef)
// six extra travelling systems, only while the weather moves (never at drift 0)
const XB: Bump[] = [[15, -60, 3.5, 10], [-20, 100, -3.5, 10], [35, 20, -3, 12], [-35, -140, 3, 12], [0, 170, 2.5, 14], [50, 140, 2.5, 10]];
export const NT = TB.length + XB.length, NP = PB.length;

export type Bumps = {c: THREE.Vector3[]; a: number[]; k: number[]};
const bumpCache = new Map<number, Bumps>();
export const tBumps = (drift: number): Bumps => {
  const key = Math.round(drift * 1000) / 1000;
  const hit = bumpCache.get(key); if (hit) return hit;
  const w = Math.min(1, Math.max(0, drift) / 20);
  const c: THREE.Vector3[] = [], a: number[] = [], k: number[] = [];
  TB.forEach(([la, lo, am, ka], i) => { c.push(geo(la, lo + (TW.has(i) ? drift : 0))); a.push(am); k.push(ka); });
  XB.forEach(([la, lo, am, ka]) => { c.push(geo(la, lo + drift)); a.push(am * w); k.push(ka); });
  const out = {c, a, k}; if (bumpCache.size > 4000) bumpCache.clear(); bumpCache.set(key, out); return out;
};
const PBC = PB.map(([la, lo]) => geo(la, lo));

/** Air temperature, °C, at unit world direction n. */
export const fT = (n: THREE.Vector3, drift = 0) => {
  const b = tBumps(drift); const s = n.y;
  let v = TBASE.x + TBASE.y * s * s + TBASE.z * s + T_OFF;
  for (let i = 0; i < b.c.length; i++) if (b.a[i] !== 0) v += b.a[i] * Math.exp(b.k[i] * (n.dot(b.c[i]) - 1));
  return v;
};
/** Sea-level pressure, hPa. */
export const fP = (n: THREE.Vector3) => {
  const la = Math.abs(Math.asin(Math.max(-1, Math.min(1, n.y))) / D2R);
  let v = 1012 + 6 * Math.exp(-(((la - 30) / 12) ** 2)) - 9 * Math.exp(-(((la - 62) / 10) ** 2));
  PB.forEach(([, , am, ka], i) => { v += am * Math.exp(ka * (n.dot(PBC[i]) - 1)); });
  return v;
};
const NEG = new THREE.Vector3();
export const gT = (n: THREE.Vector3, drift = 0) => fT(n, drift) - fT(NEG.copy(n).negate(), drift);
export const gP = (n: THREE.Vector3) => fP(n) - fP(NEG.copy(n).negate());

/** Matching points on the great circle {cos s·a + sin s·b}: every root of gT for s in [0, π), refined. */
export const circleRoots = (a: THREE.Vector3, b: THREE.Vector3, drift = 0, steps = 240) => {
  const at = (s: number) => a.clone().multiplyScalar(Math.cos(s)).addScaledVector(b, Math.sin(s));
  const out: THREE.Vector3[] = [];
  let s0 = 0, g0 = gT(at(0), drift);
  for (let i = 1; i <= steps; i++) {
    const s1 = (Math.PI * i) / steps, g1 = gT(at(s1), drift);
    if (g0 === 0) out.push(at(s0));
    else if ((g0 < 0) !== (g1 < 0) && i < steps + 1) {
      let lo = s0, hi = s1, glo = g0;
      for (let k = 0; k < 30; k++) { const m = (lo + hi) / 2, gm = gT(at(m), drift); if ((gm < 0) === (glo < 0)) { lo = m; glo = gm; } else hi = m; }
      out.push(at((lo + hi) / 2));
    }
    s0 = s1; g0 = g1;
  }
  return out;
};
export const EQ_A = new THREE.Vector3(1, 0, 0), EQ_B = new THREE.Vector3(0, 0, -1); // geo(0,0), geo(0,90)

export const LON0 = FIELD.equator.lon0 as number;
export const CROSS = FIELD.equator.cross_turn as number;
export const DP = FIELD.double_point as {lat: number; lon: number; T: number; P: number};
export const SEAM = (FIELD.seam_loops as number[][][])[0];
export const WALK = FIELD.walk as {path: number[][]; near_T: number[]; far_T: number[]; near_P: number[]; far_P: number[]; cross_index: number};

/** Newton continuation of the double point (gT = gP = 0) as the weather drifts 0 -> 20°: [drift] -> unit vector. */
let _track: THREE.Vector3[] | null = null;
export const DTRACK_STEP = 0.05;
export const doubleTrack = () => {
  if (_track) return _track;
  const out: THREE.Vector3[] = []; let la = DP.lat, lo = DP.lon;
  const F = (a: number, b: number, d: number) => { const n = geo(a, b); return [gT(n, d), gP(n)]; };
  for (let d = 0; d <= 20 + 1e-9; d += DTRACK_STEP) {
    for (let it = 0; it < 12; it++) {
      const h = 1e-4, f = F(la, lo, d), fa = F(la + h, lo, d), fb = F(la, lo + h, d);
      const j11 = (fa[0] - f[0]) / h, j21 = (fa[1] - f[1]) / h, j12 = (fb[0] - f[0]) / h, j22 = (fb[1] - f[1]) / h;
      const det = j11 * j22 - j12 * j21; if (Math.abs(det) < 1e-12) break;
      const da = (f[0] * j22 - f[1] * j12) / det, db = (j11 * f[1] - j21 * f[0]) / det;
      la -= Math.max(-2, Math.min(2, da)); lo -= Math.max(-2, Math.min(2, db));
      if (Math.abs(da) + Math.abs(db) < 1e-10) break;
    }
    out.push(geo(la, lo));
  }
  _track = out; return out;
};
export const doubleAt = (drift: number) => {
  const tr = doubleTrack(); const x = Math.max(0, Math.min(20, drift)) / DTRACK_STEP;
  const i = Math.min(tr.length - 2, Math.floor(x)), k = x - i;
  return tr[i].clone().lerp(tr[i + 1], k).normalize();
};

// ---------- formatting ----------
export const fmtT = (v: number, d = 1) => `${v.toFixed(d)}°`;
export const fmtP = (v: number, d = 1) => `${v.toFixed(d)} hPa`;

// ---------- colour ----------
export const RAMP: [number, string][] = [[-40, '#2B2F7A'], [-15, '#5B6FE0'], [0, '#9FB6F0'], [12, '#E8D9C8'], [22, '#FFB27A'], [30, '#FF6A4D']];
export const OCEAN = '#1D1230', LANDC = '#4A3758';

// ---------- textures ----------
const useTexFile = (file: string, srgb: boolean) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [handle] = React.useState(() => delayRender(`texture ${file}`));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      if (!srgb) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; }
      setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(handle); }, [tex, handle]);
  return tex;
};
export const useLand = () => useTexFile('gt_land.png', false);
export const useBg = () => useTexFile('ap_bg.png', true);
export const SceneBg: React.FC<{tex: THREE.Texture}> = ({tex}) => { const {scene} = useThree(); scene.background = tex; return null; };

const C = (h: string) => new THREE.Color(h);

// ---------- the Earth ----------
const VERT = `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`;
const earthMat = (land: THREE.Texture, pal: Record<string, string>) => new THREE.ShaderMaterial({
  uniforms: {
    uLand: {value: land}, uL: {value: new THREE.Vector3(0.4, 0.5, 0.75).normalize()}, uNight: {value: 0}, uSkin: {value: 1},
    uIso: {value: 0}, uGlass: {value: 0}, uA: {value: 1}, uPulse: {value: 0}, uCap: {value: new THREE.Vector4(0, 1, 0, 0)},
    uTC: {value: Array.from({length: NT}, () => new THREE.Vector3())}, uTA: {value: new Array(NT).fill(0)}, uTK: {value: new Array(NT).fill(1)},
    uPC: {value: PBC.map((v) => v.clone())}, uPA: {value: PB.map((b) => b[2])}, uPK: {value: PB.map((b) => b[3])}, uTOff: {value: T_OFF},
    uRC: {value: RAMP.map((r) => C(r[1]))}, uBase: {value: TBASE.clone()}, uRT: {value: RAMP.map((r) => r[0])},
    uOcean: {value: C(OCEAN)}, uLandC: {value: C(LANDC)}, uInk: {value: C(pal.INK ?? '#F2E8F5')}, uRim: {value: C(pal.ICE ?? '#B49BFF')},
    uLime: {value: C(pal.LIME ?? '#8CE7C4')},
  },
  vertexShader: VERT,
  fragmentShader: `
  #define NT ${NT}
  #define NP ${NP}
  uniform sampler2D uLand; uniform vec3 uL; uniform float uNight, uSkin, uIso, uGlass, uA, uPulse, uTOff; uniform vec4 uCap;
  uniform vec3 uTC[NT]; uniform float uTA[NT]; uniform float uTK[NT];
  uniform vec3 uPC[NP]; uniform float uPA[NP]; uniform float uPK[NP];
  uniform vec3 uRC[6]; uniform float uRT[6]; uniform vec3 uBase;
  uniform vec3 uOcean, uLandC, uInk, uRim, uLime;
  varying vec3 vW;
  float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float noise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
    return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y), f.z); }
  vec3 ramp(float t){
    vec3 c = uRC[0];
    for (int i = 0; i < 5; i++){ float k = clamp((t - uRT[i])/(uRT[i+1]-uRT[i]), 0.0, 1.0); if (t > uRT[i]) c = mix(uRC[i], uRC[i+1], k); }
    return c;
  }
  void main(){
    vec3 n = normalize(vW);
    float lat = asin(clamp(n.y,-1.0,1.0)); float lon = atan(-n.z, n.x);
    vec2 uv = vec2(fract(lon/6.2831853 + 0.5), 0.5 + lat/3.14159265);
    float land = texture2D(uLand, uv).r; float k = smoothstep(0.3, 0.7, land);
    float s = n.y; float T = uBase.x + uBase.y*s*s + uBase.z*s + uTOff;
    for (int i = 0; i < NT; i++) T += uTA[i]*exp(uTK[i]*(dot(n,uTC[i]) - 1.0));
    float la = abs(degrees(lat));
    float P = 1012.0 + 6.0*exp(-pow((la-30.0)/12.0,2.0)) - 9.0*exp(-pow((la-62.0)/10.0,2.0));
    for (int i = 0; i < NP; i++) P += uPA[i]*exp(uPK[i]*(dot(n,uPC[i]) - 1.0));
    vec3 V = normalize(cameraPosition - vW);
    float ndl = dot(n, uL);
    float wrapL = clamp((ndl + 0.35)/1.35, 0.0, 1.0);
    float day = mix(0.30 + 0.85*wrapL*wrapL, smoothstep(-0.08, 0.25, ndl), uNight);
    float tex = 0.88 + 0.24*noise(vW*16.0);
    vec3 base = mix(uOcean, uLandC*tex, k);
    vec3 c = base*(mix(0.30, 0.06, uNight) + mix(0.95, 1.25, uNight)*max(ndl,0.0));
    vec3 tc = ramp(T)*(1.0 + 0.10*k);
    c = mix(c, tc*(0.16 + 0.92*day), uSkin*0.88);
    float coast = smoothstep(0.62, 1.0, 1.0 - abs(land-0.5)*2.0);
    c += uInk*coast*(0.10 + 0.06*uSkin)*(0.35 + 0.65*day);
    float f = P/4.0; float d = abs(fract(f - 0.5) - 0.5)/max(fwidth(f), 1e-4);
    c = mix(c, uLime*(0.5 + 0.5*day), (1.0 - smoothstep(0.0, 1.3, d))*uIso*0.85);
    vec3 H = normalize(uL + V);
    c += vec3(1.0,0.9,0.95)*pow(max(dot(n,H),0.0), 60.0)*(1.0-k)*0.22*(1.0 - 0.5*uSkin);
    float fr = pow(1.0 - max(dot(n,V),0.0), 3.0);
    c += uRim*fr*0.14;
    c += tc*uPulse*0.35;
    if (uCap.w > 0.0){
      float side = dot(n, uCap.xyz);
      c = mix(c, c*0.22, uCap.w*0.85*smoothstep(0.02,-0.02,side));
      c += uInk*uCap.w*0.10*smoothstep(-0.02,0.02,side);
      c += uInk*uCap.w*1.1*exp(-pow(side/0.014, 2.0));
    }
    float a = mix(1.0, clamp(0.16 + 0.30*k + 0.85*fr, 0.0, 1.0), uGlass);
    gl_FragColor = vec4(c, a*uA);
    #include <colorspace_fragment>
  }`,
  transparent: true,
});
const rimMat = (color: string) => new THREE.ShaderMaterial({
  uniforms: {uC: {value: C(color)}, uA: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform float uA; varying vec3 vN; varying vec3 vV;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 3.2); gl_FragColor = vec4(uC*f*0.32*uA, 1.0);
    #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
});

export type EarthState = {skin?: number; iso?: number; glass?: number; night?: number; sun?: THREE.Vector3; pulse?: number; drift?: number; alpha?: number; cap?: THREE.Vector4};
export const Earth: React.FC<{land: THREE.Texture; pal: Record<string, string>} & EarthState> =
  ({land, pal, skin = 1, iso = 0, glass = 0, night = 0, sun, pulse = 0, drift = 0, alpha = 1, cap}) => {
  const m = useMemo(() => earthMat(land, pal), [land, pal]);
  const rim = useMemo(() => rimMat(pal.ICE ?? '#B49BFF'), [pal]);
  const u = m.uniforms;
  u.uSkin.value = skin; u.uIso.value = iso; u.uGlass.value = glass; u.uNight.value = night; u.uPulse.value = pulse; u.uA.value = alpha;
  if (sun) (u.uL.value as THREE.Vector3).copy(sun).normalize(); else (u.uL.value as THREE.Vector3).set(0.4, 0.5, 0.75).normalize();
  (u.uCap.value as THREE.Vector4).copy(cap ?? new THREE.Vector4(0, 1, 0, 0));
  const b = tBumps(drift);
  for (let i = 0; i < NT; i++) { (u.uTC.value as THREE.Vector3[])[i].copy(b.c[i]); (u.uTA.value as number[])[i] = b.a[i]; (u.uTK.value as number[])[i] = b.k[i]; }
  m.depthWrite = glass < 0.5;
  rim.uniforms.uA.value = alpha;
  return (
    <group>
      <mesh renderOrder={glass > 0.01 ? 10 : 0}><sphereGeometry args={[R, 192, 128]} /><primitive object={m} attach="material" /></mesh>
      {glass > 0.01 && <mesh renderOrder={1}><sphereGeometry args={[R * 0.985, 96, 64]} />
        <meshBasicMaterial color={'#0C0612'} transparent opacity={0.5 * glass * alpha} depthWrite={false} side={THREE.BackSide} /></mesh>}
      <mesh scale={1.035}><sphereGeometry args={[R, 96, 64]} /><primitive object={rim} attach="material" /></mesh>
    </group>
  );
};

// ---------- glow / rings ----------
let _gt: THREE.Texture | null = null, _rt: THREE.Texture | null = null;
const glowTex = () => {
  if (_gt) return _gt;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,0.6)');
  gr.addColorStop(0.45, 'rgba(255,255,255,0.13)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); _gt = new THREE.CanvasTexture(c); return _gt;
};
const ringTex = () => {
  if (_rt) return _rt;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 80, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.72, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); _rt = new THREE.CanvasTexture(c); return _rt;
};
export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number; depth?: boolean}> = ({pos, scale, color, opacity = 1, depth = true}) =>
  opacity <= 0.002 || scale <= 0 ? null : (
  <sprite position={pos} scale={[scale, scale, 1]} renderOrder={40}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={opacity} depthWrite={false} depthTest={depth} blending={THREE.AdditiveBlending} />
  </sprite>
);
/** A shockwave ring flat on the surface at unit direction n, expanding with k in [0,1]. */
export const SurfRing: React.FC<{n: THREE.Vector3; k: number; color: string; size?: number; o?: number}> = ({n, k, color, size = 0.9, o = 1}) => {
  if (k <= 0 || k >= 1 || o <= 0) return null;
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), n.clone().normalize());
  const s = 0.05 + size * k;
  return (
    <mesh position={n.clone().normalize().multiplyScalar(R * 1.004)} quaternion={q} scale={[s, s, 1]} renderOrder={30}>
      <planeGeometry args={[1, 1]} />
      <meshBasicMaterial map={ringTex()} color={color} transparent opacity={o * (1 - k) ** 1.4} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
    </mesh>
  );
};
/** A ring sprite facing the camera (hit shockwave). */
export const RingBurst: React.FC<{pos: THREE.Vector3; k: number; color: string; size?: number}> = ({pos, k, color, size = 1.2}) =>
  k <= 0 || k >= 1 ? null : (
  <sprite position={pos} scale={[0.1 + size * k, 0.1 + size * k, 1]} renderOrder={41}>
    <spriteMaterial map={ringTex()} color={color} transparent opacity={(1 - k) ** 1.5} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} />
  </sprite>
);

// ---------- skewer, pins, lines ----------
const Y = new THREE.Vector3(0, 1, 0);
/** The rod through the centre along unit u: from +u·L (the near end) to -u·L; `draw` grows it from the near end. */
export const Skewer: React.FC<{u: THREE.Vector3; pal: Record<string, string>; draw?: number; o?: number; L?: number; ends?: boolean; nearC?: string; farC?: string; endGlow?: number}> =
  ({u, pal, draw = 1, o = 1, L = R * TIP, ends = true, nearC, farC, endGlow = 1}) => {
  if (draw <= 0.001 || o <= 0.001) return null;
  const a = u.clone().normalize().multiplyScalar(L), b = a.clone().lerp(a.clone().negate(), draw);
  const mid = a.clone().lerp(b, 0.5), len = a.distanceTo(b);
  const q = new THREE.Quaternion().setFromUnitVectors(Y, b.clone().sub(a).normalize());
  const ink = pal.INK ?? '#F2E8F5';
  const nc = nearC ?? pal.ROSE ?? '#FF8E6B', fc = farC ?? pal.ICE ?? '#B49BFF';
  return (
    <group>
      <mesh position={mid} quaternion={q} renderOrder={2}>
        <cylinderGeometry args={[0.014, 0.014, len, 20, 1]} />
        <meshStandardMaterial color={'#D9D2E2'} emissive={ink} emissiveIntensity={0.28} metalness={0.7} roughness={0.28} transparent opacity={o} />
      </mesh>
      <mesh position={mid} quaternion={q} renderOrder={3}>
        <cylinderGeometry args={[0.034, 0.034, len, 16, 1, true]} />
        <meshBasicMaterial color={ink} transparent opacity={0.10 * o} depthWrite={false} blending={THREE.AdditiveBlending} />
      </mesh>
      {ends && <>
        <mesh position={a}><sphereGeometry args={[0.042, 20, 14]} /><meshBasicMaterial color={nc} transparent opacity={o} /></mesh>
        <Glow pos={a} scale={0.42 * endGlow} color={nc} opacity={0.85 * o} />
        {draw > 0.995 && <>
          <mesh position={b}><sphereGeometry args={[0.042, 20, 14]} /><meshBasicMaterial color={fc} transparent opacity={o} /></mesh>
          <Glow pos={b} scale={0.42 * endGlow} color={fc} opacity={0.85 * o} />
        </>}
      </>}
    </group>
  );
};
/** A glowing pin on the surface at unit direction n. */
export const Pin: React.FC<{n: THREE.Vector3; color: string; o?: number; size?: number; ghost?: boolean}> = ({n, color, o = 1, size = 1, ghost = false}) => {
  if (o <= 0.002) return null;
  const p = n.clone().normalize().multiplyScalar(R * 1.006);
  return (
    <group>
      <mesh position={p}><sphereGeometry args={[0.03 * size, 16, 12]} /><meshBasicMaterial color={color} transparent opacity={(ghost ? 0.55 : 1) * o} /></mesh>
      <Glow pos={p} scale={0.3 * size} color={color} opacity={(ghost ? 0.4 : 0.9) * o} />
    </group>
  );
};

/** A thick glowing line on (or just above) the globe through world points; draw = fraction shown. */
export const Tube: React.FC<{pts: THREE.Vector3[]; color: string; o?: number; draw?: number; r?: number; closed?: boolean; core?: boolean}> =
  ({pts, color, o = 1, draw = 1, r = 0.0075, closed = false, core = true}) => {
  const geo = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(pts, closed, 'centripetal');
    return new THREE.TubeGeometry(curve, Math.max(8, pts.length * 2), r, 6, closed);
  }, [pts, r, closed]);
  const geo2 = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(pts, closed, 'centripetal');
    return new THREE.TubeGeometry(curve, Math.max(8, pts.length * 2), r * 3.2, 6, closed);
  }, [pts, r, closed]);
  React.useEffect(() => () => { geo.dispose(); geo2.dispose(); }, [geo, geo2]);
  if (o <= 0.002 || draw <= 0.001) return null;
  const n = geo.index!.count, n2 = geo2.index!.count;
  geo.setDrawRange(0, Math.floor((n * Math.min(1, draw)) / 6) * 6);
  geo2.setDrawRange(0, Math.floor((n2 * Math.min(1, draw)) / 6) * 6);
  return (
    <group>
      <mesh geometry={geo2} renderOrder={20}><meshBasicMaterial color={color} transparent opacity={0.22 * o} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
      {core && <mesh geometry={geo} renderOrder={21}><meshBasicMaterial color={color} transparent opacity={o} depthWrite={false} /></mesh>}
    </group>
  );
};
export const greatCircle = (normal: THREE.Vector3, r = R * 1.006, n = 240) => {
  const nn = normal.clone().normalize();
  const a = new THREE.Vector3(0.31, 0.17, 0.93).cross(nn).normalize(), b = nn.clone().cross(a).normalize();
  return {a, b, pts: Array.from({length: n}, (_, i) => { const s = (2 * Math.PI * i) / n; return a.clone().multiplyScalar(Math.cos(s)).addScaledVector(b, Math.sin(s)).multiplyScalar(r); })};
};
export const geoPts = (ll: number[][], r = R * 1.008) => ll.map(([la, lo]) => geo(la, lo, r));

// ---------- camera ----------
export type Pose = {look: THREE.Vector3; dist: number; az: number; el: number; fov?: number};
export const poseCam = (p: Pose): Cam => {
  const az = p.az * D2R, el = p.el * D2R;
  const pos = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(p.dist).add(p.look);
  return {pos, look: p.look.clone(), fov: p.fov ?? 32};
};
const wrap = (d: number) => ((d % 360) + 540) % 360 - 180;
export const blendPose = (a: Pose, b: Pose, k: number): Pose => {
  const fa = a.fov ?? 32, fb = b.fov ?? 32, fov = lerp(fa, fb, k), tn = (f: number) => Math.tan((f * Math.PI) / 360);
  const h = Math.exp(lerp(Math.log(a.dist * tn(fa)), Math.log(b.dist * tn(fb)), k));
  return {look: a.look.clone().lerp(b.look, k), dist: h / tn(fov), az: a.az + wrap(b.az - a.az) * k, el: lerp(a.el, b.el, k), fov};
};
/** keys: [t_start, t_end, pose] = glide into pose during [t_start, t_end] (eased), hold otherwise. */
export const poseAt = (t: number, keys: [number, number, Pose][]) => {
  let p = keys[0][2];
  for (const [a, b, q] of keys) {
    if (t <= a) break;
    p = blendPose(p, q, ez(t, a, b <= a ? a + 1e-6 : b));
  }
  return p;
};
export const breathe = (p: Pose, t: number, amt = 1): Pose => ({
  ...p, az: p.az + amt * (0.8 * Math.sin(0.23 * t) + 0.3 * Math.sin(0.71 * t + 1)), el: p.el + amt * 0.45 * Math.sin(0.19 * t + 2),
  dist: p.dist * (1 + amt * 0.007 * Math.sin(0.17 * t)),
});
/** A pose looking square-on at the skewer along unit u: the near end (+u) sits at screen-left, both ends at the limbs;
 * el tilts the view up out of the skewer's plane, yaw turns it toward the near end (0 = exactly side-on). */
export const sideView = (u: THREE.Vector3, el = 16, dist = 8.3, fov = 32, yaw = 0, look = new THREE.Vector3(0, -0.22, 0)): Pose => {
  const uu = u.clone().normalize();
  let v0 = uu.clone().cross(Y).negate();
  if (v0.lengthSq() < 1e-6) v0 = new THREE.Vector3(0, 0, 1);
  v0.normalize();
  const up = Y.clone().addScaledVector(uu, -Y.dot(uu)); if (up.lengthSq() < 1e-6) up.set(1, 0, 0); up.normalize();
  const v = v0.multiplyScalar(Math.cos(el * D2R)).addScaledVector(up, Math.sin(el * D2R)).normalize();
  const vv = v.clone().multiplyScalar(Math.cos(yaw * D2R)).addScaledVector(uu, Math.sin(yaw * D2R)).normalize();
  return {look, dist, az: Math.atan2(vv.z, vv.x) / D2R, el: Math.asin(Math.max(-1, Math.min(1, vv.y))) / D2R, fov};
};
/** A pose looking at the globe from straight above unit direction n (tilted by el toward the north). */
export const overView = (n: THREE.Vector3, dist = 7.4, fov = 32, dEl = 0, dAz = 0, look = new THREE.Vector3(0, -0.12, 0)): Pose => {
  const [la, lo] = latlon(n);
  const v = geo(la, lo);
  return {look, dist, az: Math.atan2(v.z, v.x) / D2R + dAz, el: Math.asin(v.y) / D2R + dEl, fov};
};

// ---------- the payoff frame (the cold open's first frame = the finale's last frame) ----------
export const D_U = geo(DP.lat, DP.lon);
export const PAYOFF_POSE: Pose = sideView(D_U, 14, 8.3, 32, 7);
export const PAYOFF_EARTH: EarthState = {skin: 1, iso: 0.32, glass: 0, night: 0, pulse: 0, drift: 0};

// ---------- 2D overlay: tags ----------
export type Card = {at: THREE.Vector3; side?: 'left' | 'right'; color: string; label?: string; lines: {text: string; color?: string; size?: number}[];
  o: number; glow?: number; dy?: number; dx?: number};
/** Readout cards pinned to 3D points, with a short leader. side: which side of the point the card sits on. */
export const Cards: React.FC<{cards: Card[]; cam: Cam; width: number; height: number; ink: string; bg?: string; occlude?: boolean}> =
  ({cards, cam, width, height, ink, occlude = true}) => {
  const s = width / 1920;
  return (
    <>
      {cards.map((c, i) => {
        if (c.o <= 0.01) return null;
        const p = project(c.at, cam, width, height);
        if (!p.vis) return null;
        let o = c.o;
        if (occlude) {
          const d = c.at.clone().sub(cam.pos); const len = d.length(); d.normalize();
          const oc = cam.pos.clone(); const b = oc.dot(d); const disc = b * b - (oc.lengthSq() - R * R);
          if (disc > 0) { const th = -b - Math.sqrt(disc); if (th > 1e-3 && th < len - 1e-3) o *= 0; }
        }
        if (o <= 0.01) return null;
        const side = c.side ?? (p.x > width / 2 ? 'right' : 'left');
        const lead = 34 * s;
        const x = p.x + (side === 'right' ? lead : -lead) + (c.dx ?? 0) * s;
        const y = Math.max(height * 0.13, Math.min(height * 0.72, p.y + (c.dy ?? 0) * s)); // never in the caption band
        const gl = c.glow ?? 0;
        return (
          <div key={i} style={{position: 'absolute', left: 0, top: 0, width, height, pointerEvents: 'none', opacity: o}}>
            <svg width={width} height={height} style={{position: 'absolute', left: 0, top: 0}}>
              <line x1={p.x} y1={p.y} x2={x} y2={y} stroke={c.color} strokeWidth={2.2 * s} strokeOpacity={0.85} />
            </svg>
            <div style={{position: 'absolute', left: x, top: y, transform: side === 'right' ? 'translate(0,-50%)' : 'translate(-100%,-50%)',
              padding: `${10 * s}px ${18 * s}px ${12 * s}px`, borderRadius: 12 * s, background: 'rgba(22,12,28,0.78)',
              border: `${2 * s}px solid ${c.color}`, boxShadow: `0 0 ${(16 + 40 * gl) * s}px ${c.color}${gl > 0.05 ? 'cc' : '55'}, 0 ${6 * s}px ${22 * s}px rgba(0,0,0,0.55)`,
              textAlign: side === 'right' ? 'left' : 'right', whiteSpace: 'nowrap'}}>
              {c.label && <div style={{fontFamily: WORD, fontStyle: 'italic', fontSize: 25 * s, color: ink, opacity: 0.8, marginBottom: 2 * s}}>{c.label}</div>}
              {c.lines.map((l, j) => (
                <div key={j} style={{fontFamily: NUM, fontWeight: 600, fontSize: (l.size ?? 50) * s, lineHeight: 1.12, color: l.color ?? ink,
                  fontVariantNumeric: 'tabular-nums', textShadow: gl > 0.05 ? `0 0 ${18 * gl * s}px ${c.color}` : 'none'}}>{l.text}</div>
              ))}
            </div>
          </div>
        );
      })}
    </>
  );
};
/** Small label chip pinned to a point (no card), e.g. city names. */
export const Chip: React.FC<{at: THREE.Vector3; cam: Cam; width: number; height: number; text: string; color: string; o: number; dx?: number; dy?: number; size?: number; italic?: boolean}> =
  ({at, cam, width, height, text, color, o, dx = 18, dy = -26, size = 30, italic = false}) => {
  if (o <= 0.01) return null;
  const p = project(at, cam, width, height); if (!p.vis) return null;
  const s = width / 1920;
  return (
    <div style={{position: 'absolute', left: p.x + dx * s, top: p.y + dy * s, transform: dx < 0 ? 'translate(-100%,-50%)' : 'translate(0,-50%)', opacity: o,
      fontFamily: italic ? WORD : NUM, fontStyle: italic ? 'italic' : 'normal', fontWeight: italic ? 400 : 600, fontSize: size * s, letterSpacing: italic ? 0 : 1.5 * s,
      color, whiteSpace: 'nowrap', textShadow: '0 0 12px rgba(0,0,0,0.95), 0 0 3px rgba(0,0,0,0.9)'}}>{text}</div>
  );
};
export const Note: React.FC<{width: number; text?: string; o?: number; ink: string}> = ({width, text = 'ILLUSTRATIVE WEATHER', o = 1, ink}) => {
  const s = width / 1920;
  return o <= 0.01 ? null : (
    <div style={{position: 'absolute', right: 44 * s, top: 34 * s, fontFamily: NUM, fontWeight: 600, fontSize: 19 * s, letterSpacing: 3 * s, color: ink, opacity: 0.75 * o}}>{text}</div>
  );
};
export const Flash: React.FC<{o: number; color: string}> = ({o, color}) =>
  o <= 0.002 ? null : <div style={{position: 'absolute', inset: 0, background: color, opacity: o, mixBlendMode: 'screen'}} />;

/** Keyframed value: [[t, v], ...] with eased glides between consecutive keys, held outside. */
export const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i], [b, vb] = keys[i + 1];
    if (t <= b) return b <= a ? vb : lerp(va, vb, ez(t, a, b));
  }
  return keys[keys.length - 1][1];
};
/** Standard lights for the rods and pins (the globe lights itself in its shader). */
export const Lights: React.FC<{sun?: THREE.Vector3}> = ({sun}) => {
  const s = (sun ?? new THREE.Vector3(0.4, 0.5, 0.75)).clone().normalize().multiplyScalar(10);
  return (<><ambientLight intensity={0.55} /><directionalLight position={s} intensity={2.4} /><directionalLight position={[-6, -2, -4]} intensity={0.5} color={'#B49BFF'} /></>);
};

/** Key light fixed to the camera (upper left, a little in front), so every view is modelled the same way. */
export const camLight = (cam: Cam) => {
  const v = cam.pos.clone().sub(cam.look).normalize();
  const r = cam.look.clone().sub(cam.pos).cross(new THREE.Vector3(0, 1, 0)).normalize();
  return v.multiplyScalar(0.75).addScaledVector(r, -0.75).add(new THREE.Vector3(0, 0.55, 0)).normalize();
};
