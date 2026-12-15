/** sunlight_age: shared 3D kit. Look: ember_forge light/grade over the identity's felt palette (dark green space).
 *
 * The Sun's surface is real data: SDO/HMI flattened continuum detail (granulation, spots) front-projected on the
 * sphere, coloured by the limb-darkening profile measured from the SDO HMIIC frame (videos/sunlight_age/
 * prep_assets.py), and drawn untonemapped so the real clip in the hook match-cuts into it. The cutaway removes a
 * 90-degree wedge facing the camera: core 0-0.25 R, radiative zone 0.25-0.7 R, boiling convective shell 0.7-1 R.
 * The thread is a seeded 3D random walk (numpy, data/sunlight_walk.json) folded into the open wedge: the fold
 * (|x|, |z|) keeps every point's distance from the centre, which is all the story measures.
 */
import React from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Line2} from 'three/examples/jsm/lines/Line2.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
import {LineGeometry} from 'three/examples/jsm/lines/LineGeometry.js';
import {Cam, project} from '../lib';
import LIMB from './data/sunlight_limb.json';
import WALK from './data/sunlight_walk.json';

export const FONT = "Candara, 'Segoe UI', sans-serif";
export type Pal = Record<'BG' | 'INK' | 'DIM' | 'AMBER' | 'ICE' | 'ROSE' | 'LIME', string>;
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#0A2219', INK: p.INK ?? '#F4EBDD', DIM: p.DIM ?? '#86A898', AMBER: p.AMBER ?? '#E9C46A',
  ICE: p.ICE ?? '#8FD3C1', ROSE: p.ROSE ?? '#D9534F', LIME: p.LIME ?? '#A7D676'});
export const WARM = '#FFB070';  // ember_forge key light
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------- camera ----------
export const RigS: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = cam.fov; c.near = 0.01; c.far = 5000;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
export const mixCam = (a: Cam, b: Cam, k: number): Cam => k <= 0 ? a : k >= 1 ? b :
  ({pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)});
/** Camera at azimuth az / elevation el (degrees, az measured from +x toward +z) around `at`, then the frame shifted so
 * `at` sits `shift` world units left of centre (room for counters on the right). */
export const camAround = (at: THREE.Vector3, dist: number, azDeg: number, elDeg: number, fov: number, shift = 0): Cam => {
  const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
  const pos = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(at);
  const fwd = at.clone().sub(pos).normalize();
  const right = fwd.clone().cross(new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(shift);
  return {pos: pos.add(right), look: at.clone().add(right), fov};
};
export const shakeCam = (cam: Cam, t: number, t0: number, amp = 0.015): Cam => {
  const k = t - t0; if (k < 0 || k > 0.6) return cam;
  const a = amp * Math.exp(-k * 7) * Math.sin(k * 70);
  const v = new THREE.Vector3(a, a * 0.6, 0);
  return {pos: cam.pos.clone().add(v), look: cam.look.clone().add(v), fov: cam.fov};
};

// ---------- textures ----------
export const useSunTex = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [handle] = React.useState(() => delayRender('sunlight detail'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('sa_detail.png'), (t) => {
      t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(handle); }, [tex, handle]);
  return tex;
};
export const useEarthTex = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [handle] = React.useState(() => delayRender('earth'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('gtr_earth.jpg'), (t) => { t.colorSpace = THREE.SRGBColorSpace; setTex(t); },
      undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(handle); }, [tex, handle]);
  return tex;
};
const s2l = (v: number) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
let _limb: THREE.DataTexture | null = null;
const limbTex = () => {
  if (_limb) return _limb;
  const n = LIMB.n, d = new Float32Array(n * 4);
  LIMB.rgb.forEach((c: number[], i: number) => d.set([s2l(c[0]), s2l(c[1]), s2l(c[2]), 1], i * 4));
  _limb = new THREE.DataTexture(d, n, 1, THREE.RGBAFormat, THREE.FloatType);
  _limb.magFilter = _limb.minFilter = THREE.LinearFilter; _limb.wrapS = THREE.ClampToEdgeWrapping; _limb.needsUpdate = true;
  return _limb;
};

// ---------- the Sun ----------
const NOISE = `
  float h21(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
    return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
  float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a*vn(p); p *= 2.03; a *= 0.5; } return s; }
`;
/** Photosphere: SDO detail x measured limb colour, fixed to world directions (the Sun sits at the origin) so wedge
 * rotations never drag it. uSpin turns the pattern about the Sun's axis (time-lapse rotation). */
