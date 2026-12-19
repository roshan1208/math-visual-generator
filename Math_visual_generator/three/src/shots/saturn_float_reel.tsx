/** saturn_float reel hero (vertical 1080x1920): "Sink or float?" Every planet dropped into one sunlit ocean (REELS_PLANS #26).
 * An over-under (split-level) camera sits exactly at the waterline: everything above y = 0 is air (physical sky, sun),
 * everything below is water (depth falloff, caustics, light shafts, bubbles), so one pass draws both halves and the
 * waterline is the horizon. A lens shift puts that line at design y = HY.
 * World unit = 1,000 km; every planet at its true size (NASA fact sheet radii; Jupiter and Saturn oblate).
 * Motion: reels/saturn_float/bake.py -> data/saturn_float.json (buoyancy + drag + wave damping, one g and Cd for all).
 * Before its release each planet is lowered into view and hangs (stylised); splashes and bubbles are stylised.
 * Times come from shots.json events (vars) and the bake. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {HeroCtx} from '../kit/heroes';
import SF from './data/saturn_float.json';

type PN = 'earth' | 'venus' | 'mars' | 'mercury' | 'jupiter' | 'neptune' | 'uranus' | 'saturn';
type PRec = {rho: number; a: number; c: number; x: number; cam: string; release: number; hit: number; under: number | null; v_hit: number; z: number[];
  pop?: number; turn?: number};
const PL = SF.planets as unknown as Record<PN, PRec>;
const ORDER: PN[] = ['earth', 'venus', 'mars', 'mercury', 'jupiter', 'neptune', 'uranus', 'saturn'];
const NAME: Record<PN, string> = {earth: 'EARTH', venus: 'VENUS', mars: 'MARS', mercury: 'MERCURY', jupiter: 'JUPITER', neptune: 'NEPTUNE',
  uranus: 'URANUS', saturn: 'SATURN'};
const TEX: Record<PN, string> = {earth: 'sf_earth.jpg', venus: 'sf_venus.jpg', mars: 'sf_mars.jpg', mercury: 'sf_mercury.jpg', jupiter: 'sf_jupiter.jpg',
  neptune: 'sf_neptune.jpg', uranus: 'sf_uranus.jpg', saturn: 'sf_saturn.jpg'};
// a faint limb haze per planet (thick atmospheres only), linear-ish RGB
const HAZE: Record<PN, [number, number, number, number]> = {earth: [0.35, 0.6, 1.0, 0.7], venus: [1.0, 0.9, 0.7, 0.5], mars: [1.0, 0.7, 0.5, 0.2],
  mercury: [0, 0, 0, 0], jupiter: [1.0, 0.92, 0.8, 0.35], neptune: [0.45, 0.65, 1.0, 0.6], uranus: [0.6, 0.95, 1.0, 0.6], saturn: [1.0, 0.92, 0.75, 0.35]};
const SPIN: Record<PN, number> = {earth: 0.25, venus: -0.04, mars: 0.24, mercury: 0.02, jupiter: 0.55, neptune: 0.37, uranus: -0.35, saturn: 0.5};

const C = {INK: '#FFFFFF', DIM: '#BFE3F2', GOLD: '#FFC94A', DEEP: '#04324F'};
const HEAD = "'Arial Rounded MT Bold', 'Segoe UI', sans-serif";
const SUB = "Candara, 'Segoe UI', sans-serif";
const DW = 1080, DH = 1920;
const HY = 1060;                                        // the waterline on screen (design px)
const FOV = 30;
const TANH = Math.tan(FOV * Math.PI / 360);
const SUN = new THREE.Vector3(-0.55, 0.62, 0.56).normalize();
const G = SF.g;
const RING_IN = SF.ring_km[0] / SF.km_per_unit, RING_OUT = SF.ring_km[1] / SF.km_per_unit;
const SAT_TILT = 0.36;                                  // rad: the north pole leans toward the camera so the rings' lit face shows

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);

/** Planet centre height (world units above the water) at reel time t: lowered into view, hangs, then the baked fall. */
const LOWER: Record<PN, number> = {earth: 0.4, venus: 0.42, mars: 0.4, mercury: 0.32, jupiter: 0.9, neptune: 0.45, uranus: 0.5, saturn: 1.0};
const HANG: Record<PN, number> = {earth: PL.earth.release, venus: 0.08, mars: 0.08, mercury: 0.06, jupiter: 0.1, neptune: 0.1, uranus: 0.1, saturn: 0.38};
const zAt = (n: PN, t: number, ppu: number) => {
  const p = PL[n], i = (t - p.release) * SF.hz;
  if (i >= 0) {
    const i0 = Math.floor(i);
    if (i0 >= p.z.length - 1) return p.z[p.z.length - 1];
    return lerp(p.z[i0], p.z[i0 + 1], i - i0);
  }
  // before release: lowered in from above the frame on an ease-out, then a small sway while it hangs
  const t1 = p.release - HANG[n], t0 = t1 - LOWER[n];
  const off = (HY + 2.2 * p.a * ppu) / ppu;
  const sway = 0.035 * p.c * Math.sin(Math.PI * clamp01((t - t1) / HANG[n]));     // one small lift while held, zero at release
  return p.z[0] + off * (1 - easeOut((t - t0) / LOWER[n])) + (t > t1 ? sway : 0);
};
const shown = (n: PN, t: number) => t > PL[n].release - HANG[n] - LOWER[n] - 0.02 || n === 'earth';

