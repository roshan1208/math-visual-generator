/** iss_falling reel hero v2 (vertical 1080x1920): "Is there gravity on the ISS?" then "Then why does it float?"
 * (REELS_PLANS #37, standalone: reels/iss_falling; v1, the tower climb, is kept in reels/iss_falling/v1/).
 * 0-2 s    close-up: a scanned apple floating in sunlight beside the ISS, Earth's limb below (periodic: the end matches it).
 * 2-4.5 s  true-scale Earth: the ISS (enlarged) 420 km up, a ruler from the ground; the frame's counter 100 -> 88%.
 * 4.5-15.5 Newton's cannon with an apple, from an imagined 420 km tower at Cape Canaveral: thrown east at 3, 6 and
 *          7.4 km/s it crashes 985, 2,940 and 9,480 km away; at 7.66 km/s it falls all the way around and comes back.
 *          Paths: reels/iss_falling/bake.py (two-body RK4), each throw at one constant time-lapse.
 * 15.5-19.5 the ISS rides the same circle; 19.5-22 the close-up again (seamless loop to frame 0).
 * Earth: analytic sphere traced on one shell (MODIS over Florida on the Blue Marble, Black Marble night lights,
 * single-scattering air), a grazing sun so the terminator crosses the throws. Apple and ISS drawn enlarged (said on screen). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {DRACOLoader} from 'three/examples/jsm/loaders/DRACOLoader.js';
import type {HeroCtx} from '../kit/heroes';
import D from './data/iss_falling.json';

const DW = 1080, DH = 1920;
const R = D.R, HI = D.h_iss, RI = R + HI;
const EV = D.events as Record<string, number>;
const C = {INK: '#FFFFFF', ICE: '#7FE3FF', GOLD: '#FFB13B', HOT: '#FF7A3D'};
const LAB = "'Segoe UI Semibold', 'Segoe UI', Arial, sans-serif";
type Throw = {v: number; at: number; end: number; t_flight_s: number; phi_land: number | null; path: number[][]};
const TH = D.throws as unknown as Throw[];

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };



// ---------- the Earth frame: world +y = up at Cape Canaveral, +x = east, +z = south; Earth's centre at (0, -R, 0) ----------
const CTR = new THREE.Vector3(0, -R, 0);
const geoBasis = () => {
  const la = D.tower.lat * Math.PI / 180, lo = D.tower.lon * Math.PI / 180;
  const U = new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo));
  const E = new THREE.Vector3(-Math.sin(lo), 0, -Math.cos(lo));
  const N = new THREE.Vector3(-Math.sin(la) * Math.cos(lo), Math.cos(la), Math.sin(la) * Math.sin(lo));
  return new THREE.Matrix3().set(E.x, U.x, -N.x, E.y, U.y, -N.y, E.z, U.z, -N.z);
};
const GEO = geoBasis();
// a low sun from the west-south-west: the launch site in daylight, the long throws run east into the night
const SUN = new THREE.Vector3(-0.25, 0.6, 0.5).normalize();      // the terminator falls between the 2nd and 3rd crashes
/** a point on the throw plane (x-y): phi radians east of the launch site, r km from Earth's centre */
const polar = (phi: number, r: number) => new THREE.Vector3(r * Math.sin(phi), r * Math.cos(phi) - R, 0);
const P0 = polar(0, RI);
const norm = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).normalize();

/** a throw's apple at reel time t (one constant time-lapse per throw) */
const OMEGA = D.v_circ / RI;                            // rad/s, real
const throwAt = (th: Throw, t: number) => {
  if (th.phi_land === null && t > th.end) {
    const l0 = th.t_flight_s / (th.end - th.at);
    let ph = 2 * Math.PI;
    const n = 120, dt = (t - th.end) / n;
    for (let i = 0; i < n; i++) ph += OMEGA * lerp(l0, 60, smooth(((i + 0.5) * dt) / 0.4)) * dt;
    return {phi: ph, r: RI, u: 1, idx: th.path.length - 1};
  }
  const u = clamp01((t - th.at) / (th.end - th.at)), n = th.path.length - 1, i = u * n, i0 = Math.min(n - 1, Math.floor(i)), f = i - i0;
  const a = th.path[i0], b = th.path[i0 + 1];
  return {phi: lerp(a[0], b[0], f), r: lerp(a[1], b[1], f), u, idx: i};
};

// ---------- assets ----------
const useTex = (file: string, srgb = true) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 16; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
const useGltf = (file: string) => {
  const [g, setG] = React.useState<THREE.Group | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    const l = new GLTFLoader(), dr = new DRACOLoader(); dr.setDecoderPath(staticFile('draco/')); l.setDRACOLoader(dr);   // NASA's ISS mesh is Draco-compressed
    l.load(staticFile(file), (r) => setG(r.scene), undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (g) continueRender(h); }, [g, h]);
  return g;
};

