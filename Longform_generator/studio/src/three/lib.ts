// Reusable pieces of the HelioSim prototype (glow sprite, fresnel material, camera rig, label projection, seeded rng,
// starfield, HUD) so every 3D scene shares one visual standard. HelioSim.tsx keeps its own copies on purpose.
import React, {useMemo} from 'react';
import {Easing, interpolate} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

const h = React.createElement;

export const SANS = loadInter('normal', {weights: ['300', '500', '700'], subsets: ['latin']}).fontFamily;
export const MONO = loadMono('normal', {weights: ['400', '600'], subsets: ['latin']}).fontFamily;
export const DEG = Math.PI / 180;
export const ease = Easing.bezier(0.45, 0, 0.2, 1);
export const GOLD = '#ffc35a', CREAM = '#efe2c8', BLUE = '#7fb0ff', WARN = '#ff6b5a';

export const rng = (seed: number) => () => {
  seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/** 0..1 ramp between a and b seconds (clamped, eased by default). */
export const ramp = (t: number, a: number, b: number, e: ((x: number) => number) | null = ease) =>
  interpolate(t, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', ...(e ? {easing: e} : {})});
/** fade in at a, out at b (0.5 s edges). */
export const win = (t: number, a: number, b: number, edge = 0.5) =>
  interpolate(t, [a, a + edge, Math.max(a + edge, b - edge), Math.max(a + edge + 0.001, b)], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const sph = (dist: number, az: number, el: number, around = V()) =>
  V(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(around);

/** Vertical fov that keeps a landscape-designed horizontal field (a bit tighter) in portrait frames. */
export const fovFor = (width: number, height: number, hfov16Deg: number) => {
  const aspect = width / height;
  const hf = (aspect < 1 ? hfov16Deg * 0.82 : hfov16Deg) * DEG;
  return (2 * Math.atan(Math.tan(hf / 2) / aspect)) / DEG;
};
/** UI scale: 1 at 1080 px on the short side. */
export const uiScale = (width: number, height: number) => Math.min(width, height) / 1080 * (width > height ? 1.12 : 1);

let _glow: THREE.Texture | null = null;
export const glowTex = () => {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.55)');
  gr.addColorStop(0.5, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _glow = new THREE.CanvasTexture(c); return _glow;
};

export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number; stretch?: number}> = ({pos, scale, color, opacity = 1, stretch = 1}) =>
  h('sprite', {position: pos, scale: [scale * stretch, scale, 1]},
    h('spriteMaterial', {map: glowTex(), color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending}));

/** Glowing body: solid core + two glow sprites (the HelioSim Sun/planet recipe). */
export const Body: React.FC<{pos: THREE.Vector3; r: number; color: string; glow?: number; opacity?: number}> = ({pos, r, color, glow = 5, opacity = 1}) =>
  h(React.Fragment, null,
    h('mesh', {position: pos}, h('sphereGeometry', {args: [r, 24, 16]}), h('meshBasicMaterial', {color, transparent: opacity < 1, opacity})),
    h(Glow, {pos, scale: r * glow, color, opacity: 0.8 * opacity}));

export const Sun: React.FC<{pos: THREE.Vector3; r?: number; opacity?: number}> = ({pos, r = 2.2, opacity = 1}) =>
  h(React.Fragment, null,
    h('mesh', {position: pos}, h('sphereGeometry', {args: [r, 32, 24]}), h('meshBasicMaterial', {color: '#fff4d6', transparent: opacity < 1, opacity})),
    h(Glow, {pos, scale: r * 12, color: GOLD, opacity}),
    h(Glow, {pos, scale: r * 40, color: '#ff9a2e', opacity: 0.3 * opacity}));

export const fresnelMat = (color: string, power: number, strength: number) => new THREE.ShaderMaterial({
  uniforms: {uColor: {value: new THREE.Color(color)}, uP: {value: power}, uS: {value: strength}, uA: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vV;
    void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 uColor; uniform float uP; uniform float uS; uniform float uA; varying vec3 vN; varying vec3 vV;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uP); gl_FragColor = vec4(uColor * f * uS * uA, 1.0); }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
});

/** Sets the R3F camera every frame (deterministic per frame, no controls). */
export const Rig: React.FC<{pos: THREE.Vector3; look: THREE.Vector3; fov: number; up?: THREE.Vector3}> = ({pos, look, fov, up}) => {
  const {camera} = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = fov; cam.near = 0.05; cam.far = 50000; cam.up.copy(up ?? V(0, 1, 0)); cam.position.copy(pos); cam.lookAt(look);
  cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return null;
};

/** World -> screen projection with the same camera as the Rig (labels live in a 2D overlay). */
export const projector = (pos: THREE.Vector3, look: THREE.Vector3, fov: number, width: number, height: number, up?: THREE.Vector3) => {
  const c = new THREE.PerspectiveCamera(fov, width / height, 0.05, 50000);
  c.up.copy(up ?? V(0, 1, 0)); c.position.copy(pos); c.lookAt(look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  return (v: THREE.Vector3) => {
    const p = v.clone().project(c);
    return {x: (p.x * 0.5 + 0.5) * width, y: (-p.y * 0.5 + 0.5) * height, vis: p.z < 1 && Math.abs(p.x) < 1.2 && Math.abs(p.y) < 1.2};
  };
};

/** Background stars on a shell; optional denser band tilted about X (a Milky Way hint). */
export const useStars = (seed: number, n = 5000, radius = 6000, bandTiltDeg: number | null = 60) => useMemo(() => {
  const r = rng(seed); const pos = new Float32Array(n * 3); const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const band = bandTiltDeg !== null && r() < 0.45;
    const u = band ? (r() - 0.5) * 0.18 : r() * 2 - 1; const ph = r() * Math.PI * 2; const s = Math.sqrt(1 - u * u);
    const v = V(s * Math.cos(ph), u, s * Math.sin(ph));
    if (band) v.applyAxisAngle(V(1, 0, 0), (bandTiltDeg as number) * DEG);
    v.multiplyScalar(radius * (1 + r() * 0.5)); pos.set([v.x, v.y, v.z], i * 3);
    const w = 0.35 + r() * 0.65, warm = r();
    col.set([w, w * (0.85 + warm * 0.15), w * (0.75 + (1 - warm) * 0.25)], i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}, [seed, n, radius, bandTiltDeg]);

export const Stars: React.FC<{geo: THREE.BufferGeometry; size?: number; opacity?: number}> = ({geo, size = 2.2, opacity = 0.9}) =>
  h('points', {geometry: geo}, h('pointsMaterial', {size, sizeAttenuation: false, vertexColors: true, transparent: true, opacity, depthWrite: false}));

/** A polyline rebuilt from points each frame (cheap at these sizes; keeps every frame a pure function of time). */
export const Poly: React.FC<{pts: THREE.Vector3[]; color: string; opacity?: number; loop?: boolean; additive?: boolean}> = ({pts, color, opacity = 1, loop, additive = true}) => {
  const geo = new THREE.BufferGeometry().setFromPoints(pts);
  const mat = new THREE.LineBasicMaterial({color, transparent: true, opacity, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending});
  return h('primitive', {object: loop ? new THREE.LineLoop(geo, mat) : new THREE.Line(geo, mat)});
};
export const circlePts = (r: number, n = 256, basisU = V(1, 0, 0), basisV = V(0, 0, 1), c = V()) =>
  Array.from({length: n + 1}, (_, i) => { const a = (i / n) * Math.PI * 2; return c.clone().addScaledVector(basisU, r * Math.cos(a)).addScaledVector(basisV, r * Math.sin(a)); });

/** Flat translucent disc with grid rings + spokes, in the plane spanned by u, v (used for orbital / galactic planes). */
export const PlaneGrid: React.FC<{r: number; u: THREE.Vector3; v: THREE.Vector3; color: string; opacity?: number; rings?: number; spokes?: number; c?: THREE.Vector3}> =
  ({r, u, v, color, opacity = 1, rings = 6, spokes = 12, c = V()}) => {
  const n = u.clone().cross(v).normalize();
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(u.clone().normalize(), v.clone().normalize(), n));
  const kids: React.ReactNode[] = [
    h('mesh', {key: 'd', position: c, quaternion: q}, h('circleGeometry', {args: [r, 96]}),
      h('meshBasicMaterial', {color, transparent: true, opacity: 0.07 * opacity, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending})),
  ];
  for (let i = 1; i <= rings; i++) kids.push(h(Poly, {key: `r${i}`, pts: circlePts((r * i) / rings, 160, u, v, c), color, opacity: (i === rings ? 0.5 : 0.2) * opacity}));
  for (let k = 0; k < spokes; k++) {
    const a = (k / spokes) * Math.PI * 2; const d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(v, Math.sin(a));
    kids.push(h(Poly, {key: `s${k}`, pts: [c.clone().addScaledVector(d, r * 0.06), c.clone().addScaledVector(d, r)], color, opacity: 0.12 * opacity}));
  }
  return h(React.Fragment, null, ...kids);
};

/** Straight arrow (shaft + cone head). */
export const Arrow: React.FC<{from: THREE.Vector3; dir: THREE.Vector3; len: number; color: string; opacity?: number; head?: number}> = ({from, dir, len, color, opacity = 1, head}) => {
  const d = dir.clone().normalize(); const hl = head ?? len * 0.14; const tip = from.clone().addScaledVector(d, len);
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d);
  return h(React.Fragment, null,
    h(Poly, {pts: [from, from.clone().addScaledVector(d, len - hl * 0.9)], color, opacity}),
    h('mesh', {position: from.clone().addScaledVector(d, len - hl / 2), quaternion: q}, h('coneGeometry', {args: [hl * 0.32, hl, 18]}),
      h('meshBasicMaterial', {color, transparent: true, opacity, depthWrite: false})),
    h(Glow, {pos: tip, scale: hl * 1.6, color, opacity: 0.5 * opacity}));
};

// ----------------------------------------------------------------- 2D overlay
export type Label = {v: THREE.Vector3; text: string; sub?: string; o: number; c?: string; side?: 'l' | 'r'};

export const Labels: React.FC<{labels: Label[]; proj: ReturnType<typeof projector>; width: number; u: number}> = ({labels, proj, width, u}) =>
  h(React.Fragment, null, ...labels.map((l, i) => {
    const p = proj(l.v);
    if (!p.vis || l.o <= 0.01) return null;
    let right = l.side ? l.side === 'l' : p.x > width * 0.62;            // 'l' = label sits left of the point
    if (right && p.x < width * 0.3) right = false;                        // never push text off the frame edge
    if (!right && p.x > width * 0.72) right = true;
    return h('div', {key: i, style: {position: 'absolute', left: p.x, top: p.y, opacity: l.o, pointerEvents: 'none', textAlign: right ? 'right' : 'left',
                                      transform: right ? `translate(calc(-100% - ${14 * u}px),-50%)` : `translate(${14 * u}px,-50%)`}},
      h('div', {style: {position: 'absolute', [right ? 'right' : 'left']: -14 * u, top: '50%', width: 10 * u, height: Math.max(1, u), background: l.c ?? CREAM}}),
      h('div', {style: {fontFamily: MONO, fontSize: 24 * u, fontWeight: 600, letterSpacing: 2 * u, color: l.c ?? CREAM, whiteSpace: 'nowrap', textShadow: '0 0 12px rgba(0,0,0,0.9)'}}, l.text),
      l.sub ? h('div', {style: {fontFamily: MONO, fontSize: 19 * u, color: 'rgba(235,225,205,0.72)', whiteSpace: 'nowrap', marginTop: 2 * u, textShadow: '0 0 10px rgba(0,0,0,0.9)'}}, l.sub) : null);
  }));

/** Honest corner readouts (frame, scale, time) + optional badge and headline, positioned for 16:9 or 9:16. */
export const Hud: React.FC<{width: number; height: number; u: number; o?: number; bl?: string[]; br?: string[]; badge?: {text: string; c: string} | null;
                            head?: string; headO?: number}> = ({width, height, u, o = 1, bl = [], br = [], badge, head, headO = 1}) => {
  const portrait = height > width;
  const padX = (portrait ? 60 : 72) * u, padB = (portrait ? 330 : 64) * u, padT = (portrait ? 230 : 62) * u;
  const corner: React.CSSProperties = {position: 'absolute', bottom: padB, fontFamily: MONO, fontSize: 19 * u, lineHeight: 1.6, color: 'rgba(230,220,200,0.58)', letterSpacing: 1 * u};
  return h(React.Fragment, null,
    badge ? h('div', {style: {position: 'absolute', top: padT, left: padX, opacity: o, fontFamily: MONO, fontSize: 21 * u, fontWeight: 600, letterSpacing: 4 * u,
                               color: badge.c, border: `${Math.max(1, 1.5 * u)}px solid ${badge.c}`, padding: `${6 * u}px ${14 * u}px`, background: 'rgba(0,0,0,0.35)'}}, badge.text) : null,
    head ? h('div', {style: {position: 'absolute', top: padT + (badge ? 64 * u : 0), left: padX, right: padX, opacity: o * headO, fontFamily: SANS, fontWeight: 300,
                              fontSize: (portrait ? 58 : 54) * u, letterSpacing: 2 * u, color: '#f1ead9', textShadow: '0 0 24px rgba(0,0,0,0.9)'}}, head) : null,
    h('div', {style: {...corner, left: padX, opacity: o}}, ...bl.map((x, i) => h('div', {key: i}, x))),
    h('div', {style: {...corner, right: padX, textAlign: 'right', opacity: o}}, ...br.map((x, i) => h('div', {key: i}, x))));
};