// ---------- camera: at the waterline, level, with a vertical lens shift ----------
type View = {cx: number; ppu: number; roll: number; sx: number; sy: number};
const distOf = (ppu: number) => (DH / 2) / (ppu * TANH);
const Rig: React.FC<{v: View}> = ({v}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  const D = distOf(v.ppu);
  c.fov = FOV; c.near = Math.max(0.5, D * 0.02); c.far = 2.0e6;
  c.position.set(v.cx + v.sx / v.ppu, 0, D);
  c.up.set(Math.sin(v.roll), Math.cos(v.roll), 0);
  c.lookAt(v.cx + v.sx / v.ppu, 0, 0);
  c.updateProjectionMatrix();
  // shift: a point on the camera's level plane lands at design y = HY (+ shake)
  c.projectionMatrix.elements[9] = 2 * (HY + v.sy) / DH - 1;
  c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  c.updateMatrixWorld();
  return null;
};
/** World -> design px with the same lens shift (labels). */
const toScreen = (p: THREE.Vector3, v: View) => {
  const D = distOf(v.ppu), dz = D - p.z;
  const s = (DH / 2) / (dz * TANH);
  return {x: DW / 2 + (p.x - v.cx - v.sx / v.ppu) * s, y: HY + v.sy - p.y * s};
};

// ---------- assets ----------
const useTex = (file: string, srgb = true) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8; t.wrapS = THREE.RepeatWrapping; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// ---------- shared GLSL: the water seen from the camera (gradient + light from the surface) ----------
const WATER_GLSL = `
  uniform vec3 uSun; uniform float uT; uniform float uL;        // uL: the scene's length scale (camera distance)
  vec3 waterCol(vec3 d){
    float m = clamp(-d.y, 0.0, 1.0);
    vec3 top = vec3(0.16, 0.62, 0.74), mid = vec3(0.025, 0.25, 0.42), deep = vec3(0.006, 0.065, 0.15);
    vec3 c = mix(top, mid, smoothstep(0.0, 0.06, m));
    c = mix(c, deep, smoothstep(0.04, 0.26, m));
    float sunSide = max(dot(normalize(d.xz + 1e-5), normalize(uSun.xz)), 0.0);
    c *= 0.9 + 0.35 * sunSide * (1.0 - smoothstep(0.0, 0.2, m));
    return c;
  }
  float caustic(vec2 p, float t){
    vec2 q = p; float c = 0.0;
    for (int i = 0; i < 3; i++) {
      float fi = float(i);
      q = vec2(q.x + 0.55 * sin(q.y * 1.7 + t * 0.9 + fi * 2.1), q.y + 0.55 * sin(q.x * 1.3 - t * 0.7 + fi * 1.7));
      c += abs(sin(q.x * 2.1) * sin(q.y * 2.1));
    }
    return pow(clamp(1.0 - c / 3.0, 0.0, 1.0), 5.0) * 4.0;
  }
  // light reaching depth y (< 0): red goes first
  vec3 depthLight(float y){ float d = max(-y, 0.0) / (0.16 * uL); return exp(-d * vec3(2.6, 0.75, 0.42)); }
  vec3 underwater(vec3 lit, vec3 alb, vec3 N, vec3 W, vec3 cam){
    vec3 dir = normalize(W - cam);
    float dist = length(W - cam);
    float ndl = max(dot(N, uSun), 0.0);
    vec3 c = lit * depthLight(W.y);
    c += alb * vec3(0.55, 0.95, 1.0) * caustic(W.xz / (0.028 * uL) + W.y / (0.05 * uL), uT * 1.3) * ndl * 0.45 * depthLight(W.y * 1.4);
    c += alb * vec3(0.03, 0.16, 0.22) * (0.5 + 0.5 * N.y);    // blue light scattered down from the surface
    float f = 1.0 - exp(-dist / (4.2 * uL));
    return mix(c, waterCol(dir), clamp(f, 0.0, 1.0));
  }
`;