// ---------- atmosphere (single scattering, Rayleigh + Mie; km units), drawn on one shell that traces ground and sky ----------
const ATMO_GLSL = `
  uniform vec3 uC; uniform vec3 uSun;
  const float RE = ${R.toFixed(1)}; const float RA = ${(R + 100).toFixed(1)};
  const vec3 BR = vec3(5.8e-3, 13.5e-3, 33.1e-3); const float HR = 8.0; const float BM = 21e-3; const float HM = 1.2;
  const float SUNI = 13.0;
  vec2 rsi(vec3 ro, vec3 rd, float r){ vec3 o = ro - uC; float b = dot(o, rd); float c = dot(o, o) - r * r; float d = b * b - c;
    if (d < 0.0) return vec2(1e9, -1e9); d = sqrt(d); return vec2(-b - d, -b + d); }
  void atmo(vec3 ro, vec3 rd, float tmax, out vec3 ins, out vec3 trans){
    ins = vec3(0.0); trans = vec3(1.0);
    vec2 a = rsi(ro, rd, RA); float t0 = max(a.x, 0.0), t1 = min(a.y, tmax);
    if (t1 <= t0) return;
    const int N = 20; float ds = (t1 - t0) / float(N); vec2 od = vec2(0.0); vec3 sR = vec3(0.0), sM = vec3(0.0);
    for (int i = 0; i < N; i++) {
      vec3 p = ro + rd * (t0 + (float(i) + 0.5) * ds);
      float h = max(length(p - uC) - RE, 0.0);
      vec2 dd = exp(-h / vec2(HR, HM)) * ds; od += dd;
      vec2 g = rsi(p, uSun, RE);
      if (g.x > 0.0) continue;
      vec2 b = rsi(p, uSun, RA); float dl = b.y / 6.0; vec2 odl = vec2(0.0);
      for (int j = 0; j < 6; j++) { vec3 q = p + uSun * ((float(j) + 0.5) * dl); odl += exp(-max(length(q - uC) - RE, 0.0) / vec2(HR, HM)) * dl; }
      vec3 att = exp(-(BR * (od.x + odl.x) + BM * 1.1 * (od.y + odl.y)));
      sR += dd.x * att; sM += dd.y * att;
    }
    float mu = dot(rd, uSun); float gg = 0.76;
    float pR = 3.0 / (16.0 * 3.14159) * (1.0 + mu * mu);
    float pM = 3.0 / (8.0 * 3.14159) * ((1.0 - gg * gg) * (1.0 + mu * mu)) / ((2.0 + gg * gg) * pow(1.0 + gg * gg - 2.0 * gg * mu, 1.5));
    ins = SUNI * (sR * BR * pR + sM * BM * pM);
    trans = exp(-(BR * od.x + BM * 1.1 * od.y));
  }
  vec3 sunTrans(vec3 p){ vec2 b = rsi(p, uSun, RA); float dl = max(b.y, 0.0) / 6.0; vec2 od = vec2(0.0);
    for (int j = 0; j < 6; j++) { vec3 q = p + uSun * ((float(j) + 0.5) * dl); od += exp(-max(length(q - uC) - RE, 0.0) / vec2(HR, HM)) * dl; }
    return exp(-(BR * od.x + BM * 1.1 * od.y)); }
`;