export const sunMat = (detail: THREE.Texture) => new THREE.ShaderMaterial({
  uniforms: {uDetail: {value: detail}, uLimb: {value: limbTex()}, uSpin: {value: 0}, uE: {value: 1}, uAmt: {value: 1}, uO: {value: 1}},
  vertexShader: `varying vec3 vL; varying vec3 vN; varying vec3 vW;
    void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; vL = normalize(w.xyz);  // Sun at the world origin
      vN = normalize(mat3(modelMatrix)*normal); gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform sampler2D uDetail; uniform sampler2D uLimb; uniform float uSpin; uniform float uE; uniform float uAmt; uniform float uO;
    varying vec3 vL; varying vec3 vN; varying vec3 vW;
    void main(){
      float mu = clamp(dot(normalize(vN), normalize(cameraPosition - vW)), 0.0, 1.0);
      float c = cos(uSpin), s = sin(uSpin);
      vec3 n = vec3(c*vL.x + s*vL.z, vL.y, -s*vL.x + c*vL.z);
      vec2 uv = vec2(0.5 + 0.5*n.x, 0.5 + 0.5*n.y);
      float d = texture2D(uDetail, uv).r * 2.0;
      vec3 col = texture2D(uLimb, vec2(clamp(mu, 0.01, 0.99), 0.5)).rgb * mix(1.0, d, uAmt) * uE;
      gl_FragColor = vec4(col, uO);
      #include <colorspace_fragment>
    }`,
  transparent: true,
});