// ---------- the sky above the waterline: deep blue overhead to a pale sea horizon, the sun's glow, soft fair-weather cloud ----------
const skyMat = () => new THREE.ShaderMaterial({
  uniforms: {uSun: {value: SUN.clone()}, uT: {value: 0}},
  vertexShader: `varying vec3 vD; void main(){ vD = (modelMatrix * vec4(position, 0.0)).xyz;
    gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform vec3 uSun; uniform float uT; varying vec3 vD;
    float h21(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
    vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
    void main(){
      vec3 d = normalize(vD);
      if (d.y < 0.0) discard;
      float e = asin(clamp(d.y, 0.0, 1.0));
      vec3 hor = lin(vec3(0.80, 0.91, 0.97)), mid = lin(vec3(0.40, 0.69, 0.92)), top = lin(vec3(0.16, 0.45, 0.82));
      vec3 c = mix(hor, mid, smoothstep(0.0, 0.09, e));
      c = mix(c, top, smoothstep(0.07, 0.30, e));
      float sd = max(dot(d, normalize(uSun)), 0.0);
      c += lin(vec3(1.0, 0.93, 0.78)) * (pow(sd, 6.0) * 0.35 + pow(sd, 40.0) * 0.4);
      // a low band of soft cumulus over the horizon (projected on a cloud deck), drifting
      vec2 q = d.xz / (d.y + 0.035) * 0.9 + vec2(uT * 0.02, 0.0);
      float cl = smoothstep(0.52, 0.78, fbm(q * 1.6)) * smoothstep(0.0, 0.025, e) * (1.0 - smoothstep(0.05, 0.16, e));
      vec3 cc = lin(vec3(1.0, 0.99, 0.97)) * (0.9 + 0.25 * sd) - lin(vec3(0.25, 0.22, 0.2)) * (1.0 - fbm(q * 3.0 + 3.0)) * 0.5;
      c = mix(c, cc, cl * 0.85);
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide, depthWrite: false,
});

// ---------- the sea below the waterline: a far bowl ----------
const bowlMat = () => new THREE.ShaderMaterial({
  uniforms: {uSun: {value: SUN.clone()}, uT: {value: 0}, uL: {value: 100}},
  vertexShader: `varying vec3 vD; void main(){ vD = (modelMatrix * vec4(position, 0.0)).xyz;
    gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }`,
  fragmentShader: `${WATER_GLSL}
    varying vec3 vD;
    void main(){
      vec3 d = normalize(vD);
      if (d.y > 0.0) discard;
      vec3 c = waterCol(d);
      // just under the surface: the silvery underside (total internal reflection), rippling
      float m = -d.y;
      float rip = 0.5 + 0.5 * sin(d.x * 140.0 + uT * 2.3 + sin(d.x * 37.0 - uT * 1.1) * 2.0);
      c += vec3(0.55, 0.85, 0.95) * (1.0 - smoothstep(0.0, 0.012, m)) * (0.55 + 0.45 * rip);
      gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide, depthWrite: false,
});

// ---------- light shafts: screen-space rays fanning down from the surface (drawn over everything below the line) ----------
const shaftMat = () => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uHy: {value: 0.5}, uO: {value: 1}, uAsp: {value: DW / DH}},
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }`,
  fragmentShader: `uniform float uT; uniform float uHy; uniform float uO; uniform float uAsp; varying vec2 vUv;
    float n1(float x){ float i = floor(x), f = fract(x); float a = fract(sin(i * 91.7) * 43758.5), b = fract(sin((i + 1.0) * 91.7) * 43758.5);
      return mix(a, b, f * f * (3.0 - 2.0 * f)); }
    void main(){
      float y = vUv.y;                                  // 0 bottom .. 1 top
      if (y > uHy) discard;
      vec2 src = vec2(0.18, 1.35);                      // rays converge on the refracted sun, above the frame, left
      vec2 d = vec2((vUv.x - src.x) * uAsp, y - src.y);
      float ang = atan(d.x, -d.y);
      float r = n1(ang * 60.0 + uT * 0.35) * n1(ang * 23.0 - uT * 0.22 + 4.0);
      r = pow(r, 2.2);
      float depth = (uHy - y) / uHy;
      float a = r * (1.0 - smoothstep(0.0, 0.95, depth)) * smoothstep(0.0, 0.03, uHy - y) * 0.9 * uO;
      gl_FragColor = vec4(vec3(0.62, 0.92, 1.0) * a, 0.0);
    }`,
  transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending,
});

// ---------- planets ----------
const planetMat = (haze: [number, number, number, number]) => new THREE.ShaderMaterial({
  uniforms: {uMap: {value: null}, uClouds: {value: null}, uHasClouds: {value: 0}, uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()},
    uT: {value: 0}, uL: {value: 100}, uHaze: {value: new THREE.Vector4(...haze)}, uFoam: {value: 0}, uA: {value: 1},
    uRingTex: {value: null}, uRing: {value: 0}, uRingN: {value: new THREE.Vector3(0, 1, 0)}, uCtr: {value: new THREE.Vector3()},
    uRin: {value: RING_IN}, uRout: {value: RING_OUT}, uSpec: {value: 0}},
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    void main(){ vUv = uv; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz;
      gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${WATER_GLSL}
    uniform sampler2D uMap; uniform sampler2D uClouds; uniform float uHasClouds; uniform vec3 uCam; uniform vec4 uHaze; uniform float uFoam;
    uniform float uA; uniform sampler2D uRingTex; uniform float uRing; uniform vec3 uRingN; uniform vec3 uCtr; uniform float uRin; uniform float uRout;
    uniform float uSpec;
    varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    float h21(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
    void main(){
      vec3 N = normalize(vN), V = normalize(uCam - vW), L = normalize(uSun);
      vec3 alb = texture2D(uMap, vUv).rgb;
      if (uHasClouds > 0.5) { float cl = texture2D(uClouds, vUv).r; alb = mix(alb, vec3(0.92), smoothstep(0.3, 0.95, cl) * 0.7); }
      float ndl = dot(N, L);
      float lamb = max(ndl, 0.0);
      // Saturn: the rings' shadow on the globe
      float sh = 1.0;
      if (uRing > 0.5) {
        float dn = dot(L, uRingN);
        if (abs(dn) > 1e-3) {
          float s = dot(uCtr - vW, uRingN) / dn;
          if (s > 0.0) { float r = length(vW + L * s - uCtr); if (r > uRin && r < uRout) sh = 1.0 - 0.8 * texture2D(uRingTex, vec2((r - uRin) / (uRout - uRin), 0.5)).a; }
        }
      }
      vec3 sky = vec3(0.32, 0.48, 0.75) * (0.55 + 0.45 * N.y);
      vec3 sea = vec3(0.10, 0.30, 0.38) * max(-N.y, 0.0);        // the bright sea below lights the planet's underside
      vec3 lit = alb * (vec3(1.0, 0.96, 0.9) * 3.0 * lamb * sh + sky * 0.5 + sea * 0.6);
      // ocean glint (Earth only)
      if (uSpec > 0.0) { vec3 Hh = normalize(L + V); float lum = dot(texture2D(uMap, vUv).rgb, vec3(0.3, 0.6, 0.1));
        lit += vec3(1.0, 0.95, 0.85) * pow(max(dot(N, Hh), 0.0), 60.0) * 1.2 * uSpec * (1.0 - smoothstep(0.05, 0.2, lum)) * step(0.0, ndl); }
      // limb haze for thick atmospheres
      float rim = pow(1.0 - max(dot(N, V), 0.0), 3.0);
      lit += uHaze.rgb * rim * uHaze.a * (0.25 + 1.2 * smoothstep(-0.2, 0.6, ndl));
      vec3 col;
      if (vW.y >= 0.0) {
        col = lit;
        // foam collar where it cuts the water (splash-white, broken by noise)
        float band = 0.05 * uL * 0.06;
        float fz = 1.0 - smoothstep(0.0, band * (0.6 + 0.8 * vn(vW.xz / band * 0.7 + uT * 2.0)), vW.y);
        col = mix(col, vec3(1.6, 1.7, 1.75) * (0.6 + 0.4 * lamb), fz * uFoam * 0.9);
      } else {
        col = underwater(lit, alb, N, vW, uCam);
        // a thin bright line right under the surface (light skimming the wet edge)
        float band = 0.004 * uL;
        col += vec3(0.6, 0.9, 1.0) * (1.0 - smoothstep(0.0, band, -vW.y)) * 0.5 * uFoam;
      }
      gl_FragColor = vec4(col, uA);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true,
});

// ---------- Saturn's rings: colour + alpha from the ring map, lit both sides, shadowed by the globe ----------
const ringMat = () => new THREE.ShaderMaterial({
  uniforms: {uTex: {value: null}, uSun: {value: SUN.clone()}, uCam: {value: new THREE.Vector3()}, uT: {value: 0}, uL: {value: 100},
    uCtr: {value: new THREE.Vector3()}, uA: {value: 60}, uCpol: {value: 54}, uRin: {value: RING_IN}, uRout: {value: RING_OUT}, uPole: {value: new THREE.Vector3(0, 1, 0)}},
  vertexShader: `varying vec3 vL; varying vec3 vW; void main(){ vL = position; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${WATER_GLSL}
    uniform sampler2D uTex; uniform vec3 uCam; uniform vec3 uCtr; uniform float uA; uniform float uCpol; uniform float uRin; uniform float uRout; uniform vec3 uPole;
    varying vec3 vL; varying vec3 vW;
    void main(){
      float r = length(vL.xy);
      float u = (r - uRin) / (uRout - uRin);
      if (u < 0.0 || u > 1.0) discard;
      vec4 tx = texture2D(uTex, vec2(u, 0.5));
      vec3 L = normalize(uSun);
      // the globe's shadow: does the ray to the sun hit the (oblate) planet?
      vec3 p = vW - uCtr;
      vec3 e = vec3(1.0 / uA, 1.0 / uCpol, 1.0 / uA);
      // work in the planet's frame (pole = uPole): squash along the pole
      vec3 ax = normalize(cross(uPole, vec3(0.0, 0.0, 1.0))); vec3 az = cross(ax, uPole);
      vec3 P = vec3(dot(p, ax), dot(p, uPole), dot(p, az)) * e; vec3 D = vec3(dot(L, ax), dot(L, uPole), dot(L, az)) * e;
      float b = dot(P, D), c = dot(P, P) - 1.0, disc = b * b - dot(D, D) * c;
      float shadow = (disc > 0.0 && b < 0.0) ? 0.08 : 1.0;
      float lit = 0.35 + 0.65 * abs(dot(L, uPole));
      vec3 col = tx.rgb * vec3(1.0, 0.96, 0.88) * 2.4 * lit * shadow + tx.rgb * vec3(0.3, 0.42, 0.6) * 0.35;
      float a = tx.a;
      if (vW.y < 0.0) col = underwater(col, tx.rgb, uPole, vW, uCam);
      gl_FragColor = vec4(col, a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true, side: THREE.DoubleSide, depthWrite: false,
});

// ---------- droplets (air) and bubbles (water): one point cloud each, filled on the CPU per frame ----------
const MAXD = 16000, MAXB = 7000;
const dropMat = (bubble: boolean) => new THREE.ShaderMaterial({
  uniforms: {uProj: {value: 1}, uSun: {value: SUN.clone()}, uT: {value: 0}, uL: {value: 100}},
  vertexShader: `attribute float size; attribute float alpha; varying float vA; varying float vY; varying vec3 vW; uniform float uProj;
    void main(){ vA = alpha; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vY = w.y; vec4 mv = viewMatrix * w;
      gl_Position = projectionMatrix * mv; gl_PointSize = max(1.5, 2.0 * size * uProj / -mv.z); }`,
  fragmentShader: `${WATER_GLSL}
    varying float vA; varying float vY; varying vec3 vW;
    void main(){
      vec2 q = gl_PointCoord * 2.0 - 1.0; float r2 = dot(q, q); if (r2 > 1.0) discard;
      ${bubble ? `
      if (vY > 0.0) discard;
      float rim = smoothstep(0.55, 0.95, r2) * (1.0 - smoothstep(0.95, 1.0, r2));
      float hl = smoothstep(0.25, 0.0, length(q - vec2(-0.35, 0.4)));
      vec3 c = vec3(0.75, 0.95, 1.0) * (rim * 0.9 + hl * 1.4) * (0.4 + 0.6 * depthLight(vY * 0.6).g);
      float a = (rim * 0.75 + hl) * vA;
      gl_FragColor = vec4(c * a, a);` : `
      if (vY < -0.002 * uL) discard;
      vec3 n = vec3(q.x, -q.y, sqrt(1.0 - r2));
      float l = max(dot(n, normalize(vec3(uSun.x, uSun.y, uSun.z))), 0.0);
      vec3 c = vec3(0.92, 0.97, 1.0) * (0.95 + 0.9 * l) + vec3(1.0) * pow(l, 24.0) * 2.5;
      float a = vA * (1.0 - smoothstep(0.7, 1.0, r2));
      gl_FragColor = vec4(c * a, a);`}
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
});
const cloud = (n: number) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('size', new THREE.BufferAttribute(new Float32Array(n), 1));
  g.setAttribute('alpha', new THREE.BufferAttribute(new Float32Array(n), 1));
  return g;
};

/** Splash droplets for one planet: the crown at impact, the jet when the cavity closes (sinkers), the eruption on Saturn's pop. */
const splash = (n: PN, t: number, put: (x: number, y: number, z: number, s: number, a: number) => void) => {
  const p = PL[n], a = p.a, seed = ORDER.indexOf(n) * 1000;
  const giant = a > 20;
  const burst = (t0: number, count: number, h: number, rMin: number, rMax: number, spread: number, sz: number, sd: number, dly: number) => {
    const s0 = t - t0;
    if (s0 < 0 || s0 > 4.5) return;
    for (let i = 0; i < count; i++) {
      const hs = (k: number) => hash(sd + i * 7.13 + k * 0.917);
      const d = dly * hs(1) * hs(1);
      const s = s0 - d; if (s <= 0) continue;
      const th = hs(2) * Math.PI * 2;
      const vy = Math.sqrt(2 * G * h) * (0.45 + 0.65 * hs(3));
      const vr = vy * spread * (0.4 + 0.9 * hs(4));
      const r0 = lerp(rMin, rMax, hs(5));
      const y = vy * s - 0.5 * G * s * s;
      if (y < -0.004 * a) continue;
      const rr = r0 + vr * s;
      const life = 2 * vy / G;
      const fade = 1 - smooth((s - life * 0.75) / (life * 0.25 + 1e-3));
      put(p.x + Math.cos(th) * rr, y, Math.sin(th) * rr, a * sz * (0.4 + 0.9 * hs(6)), 0.95 * fade * smooth(s / 0.03));
    }
  };
  // crown: a ring sheet thrown up and out at the contact edge
  burst(p.hit, giant ? 1700 : 900, a * (giant ? 0.55 : 0.9), a * 0.35, a * 0.95, 0.42, giant ? 0.022 : 0.04, seed + 1, 0.25 * Math.sqrt(a / G));
  // fine mist
  burst(p.hit, giant ? 900 : 400, a * (giant ? 0.75 : 1.2), a * 0.3, a * 0.8, 0.8, giant ? 0.009 : 0.016, seed + 2, 0.15 * Math.sqrt(a / G));
  // the jet: the cavity above a sinking planet closes and fires a column straight up
  if (p.under !== null && n !== 'saturn') burst(p.under + 0.35 * Math.sqrt(a / G), giant ? 500 : 350, a * (giant ? 0.9 : 1.8), 0, a * 0.12, 0.08,
    giant ? 0.02 : 0.034, seed + 3, 0.5 * Math.sqrt(a / G));
  // Saturn breaking back out: the biggest eruption (water sheeting off the cap)
  if (n === 'saturn' && p.pop) {
    burst(p.pop - 0.1, 4200, a * 1.25, 0, a * 0.8, 0.38, 0.024, seed + 4, 0.5);
    burst(p.pop - 0.1, 2000, a * 1.6, a * 0.1, a * 0.7, 0.6, 0.012, seed + 5, 0.35);
  }
};

/** Bubbles: a cloud dragged under at entry, then a trail off the sinking planet's top; all rise and wobble. */
const bubbles = (n: PN, t: number, put: (x: number, y: number, z: number, s: number, a: number) => void) => {
  const p = PL[n], a = p.a, c = p.c, seed = ORDER.indexOf(n) * 1000 + 500;
  if (t < p.hit) return;
  const rise = 0.22 * Math.sqrt(G * a);
  const count = a > 20 ? 900 : 520;
  const span = n === 'saturn' ? (p.pop ?? p.hit + 2) - p.hit : 2.2;
  for (let i = 0; i < count; i++) {
    const hs = (k: number) => hash(seed + i * 5.71 + k * 1.37);
    const tb = p.hit + span * Math.pow(hs(1), 1.6);
    const s = t - tb; if (s < 0) continue;
    // birth: on the planet's upper surface at tb (the cap still in the cavity)
    const zc = zAt(n, tb, 1);
    const th = hs(2) * Math.PI * 2, rr = a * (0.25 + 0.75 * Math.sqrt(hs(3)));
    const yb = Math.min(-0.01 * a, zc + c * Math.sqrt(Math.max(0, 1 - (rr / a) ** 2)) * 0.95);
    const v = rise * (0.5 + hs(4));
    const y = yb + v * s;
    if (y > -0.003 * a) continue;
    const wob = 0.04 * a * Math.sin(s * (6 + 4 * hs(5)) + hs(6) * 6.28);
    put(p.x + Math.cos(th) * rr * (1 + 0.15 * s) + wob, y, Math.sin(th) * rr * (1 + 0.15 * s), a * (0.008 + 0.03 * Math.pow(hs(7), 3)),
      0.85 * smooth(s / 0.08) * (1 - smooth((s - 2.6) / 0.8)));
  }
};

// ---------- the reel ----------
export const SaturnFloatReel: React.FC<HeroCtx> = ({p: props, t, k, vars: v}) => {
  const W = props.width, H = props.height;
  const tx: Record<PN, THREE.Texture | null> = {
    earth: useTex(TEX.earth), venus: useTex(TEX.venus), mars: useTex(TEX.mars), mercury: useTex(TEX.mercury),
    jupiter: useTex(TEX.jupiter), neptune: useTex(TEX.neptune), uranus: useTex(TEX.uranus), saturn: useTex(TEX.saturn)};
  const clouds = useTex('sf_clouds.jpg', false);
  const ringTex = useTex('sf_ring.png');
  const mats = React.useMemo(() => Object.fromEntries(ORDER.map((n) => [n, planetMat(HAZE[n])])) as Record<PN, THREE.ShaderMaterial>, []);
  const ring = React.useMemo(ringMat, []);
  const bowl = React.useMemo(bowlMat, []);
  const shafts = React.useMemo(shaftMat, []);
  const sphere = React.useMemo(() => new THREE.SphereGeometry(1, 256, 160), []);
  const ringGeo = React.useMemo(() => new THREE.RingGeometry(RING_IN, RING_OUT, 512, 1), []);
  const sky = React.useMemo(skyMat, []);
  const drops = React.useMemo(() => ({g: cloud(MAXD), m: dropMat(false)}), []);
  const bubs = React.useMemo(() => ({g: cloud(MAXB), m: dropMat(true)}), []);

  // ---- camera ----
  const PPU_CLOSE = 20, PPU_WIDE = 3.6, PPU_SAT = 2.75;
  const pull = smoother((t - v.pull) / 1.7);
  const logl = (a: number, b: number, kk: number) => Math.exp(lerp(Math.log(a), Math.log(b), kk));
  let ppu = logl(PPU_CLOSE * 0.84, PPU_CLOSE * 1.04, 1 - Math.pow(1 - clamp01(t / v.pull), 2.2));   // a push-in that is already moving on frame 0          // slow push on the rocky planets
  ppu = logl(ppu, PPU_WIDE, pull);
  ppu = logl(ppu, PPU_SAT, smoother((t - v.breath + 1.0) / 1.4));                  // wider to take Saturn's rings as it is lowered
  ppu = logl(ppu, 3.5, smoother((t - (v.saturn - 0.9)) / 1.4));                    // follow it down into the water
  ppu = logl(ppu, 5.0, smoother((t - v.payoff) / (v.dur - v.payoff)));             // slow push-in on the floating planet
  let cx = lerp(0, -22, smoother((t - v.pull) / 1.6));
  cx = lerp(cx, 4, smoother((t - v.neptune + 1.0) / 1.6));
  cx = lerp(cx, 0, smoother((t - v.breath) / 1.2));
  cx += 0.012 * distOf(ppu) * Math.sin(t * 0.37) * (1 - smooth((t - v.payoff + 1) / 2));  // a slow drift so the frame never sits still
  // shake on each impact (screen px, decays)
  let sy = 0;
  for (const n of ORDER) {
    const q = t - PL[n].hit; if (q < 0 || q > 1) continue;
    const amp = (PL[n].a > 20 ? 7 : 4) * (n === 'saturn' ? 1.6 : 1);
    sy += amp * Math.exp(-q * 7) * Math.sin(q * 48);
  }
  if (PL.saturn.pop) { const q = t - PL.saturn.pop; if (q > 0 && q < 1) sy += 9 * Math.exp(-q * 6) * Math.sin(q * 40); }
  const view: View = {cx, ppu, roll: 0.006 * Math.sin(t * 0.9) + 0.004 * Math.sin(t * 2.1), sx: 0, sy};
  const D = distOf(ppu);
  const camPos = new THREE.Vector3(cx, 0, D);

  // ---- per-planet state ----
  const sat = PL.saturn;
  const pole = new THREE.Vector3(0, Math.cos(SAT_TILT), Math.sin(SAT_TILT));
  const state = ORDER.map((n) => {
    const p = PL[n], z = zAt(n, t, ppu);
    const crossing = z - p.c < 0.02 * p.c && z + p.c > -0.02 * p.c;
    const gone = z + p.c < -(DH - HY) / ppu - 0.2 * p.c;   // below the frame
    return {n, p, z, pos: new THREE.Vector3(p.x, z, 0), foam: crossing ? 1 : 0, vis: shown(n, t) && !gone};
  });
  for (const s of state) {
    const m = mats[s.n];
    m.uniforms.uMap.value = tx[s.n]; m.uniforms.uCam.value.copy(camPos); m.uniforms.uT.value = t; m.uniforms.uL.value = D;
    m.uniforms.uFoam.value = s.foam; m.uniforms.uSpec.value = s.n === 'earth' ? 1 : 0;
    if (s.n === 'earth') { m.uniforms.uClouds.value = clouds; m.uniforms.uHasClouds.value = 1; }
    if (s.n === 'saturn') {
      m.uniforms.uRing.value = 1; m.uniforms.uRingTex.value = ringTex; m.uniforms.uRingN.value.copy(pole); m.uniforms.uCtr.value.copy(s.pos);
    }
  }
  ring.uniforms.uTex.value = ringTex; ring.uniforms.uCam.value.copy(camPos); ring.uniforms.uT.value = t; ring.uniforms.uL.value = D;
  ring.uniforms.uCtr.value.copy(state[7].pos); ring.uniforms.uA.value = sat.a; ring.uniforms.uCpol.value = sat.c; ring.uniforms.uPole.value.copy(pole);
  sky.uniforms.uT.value = t; bowl.uniforms.uT.value = t; bowl.uniforms.uL.value = D;
  shafts.uniforms.uT.value = t; shafts.uniforms.uHy.value = 1 - (HY + sy) / DH;

  // ---- droplets + bubbles ----
  {
    const fill = (geo: THREE.BufferGeometry, max: number, gen: (put: (x: number, y: number, z: number, s: number, a: number) => void) => void) => {
      const P = geo.getAttribute('position') as THREE.BufferAttribute, S = geo.getAttribute('size') as THREE.BufferAttribute,
        A = geo.getAttribute('alpha') as THREE.BufferAttribute;
      let i = 0;
      gen((x, y, z, s, a) => { if (i >= max || a < 0.01) return; P.setXYZ(i, x, y, z); S.setX(i, s); A.setX(i, a); i++; });
      geo.setDrawRange(0, i); P.needsUpdate = true; S.needsUpdate = true; A.needsUpdate = true;
    };
    fill(drops.g, MAXD, (put) => { for (const n of ORDER) splash(n, t, put); });
    fill(bubs.g, MAXB, (put) => { for (const n of ORDER) bubbles(n, t, put); });
    const proj = (H / 2) / TANH;
    for (const m of [drops.m, bubs.m]) { m.uniforms.uProj.value = proj; m.uniforms.uT.value = t; m.uniforms.uL.value = D; }
  }

  if (ORDER.some((n) => !tx[n]) || !clouds || !ringTex) return null;

  // ---- 2D: the waterline (dome-port meniscus), labels, the planet chips ----
  const hy = (HY + sy) * k;
  let swell = 0;                                      // each impact's swell reaches the lens and lifts the line
  for (const n of ORDER) { const q = t - PL[n].hit - 0.15; if (q > 0 && q < 2.5) swell += (PL[n].a > 20 ? 9 : 5) * Math.exp(-q * 2.2) * Math.sin(q * 9); }
  const wave = (x: number) => hy + k * (2.2 * Math.sin(x / (W) * 9.0 + t * 2.4) + 1.4 * Math.sin(x / W * 23.0 - t * 3.1) + swell * Math.sin(x / W * 3.2 + t * 1.3));
  const pts = Array.from({length: 49}, (_, i) => { const x = (i / 48) * W; return `${x.toFixed(1)},${wave(x).toFixed(1)}`; });
  const line = `M ${pts.join(' L ')}`;
  const band = `${line} L ${W},${(hy - 26 * k).toFixed(1)} L 0,${(hy - 26 * k).toFixed(1)} Z`;

  // pin labels: the planet's name while it hangs and falls; its density once it is under (white, sinks) / Saturn (gold, floats)
  const labels: React.ReactNode[] = [];
  state.forEach((s, i) => {
    const p = s.p, n = s.n;
    if (!s.vis && t > p.hit + 3) return;
    const t0 = p.release - HANG[n] - LOWER[n] - 0.05;
    const nameO = (n === 'earth' ? 1 : smooth((t - t0) / 0.25)) * (1 - smooth((t - p.hit - 0.05) / 0.15));
    const sc = toScreen(s.pos, view);
    const rpx = p.a * ppu;
    const right = n === 'jupiter' || n === 'uranus' || n === 'venus' || n === 'saturn';
    const lowO = smooth((sc.y - 520) / 40);                // names stay out of the top band: shown once the planet is below the chips
    if (nameO * lowO > 0.01 && n !== 'saturn') {
      labels.push(<div key={`n${i}`} style={{position: 'absolute', left: (sc.x + (right ? rpx + 24 : -rpx - 24)) * k, top: sc.y * k,
        transform: `translate(${right ? '0' : '-100%'},-50%)`, opacity: nameO * lowO, fontFamily: HEAD, fontWeight: 700, fontSize: 52 * k, color: C.INK, letterSpacing: 2 * k,
        textShadow: '0 2px 10px rgba(0,25,60,0.85), 0 0 24px rgba(0,25,60,0.5)', whiteSpace: 'nowrap'}}>{NAME[n]}</div>);
    }
    // density readout: sinkers get it under the waterline at their impact point
    if (n !== 'saturn') {
      const t1 = n === 'uranus' ? v.fake + 1.0 : (p.under ?? p.hit) + 0.05, t2 = n === 'uranus' ? v.breath - 0.4 : t1 + (p.a > 20 ? 1.1 : 0.6);
      const o = smooth((t - t1) / 0.15) * (1 - smooth((t - t2) / 0.25));
      if (o > 0.01) {
        const x = Math.min(770, Math.max(170, toScreen(new THREE.Vector3(p.x, 0, 0), view).x));   // inside the safe band (x < 940)
        labels.push(<div key={`d${i}`} style={{position: 'absolute', left: x * k, top: (HY + 150) * k, transform: 'translate(-50%,-50%)', opacity: o,
          fontFamily: HEAD, fontWeight: 700, textAlign: 'center', color: C.INK, textShadow: '0 2px 14px rgba(0,10,30,0.9)', whiteSpace: 'nowrap'}}>
          <div style={{fontSize: 46 * k, letterSpacing: 2 * k}}>{NAME[n]} {p.rho.toFixed(2)}</div>
          <div style={{fontSize: 44 * k, color: C.DIM, fontFamily: SUB, fontStyle: 'italic', fontWeight: 700}}>sinks ↓</div>
        </div>);
      }
    }
  });
  // Uranus: the fake-out (it brakes hardest and lags its twin)
  {
    const p = PL.uranus, o = smooth((t - v.fake) / 0.2) * (1 - smooth((t - v.fake - 0.9) / 0.2));
    if (o > 0.01) {
      const sc = toScreen(new THREE.Vector3(p.x, 0, 0), view);
      labels.push(<div key="fake" style={{position: 'absolute', left: (sc.x + p.a * ppu + 30) * k, top: (HY - 90) * k, transform: 'translate(0,-50%)',
        opacity: o, fontFamily: HEAD, fontWeight: 700, fontSize: 60 * k, color: C.INK, textShadow: '0 2px 10px rgba(0,25,60,0.85), 0 0 24px rgba(0,25,60,0.5)', whiteSpace: 'nowrap'}}>…float?</div>);
    }
  }
  // Saturn: its density, gold, once it is back up
  const popO = sat.pop ? smooth((t - sat.pop - 0.35) / 0.3) : 0;
  const satSc = toScreen(state[7].pos, view);

  // chips: the 8 planets in drop order; each dims and drops once it sinks, Saturn lifts and glows
  const chipO = smooth((t - v.names) / 0.3);
  const chips = ORDER.map((n, i) => {
    const p = PL[n];
    const sunk = n !== 'saturn' && p.under !== null && t > p.under + 0.1;
    const sk = sunk ? smooth((t - (p.under as number) - 0.1) / 0.3) : 0;
    const fl = n === 'saturn' && sat.pop ? smooth((t - sat.pop) / 0.4) : 0;
    const active = t > p.release - HANG[n] - LOWER[n] && t < p.hit + 0.3;
    const s = 64, gap = 20, x0 = (DW - (8 * s + 7 * gap)) / 2;
    return (
      <div key={n} style={{position: 'absolute', left: (x0 + i * (s + gap)) * k, top: (440 + 130 * smoother((t - v.payoff) / 0.5) + 14 * sk - 10 * fl) * k, width: s * k, height: s * k, borderRadius: '50%',
        backgroundImage: `radial-gradient(circle at 34% 30%, rgba(255,255,255,0.35), rgba(255,255,255,0) 45%), radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,10,30,0.55) 100%), url(${staticFile(TEX[n])})`,
        backgroundSize: `100% 100%, 100% 100%, 200% 100%`, backgroundPosition: `0 0, 0 0, ${(-(t * 6 + i * 13) % 100).toFixed(1)}% 0`,
        opacity: chipO * (1 - 0.62 * sk), filter: sk > 0 ? `grayscale(${(0.7 * sk).toFixed(2)})` : undefined,
        boxShadow: fl > 0 ? `0 0 ${(26 * fl * k).toFixed(1)}px ${(6 * fl * k).toFixed(1)}px rgba(255,201,74,${(0.85 * fl).toFixed(2)}), 0 0 0 ${(4 * fl * k).toFixed(1)}px #FFC94A`
          : active ? `0 0 0 ${(3 * k).toFixed(1)}px rgba(255,255,255,0.9)` : `0 2px 10px rgba(0,20,40,0.5)`}} />
    );
  });

  return (
    <AbsoluteFill style={{background: C.DEEP}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.62}}>
        <Rig v={view} />
        <mesh material={sky} scale={9.0e5} renderOrder={0} frustumCulled={false}><sphereGeometry args={[1, 64, 32]} /></mesh>
        <mesh material={bowl} scale={8.0e5} renderOrder={1} frustumCulled={false}><sphereGeometry args={[1, 64, 32]} /></mesh>
        {state.map((s) => s.vis && (
          <group key={s.n} position={s.pos}>
            <group rotation={s.n === 'saturn' ? [SAT_TILT, 0, 0] : [0.05, 0, 0]}>
              <mesh geometry={sphere} material={mats[s.n]} scale={[s.p.a, s.p.c, s.p.a]} rotation={[0, SPIN[s.n] * t + (s.n === 'earth' ? -2.05 : ORDER.indexOf(s.n) * 1.3), 0]} renderOrder={2} />
              {s.n === 'saturn' && <mesh geometry={ringGeo} material={ring} rotation={[-Math.PI / 2, 0, 0]} renderOrder={4} />}
            </group>
          </group>
        ))}
        <points geometry={bubs.g} material={bubs.m} renderOrder={5} frustumCulled={false} />
        <points geometry={drops.g} material={drops.m} renderOrder={6} frustumCulled={false} />
        <mesh material={shafts} renderOrder={7} frustumCulled={false}><planeGeometry args={[1, 1]} /></mesh>
      </ThreeCanvas>

      {/* the dome-port waterline: a darker sliver of sea surface above, a bright meniscus line */}
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="sfband" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#7fb4cf" stopOpacity="0" />
            <stop offset="1" stopColor="#2f7fa3" stopOpacity="0.85" />
          </linearGradient>
          <filter id="sfglow"><feGaussianBlur stdDeviation={3 * k} /></filter>
        </defs>
        <path d={band} fill="url(#sfband)" />
        <path d={line} stroke="#e8fbff" strokeWidth={9 * k} fill="none" opacity={0.55} filter="url(#sfglow)" />
        <path d={line} stroke="#ffffff" strokeWidth={2.6 * k} fill="none" opacity={0.95} />
      </svg>

      {chips}
      {labels}
      {popO > 0.01 && (
        <div style={{position: 'absolute', left: satSc.x * k, top: (toScreen(new THREE.Vector3(sat.x, state[7].z + sat.c, 0), view).y - 34) * k, transform: `translate(-50%,-100%) scale(${1 + 0.18 * Math.exp(-(t - (sat.pop ?? 0) - 0.35) * 7)})`,
          opacity: popO, fontFamily: HEAD, fontWeight: 700, fontSize: 76 * k, color: C.GOLD, whiteSpace: 'nowrap', textShadow: '0 3px 10px rgba(30,20,0,0.85), 0 0 26px rgba(20,40,80,0.6)'}}>
          0.69 g/cm³
        </div>
      )}
    </AbsoluteFill>
  );
};