const earthMat = () => new THREE.ShaderMaterial({
  uniforms: {uC: {value: CTR.clone()}, uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()}, uGeo: {value: GEO.clone()},
    uDay: {value: null}, uClouds: {value: null}, uPatch: {value: null}, uMask: {value: null}, uNight: {value: null}},
  depthWrite: false,
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${ATMO_GLSL}
    uniform vec3 uCam; uniform mat3 uGeo; uniform sampler2D uDay; uniform sampler2D uClouds; uniform sampler2D uPatch; uniform sampler2D uMask;
    uniform sampler2D uNight;
    varying vec3 vW;
    void main(){
      // drawn on the atmosphere shell: trace the analytic sphere (no mesh facets at the limb)
      vec3 rd = normalize(vW - uCam);
      vec2 hit = rsi(uCam, rd, RE);
      if (!(hit.x > 0.0 && hit.x < 1e8)) {
        vec3 ins0, tr0; atmo(uCam, rd, 1e9, ins0, tr0);
        gl_FragColor = vec4(ins0, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        return;
      }
      vec3 P = uCam + rd * hit.x;
      vec3 N = normalize(P - uC);
      vec3 g = uGeo * N;
      float lat = asin(clamp(g.y, -1.0, 1.0)), lon = atan(-g.z, g.x);
      vec2 uv = vec2(lon / 6.2831853 + 0.5, lat / 3.14159265 + 0.5);
      vec3 base = texture2D(uDay, uv).rgb;
      float cl = texture2D(uClouds, uv).r;
      float latd = degrees(lat), lond = degrees(lon);
      vec2 puv = vec2((lond + 94.0) / 34.0, (latd - 12.0) / 26.0);
      float m = 0.0;
      if (puv.x > 0.0 && puv.x < 1.0 && puv.y > 0.0 && puv.y < 1.0) m = texture2D(uMask, puv).r;
      base = mix(base, vec3(0.9), smoothstep(0.25, 0.9, cl) * 0.85 * (1.0 - m));
      if (m > 0.0) base = mix(base, texture2D(uPatch, puv).rgb, m);
      vec3 V = -rd, L = normalize(uSun);
      float ndl = dot(N, L);
      float lum = dot(base, vec3(0.3, 0.59, 0.11));
      float water = smoothstep(0.12, 0.05, lum) * step(base.r, base.b);
      vec3 Hh = normalize(L + V); float nh = max(dot(N, Hh), 0.0);
      float a = 0.18, a2 = a * a, dd = nh * nh * (a2 - 1.0) + 1.0;
      float spec = a2 / (3.14159 * dd * dd) * (0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0));
      vec3 lit = pow(base, vec3(1.18)) * 1.25 * smoothstep(-0.05, 0.35, ndl) * (0.25 + 0.75 * clamp(ndl * 1.6, 0.0, 1.0)) * sunTrans(P);
      lit += vec3(1.0, 0.93, 0.8) * spec * 0.9 * water * step(0.0, ndl);
      // night side: city lights (NASA Black Marble), warm sodium, fading in past the terminator
      vec3 nl = texture2D(uNight, uv).rgb;
      float city = max(dot(nl, vec3(0.3, 0.59, 0.11)) - 0.16, 0.0);
      lit += vec3(1.0, 0.72, 0.38) * city * 2.6 * (1.0 - smoothstep(-0.18, 0.02, ndl)) * (1.0 - smoothstep(0.3, 0.8, cl) * 0.6);
      vec3 ins, tr;
      atmo(uCam, rd, hit.x, ins, tr);
      gl_FragColor = vec4(lit * tr + ins, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});

// a faint star field
const starGeo = (() => {
  const n = 2600, p = new Float32Array(n * 3), s = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const u = hash(i * 1.7) * 2 - 1, a = hash(i * 9.1) * Math.PI * 2, q = Math.sqrt(1 - u * u);
    p.set([q * Math.cos(a) * 9e5, u * 9e5, q * Math.sin(a) * 9e5], i * 3);
    s[i] = Math.pow(hash(i * 3.3), 6);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('b', new THREE.BufferAttribute(s, 1));
  return g;
})();
const starMat = () => new THREE.ShaderMaterial({
  vertexShader: `attribute float b; varying float vB; void main(){ vB = b; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); gl_PointSize = 1.4 + 2.2 * b; }`,
  fragmentShader: `varying float vB; void main(){ vec2 q = gl_PointCoord * 2.0 - 1.0; float a = smoothstep(1.0, 0.0, dot(q, q)); gl_FragColor = vec4(vec3(0.75, 0.82, 1.0) * (0.18 + 0.8 * vB) * a, 1.0); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
});

// ---------- the ISS model: NASA's untextured mesh, shaded by part ----------
const shadeIss = (root: THREE.Group) => {
  const panel = new THREE.MeshStandardMaterial({color: new THREE.Color('#3a2e12'), metalness: 0.6, roughness: 0.32, emissive: new THREE.Color('#2a1a04')});
  const mod = new THREE.MeshStandardMaterial({color: new THREE.Color('#e4e0d6'), metalness: 0.15, roughness: 0.55, emissive: new THREE.Color('#202428')});
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.geometry.computeBoundingBox();
    const s = new THREE.Vector3(); m.geometry.boundingBox!.getSize(s);
    const dims = [s.x, s.y, s.z].sort((a, b) => a - b);
    m.material = dims[0] < 0.06 * dims[2] ? panel : mod;
  });
  const box = new THREE.Box3().setFromObject(root), c = new THREE.Vector3(), s = new THREE.Vector3();
  box.getCenter(c); box.getSize(s);
  root.position.sub(c);
  return {size: Math.max(s.x, s.y, s.z)};          // NASA's mesh is ~45 units across; the real truss is 109 m
};

// ---------- cameras: aim + direction + distance (+ vertical lens shift), blended in log distance ----------
type CamS = {tgt: THREE.Vector3; dir: THREE.Vector3; dist: number; up: THREE.Vector3; fov: number; sy?: number};
const camKeys = (t: number): CamS[] => {
  const dr = 0.04 * Math.sin(t * 0.31);
  const up = new THREE.Vector3(0, 1, 0);
  return [
    // 0 scale: the ISS 420 km up with the ruler to the ground, from the south-east, a little above
    {tgt: polar(0, R + 180), dir: norm(0.32 + dr, 0.22, 1), dist: lerp(1650, 1450, smooth((t - EV.scale) / 2.5)), up, fov: 40, sy: 270},
    // 1 chase: behind (west of) the launch point, above and to the south, looking east along the throws over the curve
    fromTo(polar(-0.17 + 0.03 * smooth((t - EV.throw1) / 4), R + 700).add(new THREE.Vector3(0, 0, 380)), polar(0.12, R + 230), 44, 120),
    // 2 crane: high above the arc's middle, to the south, to follow the 7.4 km/s throw over a quarter of Earth
    {tgt: CTR.clone().add(new THREE.Vector3(2600, 3300, 0)), dir: norm(0.18 + dr, 0.62, 1), dist: lerp(21000, 23000, smooth((t - EV.throw3) / 3)), up, fov: 40, sy: 60},
    // 3 orbit: the whole circle as a tilted ring around Earth; the launch point near the camera
    // near face-on to the circle, so the apple stays in view all the way round; the tilt eases while it goes
    (() => { const el = lerp(0.42, 0.22, smoother((t - EV.throw4) / 4)), az = lerp(0.12, -0.06, smoother((t - EV.throw4) / 5));
      return {tgt: CTR.clone(), dir: norm(az, el, 1), dist: lerp(38000, 41000, smooth((t - EV.throw4) / 3)), up, fov: 40, sy: 120}; })(),
  ];
};
/** a camera at `pos` looking at `tgt` (sy: lens shift of the aim point, design px) */
const fromTo = (pos: THREE.Vector3, tgt: THREE.Vector3, fov: number, sy = 0): CamS => {
  const d = pos.clone().sub(tgt);
  return {tgt, dir: d.clone().normalize(), dist: d.length(), up: pos.clone().sub(CTR).normalize(), fov, sy};
};
const blend = (a: CamS, b: CamS, k: number, lead = 0): CamS => {
  // lead > 0: the aim reaches b's target by k = lead (push-ins), so the camera never swings through the planet
  const e = smoother(k), et = lead > 0 ? smoother(k / lead) : e;
  const q = new THREE.Quaternion().setFromUnitVectors(a.dir, b.dir);
  const dir = a.dir.clone().applyQuaternion(new THREE.Quaternion().slerp(q, e));
  return {tgt: a.tgt.clone().lerp(b.tgt, et), dir, dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), e)), up: a.up.clone().lerp(b.up, e).normalize(),
    fov: lerp(a.fov, b.fov, e), sy: lerp(a.sy ?? 0, b.sy ?? 0, e)};
};
/** the push-in at the end: to the apple and the ISS flying together */
const closeCam = (apple: THREE.Vector3, phi: number): CamS => {
  const up = norm(Math.sin(phi), Math.cos(phi), 0), fwd = norm(Math.cos(phi), -Math.sin(phi), 0);
  // from behind and to the side, level with them: Earth's limb and blue air behind, black space above
  return {tgt: apple.clone().add(fwd.clone().multiplyScalar(-40)), dir: up.clone().multiplyScalar(0.45).add(fwd.clone().multiplyScalar(-0.55)).add(new THREE.Vector3(0, 0, 0.7)).normalize(),
    dist: 330, up, fov: 40, sy: 0};
};
const CLOSE = (t: number) => t < EV.scale || t >= EV.photo - 0.02;
/** frame 0 and the end: the view from beside the station, east over the limb; periodic in the reel's length (seamless loop) */
const openCam = (t: number): CamS => {
  const w = 2 * Math.PI * t / D.dur, yaw = 0.35 + 0.03 * Math.sin(w), pitch = -0.2 + 0.012 * Math.cos(w);
  const look = new THREE.Vector3(Math.cos(pitch) * Math.cos(yaw), Math.sin(pitch), -Math.cos(pitch) * Math.sin(yaw));
  const pos = P0.clone().add(new THREE.Vector3(-1, 0.2, 0.5));
  return fromTo(pos, pos.clone().add(look.multiplyScalar(1000)), 45, 0);
};
const camAt = (t: number, apple: THREE.Vector3, phi: number): CamS => {
  if (CLOSE(t)) return openCam(t);
  const K = camKeys(t);
  if (t < EV.q2) return K[0];
  if (t < EV.throw1 + 0.3) return blend(K[0], K[1], (t - EV.q2) / 0.8);
  if (t < EV.throw3 - 0.2) return K[1];
  if (t < EV.throw4) return blend(K[1], K[2], (t - (EV.throw3 - 0.2)) / 1.6);
  if (t < EV.payoff + 1.5) return blend(K[2], K[3], (t - EV.throw4) / 1.8);
  return blend(K[3], closeCam(apple, phi), (t - (EV.payoff + 1.5)) / (EV.photo - EV.payoff - 1.4), 0.3);
};
const makeCam = (s: CamS, W: number, H: number) => {
  const c = new THREE.PerspectiveCamera(s.fov, W / H, Math.max(0.05, s.dist * 0.01), 2e6);
  c.position.copy(s.tgt.clone().add(s.dir.clone().multiplyScalar(s.dist))); c.up.copy(s.up); c.lookAt(s.tgt); c.updateProjectionMatrix();
  c.projectionMatrix.elements[9] = 2 * (s.sy ?? 0) / DH;
  c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld();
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
const hidden = (p: THREE.Vector3, o: THREE.Vector3) => {
  const d = p.clone().sub(o), L = d.length(); d.normalize();
  const oc = o.clone().sub(CTR), b = oc.dot(d), c = oc.lengthSq() - (R - 2) * (R - 2), disc = b * b - c;
  if (disc < 0) return false;
  const t0 = -b - Math.sqrt(disc);
  return t0 > 0 && t0 < L;
};

/** space light for the close-up: black sky, a bright Earth below (blue-white), the sun up and to the left */
const SpaceEnv: React.FC = () => {
  const {gl, scene} = useThree();
  React.useMemo(() => {
    const c = document.createElement('canvas'); c.width = 512; c.height = 256;
    const g = c.getContext('2d')!;
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#000000'); gr.addColorStop(0.5, '#02040a'); gr.addColorStop(0.56, '#9fd0ff'); gr.addColorStop(0.7, '#5f8fc4'); gr.addColorStop(1, '#2f5d8c');
    g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
    const sg = g.createRadialGradient(90, 70, 0, 90, 70, 26); sg.addColorStop(0, '#ffffff'); sg.addColorStop(1, 'rgba(255,240,220,0)');
    g.fillStyle = sg; g.fillRect(0, 0, 512, 256);
    const tex = new THREE.CanvasTexture(c); tex.mapping = THREE.EquirectangularReflectionMapping; tex.colorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromEquirectangular(tex).texture;
  }, [gl, scene]);
  return null;
};
/** frame 0 and the end: the scanned apple floating in sunlight beside the station (true size, ~400 m behind), Earth below
 * (drawn by the Earth layer underneath). Everything periodic in the reel's length, so the end matches frame 0. */
const CloseUp: React.FC<{t: number; apple: THREE.Group; iss: THREE.Group; part: 'apple' | 'iss'}> = ({t, apple, iss, part}) => {
  const {camera} = useThree();
  const w = 2 * Math.PI * t / D.dur;
  const c = camera as THREE.PerspectiveCamera;
  c.fov = 45; c.near = 0.05; c.far = 5000; c.position.set(0.012 * Math.sin(w), 0.004 * Math.cos(w), 0.33); c.lookAt(0, -0.012, 0); c.updateProjectionMatrix();
  return (
    <>
      <SpaceEnv />
      <ambientLight intensity={0.12} />
      <directionalLight position={[-2.0, 2.0, 1.6]} intensity={7.5} color="#fff1dc" />
      <directionalLight position={[2.4, 1.2, -2.0]} intensity={6.0} color="#fff6ee" />
      <directionalLight position={[0.4, -3, 1.4]} intensity={2.0} color="#9cc8ff" />
      {part === 'apple' && <group rotation={[0.35 + 0.18 * Math.sin(w), w, 0.25 * Math.sin(w + 1)]}>
        <group position={[0, -0.0425, 0]}><primitive object={apple} /></group>
      </group>}
      {part === 'iss' && <group position={[-70, 18, -620]} rotation={[0.45, 0.75 + 0.05 * Math.sin(w), 0.12]} scale={109 / 45}>
        <primitive object={iss} />
      </group>}
    </>
  );
};

const APPLE_KM = 55;                                   // the apple drawn 55 km across (enlarged, said on screen)

export const IssFallingReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const day = useTex('gtr_earth.jpg');
  const clouds = useTex('sf_clouds.jpg', false);
  const patch = useTex('if_modis.jpg');
  const mask = useTex('if_modis_mask.png', false);
  const night = useTex('if_night.jpg');
  const issG = useGltf('if_iss.glb');
  const appleG = useGltf('if_apple/apple.gltf');
  const earth = React.useMemo(earthMat, []);
  const stars = React.useMemo(starMat, []);
  const shell = React.useMemo(() => new THREE.SphereGeometry(1, 512, 256), []);
  const issInfo = React.useMemo(() => (issG ? shadeIss(issG) : null), [issG]);
  const issC = React.useMemo(() => (issG && issInfo ? issG.clone(true) : null), [issG, issInfo]);
  const appleC = React.useMemo(() => {
    const a = appleG ? appleG.clone(true) : null;
    // its own material copy, with the environment's bright Earth band toned down in the gloss
    a?.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { const mm = (m.material as THREE.MeshStandardMaterial).clone(); mm.envMapIntensity = 0.55; m.material = mm; } });
    return a;
  }, [appleG]);
  if (!day || !clouds || !patch || !mask || !night || !issG || !appleG || !issInfo || !issC || !appleC) return null;

  const space = true;
  const close = CLOSE(t);
  const live = TH.reduce((j, th, i) => (t >= th.at - 0.5 ? i : j), 0);
  const cur = throwAt(TH[live], t);
  const applePos = polar(cur.phi, cur.r);
  const cam = makeCam(camAt(t, applePos, cur.phi), W, H);
  earth.uniforms.uCam.value.copy(cam.position); earth.uniforms.uDay.value = day; earth.uniforms.uClouds.value = clouds;
  earth.uniforms.uPatch.value = patch; earth.uniforms.uMask.value = mask; earth.uniforms.uNight.value = night;

  // the apple: shown from q2 (ready on the tower top); on each crash it is gone until the next throw
  const crashed = TH[live].phi_land !== null && t > TH[live].end;
  const appleOn = t >= EV.q2 + 0.2 && !crashed && !close;
  const appleScale = APPLE_KM / 0.097;
  // the ISS: the scale shot (at its true height), then riding the same circle as the last apple, just behind it
  const issPhi = t < EV.q2 + 0.3 ? 0.0 : cur.phi - 0.009;          // riding the same circle ~80 km behind the apple
  const issOn = !close && (t < EV.q2 + 0.3 || (live === 3 && t > EV.payoff + 0.2));
  const issPos = polar(issPhi, RI);
  const issUp = norm(Math.sin(issPhi), Math.cos(issPhi), 0), issF = norm(Math.cos(issPhi), -Math.sin(issPhi), 0);
  const issBasis = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, 1), issUp, issF.clone().negate());
  const issScale = 40 / issInfo.size;                 // drawn ~32 km across (the real truss is 109 m)

  // ---------------- 2D overlay ----------------
  const ov: React.ReactNode[] = [];
  if (!close) {
    const camPos = cam.position;
    const pathSvg: React.ReactNode[] = [];
    TH.forEach((th, j) => {
      if (t < th.at) return;
      const u = throwAt(th, t);
      const n = Math.max(1, Math.floor(u.idx));
      const old = j < live;
      const col = j === 3 ? C.ICE : C.GOLD;
      // the path, segment by segment: hidden behind Earth, nearer = thicker
      let prev: ReturnType<typeof proj> | null = null, prevVis = false;
      const step = Math.max(1, Math.floor(n / 160));
      for (let i = 0; i <= n + step - 1; i += step) {
        const ii = Math.min(i, n);
        const q = ii >= n ? polar(u.phi, u.r) : polar(th.path[ii][0], th.path[ii][1]);
        const s = proj(q, cam), vis = s.front && !hidden(q, camPos);
        if (prev && vis && prevVis) {
          const w = Math.min(14, Math.max(j === 3 ? 6 : old ? 3.5 : 2.6, 2600 / Math.max(1, (s.depth + prev.depth) / 2)));
          const fade = old ? 0.72 : 0.45 + 0.55 * (ii / n);
          pathSvg.push(<line key={`${j}-${ii}`} x1={prev.x * k} y1={prev.y * k} x2={s.x * k} y2={s.y * k} stroke={col} strokeWidth={w * k} strokeLinecap="round" opacity={fade} />);
        }
        prev = s; prevVis = vis;
        if (ii >= n) break;
      }
      // the crash: a flash, a ring spreading over the ground in perspective, a glowing scar left behind
      if (th.phi_land !== null && t > th.end - 0.02) {
        const q = t - th.end, cp = polar(th.phi_land, R), s = proj(cp, cam);
        if (s.front && !hidden(cp, camPos)) {
          const fl = Math.exp(-q * 5) * smooth(q / 0.03);
          const ringR = 40 + 520 * (1 - Math.exp(-q * 2.2));
          const N0 = norm(Math.sin(th.phi_land), Math.cos(th.phi_land), 0), E0 = norm(Math.cos(th.phi_land), -Math.sin(th.phi_land), 0), S0 = new THREE.Vector3(0, 0, 1);
          let ring = '';
          for (let a = 0; a <= 48; a++) {
            const ang = a / 48 * Math.PI * 2;
            const rp = cp.clone().add(E0.clone().multiplyScalar(Math.cos(ang) * ringR)).add(S0.clone().multiplyScalar(Math.sin(ang) * ringR)).add(N0.clone().multiplyScalar(2));
            const rs = proj(rp, cam);
            ring += `${a ? 'L' : 'M'}${(rs.x * k).toFixed(1)},${(rs.y * k).toFixed(1)} `;
          }
          pathSvg.push(<g key={`c${j}`}>
            <path d={ring} fill="none" stroke={C.HOT} strokeWidth={4 * k} opacity={0.9 * Math.exp(-q * 1.6)} />
            <circle cx={s.x * k} cy={s.y * k} r={(10 + 240 * fl) * k} fill="url(#ifflare)" opacity={Math.min(1, fl * 1.4)} />
            <circle cx={s.x * k} cy={s.y * k} r={9 * k} fill={C.HOT} opacity={0.85} />
            <circle cx={s.x * k} cy={s.y * k} r={4 * k} fill="#ffe0b0" />
          </g>);
        }
      }
    });
    // the scale ruler: from the ground under the ISS up to it, a gold marker rising with the counter
    let ruler: React.ReactNode = null;
    const rO = win(t, EV.scale + 0.1, EV.q2 - 0.1, 0.25);
    if (rO > 0.01) {
      const g0 = proj(polar(0, R), cam), g1 = proj(P0, cam);
      const mk = smoother((t - EV.scale - 0.15) / 1.2), m = {x: lerp(g0.x, g1.x, mk), y: lerp(g0.y, g1.y, mk)};
      ruler = <g opacity={rO}>
        <line x1={g0.x * k} y1={g0.y * k} x2={g1.x * k} y2={g1.y * k} stroke="#ffffff" strokeWidth={3 * k} opacity={0.75} />
        {[0, 0.25, 0.5, 0.75, 1].map((f) => <line key={f} x1={(lerp(g0.x, g1.x, f) - 14) * k} y1={lerp(g0.y, g1.y, f) * k} x2={(lerp(g0.x, g1.x, f) + 14) * k} y2={lerp(g0.y, g1.y, f) * k} stroke="#ffffff" strokeWidth={3 * k} opacity={0.75} />)}
        <circle cx={m.x * k} cy={m.y * k} r={30 * k} fill="url(#ifflare)" />
        <circle cx={m.x * k} cy={m.y * k} r={9 * k} fill={C.GOLD} />
      </g>;
      const lo = smooth((t - EV.scale - 0.3) / 0.3) * rO;
      ov.push(<div key="isslab" style={{position: 'absolute', left: (g1.x + 60) * k, top: g1.y * k, transform: 'translateY(-50%)', opacity: lo, fontFamily: LAB, fontWeight: 600,
        fontSize: 46 * k, color: C.INK, whiteSpace: 'nowrap', textShadow: '0 2px 10px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.6)'}}>ISS · 420 km up</div>);
    }
    // the apple's glow (small in the wide shots), the tower, the payoff ring where the circle closes
    const ap = proj(applePos, cam);
    const apVis = appleOn && ap.front && !hidden(applePos, camPos);
    const tTop = proj(P0, cam), tBot = proj(polar(0, R), cam);
    const towerO = smooth((t - EV.q2) / 0.4) * (1 - smooth((t - EV.payoff - 1.2) / 0.6));
    const bq = t - EV.payoff, be = 1 - Math.pow(1 - clamp01(bq / 1.0), 3);
    ov.unshift(
      <svg key="orb" width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <filter id="ifglow2"><feGaussianBlur stdDeviation={14 * k} /></filter>
          <radialGradient id="ifflare"><stop offset="0" stopColor="#ffffff" stopOpacity="1" /><stop offset="0.25" stopColor="#FFE2A8" stopOpacity="0.85" /><stop offset="1" stopColor="#FFB13B" stopOpacity="0" /></radialGradient>
          <radialGradient id="ifapple"><stop offset="0" stopColor="#fff1e0" stopOpacity="0.95" /><stop offset="0.3" stopColor="#ff6a3d" stopOpacity="0.5" /><stop offset="1" stopColor="#ff6a3d" stopOpacity="0" /></radialGradient>
        </defs>
        {towerO > 0.01 && tTop.front && <line x1={tBot.x * k} y1={tBot.y * k} x2={tTop.x * k} y2={tTop.y * k} stroke="#dfe8f2"
          strokeWidth={Math.max(2, Math.min(6, 3200 / Math.max(1, tTop.depth))) * k} opacity={0.85 * towerO} />}
        <g filter="url(#ifglow2)" opacity={0.55}>{pathSvg}</g>
        <g>{pathSvg}</g>
        {ruler}
        {apVis && <circle cx={ap.x * k} cy={ap.y * k} r={Math.max(live === 3 ? 48 : 26, Math.min(120, 46000 / Math.max(1, ap.depth))) * k} fill="url(#ifapple)" />}
        {bq > -0.05 && bq < 1.4 && <g>
          <circle cx={tTop.x * k} cy={tTop.y * k} r={(30 + 380 * be) * k} fill="none" stroke={C.ICE} strokeWidth={(12 * (1 - be) + 1.5) * k} opacity={0.95 * (1 - be)} />
          <circle cx={tTop.x * k} cy={tTop.y * k} r={(20 + 190 * be) * k} fill="none" stroke="#ffffff" strokeWidth={4 * k} opacity={0.8 * (1 - be)} />
          <circle cx={tTop.x * k} cy={tTop.y * k} r={200 * k} fill="url(#ifflare)" opacity={Math.exp(-Math.max(0, bq) * 3) * smooth((bq + 0.05) / 0.05)} />
        </g>}
      </svg>);
    const noteO = win(t, EV.q2 + 0.4, EV.photo - 0.2, 0.3);
    if (noteO > 0.01) ov.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1446 * k, opacity: 0.85 * noteO, fontFamily: LAB, fontWeight: 600,
      fontSize: 36 * k, color: '#D5DEE8', letterSpacing: 1 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.9)', background: 'rgba(0,6,16,0.55)',
      padding: `${4 * k}px ${16 * k}px`, borderRadius: 10 * k}}>imagined tower · not to scale · sped up</div>);
  }

  const flash = Math.exp(-Math.pow((t - (EV.photo - 0.02)) / 0.09, 2)) + 0.8 * Math.exp(-Math.pow((t - (EV.scale - 0.03)) / 0.07, 2));
  let shake = 0;
  for (const th of TH) if (th.phi_land !== null) { const q = t - th.end; if (q > 0 && q < 0.4) shake += 9 * Math.exp(-q * 12) * Math.sin(q * 70); }

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {space && (
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${shake * k}px)`}}>
          <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.95}}>
            <Rig c={cam} />
            <color attach="background" args={['#000000']} />
            <points geometry={starGeo} material={stars} renderOrder={0} frustumCulled={false} />
            <mesh geometry={shell} material={earth} position={CTR} scale={R + 100} renderOrder={1} />
            <ambientLight intensity={0.18} />
            <directionalLight position={SUN.clone().multiplyScalar(1e5).toArray()} intensity={3.4} color="#fff3e2" />
            <directionalLight position={SUN.clone().multiplyScalar(-1e5).add(new THREE.Vector3(0, 0, 4e4)).toArray()} intensity={0.35} color="#6f8fd0" />
            {appleOn && <group position={applePos} rotation={[0.3 + t * 2.1, t * 1.3, 0.2]} scale={appleScale} renderOrder={5}>
              <group position={[0, -0.0425, 0]}><primitive object={appleG} /></group>
            </group>}
            {issOn && <group position={issPos} quaternion={new THREE.Quaternion().setFromRotationMatrix(issBasis)} scale={issScale} renderOrder={5}>
              <primitive object={issG} />
            </group>}
          </ThreeCanvas>
        </div>
      )}
      {space && <div style={{position: 'absolute', inset: 0, transform: `translateY(${shake * k}px)`}}>{ov}</div>}
      {/* the close-up: the station behind, out of focus (a real lens at this distance), then the apple, sharp */}
      {close && <div style={{position: 'absolute', inset: 0, filter: `blur(${(7 * k).toFixed(1)}px)`, opacity: 0.9}}>
        <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2}}>
          <CloseUp t={t} apple={appleC} iss={issC} part="iss" />
        </ThreeCanvas>
      </div>}
      {close && <div style={{position: 'absolute', inset: 0}}>
        <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.3}}>
          <CloseUp t={t} apple={appleC} iss={issC} part="apple" />
        </ThreeCanvas>
      </div>}
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 52%, #ffffff 0%, #eaf6ff 45%, #bfe3ff 100%)', opacity: Math.min(0.95, flash)}} />}
    </AbsoluteFill>
  );
};