/** A cut face (half disc, local xy, x >= 0): the layers, lit from inside. */
export const faceMat = () => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uCore: {value: 1}, uLayers: {value: 0}, uE: {value: 1}, uBoil: {value: 1}, uFrost: {value: 0}},
  vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform float uT; uniform float uCore; uniform float uLayers; uniform float uE; uniform float uBoil; uniform float uFrost;
    varying vec2 vP;
    ${NOISE}
    vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
    void main(){
      float r = length(vP), a = atan(vP.y, vP.x);
      vec3 core = mix(lin(vec3(1.0,0.93,0.72))*1.45, lin(vec3(1.0,0.76,0.36))*1.2, smoothstep(0.0, 0.25, r));
      vec3 rad = mix(lin(vec3(1.0,0.66,0.26))*1.25, lin(vec3(0.93,0.43,0.12))*0.95, smoothstep(0.25, 0.7, r));
      float fog = fbm(vec2(a*5.0, r*22.0) + vec2(0.0, uT*0.02));
      rad *= 0.88 + 0.24*fog;
      // convection: rolls of rising (bright) and sinking (dark) gas, boiling with time
      vec2 q = vec2(a*7.0, (r-0.7)*14.0);
      float cell = fbm(q*1.6 + vec2(uT*0.18*uBoil, -uT*0.35*uBoil)) ;
      float roll = 0.5 + 0.5*sin(a*26.0 + 3.0*fbm(q + uT*0.1*uBoil));
      vec3 conv = mix(lin(vec3(0.78,0.24,0.05))*0.75, lin(vec3(1.0,0.55,0.16))*1.2, clamp(0.25 + 0.55*cell + 0.35*roll*(r-0.7)/0.3, 0.0, 1.0));
      vec3 col = r < 0.25 ? core : r < 0.7 ? rad : conv;
      // soft layer seams so the change in look reads as a change in place
      float seam = exp(-pow((r-0.25)/0.006, 2.0)) + exp(-pow((r-0.7)/0.006, 2.0));
      col += lin(vec3(1.0,0.92,0.75)) * seam * 0.55 * uLayers;
      // the core switched off: the middle goes dull red, the outside keeps its stored heat
      float off = (1.0 - uCore) * (1.0 - smoothstep(0.2, 0.55, r));
      col = mix(col, lin(vec3(0.35,0.06,0.02))*0.6, off);
      col = mix(col, col*0.55 + lin(vec3(0.95,0.75,0.6))*0.25, uFrost * (1.0 - smoothstep(0.24, 0.3, r)));
      col *= 1.0 - 0.25*smoothstep(0.96, 1.0, r);
      gl_FragColor = vec4(col*uE, 1.0);
      #include <colorspace_fragment>
    }`,
  side: THREE.DoubleSide,
});

/** The missing wedge's surface as faint warm glass, so "the surface" is visible where the walk must end. */
export const glassMat = () => new THREE.ShaderMaterial({
  uniforms: {uC: {value: new THREE.Color('#ffb070')}, uA: {value: 0.2}},
  vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform float uA; varying vec3 vN; varying vec3 vV;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.2); gl_FragColor = vec4(uC*(0.25 + 1.4*f)*uA, 1.0); }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
});

/** The Sun at the origin, radius 1. open: 0..1 opens a 90-degree wedge centred on azimuth `facing` (deg from +x
 * toward +z). spin: radians of rotation. face (deg) turns the front-projected disk to face a camera azimuth. */
export const Sun: React.FC<{tex: THREE.Texture; open?: number; facing?: number; t?: number; spin?: number; core?: number;
  layers?: number; glass?: number; exposure?: number; faceE?: number; boil?: number; frost?: number; faceTo?: THREE.Vector3}> =
  ({tex, open = 0, facing = 0, t = 0, spin = 0, core = 1, layers = 0, glass = 0, exposure = 1, faceE = 1, boil = 1, frost = 0, faceTo}) => {
  const sm = React.useMemo(() => sunMat(tex), [tex]);
  const fm = React.useMemo(() => faceMat(), []);
  const gm = React.useMemo(() => glassMat(), []);
  const g = Math.max(open, 0) * Math.PI / 2;           // gap angle
  // faceTo: rotate the projection so the SDO disk faces that direction (hook framing)
  const faceAz = faceTo ? Math.atan2(faceTo.x, faceTo.z) : 0;
  sm.uniforms.uSpin.value = spin - faceAz; sm.uniforms.uE.value = exposure;
  fm.uniforms.uT.value = t; fm.uniforms.uCore.value = core; fm.uniforms.uLayers.value = layers;
  fm.uniforms.uE.value = exposure * faceE; fm.uniforms.uBoil.value = boil; fm.uniforms.uFrost.value = frost;
  gm.uniforms.uA.value = glass;
  const shellGeo = React.useMemo(() => g < 1e-3 ? new THREE.SphereGeometry(1, 256, 160)
    : new THREE.SphereGeometry(1, 256, 160, 0, Math.PI * 2 - g), [g]);
  const gapGeo = React.useMemo(() => g < 1e-3 ? null : new THREE.SphereGeometry(1.0015, 96, 64, Math.PI * 2 - g, g), [g]);
  const faceGeo = React.useMemo(() => new THREE.CircleGeometry(1, 256, -Math.PI / 2, Math.PI), []);
  // SphereGeometry vertex azimuth (atan2(z, x)) = pi - phi: the gap [2pi - g, 2pi] is centred at az = -pi + g/2.
  const A = facing * Math.PI / 180;
  const shellRot = (-Math.PI + g / 2);                 // rotation.y that puts the gap centre at az 0 (wedge frame)
  return (
    <group rotation={[0, -A, 0]}>
      <mesh geometry={shellGeo} material={sm} rotation={[0, shellRot, 0]} />
      {gapGeo && glass > 0.003 && <mesh geometry={gapGeo} material={gm} rotation={[0, shellRot, 0]} renderOrder={8} />}
      {g > 1e-3 && <>
        <mesh geometry={faceGeo} material={fm} rotation={[0, -g / 2, 0]} />
        <mesh geometry={faceGeo} material={fm} rotation={[0, g / 2, 0]} />
      </>}
    </group>
  );
};

// ---------- the walk: thread (path flown) and line (distance got) ----------
const WN = WALK.p.length / 3;
export const WALK_HOPS = WALK.hops;
/** Walk point i in the wedge frame (gap centred on +x): folded into the octant, turned so its diagonal is +x. */
export const walkPt = (i: number, scale = 1): THREE.Vector3 => {
  const k = Math.max(0, Math.min(WN - 1, i)), j = Math.floor(k), f = k - j, j2 = Math.min(WN - 1, j + 1);
  const P = WALK.p;
  const x = Math.abs(lerp(P[3 * j], P[3 * j2], f)), y = lerp(P[3 * j + 1], P[3 * j2 + 1], f), z = Math.abs(lerp(P[3 * j + 2], P[3 * j2 + 2], f));
  const c = Math.SQRT1_2;  // rotate az 45 -> 0
  return new THREE.Vector3((x + z) * c, y, (z - x) * c).multiplyScalar(scale);
};
export const walkR = (i: number) => walkPt(i).length();

const fat = (pts: number[], color: string, width: number, W: number, H: number, opacity: number, additive: boolean) => {
  const g = new LineGeometry(); g.setPositions(pts);
  const m = new LineMaterial({color: new THREE.Color(color).getHex(), linewidth: width, transparent: true, opacity, depthWrite: false,
    blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending});
  m.resolution.set(W, H);
  const l = new Line2(g, m); l.frustumCulled = false; l.renderOrder = 10; return l;
};

/** The tangled thread up to hop n (fractional), plus its glow; the light itself as a bright dot at the tip. */
export const Thread: React.FC<{n: number; o: number; W: number; H: number; scale?: number; facing?: number; ink: string; u: number}> =
  ({n, o, W, H, scale = 1, facing = 0, ink, u}) => {
  const lines = React.useMemo(() => {
    const pts: number[] = [];
    for (let i = 0; i < WN; i++) { const v = walkPt(i); pts.push(v.x, v.y, v.z); }
    return {under: fat(pts, '#2a0e04', 4.2 * u, W, H, 0.35, false), glow: fat(pts, '#ff9a4a', 5.5 * u, W, H, 0.22, true),
      core: fat(pts, ink, 1.9 * u, W, H, 0.9, false)};
  }, [W, H, ink, u]);
  const segs = Math.max(0, Math.min(WN - 1, Math.floor(n)));
  const base = new Map([[lines.under, 0.35], [lines.glow, 0.22], [lines.core, 0.9]]);
  for (const l of [lines.under, lines.glow, lines.core]) {
    (l.geometry as LineGeometry).instanceCount = segs;
    (l.material as LineMaterial).opacity = base.get(l)! * o;
    l.visible = o > 0.003 && segs > 0;
  }
  return (
    <group rotation={[0, -facing * Math.PI / 180, 0]} scale={scale}>
      <primitive object={lines.under} />
      <primitive object={lines.glow} />
      <primitive object={lines.core} />
    </group>
  );
};

/** The taut ICE line from the centre to the walk's tip. */
export const StraightLine: React.FC<{to: THREE.Vector3; o: number; color: string; W: number; H: number; u: number; width?: number}> =
  ({to, o, color, W, H, u, width = 5}) => {
  const ls = React.useMemo(() => [fat([0, 0, 0, 1, 0, 0], '#06140e', (width + 4) * u, W, H, 1, false),
    fat([0, 0, 0, 1, 0, 0], color, width * u, W, H, 1, false)], [color, W, H, u, width]);
  ls.forEach((l, i) => {
    (l.geometry as LineGeometry).setPositions([0, 0, 0, to.x, to.y, to.z]);
    (l.material as LineMaterial).opacity = o * (i ? 1 : 0.55); (l.material as LineMaterial).depthTest = false;
    l.visible = o > 0.003 && to.lengthSq() > 1e-8; l.renderOrder = 12 + i;
  });
  return <>{ls.map((l, i) => <primitive key={i} object={l} />)}</>;
};

/** A straight segment a -> b drawn up to fraction k (for the road and beams). */
export const Seg: React.FC<{a: THREE.Vector3; b: THREE.Vector3; k: number; o: number; color: string; W: number; H: number; width: number;
  additive?: boolean; top?: boolean}> = ({a, b, k, o, color, W, H, width, additive = false, top = true}) => {
  const l = React.useMemo(() => fat([0, 0, 0, 1, 0, 0], color, width, W, H, 1, additive), [color, W, H, width, additive]);
  const e = a.clone().lerp(b, clamp01(k));
  (l.geometry as LineGeometry).setPositions([a.x, a.y, a.z, e.x, e.y, e.z]);
  (l.material as LineMaterial).opacity = o; (l.material as LineMaterial).depthTest = !top;
  l.visible = o > 0.003 && k > 0.001; l.renderOrder = 12;
  return <primitive object={l} />;
};

// ---------- soft light ----------
let _glow: THREE.Texture | null = null;
const glowTex = () => {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,0.5)');
  gr.addColorStop(0.45, 'rgba(255,255,255,0.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _glow = new THREE.CanvasTexture(c); return _glow;
};
export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; o?: number; order?: number; depth?: boolean}> =
  ({pos, scale, color, o = 1, order = 14, depth = false}) =>
  o <= 0.003 ? null : (
  <sprite position={pos} scale={[scale, scale, 1]} renderOrder={order}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={o} depthWrite={false} depthTest={depth} blending={THREE.AdditiveBlending} toneMapped={false} />
  </sprite>
);
/** Halo around the bright disk (ember_forge bloom, only on the Sun). */
/** Sits behind the Sun as seen from `from` (the camera), so a cut-open core never gets washed over. */
export const Halo: React.FC<{o: number; from: THREE.Vector3; s?: number}> = ({o, from, s = 3.4}) => {
  const at = from.clone().normalize().multiplyScalar(-1.6);
  const k = (from.length() + 1.6) / Math.max(from.length(), 1e-3);  // keep its apparent size
  return (<>
    <Glow pos={at} scale={s * k} color="#ff9a3a" o={0.42 * o} order={20} depth />
    <Glow pos={at} scale={s * 1.9 * k} color="#ff7a2a" o={0.16 * o} order={20} depth />
  </>);
};

/** Neutrinos: straight LIME streaks from the core, outward at a steady (slowed, labelled) speed. emitUntil stops
 * new ones; the ones already flying keep going. */
export const Streaks: React.FC<{t: number; t0: number; emitUntil?: number; o: number; color: string; W: number; H: number; u: number;
  n?: number; speed?: number; reach?: number}> = ({t, t0, emitUntil = 1e9, o, color, W, H, u, n = 46, speed = 0.9, reach = 6}) => {
  const rays = React.useMemo(() => {
    let s = 9; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    return Array.from({length: n}, () => {
      const z = r() * 2 - 1, ph = r() * Math.PI * 2, q = Math.sqrt(1 - z * z);
      return n === 1 ? {d: new THREE.Vector3(0.9, 0.22, 0.35).normalize(), off: 0, l: 0.9}  // a lone streak: now, out to the right
        : {d: new THREE.Vector3(q * Math.cos(ph), z, q * Math.sin(ph)), off: r() * 2.2, l: 0.35 + r() * 0.3};
    });
  }, [n]);
  const lines = React.useMemo(() => rays.map(() => fat([0, 0, 0, 1, 0, 0], color, 2.6 * u, W, H, 1, true)), [rays, color, W, H, u]);
  const period = reach / speed;
  return (
    <>
      {rays.map((ry, i) => {
        const l = lines[i];
        // launches every `period` s, phase-offset per ray; a launch exists if it happened after t0 and before emitUntil
        const since = t - t0 - ry.off;
        const k = Math.floor(since / period);
        const launch = t0 + ry.off + k * period;
        const age = t - launch;
        const alive = since >= 0 && launch <= emitUntil;
        const head = age * speed, tail = Math.max(0, head - ry.l);
        const a = ry.d.clone().multiplyScalar(tail), b = ry.d.clone().multiplyScalar(head);
        (l.geometry as LineGeometry).setPositions([a.x, a.y, a.z, b.x, b.y, b.z]);
        (l.material as LineMaterial).opacity = o * (alive ? 1 : 0) * clamp01((reach - head) / 1.2);
        (l.material as LineMaterial).depthTest = false; l.renderOrder = 13;
        l.visible = alive && o > 0.003;
        return <primitive key={i} object={l} />;
      })}
    </>
  );
};

// ---------- 2D overlays (identity font, palette) ----------
export const pt = (v: THREE.Vector3, cam: Cam, W: number, H: number) => project(v, cam, W, H);
export const Label: React.FC<{x: number; y: number; text: string; o: number; color: string; u: number; size?: number; align?: 'left' | 'center' | 'right';
  sub?: string; subColor?: string; weight?: number}> = ({x, y, text, o, color, u, size = 44, align = 'left', sub, subColor, weight = 700}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, opacity: o, transform: `translate(${align === 'left' ? 0 : align === 'center' ? -50 : -100}%, -50%) translateY(${(1 - o) * 10 * u}px)`,
    textAlign: align, fontFamily: FONT, whiteSpace: 'nowrap', pointerEvents: 'none'}}>
    <div style={{fontSize: size * u, fontWeight: weight, color, letterSpacing: 1.5 * u, textShadow: `0 ${3 * u}px ${16 * u}px rgba(0,0,0,0.85)`}}>{text}</div>
    {sub && <div style={{fontSize: size * 0.55 * u, color: subColor ?? color, opacity: 0.85, marginTop: 4 * u, letterSpacing: 1 * u,
      textShadow: `0 ${2 * u}px ${12 * u}px rgba(0,0,0,0.9)`}}>{sub}</div>}
  </div>
);
/** Pin: a small dot on a 3D point with a label above it. */
export const Pin: React.FC<{at: THREE.Vector3; cam: Cam; W: number; H: number; text: string; o: number; color: string; u: number; dy?: number; size?: number;
  sub?: string; align?: 'left' | 'center' | 'right'}> = ({at, cam, W, H, text, o, color, u, dy = -58, size = 40, sub, align = 'center'}) => {
  if (o <= 0.01) return null;
  const p = pt(at, cam, W, H);
  return (<>
    <div style={{position: 'absolute', left: p.x - 5 * u, top: p.y - 5 * u, width: 10 * u, height: 10 * u, borderRadius: '50%', background: color, opacity: o,
      boxShadow: `0 0 ${12 * u}px ${color}`}} />
    <div style={{position: 'absolute', left: p.x - 1 * u, top: p.y + dy * u * 0.45, width: 2 * u, height: Math.abs(dy) * u * 0.45, background: color, opacity: o * 0.7}} />
    <Label x={p.x} y={p.y + dy * u} text={text} o={o} color={color} u={u} size={size} align={align} sub={sub} />
  </>);
};
export const Note: React.FC<{text: string; o: number; P: Pal; u: number; corner?: 'tl' | 'tr'}> = ({text, o, P, u, corner = 'tl'}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', [corner === 'tl' ? 'left' : 'right']: 48 * u, top: 40 * u, opacity: o * 0.85, fontFamily: FONT,
    fontSize: 22 * u, letterSpacing: 3 * u, color: P.DIM, textTransform: 'uppercase'}}>{text}</div>
);
export const Stamp: React.FC<{x: number; y: number; text: string; k: number; color: string; u: number; rot?: number; size?: number}> =
  ({x, y, text, k, color, u, rot = -7, size = 46}) => k <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${1 + 0.6 * (1 - smooth(k))})`,
    opacity: clamp01(k * 1.6), border: `${4 * u}px solid ${color}`, borderRadius: 10 * u, padding: `${8 * u}px ${20 * u}px`,
    fontFamily: FONT, fontWeight: 700, fontSize: size * u, letterSpacing: 3 * u, color, whiteSpace: 'nowrap', background: 'rgba(10,34,25,0.35)'}}>{text}</div>
);
/** Flash hit: a bloom of light at (x, y), no geometry. */
export const Flash: React.FC<{t: number; t0: number; x: number; y: number; W: number; H: number; color?: string; power?: number}> =
  ({t, t0, x, y, W, H, color = '#ffe2b0', power = 1}) => {
  const k = t - t0; if (k < -0.05 || k > 0.9) return null;
  const a = (k < 0 ? 0 : Math.exp(-k * 5.5)) * power;
  return <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', mixBlendMode: 'screen',
    background: `radial-gradient(circle at ${x}px ${y}px, ${color} 0%, rgba(255,190,120,${0.55 * a}) ${18}%, rgba(0,0,0,0) ${55}%)`, opacity: a}} />;
};
export const SceneBg: React.FC<{color: string}> = ({color}) => {
  const {scene} = useThree();
  scene.background = new THREE.Color(color);
  return null;
};
/** Sparse far stars (identity texture "stars"), seeded. */
export const useSky = (n = 1400, seed = 11) => React.useMemo(() => {
  let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const z = r() * 2 - 1, ph = r() * Math.PI * 2, q = Math.sqrt(1 - z * z), d = 900;
    pos.set([q * Math.cos(ph) * d, z * d, q * Math.sin(ph) * d], i * 3);
    const w = 0.25 + Math.pow(r(), 3) * 0.75; col.set([w * 0.95, w, w * 0.92], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}, [n, seed]);
export const Sky: React.FC<{geo: THREE.BufferGeometry; o?: number}> = ({geo, o = 0.8}) => (
  <points geometry={geo} renderOrder={0}>
    <pointsMaterial size={1.8} sizeAttenuation={false} vertexColors transparent opacity={o} depthWrite={false} toneMapped={false} />
  </points>
);
export const fmt = (v: number) => Math.round(v).toLocaleString('en-US');
