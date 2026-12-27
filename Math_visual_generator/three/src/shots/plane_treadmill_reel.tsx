/** plane_treadmill reel hero (vertical 1080x1920): "Can planes take off on treadmills?" (REELS_PLANS #67, standalone: reels/plane_treadmill).
 * A generic white high-wing light plane rolls along a giant conveyor belt laid on a grass airfield; the belt runs backwards at
 * exactly the plane's ground speed. The propeller pushes the air (visible slipstream streaks, grass flattened behind it), so
 * the plane gathers airspeed anyway, the wheels just spin twice as fast (the WHEELS dial), and it lifts off at 55 kt.
 * Motion: reels/plane_treadmill/bake.py (thrust, drag, rolling friction, the wheels' spin-up inertia), played back in REAL time.
 * Light: Poly Haven 'Noon Grass' (CC0) HDR for the sky light and its tonemapped panorama behind the set; a sun for shadows.
 * Camera: a tracking rig at wheel height (3/4 front -> alongside -> a pass by the wheel -> rear quarter for the wash -> it
 * rises with the plane at lift-off). No real aircraft brand, livery or registration. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RGBELoader} from 'three/examples/jsm/loaders/RGBELoader.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import type {HeroCtx} from '../kit/heroes';
import PHraw from './data/plane_treadmill.json';

type PH = {cols: string[]; table: number[][]; fps: number; dur: number; lof_at: number; rot_at: number; belt: {x_lof: number; kt_lof: number}};
const PHY = PHraw as unknown as PH;
const DW = 1080, DH = 1920;
const LIME = '#A6F04D', INK = '#FFFDF5', NAVY = '#1E3A6B';
const FONT = "Stencil, 'Stencil Std', Impact, sans-serif";
const UIF = "Bahnschrift, 'Segoe UI', sans-serif";
const YB = 0.8, BELT_HW = 3.5, BELT_X0 = -7, BELT_X1 = 490, BELT_P = 1.4;
const KT = 0.514444, MPH = 0.44704;
const EV = {bet: 0, setup: 0.5, wash: 2.5, wheels: 3.5, side: 5.5, wheel_close: 8.0, half: 10.0, rotate: 12.0, liftoff: 13.0, payoff: 14.0, why: 16.5};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rng = (seed: number) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };

/** the baked state at reel time t (linear between 60 fps samples) */
const C = Object.fromEntries(PHY.cols.map((c, i) => [c, i])) as Record<string, number>;
const stateAt = (t: number) => {
  const tb = PHY.table, f = clamp01(t / PHY.dur) * (tb.length - 1), i = Math.min(tb.length - 2, Math.floor(f)), u = f - i;
  const g = (c: string) => lerp(tb[i][C[c]], tb[i + 1][C[c]], u);
  return {x: g('x'), v: g('v'), h: g('h'), pitch: g('pitch'), angM: g('ang_main'), angN: g('ang_nose'), rpm: g('wheel_rpm'), rwy: g('runway_rpm'),
    belt: g('belt_pos'), on: tb[i][C.on_belt] > 0.5};
};

// ---------- assets ----------
const useTex = (file: string, srgb = true, repeat = false) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
      t.anisotropy = 16; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb, repeat]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
const useHDR = (file: string) => {
  const [tex, setTex] = React.useState<THREE.DataTexture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new RGBELoader().load(staticFile(file), (t) => { t.mapping = THREE.EquirectangularReflectionMapping; setTex(t); }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// the panorama lookup shared by the sky dome and the far ground (so the set dissolves into the photo exactly)
const PANO_GLSL = /* glsl */`
uniform sampler2D uPano; uniform float uYaw;
vec3 panoAt(vec3 d) {
  d = normalize(d);
  float u = atan(d.x, -d.z) / 6.2831853 + 0.5 + uYaw;
  float v = asin(clamp(d.y, -1.0, 1.0)) / 3.1415927 + 0.5;
  return texture2D(uPano, vec2(fract(u), v)).rgb;
}`;

const skyMaterial = (pano: THREE.Texture) => new THREE.ShaderMaterial({
  uniforms: {uPano: {value: pano}, uYaw: {value: 0}},
  vertexShader: /* glsl */`varying vec3 vDir; void main() { vDir = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position = p.xyww; }`,
  fragmentShader: /* glsl */`${PANO_GLSL}
varying vec3 vDir; void main() { gl_FragColor = vec4(panoAt(vDir), 1.0);
#include <colorspace_fragment>
}`,
  side: THREE.BackSide, depthWrite: false, depthTest: false, toneMapped: false, fog: false,
});

// ---------- ground: mown grass with stripes (procedural), dissolving into the panorama's own field far away ----------
const NOISE_GLSL = /* glsl */`
float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash2(i), hash2(i + vec2(1, 0)), u.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), u.x), u.y); }
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p *= 2.03; a *= 0.5; } return s; }
vec3 grassCol(vec2 w) {
  float n = fbm(w * 0.35), m = fbm(w * 2.7 + 7.0), fine = vnoise(w * 23.0);
  float stripe = step(0.5, fract(w.y / 12.0));                     // mower stripes along the strip, 6 m wide
  vec3 a = vec3(0.105, 0.20, 0.045), b = vec3(0.16, 0.25, 0.06), dry = vec3(0.30, 0.28, 0.12);
  vec3 c = mix(a, b, n);
  c = mix(c, dry, smoothstep(0.62, 0.8, m) * 0.45);
  c *= 0.86 + 0.14 * fine;
  c *= mix(0.88, 1.1, stripe);
  return c;
}`;
const groundMaterial = (pano: THREE.Texture) => {
  const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.95, metalness: 0, envMapIntensity: 0.7});
  const u = {uPano: {value: pano}, uYaw: {value: 0}, uCam: {value: new THREE.Vector3()}};
  m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform vec3 uCam;\n${PANO_GLSL}\n${NOISE_GLSL}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= grassCol(vW.xz);')
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
      { float d = length(vW.xz - uCam.xz); float f = smoothstep(70.0, 190.0, d);
        vec3 p = sRGBTransferOETF(vec4(panoAt(vW - uCam), 1.0)).rgb; gl_FragColor.rgb = mix(gl_FragColor.rgb, p, f); }`);
  };
  return m;
};

// ---------- grass blades: instanced, world-fixed, wrapped around the camera; bent by a breeze and by the prop wash ----------
const bladeGeo = (count: number, patch: number, seed: number, hMin: number, hMax: number, wid: number) => {
  const base = new THREE.BufferGeometry();
  const segs = 4, pos: number[] = [], vv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= segs; i++) {
    const v = i / segs, w = wid * Math.pow(1 - v, 0.9) * 0.5 + (i === segs ? 0 : 0.0006);
    pos.push(-w, v, 0, w, v, 0); vv.push(v, v);
    if (i < segs) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  base.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  base.setAttribute('aV', new THREE.Float32BufferAttribute(vv, 1));
  base.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pos.length).fill(0).map((_, i) => (i % 3 === 2 ? 1 : 0)), 3));
  base.setIndex(idx);
  const g = new THREE.InstancedBufferGeometry();
  g.index = base.index; g.attributes.position = base.attributes.position; g.attributes.aV = base.attributes.aV; g.attributes.normal = base.attributes.normal;
  const R = rng(seed), off = new Float32Array(count * 2), rnd = new Float32Array(count * 4);
  for (let i = 0; i < count; i++) {
    off[i * 2] = R() * patch; off[i * 2 + 1] = R() * patch;
    rnd[i * 4] = hMin + (hMax - hMin) * Math.pow(R(), 1.3); rnd[i * 4 + 1] = R() * 6.2832; rnd[i * 4 + 2] = R(); rnd[i * 4 + 3] = R();
  }
  g.setAttribute('aOff', new THREE.InstancedBufferAttribute(off, 2));
  g.setAttribute('aRnd', new THREE.InstancedBufferAttribute(rnd, 4));
  g.instanceCount = count;
  g.boundingSphere = new THREE.Sphere(v3(0, 0, 0), 1e6);
  return g;
};
type BladeU = {uCam: {value: THREE.Vector3}; uP: {value: number}; uTime: {value: number}; uProp: {value: THREE.Vector3}; uWash: {value: number}};
const bladeMaterial = (patch: number) => {
  const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.78, metalness: 0, side: THREE.DoubleSide, envMapIntensity: 0.8});
  const u: BladeU = {uCam: {value: new THREE.Vector3()}, uP: {value: patch}, uTime: {value: 0}, uProp: {value: new THREE.Vector3()}, uWash: {value: 0}};
  m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
attribute vec2 aOff; attribute vec4 aRnd; attribute float aV;
uniform vec3 uCam; uniform float uP; uniform float uTime; uniform vec3 uProp; uniform float uWash;
varying float vV; varying vec3 vBW; varying float vCol; varying float vJet;`)
      .replace('#include <beginnormal_vertex>', `
vec2 rel = mod(aOff - uCam.xz + 0.5 * uP, uP) - 0.5 * uP;
vec2 wxz = uCam.xz + rel;
float keep = step(${(BELT_HW + 0.5).toFixed(2)}, abs(wxz.y));             // no grass under the belt
float H = aRnd.x * keep * (1.0 - smoothstep(0.42, 0.5, length(rel) / uP));
float yaw = aRnd.y;
// breeze: small, slow
float ang = 0.18 + 0.12 * aRnd.z + 0.06 * sin(uTime * 1.7 + wxz.x * 0.35 + wxz.y * 0.2);
vec2 dir = vec2(cos(yaw * 0.3 + 0.6), sin(yaw * 0.3 + 0.6));
// prop wash: a widening jet behind the propeller, strongest a few metres back, fading with distance and with height
float dx = uProp.x - wxz.x;
float spread = 3.5 + 0.35 * max(dx, 0.0);
float jet = uWash * smoothstep(-1.0, 3.0, dx) * exp(-max(dx, 0.0) / 45.0) * exp(-pow(abs(wxz.y) / spread, 2.0)) * exp(-max(uProp.y - ${(YB + 1.23).toFixed(2)}, 0.0) / 3.5);
jet *= 0.62 + 0.38 * sin(dx * 0.9 - uTime * 14.0 + aRnd.z * 0.6);       // gusts roll back through the wake
float flutter = sin(uTime * (21.0 + 9.0 * aRnd.w) + aRnd.y * 7.0 + wxz.x * 1.3);
ang += jet * (1.15 + 0.3 * flutter);
vec2 wdir = normalize(vec2(-1.0, sign(wxz.y) * 0.35));
dir = normalize(mix(dir, wdir, clamp(jet * 1.5, 0.0, 1.0)));
ang = min(ang, 1.45);
vec3 objectNormal = normalize(vec3(-dir.x * 0.4, 1.0, -dir.y * 0.4));
vV = aV; vCol = aRnd.w; vJet = clamp(jet, 0.0, 1.0);`)
      .replace('#include <begin_vertex>', `
float vb = aV;
float bend = ang * vb;
vec2 side = vec2(cos(yaw), sin(yaw));
vec3 transformed = vec3(wxz.x, 0.0, wxz.y);
transformed.xz += side * position.x;
transformed.xz += dir * H * vb * sin(bend);
transformed.y += H * vb * cos(bend);
vBW = transformed;`)
      .replace('#include <project_vertex>', 'vec4 mvPosition = viewMatrix * vec4(transformed, 1.0); gl_Position = projectionMatrix * mvPosition;')
      .replace('#include <worldpos_vertex>', 'vec4 worldPosition = vec4(transformed, 1.0);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying float vV; varying vec3 vBW; varying float vCol; varying float vJet;\n${NOISE_GLSL}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
vec3 gc = grassCol(vBW.xz) * mix(0.75, 1.25, vCol);
gc = mix(gc * 0.45, gc * 1.25 + vec3(0.03, 0.05, 0.0), vV);            // dark at the root, light at the tip
gc = mix(gc, gc * 2.3 + vec3(0.10, 0.11, 0.05), vJet * (0.45 + 0.55 * vV));   // combed flat: the pale undersides show
diffuseColor.rgb *= gc;`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normal * faceDirection;');
  };
  return m;
};

// ---------- the plane: a generic high-wing light aircraft (local frame: x forward, y up, origin = main-wheel contact) ----------
const PROF: [number, number, number, number][] = [   // x, top y, bottom y, half width
  [2.62, 1.47, 0.99, 0.32], [2.40, 1.55, 0.90, 0.43], [1.90, 1.61, 0.82, 0.48], [1.36, 1.65, 0.78, 0.50], [0.86, 1.97, 0.76, 0.53],
  [0.05, 1.99, 0.76, 0.54], [-0.74, 1.95, 0.82, 0.50], [-1.60, 1.83, 1.02, 0.39], [-3.00, 1.70, 1.27, 0.24], [-4.60, 1.62, 1.43, 0.12], [-5.30, 1.60, 1.50, 0.05],
];
const prof = (x: number) => {
  let i = 0; while (i < PROF.length - 2 && x < PROF[i + 1][0]) i++;
  const a = PROF[i], b = PROF[i + 1], u = smooth((a[0] - x) / (a[0] - b[0]));
  return {yt: lerp(a[1], b[1], u), yb: lerp(a[2], b[2], u), hw: lerp(a[3], b[3], u)};
};
const WING_Y = 1.99, DIH = Math.tan(1.7 * Math.PI / 180);
const fuselageGeo = () => {
  const NS = 170, NA = 64, N = 2.6;
  const pos: number[] = [], idx: number[] = [];
  const x0 = 2.62, x1 = -5.30;
  for (let i = 0; i <= NS; i++) {
    const x = lerp(x0, x1, i / NS), p = prof(x), yc = (p.yt + p.yb) / 2, hh = (p.yt - p.yb) / 2;
    for (let j = 0; j <= NA; j++) {
      const th = (j / NA) * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
      const z = p.hw * Math.sign(c) * Math.pow(Math.abs(c), 2 / N), y = yc + hh * Math.sign(s) * Math.pow(Math.abs(s), 2 / N);
      pos.push(x, y, z);
    }
  }
  for (let i = 0; i < NS; i++) for (let j = 0; j < NA; j++) {
    const a = i * (NA + 1) + j, b = a + NA + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
};
const airfoil = (n: number, t: number, camber: number) => {   // NACA 4-digit, upper TE -> LE -> lower TE; x in [0,1]
  const yAt = (x: number, sgn: number) => {
    const yt = 5 * t * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4);
    const p = 0.4, yc = camber * (x < p ? (2 * p * x - x * x) / (p * p) : ((1 - 2 * p) + 2 * p * x - x * x) / ((1 - p) ** 2));
    return yc + sgn * yt;
  };
  const pts: [number, number][] = [];
  for (let i = 0; i <= n; i++) { const x = 0.5 * (1 + Math.cos((i / n) * Math.PI)); pts.push([x, yAt(x, 1)]); }
  for (let i = n - 1; i >= 0; i--) { const x = 0.5 * (1 + Math.cos((i / n) * Math.PI)); pts.push([x, yAt(x, -1)]); }
  return pts;
};
/** a lifting surface along `axis` ('z' wing / stab, 'y' fin): sections with chord/LE/offset per station */
const surfaceGeo = (sects: {s: number; le: number; c: number; o: number; th: number}[], foil: [number, number][], axis: 'z' | 'y') => {
  const pos: number[] = [], idx: number[] = [], NF = foil.length;
  sects.forEach((q) => foil.forEach(([fx, fy]) => {
    const x = q.le - fx * q.c, d = fy * q.c * q.th;
    if (axis === 'z') pos.push(x, q.o + d, q.s); else pos.push(x, q.s, q.o + d);
  }));
  for (let i = 0; i < sects.length - 1; i++) for (let j = 0; j < NF - 1; j++) {
    const a = i * NF + j, b = a + NF;
    if (axis === 'z') idx.push(a, b, a + 1, b, b + 1, a + 1); else idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
};
const wingSect = (z: number) => {
  const az = Math.abs(z), out = clamp01((az - 2.6) / 2.9);
  const c = lerp(1.6, 1.16, out), le = 0.93 - 0.12 * out;
  const tip = az > 5.3 ? Math.sqrt(Math.max(0.02, 1 - ((az - 5.3) / 0.2) ** 2)) : 1;
  return {s: z, le, c: c * (0.85 + 0.15 * tip), o: WING_Y + az * DIH, th: tip};
};
const wingGeo = () => surfaceGeo(Array.from({length: 111}, (_, i) => wingSect(lerp(-5.5, 5.5, i / 110))), airfoil(40, 0.12, 0.02), 'z');
const stabGeo = () => {
  const sects = [];
  for (let i = 0; i <= 40; i++) {
    const z = lerp(-1.75, 1.75, i / 40), az = Math.abs(z), out = clamp01(az / 1.75);
    const tip = az > 1.6 ? Math.sqrt(Math.max(0.02, 1 - ((az - 1.6) / 0.15) ** 2)) : 1;
    sects.push({s: z, le: -4.45 - 0.25 * out, c: lerp(1.0, 0.72, out), o: 1.53, th: tip});
  }
  return surfaceGeo(sects, airfoil(24, 0.09, 0), 'z');
};
const finSect = (u: number) => ({s: lerp(1.45, 2.74, u), le: lerp(-3.65, -4.72, Math.pow(u, 0.75)), c: lerp(1.75, 0.8, u), o: 0,
  th: u > 0.93 ? Math.sqrt(Math.max(0.02, 1 - ((u - 0.93) / 0.07) ** 2)) : 1});
const finGeo = () => surfaceGeo(Array.from({length: 31}, (_, i) => finSect(i / 30)), airfoil(24, 0.09, 0), 'y');
/** a rod between a and b: radius r, flattened by `flat` across (streamlined struts, spring legs) */
const rod = (a: THREE.Vector3, b: THREE.Vector3, r: number, flat: number, m: THREE.Material) => {
  const d = b.clone().sub(a), L = d.length();
  const g = new THREE.CylinderGeometry(r, r, L, 16, 1).scale(1, 1, flat);
  const o = new THREE.Mesh(g, m);
  o.position.copy(a).addScaledVector(d, 0.5);
  o.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize());
  o.castShadow = true; o.receiveShadow = true;
  return o;
};
const R_MAIN = 0.222, R_NOSE = 0.18;
const makeWheel = (R: number, rubber: THREE.Material, hub: THREE.Material, blurMat: THREE.Material) => {
  const g = new THREE.Group();
  const spin = new THREE.Group(); g.add(spin);
  const tire = new THREE.Mesh(new THREE.TorusGeometry(R * 0.66, R * 0.34, 32, 96), rubber);
  tire.castShadow = true; tire.receiveShadow = true; spin.add(tire);
  const hubM = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.44, R * 0.44, R * 0.6, 40).rotateX(Math.PI / 2), hub);
  hubM.castShadow = true; spin.add(hubM);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.5, R * 0.5, 0.012, 40).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({color: '#8E2A22', roughness: 0.5, metalness: 0.6}));
  disc.position.z = R * 0.33; spin.add(disc);                       // brake disc (red caliper side)
  for (let i = 0; i < 6; i++) {                                     // lug bolts: smear into a ring at speed (the blur disc)
    const a = (i / 6) * Math.PI * 2, b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, R * 0.66, 8).rotateX(Math.PI / 2), hub);
    b.position.set(Math.cos(a) * R * 0.27, Math.sin(a) * R * 0.27, 0); spin.add(b);
  }
  const discs: THREE.Mesh[] = [];
  for (const s of [-1, 1]) {
    const d = new THREE.Mesh(new THREE.RingGeometry(R * 0.12, R * 0.46, 48), blurMat);
    d.position.z = s * R * 0.31; d.rotation.y = s < 0 ? Math.PI : 0; g.add(d); discs.push(d);
  }
  return {g, spin, discs, tire};
};
const propDiscMat = () => new THREE.ShaderMaterial({
  uniforms: {uPhase: {value: 0}, uO: {value: 1}, uGlint: {value: 0.5}},
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: /* glsl */`varying vec2 vUv; uniform float uPhase; uniform float uO; uniform float uGlint;
  void main() {
    vec2 p = vUv * 2.0 - 1.0; float r = length(p); if (r > 1.0 || r < 0.16) discard;
    float a = atan(p.y, p.x);
    float blade = pow(0.5 + 0.5 * cos(2.0 * (a - uPhase)), 6.0);          // two smeared blade ghosts (a camera shutter's worth)
    float al = 0.07 + 0.30 * blade * (1.0 - 0.5 * r);
    vec3 c = vec3(0.07, 0.07, 0.075);
    float tipR = smoothstep(0.84, 0.9, r) * (1.0 - smoothstep(0.96, 1.0, r));   // painted tips smeared into a ring
    c = mix(c, vec3(1.0, 0.86, 0.22), tipR); al = max(al, tipR * 0.42);
    float glint = exp(-pow((a - 1.05) / 0.22, 2.0)) * smoothstep(0.35, 0.6, r) * (1.0 - smoothstep(0.86, 0.95, r));  // sun glint on the blades
    c = mix(c, vec3(1.0), glint * uGlint); al = max(al, glint * uGlint * 0.55);
    al *= smoothstep(1.0, 0.97, r);
    gl_FragColor = vec4(c, al * uO);
    #include <colorspace_fragment>
  }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,
});
/** windows and panel layout, shared by the paint (which cuts the windows out) and the glass (which keeps only them) */
const FUSE_GLSL = /* glsl */`
varying vec3 vP;
float box1(float v, float a, float b, float e) { return smoothstep(a - e, a + e, v) * (1.0 - smoothstep(b - e, b + e, v)); }
float lin(float v, float c, float e) { return 1.0 - smoothstep(0.0035, 0.0035 + e, abs(v - c)); }
float glassMask(vec3 q, float e) {
  float x = q.x, y = q.y, az = abs(q.z);
  float wind = box1(x, 0.90, 1.33, e) * smoothstep(1.67 - e, 1.67 + e, y) * smoothstep(0.03, 0.06, 1.97 - y);
  float post = 1.0 - box1(x, 0.02, 0.08, e);
  float slope = (x - 0.84) * 0.9;                                   // the door window's raked front edge
  float side = box1(x, -0.66, 0.84 - max(0.0, (y - 1.55)) * 0.55, e) * box1(y, 1.50, 1.93, e) * smoothstep(0.30 - e, 0.30 + e, az) * post;
  float rear = box1(x, -1.50, -0.78, e) * box1(y, 1.57 + (-0.78 - x) * 0.2, 1.90 - (-0.78 - x) * 0.14, e) * smoothstep(0.25 - e, 0.25 + e, az);
  return clamp(wind + side + rear, 0.0, 1.0) * (1.0 + 0.0 * slope);
}`;
const fuselageMaterial = () => {
  const m = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 0.85});
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${FUSE_GLSL}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float e = 0.003 + 0.6 * length(fwidth(vP));
float x = vP.x, y = vP.y, az = abs(vP.z);
if (glassMask(vP, e) > 0.5) discard;
float ys = mix(1.17, 1.50, clamp((1.6 - x) / 6.6, 0.0, 1.0));
float sideM = smoothstep(0.06, 0.12, az);
float navyM = box1(y, ys - 0.07, ys + 0.07, e) * sideM;
float pinM = box1(y, ys - 0.125, ys - 0.092, e) * sideM;
vec3 col = vec3(0.92, 0.93, 0.91);
col = mix(col, vec3(0.013, 0.04, 0.12), navyM);
col = mix(col, vec3(0.26, 0.62, 0.06), pinM);
// panel lines: cowling joint, door, fuselage frames, door sill, oil door; window frames darker
float pl = lin(x, 1.36, e) + lin(x, -0.74, e) * step(0.85, y) + lin(x, 0.86, e) * step(0.95, y) * step(y, 1.5) + lin(x, -1.62, e) + lin(x, -2.70, e) + lin(x, -3.78, e) + lin(x, -4.55, e)
  + lin(y, 0.98, e) * box1(x, -0.74, 0.86, e) * sideM + box1(x, 1.55, 2.05, e) * lin(az, 0.16, e) * step(1.5, y) + lin(x, 1.55, e) * step(az, 0.16) * step(1.5, y);
float frame = clamp(glassMask(vP, e + 0.018) - glassMask(vP, e), 0.0, 1.0);
col *= 1.0 - 0.38 * clamp(pl, 0.0, 1.0);
col = mix(col, vec3(0.16, 0.17, 0.18), frame * 0.85);
diffuseColor.rgb = col;`);
  };
  return m;
};
const glassMaterial = () => {
  const m = new THREE.MeshPhysicalMaterial({color: '#243444', roughness: 0.03, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.5,
    transparent: true, opacity: 0.5, depthWrite: false});
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${FUSE_GLSL}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\nif (glassMask(vP, 0.003 + 0.6 * length(fwidth(vP))) < 0.5) discard;');
  };
  return m;
};
const wingMaterial = (base: THREE.MeshPhysicalMaterial) => {
  const m = base.clone();
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;\nfloat lin(float v, float c, float e) { return 1.0 - smoothstep(0.0035, 0.0035 + e, abs(v - c)); }')
      .replace('#include <color_fragment>', `#include <color_fragment>
float e = 0.003 + 0.6 * length(fwidth(vP));
float az = abs(vP.z), ow = clamp((az - 2.6) / 2.9, 0.0, 1.0);
float c = mix(1.6, 1.16, ow), le = 0.93 - 0.12 * ow;
float hinge = le - 0.74 * c;
float pl = lin(vP.x, hinge, e) * step(0.6, az) * step(az, 5.15) + lin(az, 2.6, e) * step(vP.x, hinge + 0.02) + lin(az, 5.15, e)
  + (lin(az, 1.5, e) + lin(az, 3.5, e) + lin(az, 4.4, e)) * 0.5 + lin(vP.x, le - 0.25 * c, e) * 0.45;
diffuseColor.rgb *= 1.0 - 0.32 * clamp(pl, 0.0, 1.0);`);
  };
  return m;
};
const makePlane = (treadN: THREE.Texture | null) => {
  const paint = new THREE.MeshPhysicalMaterial({color: '#EEF0EC', roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 0.85});
  const navy = new THREE.MeshPhysicalMaterial({color: NAVY, roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 0.85});
  const steel = new THREE.MeshStandardMaterial({color: '#C9CCD0', roughness: 0.32, metalness: 0.9});
  const dark = new THREE.MeshStandardMaterial({color: '#2B2E33', roughness: 0.55, metalness: 0.3});
  const cabin = new THREE.MeshStandardMaterial({color: '#1d2024', roughness: 0.9, side: THREE.BackSide});
  const seat = new THREE.MeshStandardMaterial({color: '#3a3f46', roughness: 0.85});
  const shirt = new THREE.MeshStandardMaterial({color: '#4a5a6e', roughness: 0.8});
  const skin = new THREE.MeshStandardMaterial({color: '#b98a6c', roughness: 0.6});
  const rubber = new THREE.MeshStandardMaterial({color: '#161616', roughness: 0.78, metalness: 0, normalMap: treadN ?? undefined, normalScale: new THREE.Vector2(1.4, 1.4)});
  const blur = new THREE.MeshStandardMaterial({color: '#9EA3A8', roughness: 0.45, metalness: 0.6, transparent: true, opacity: 0.0});
  const root = new THREE.Group();
  const add = (o: THREE.Object3D) => { o.traverse((c) => { if ((c as THREE.Mesh).isMesh) { c.castShadow = true; c.receiveShadow = true; } }); root.add(o); return o; };
  const fg = fuselageGeo();
  add(new THREE.Mesh(fg, fuselageMaterial()));
  const gl = new THREE.Mesh(fg, glassMaterial()); gl.renderOrder = 3; gl.castShadow = false; root.add(gl);
  // cabin interior seen through the glass: dark walls, panel, seats, a pilot in the left seat (headset on)
  const inner = new THREE.Mesh(new THREE.BoxGeometry(2.7, 1.15, 0.98), cabin); inner.position.set(-0.25, 1.38, 0); root.add(inner);
  const panel = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.28, 0.96), dark); panel.position.set(0.86, 1.47, 0); root.add(panel);
  for (const s of [-1, 1]) { const sb = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.62, 0.42, 3, 0.04), seat); sb.position.set(-0.32, 1.36, s * 0.24); sb.rotation.z = 0.18; root.add(sb); }
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.26, 6, 16).scale(0.8, 1, 1.05), shirt); torso.position.set(-0.12, 1.42, -0.24); torso.rotation.z = 0.15; root.add(torso);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.1, 24, 18), skin); head.position.set(-0.08, 1.75, -0.24); root.add(head);
  const set = new THREE.Mesh(new THREE.TorusGeometry(0.108, 0.016, 8, 24, Math.PI).rotateY(Math.PI / 2), dark); set.position.set(-0.09, 1.76, -0.24); root.add(set);
  for (const s of [-1, 1]) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.04, 16).rotateX(Math.PI / 2), dark); cup.position.set(-0.09, 1.74, -0.24 + s * 0.1); root.add(cup); }
  add(new THREE.Mesh(wingGeo(), wingMaterial(paint)));
  add(new THREE.Mesh(stabGeo(), paint));
  add(new THREE.Mesh(finGeo(), paint));
  add(new THREE.Mesh(surfaceGeo([0, 1, 2, 3, 4].map((i) => { const q = finSect(0.78 + i * 0.05); return {...q, le: q.le + 0.004, c: q.c + 0.01, th: q.th * 1.08}; }), airfoil(24, 0.09, 0), 'y'), navy));
  for (const s of [-1, 1]) {                                        // navy wing tips
    const tipG = surfaceGeo([0, 1, 2, 3, 4, 5, 6].map((i) => { const q = wingSect(s * (4.9 + i * 0.1)); return {...q, le: q.le + 0.004, c: q.c + 0.008, th: q.th * 1.08}; }), airfoil(40, 0.12, 0.02), 'z');
    if (s < 0) tipG.index!.array.reverse();
    tipG.computeVertexNormals();
    add(new THREE.Mesh(tipG, navy));
  }
  for (const s of [-1, 1]) add(rod(v3(0.22, 0.97, s * 0.5), v3(0.4, WING_Y - 0.01 + 2.6 * DIH, s * 2.65), 0.034, 0.38, paint));   // wing struts
  const spinner = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.38, 48).rotateZ(-Math.PI / 2), navy); spinner.position.set(2.81, 1.23, 0); add(spinner);
  const intake = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.13, 0.5, 2, 0.02), dark); intake.position.set(2.62, 1.03, 0); add(intake);
  add(rod(v3(2.0, 0.86, 0.2), v3(1.75, 0.82, 0.26), 0.025, 1, steel));          // exhaust
  const wheels: {spin: THREE.Group; disc: THREE.Mesh[]; R: number; tire: THREE.Mesh}[] = [];
  for (const s of [-1, 1]) {
    add(rod(v3(-0.12, 0.8, s * 0.42), v3(0.0, R_MAIN, s * 1.13), 0.045, 0.3, paint));   // spring-steel main legs
    const w = makeWheel(R_MAIN, rubber, steel, blur);
    w.g.position.set(0, R_MAIN, s * 1.25); add(w.g);
    wheels.push({spin: w.spin, disc: w.discs, R: R_MAIN, tire: w.tire});
  }
  add(rod(v3(2.04, 0.88, 0), v3(2.0, R_NOSE + 0.1, 0), 0.038, 1, steel));       // nose oleo + fork
  for (const s of [-1, 1]) add(rod(v3(2.0, R_NOSE + 0.13, s * 0.085), v3(2.0, R_NOSE, s * 0.085), 0.016, 1, dark));
  const nw = makeWheel(R_NOSE, rubber, steel, blur);
  nw.g.position.set(2.0, R_NOSE, 0); add(nw.g);
  wheels.push({spin: nw.spin, disc: nw.discs, R: R_NOSE, tire: nw.tire});
  const disc = new THREE.Mesh(new THREE.CircleGeometry(0.95, 128).rotateY(Math.PI / 2), propDiscMat());
  disc.position.set(2.71, 1.23, 0); disc.renderOrder = 5; root.add(disc);
  return {root, wheels, disc, blur, rubber};
};

// ---------- the belt: black cleated rubber over steel idlers on yellow stringers, wrapping round big end drums ----------
const RD = 0.3, BT = 0.016;                       // drum radius, belt thickness
const beltMaterial = (beltC: THREE.Texture, beltN: THREE.Texture, beltR: THREE.Texture, rep: number) => {
  const c = beltC.clone(), n = beltN.clone(), r = beltR.clone();
  for (const t of [c, n, r]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, 1); t.needsUpdate = true; }
  const m = new THREE.MeshStandardMaterial({map: c, normalMap: n, roughnessMap: r, normalScale: new THREE.Vector2(2.0, 2.0), roughness: 1, metalness: 0, envMapIntensity: 0.9});
  const u = {uBlur: {value: 0}};
  m.userData.u = u; m.userData.tex = [c, n, r];
  // motion blur along the belt: a camera-shutter's worth of travel, sampled 16 times (the belt runs at 2x the plane past the camera)
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform float uBlur;
vec4 blurTex(sampler2D s, vec2 uv) { vec4 a = vec4(0.0); for (int i = 0; i < 16; i++) { a += texture2D(s, uv + vec2((float(i) / 15.0 - 0.5) * uBlur, 0.0)); } return a / 16.0; }`)
      .replace('#include <map_fragment>', THREE.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv )', 'blurTex( map, vMapUv )'))
      .replace('#include <roughnessmap_fragment>', THREE.ShaderChunk.roughnessmap_fragment.replace('texture2D( roughnessMap, vRoughnessMapUv )', 'blurTex( roughnessMap, vRoughnessMapUv )'))
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.split('texture2D( normalMap, vNormalMapUv )').join('blurTex( normalMap, vNormalMapUv )'));
  };
  return m;
};
const beltParts = (beltC: THREE.Texture, beltN: THREE.Texture, beltR: THREE.Texture) => {
  const L = BELT_X1 - BELT_X0, XM = (BELT_X0 + BELT_X1) / 2;
  const topM = beltMaterial(beltC, beltN, beltR, L / BELT_P);
  const wrapM = beltMaterial(beltC, beltN, beltR, 1);
  const yellow = new THREE.MeshStandardMaterial({color: '#E9B514', roughness: 0.4, metalness: 0.2, envMapIntensity: 0.8});
  const steelD = new THREE.MeshStandardMaterial({color: '#4A4E54', roughness: 0.45, metalness: 0.8});
  const rubberEdge = new THREE.MeshStandardMaterial({color: '#101010', roughness: 0.85});
  const g = new THREE.Group();
  const add = (o: THREE.Mesh, cast = true) => { o.castShadow = cast; o.receiveShadow = true; g.add(o); return o; };
  const top = add(new THREE.Mesh(new THREE.PlaneGeometry(L, 2 * BELT_HW).rotateX(-Math.PI / 2), topM), false); top.position.set(XM, YB, 0);
  const ret = add(new THREE.Mesh(new THREE.PlaneGeometry(L, 2 * BELT_HW).rotateX(Math.PI / 2), topM), false); ret.position.set(XM, YB - 2 * RD - 2 * BT, 0);
  for (const s of [-1, 1]) { const ed = add(new THREE.Mesh(new THREE.BoxGeometry(L, BT + 0.004, 0.02), rubberEdge)); ed.position.set(XM, YB - BT / 2, s * BELT_HW); }
  // stringers: yellow channels below the belt edge; the idler ends and bearing caps stick out above them
  for (const s of [-1, 1]) {
    const st = add(new THREE.Mesh(new THREE.BoxGeometry(L, 0.2, 0.1), yellow)); st.position.set(XM, YB - 0.33, s * (BELT_HW + 0.26));
    const lip = add(new THREE.Mesh(new THREE.BoxGeometry(L, 0.03, 0.2), yellow)); lip.position.set(XM, YB - 0.22, s * (BELT_HW + 0.22));
  }
  // drums at both ends, the belt wrapping round them, yellow end frames with bearing blocks
  for (const [xe, dir] of [[BELT_X0, -1], [BELT_X1, 1]] as const) {
    const cy = YB - BT - RD;
    const drum = add(new THREE.Mesh(new THREE.CylinderGeometry(RD, RD, 2 * BELT_HW + 0.12, 64).rotateX(Math.PI / 2), steelD)); drum.position.set(xe, cy, 0);
    const wrap = add(new THREE.Mesh(new THREE.CylinderGeometry(RD + BT, RD + BT, 2 * BELT_HW, 64, 1, true, dir < 0 ? Math.PI : 0, Math.PI).rotateX(Math.PI / 2), wrapM), false);
    wrap.position.set(xe, cy, 0); wrap.rotation.y = 0;
    for (const s of [-1, 1]) {
      const plate = add(new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.05, 0.1), yellow)); plate.position.set(xe - dir * 0.55, cy + 0.02, s * (BELT_HW + 0.3));
      const brg = add(new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.3, 0.16, 3, 0.03), steelD)); brg.position.set(xe, cy, s * (BELT_HW + 0.42));
      const shaft = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.4, 20).rotateX(Math.PI / 2), steelD)); shaft.position.set(xe, cy, s * (BELT_HW + 0.3));
      for (const lx of [-0.85, 0.85]) { const leg = add(new THREE.Mesh(new THREE.BoxGeometry(0.12, cy - 0.4, 0.12), yellow)); leg.position.set(xe - dir * 0.55 + lx, (cy - 0.4) / 2, s * (BELT_HW + 0.3)); }
    }
    if (dir > 0) { const motor = add(new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.6, 0.6, 3, 0.05), steelD)); motor.position.set(xe, cy, BELT_HW + 0.95); }
  }
  g.userData.mats = [topM, wrapM];
  return g;
};
const IDL = 1.2, LEG = 3.0;
const idlerMeshes = () => {
  const n = Math.floor((BELT_X1 - BELT_X0 - 1) / IDL);
  const roll = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.065, 0.065, 2 * BELT_HW + 0.34, 24).rotateX(Math.PI / 2),
    new THREE.MeshStandardMaterial({color: '#8a8f95', roughness: 0.3, metalness: 0.9}), n);
  const caps = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.048, 0.048, 0.05, 20).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({color: '#1e2023', roughness: 0.5, metalness: 0.4}), 2 * n);
  const nl = Math.floor((BELT_X1 - BELT_X0 - 2) / LEG);
  const legs = new THREE.InstancedMesh(new THREE.BoxGeometry(0.1, YB - 0.43, 0.1), new THREE.MeshStandardMaterial({color: '#E9B514', roughness: 0.4, metalness: 0.2}), 2 * nl);
  const retr = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.05, 0.05, 2 * BELT_HW + 0.2, 16).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({color: '#6d7278', roughness: 0.4, metalness: 0.8}), nl);
  const M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), one = v3(1, 1, 1);
  for (let i = 0; i < n; i++) {
    const x = BELT_X0 + 0.9 + i * IDL;
    M4.compose(v3(x, YB - BT - 0.066, 0), q, one); roll.setMatrixAt(i, M4);
    for (const s of [0, 1]) { M4.compose(v3(x, YB - BT - 0.066, (s ? 1 : -1) * (BELT_HW + 0.19)), q, one); caps.setMatrixAt(2 * i + s, M4); }
  }
  for (let i = 0; i < nl; i++) {
    const x = BELT_X0 + 1.5 + i * LEG;
    for (const s of [0, 1]) { M4.compose(v3(x, (YB - 0.43) / 2, (s ? 1 : -1) * (BELT_HW + 0.26)), q, one); legs.setMatrixAt(2 * i + s, M4); }
    M4.compose(v3(x + 0.6, YB - 2 * RD - 2 * BT - 0.06, 0), q, one); retr.setMatrixAt(i, M4);
  }
  for (const m of [roll, caps, legs, retr]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.instanceMatrix.needsUpdate = true; }
  return [roll, caps, legs, retr];
};
/** direction-of-travel arrows: black stencils on the yellow stringers, pointing the way the belt surface runs (-x) */
const ARROW_GAP = 6;
const arrowDecals = () => {
  const sh = new THREE.Shape();
  sh.moveTo(-0.3, 0); sh.lineTo(-0.1, 0.075); sh.lineTo(-0.1, 0.03); sh.lineTo(0.3, 0.03); sh.lineTo(0.3, -0.03); sh.lineTo(-0.1, -0.03); sh.lineTo(-0.1, -0.075); sh.closePath();
  const geo = new THREE.ShapeGeometry(sh);
  const n = Math.floor((BELT_X1 - BELT_X0 - 4) / ARROW_GAP);
  const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({color: '#141414', roughness: 0.7, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2}), 2 * n);
  const M4 = new THREE.Matrix4(), one = v3(1, 1, 1);
  for (let i = 0; i < n; i++) for (const s of [0, 1]) {
    const z = (s ? 1 : -1) * (BELT_HW + 0.26 + 0.052);
    const q = new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), s ? 0 : Math.PI);
    const qq = s ? q : q.multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 0, 1), Math.PI));   // keep pointing -x when mirrored
    M4.compose(v3(BELT_X0 + 3 + i * ARROW_GAP, YB - 0.33, z), qq, one); m.setMatrixAt(2 * i + s, M4);
  }
  m.frustumCulled = false; m.instanceMatrix.needsUpdate = true;
  return m;
};
/** grass clippings (small flecks) and dust (big soft puffs) lifted by the prop wash beside the belt, blown back in the ground frame */
const DUST_N = 5200;
const dustMat = () => new THREE.ShaderMaterial({
  uniforms: {uScale: {value: 1000}},
  vertexShader: /* glsl */`attribute float aA; attribute float aS; attribute vec3 aC; varying float vA; varying vec3 vC; varying float vSoft; uniform float uScale;
  void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = min(aS * uScale / -mv.z, 46.0);
    vA = aA * smoothstep(2.0, 4.5, -mv.z); vC = aC; vSoft = step(0.1, aS); }`,
  fragmentShader: /* glsl */`varying float vA; varying vec3 vC; varying float vSoft; void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float d = dot(q, q); if (d > 1.0) discard;
    float a = vSoft > 0.5 ? (1.0 - d) * (1.0 - d) : 1.0 - d * d * d;
    gl_FragColor = vec4(vC, vA * a);
    #include <colorspace_fragment>
  }`,
  transparent: true, depthWrite: false, toneMapped: false,
});
const DUST_R = (() => { const R = rng(77); return Array.from({length: DUST_N}, () => [R(), R(), R(), R(), R(), R()]); })();

// ---------- airfield props: edge lights, boundary markers, windsock, hangars ----------
const fieldProps = (hangarN: THREE.Texture) => {
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({color: '#F2F2EE', roughness: 0.5});
  const orange = new THREE.MeshStandardMaterial({color: '#FF6A1F', roughness: 0.55});
  const stalk = new THREE.MeshStandardMaterial({color: '#E9C21A', roughness: 0.5});
  const lens = new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.1, transmission: 0.0, emissive: new THREE.Color('#FFF6D8'), emissiveIntensity: 0.35, clearcoat: 1});
  for (let x = BELT_X0; x < BELT_X1 + 300; x += 15) for (const s of [-1, 1]) {
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.36, 10), stalk); st.position.set(x, 0.18, s * 4.7);
    const ln = new THREE.Mesh(new THREE.SphereGeometry(0.075, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.6), lens); ln.position.set(x, 0.38, s * 4.7);
    st.castShadow = true; ln.castShadow = true; g.add(st, ln);
  }
  // boundary markers: orange/white striped boards on stakes, every 30 m
  for (let x = BELT_X0 + 7.5; x < BELT_X1 + 300; x += 30) for (const s of [-1, 1]) {
    const grp = new THREE.Group();
    for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.9), i % 2 ? white : orange); b.position.y = 0.2 + i * 0.16; b.castShadow = true; grp.add(b); }
    grp.position.set(x, 0, s * 9.5); grp.rotation.y = 0.15 * s; g.add(grp);
  }
  // windsock (calm day: it hangs) on the far side
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 5.2, 12), white); pole.position.set(168, 2.6, 22); pole.castShadow = true; g.add(pole);
  for (let i = 0; i < 5; i++) {
    const r0 = 0.34 - i * 0.045, r1 = r0 - 0.045;
    const seg = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, 0.42, 20, 1, true), i % 2 ? white : orange);
    const sm = (seg.material as THREE.MeshStandardMaterial).clone(); sm.side = THREE.DoubleSide; seg.material = sm;
    // hanging: tilted down from the ring, slight sag per segment
    const ang = 0.25 + i * 0.12;
    seg.position.set(168 + 0.18 + Math.sin(ang) * (0.21 + i * 0.4) * 0.5, 5.05 - (0.21 + i * 0.4) * Math.cos(ang) * 0.95, 22);
    seg.rotation.z = ang; seg.castShadow = true; g.add(seg);
  }
  // hangars in the haze: arched corrugated roofs
  hangarN.wrapS = hangarN.wrapT = THREE.RepeatWrapping;
  const wall = new THREE.MeshStandardMaterial({color: '#B9BDB8', roughness: 0.6, metalness: 0.35, normalMap: hangarN, normalScale: new THREE.Vector2(0.6, 0.6)});
  const roof = new THREE.MeshStandardMaterial({color: '#9FA6A6', roughness: 0.45, metalness: 0.5, normalMap: hangarN, normalScale: new THREE.Vector2(0.6, 0.6)});
  const door = new THREE.MeshStandardMaterial({color: '#2E3336', roughness: 0.7});
  const H: [number, number, number, number][] = [[60, 330, 62, 1.35], [135, 345, 52, 1.25], [215, 330, 66, 1.4], [400, 360, 70, 1.45], [-80, 350, 56, 1.3]];
  for (const [x, z, w, sc] of H) {
    const grp = new THREE.Group();
    const d = 32 * sc, h = 7 * sc;
    const box = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wall); box.position.y = h / 2; grp.add(box);
    const arch = new THREE.Mesh(new THREE.CylinderGeometry(d / 2, d / 2, w, 48, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).scale(1, 0.38, 1), roof);
    arch.position.y = h; grp.add(arch);
    const dr = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.7, h * 0.85), door); dr.position.set(0, h * 0.43, -d / 2 - 0.05); dr.rotation.y = Math.PI; grp.add(dr);
    grp.position.set(x, 0, z); grp.traverse((c) => { c.castShadow = true; c.receiveShadow = true; }); g.add(grp);
  }
  return g;
};

// ---------- slipstream streaks (the reason, on screen) + blown grass clippings ----------
const STREAKS = 22;
const streakMat = () => new THREE.ShaderMaterial({
  uniforms: {uTime: {value: 0}, uO: {value: 0.5}},
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: /* glsl */`varying vec2 vUv; uniform float uTime; uniform float uO;
  void main() {
    float s = vUv.x;                                   // 0 at the prop disc -> 1 far behind
    float ph = fract(s * 5.0 - uTime * 2.6);
    float dash = smoothstep(0.0, 0.3, ph) * (1.0 - smoothstep(0.5, 1.0, ph));
    float fade = smoothstep(0.06, 0.24, s) * (1.0 - smoothstep(0.45, 1.0, s));
    float edge = 1.0 - abs(vUv.y - 0.5) * 2.0;
    gl_FragColor = vec4(vec3(0.92, 0.97, 1.0), uO * fade * (0.12 + 0.88 * dash) * edge);
  }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false,
});
const streakGeo = (i: number, phase: number) => {
  const R = rng(300 + i), r0 = 0.55 + 0.4 * R(), a0 = (i / STREAKS) * Math.PI * 2 + R() * 0.3, L = 18 + 9 * R();
  const pts: THREE.Vector3[] = [];
  for (let k = -12; k <= 70; k++) {
    const s = k / 70, d = s * L;                    // d: metres behind the disc (negative = the air being drawn in ahead of it)
    const x = 2.71 - d;
    const contract = s < 0 ? 1 + 0.6 * (-s / (12 / 70)) : 1 - 0.18 * smooth(s * 5) + 0.9 * s * s;
    const a = a0 + phase + Math.max(0, s) * 1.9;    // the slipstream corkscrews the way the prop turns
    const r = r0 * contract;
    const y = 1.23 + r * Math.sin(a) - 0.035 * Math.max(0, d), z = r * Math.cos(a) * (1 + 0.6 * Math.max(0, s));
    pts.push(v3(x, y, z));
  }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 110, 0.012 + 0.008 * R(), 5, false);
};

// ---------- camera ----------
type Key = {t: number; p: [number, number, number]; a: [number, number, number]; fov: number};
const SHOTS: Key[][] = [
  [ // raised, nearly nose-on: the plane coming at us on the belt, the belt running up the tall frame to its tail drum; push in, then swing alongside
    {t: 0.0, p: [17.0, 6.5, -4.5], a: [-6.0, 0.4, 0], fov: 54},
    {t: 2.5, p: [13.0, 5.0, -6.0], a: [-4.0, 0.6, 0], fov: 52},
    {t: 5.0, p: [3.4, 2.6, -13.5], a: [-0.9, 0.95, 0], fov: 46},
    {t: 6.6, p: [0.6, 3.0, -17.5], a: [-1.1, 1.0, 0], fov: 44},
    {t: 8.0, p: [-0.6, 3.0, -17.5], a: [-1.1, 1.0, 0], fov: 44},
  ],
  [ // a pass by the near main wheel: tread blurred, belt streaming under it, idlers below, the wing overhead
    {t: 8.0, p: [1.35, 0.75, -3.5], a: [-0.1, 0.2, -1.25], fov: 52},
    {t: 10.0, p: [0.6, 0.8, -3.7], a: [-0.35, 0.24, -1.25], fov: 52},
  ],
  [ // raised rear quarter: the wash combing the grass; then low alongside for the lift-off (gap + shadows); it rises with the plane
    {t: 10.0, p: [-9.0, 3.6, -9.0], a: [-1.2, 0.5, 0], fov: 50},
    {t: 11.8, p: [-3.5, 2.2, -14.5], a: [0.0, 0.85, 0], fov: 46},
    {t: 13.0, p: [0.5, 1.6, -18.5], a: [-1.2, 0.7, 0], fov: 46},
    {t: 14.0, p: [1.0, 1.8, -19.0], a: [-1.2, 0.9, 0], fov: 46},
    {t: 16.5, p: [2.0, 1.5, -20.0], a: [-1.0, -1.2, 0], fov: 48},
    {t: 20.0, p: [2.5, 2.0, -21.0], a: [-1.2, 0.6, 0], fov: 48},
  ],
];
const hermite = (keys: Key[], t: number) => {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const a = keys[i], b = keys[i + 1], dt = b.t - a.t, u = clamp01((t - a.t) / dt);
  const tan = (j: number, c: number, f: (k: Key) => number) => {
    const p = keys[Math.max(0, j - 1)], n = keys[Math.min(keys.length - 1, j + 1)];
    return j === 0 || j === keys.length - 1 ? 0 : ((f(n) - f(p)) / (n.t - p.t)) * dt * c;
  };
  const H = (f: (k: Key) => number) => {
    const m0 = tan(i, 1, f), m1 = tan(i + 1, 1, f), u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * f(a) + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * f(b) + (u3 - u2) * m1;
  };
  return {p: v3(H((k) => k.p[0]), H((k) => k.p[1]), H((k) => k.p[2])), a: v3(H((k) => k.a[0]), H((k) => k.a[1]), H((k) => k.a[2])), fov: H((k) => k.fov)};
};
const camAt = (t: number) => {
  const shot = t < EV.wheel_close ? SHOTS[0] : t < EV.half ? SHOTS[1] : SHOTS[2];
  return hermite(shot, t);
};
const Rig: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => {
  const {camera} = useThree();
  const k = camera as THREE.PerspectiveCamera;
  k.fov = c.fov; k.aspect = c.aspect; k.near = c.near; k.far = c.far; k.position.copy(c.position); k.quaternion.copy(c.quaternion);
  k.updateProjectionMatrix(); k.updateMatrixWorld();
  return null;
};
const Env: React.FC<{hdr: THREE.DataTexture}> = ({hdr}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const rt = pm.fromEquirectangular(hdr); pm.dispose(); return rt.texture; }, [gl, hdr]);
  scene.environment = env; scene.environmentIntensity = 0.6;
  return null;
};
const SUN = v3(0.79, 0.57, -0.21).normalize();        // mid-morning sun, 35 deg up, from the plane's 3/4 front: shape, and long shadows back over the belt
const SunLight: React.FC<{focus: THREE.Vector3}> = ({focus}) => {
  const l = React.useMemo(() => {
    const d = new THREE.DirectionalLight('#FFF1DC', 4.6);
    d.castShadow = true; d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0002; d.shadow.normalBias = 0.03;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -16; c.right = 16; c.top = 16; c.bottom = -16; c.near = 1; c.far = 300; c.updateProjectionMatrix();
    return d;
  }, []);
  l.position.copy(focus).addScaledVector(SUN, 120); l.target.position.copy(focus); l.target.updateMatrixWorld();
  return <><primitive object={l} /><primitive object={l.target} /></>;
};
const proj = (p: THREE.Vector3, c: THREE.PerspectiveCamera) => { const s = p.clone().project(c); return {x: (s.x + 1) / 2 * DW, y: (1 - s.y) / 2 * DH}; };

// ---------- the hero ----------
export const PlaneTreadmillReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const hdr = useHDR('pt_env.hdr');
  const pano = useTex('pt_sky.jpg');
  const beltC = useTex('pt_belt_c.png', true, true);
  const beltN = useTex('pt_belt_n.png', false, true);
  const hangarN = useTex('pt_hangar_n.png', false, true);
  const beltR = useTex('pt_belt_r.png', false, true);
  const treadN = useTex('pt_tread_n.png', false, true);
  const ready = !!(hdr && pano && beltC && beltN && hangarN && beltR && treadN);
  const sky = React.useMemo(() => (pano ? skyMaterial(pano) : null), [pano]);
  const groundM = React.useMemo(() => (pano ? groundMaterial(pano) : null), [pano]);
  const plane = React.useMemo(() => makePlane(treadN), [treadN]);
  const belt = React.useMemo(() => (beltC && beltN && beltR ? beltParts(beltC, beltN, beltR) : null), [beltC, beltN, beltR]);
  const props3 = React.useMemo(() => (hangarN ? fieldProps(hangarN) : null), [hangarN]);
  const idlers = React.useMemo(idlerMeshes, []), arrows = React.useMemo(arrowDecals, []);
  const dustGeo = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(DUST_N * 3), 3));
    g.setAttribute('aA', new THREE.BufferAttribute(new Float32Array(DUST_N), 1));
    // 60% grass clippings (small, green-straw), 40% dust (big soft beige puffs)
    g.setAttribute('aS', new THREE.BufferAttribute(Float32Array.from(DUST_R.map((r) => (r[5] < 0.6 ? 0.04 + 0.07 * r[2] : 0.35 + 0.6 * r[3]))), 1));
    g.setAttribute('aC', new THREE.BufferAttribute(Float32Array.from(DUST_R.flatMap((r) => (r[5] < 0.6 ? [0.42 + 0.3 * r[4], 0.55 + 0.2 * r[4], 0.2 + 0.15 * r[3]] : [0.80, 0.76, 0.64]))), 3));
    return g;
  }, []);
  const dMat = React.useMemo(dustMat, []);
  const nearG = React.useMemo(() => bladeGeo(230000, 26, 11, 0.09, 0.24, 0.011), []), nearM = React.useMemo(() => bladeMaterial(26), []);
  const midG = React.useMemo(() => bladeGeo(160000, 70, 12, 0.08, 0.2, 0.016), []), midM = React.useMemo(() => bladeMaterial(70), []);
  const sMat = React.useMemo(streakMat, []);
  const streaks = React.useMemo(() => Array.from({length: STREAKS}, (_, i) => streakGeo(i, 0)), []);

  const st = stateAt(t);
  const X = st.x, Y = YB + st.h;
  // the plane
  plane.root.position.set(X, Y, 0);
  plane.root.rotation.set(0, 0, st.pitch);
  plane.wheels.forEach((w, i) => {
    const ang = i < 2 ? st.angM : st.angN;
    w.spin.rotation.z = -ang;
    const om = (i < 2 ? st.rpm : st.rpm * R_MAIN / R_NOSE) * 2 * Math.PI / 60;
    const smear = clamp01((om / 60 - 4) / 10);                     // degrees per frame -> hub detail smears into a disc
    w.disc.forEach((d) => { (d.material as THREE.MeshStandardMaterial).opacity = 0.85 * smear; });
    if (i === 0) plane.rubber.normalScale.setScalar(1.4 * (1 - 0.85 * smear));
  });
  const dm = plane.disc.material as THREE.ShaderMaterial;
  dm.uniforms.uPhase.value = t * 2 * Math.PI * 0.6;
  // belt texture: the surface moves with the belt (ground frame)
  if (belt) {
    const o = -st.belt / BELT_P;
    for (const m of belt.userData.mats as THREE.MeshStandardMaterial[]) {
      for (const tx of m.userData.tex as THREE.Texture[]) tx.offset.x = o;
      (m.userData.u as {uBlur: {value: number}}).uBlur.value = (2 * st.v / 120) / BELT_P;   // 1/120 s shutter, belt passes the camera at 2v
    }
  }
  // camera
  const cs = camAt(t);
  const camPos = v3(X, Y, 0).add(cs.p), camAim = v3(X, Y, 0).add(cs.a);
  camPos.y = Math.max(0.35, camPos.y);
  const cam = new THREE.PerspectiveCamera(cs.fov, W / H, 0.1, 5000);
  cam.position.copy(camPos); cam.lookAt(camAim); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  {
    // each fleck lives PER s: picked up beside the belt behind the prop, thrown back by the jet and dropped
    const pos = dustGeo.attributes.position as THREE.BufferAttribute, al = dustGeo.attributes.aA as THREE.BufferAttribute;
    for (let i = 0; i < DUST_N; i++) {
      const r = DUST_R[i], fleck = r[5] < 0.6, PER = fleck ? 1.4 : 2.2;
      const age = (t + r[0] * PER) % PER, born = t - age;
      const sb = stateAt(Math.max(0, born));
      const side = r[1] < 0.5 ? -1 : 1;
      const air = sb.h < 3 ? 1 - sb.h / 3 : 0;
      const jet = (10 + 10 * r[2]) * (0.75 + 0.25 * clamp01(1 - sb.v / 40));
      const x = sb.x + 1.5 - (1.0 + 9 * r[3]) - jet * age * (1 - 0.22 * age);
      const z = side * (BELT_HW + 0.55 + (fleck ? 3.0 : 2.0) * r[4] + 1.8 * age);
      const y = fleck ? 0.03 + (0.3 + 1.1 * r[2]) * age * Math.exp(-age * 1.3) * 2.2 : 0.15 + 0.9 * age + 0.3 * r[2];
      pos.setXYZ(i, x, y, z);
      al.setX(i, air * (fleck ? 0.95 : 0.3) * Math.sin(Math.PI * age / PER));
    }
    pos.needsUpdate = true; al.needsUpdate = true;
    dMat.uniforms.uScale.value = H / (2 * Math.tan((cs.fov * Math.PI / 180) / 2));
  }
  // background parallax: the panorama's tree line is ~600 m away
  const yaw = camPos.x / (600 * 2 * Math.PI);
  if (sky) sky.uniforms.uYaw.value = yaw;
  const gu = groundM?.userData.u as {uYaw: {value: number}; uCam: {value: THREE.Vector3}} | undefined;
  if (gu) { gu.uYaw.value = yaw; gu.uCam.value.copy(camPos); }
  const propW = v3(2.72, 1.25, 0).applyAxisAngle(v3(0, 0, 1), st.pitch).add(v3(X, Y, 0));
  const wash = 0.75 + 0.25 * clamp01(1 - st.v / 40);              // the slipstream is strongest at low speed and full power
  for (const [m, g] of [[nearM, nearG], [midM, midG]] as const) {
    const u = m.userData.u as BladeU;
    u.uCam.value.copy(camPos); u.uTime.value = t; u.uProp.value.set(propW.x, propW.y, propW.z); u.uWash.value = wash;
    void g;
  }
  sMat.uniforms.uTime.value = t * (1 + st.v / 12);
  sMat.uniforms.uO.value = 0.55 + 0.35 * smooth((t - EV.why + 0.2) / 0.6);

  // ---- overlays ----
  const ov: React.ReactNode[] = [];
  const label = (key: string, txt: React.ReactNode, top: number, o: number, size = 64, left = 50, width = 870) => o > 0.01 && ov.push(
    <div key={key} style={{position: 'absolute', left: left * k, top: top * k, width: width * k, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 16 * k}px)`,
      fontFamily: FONT, fontWeight: 400, fontSize: size * k, lineHeight: 1.1, color: INK, letterSpacing: 2 * k,
      textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.85), 0 0 ${26 * k}px rgba(0,0,0,0.55)`}}>
      <span style={{background: 'rgba(14,30,58,0.55)', padding: `${6 * k}px ${22 * k}px`, borderRadius: 14 * k, boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>{txt}</span></div>);
  label('setup', <>BELT RUNS BACK ▶<br />SAME SPEED</>, 1250, win(t, EV.setup, EV.wheels - 0.1, 0.3), 66);
  label('why', <>THE PROPELLER PUSHES<br /><span style={{color: LIME}}>AIR</span>, NOT THE BELT</>, 1240, win(t, EV.why, PHY.dur - 0.35, 0.35), 62);
  // the WHEELS dial: needle = the wheel on the belt; dashed ghost = the same wheel on a normal runway
  const dO = win(t, EV.wheels, EV.why - 0.25, 0.35);
  if (dO > 0.01) {
    const cx = 225, cy = 1300, R = 150, MAXR = 3000;
    const angOf = (r: number) => (-225 + 270 * clamp01(r / MAXR)) * Math.PI / 180;
    const nd = (r: number, len: number) => [cx + Math.cos(angOf(r)) * len, cy + Math.sin(angOf(r)) * len];
    const [nx, ny] = nd(st.rpm, R * 0.82), [gx, gy] = nd(st.on ? st.rwy : st.rpm / 2, R * 0.82);
    const ticks = Array.from({length: 31}, (_, i) => i * 100);
    ov.push(<svg key="dial" width={W} height={H} style={{position: 'absolute', inset: 0, opacity: dO}}>
      <defs>
        <radialGradient id="ptface" cx="50%" cy="40%" r="60%"><stop offset="0%" stopColor="#23272d" /><stop offset="100%" stopColor="#0a0c0f" /></radialGradient>
        <linearGradient id="ptbezel" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#e7e9ec" /><stop offset="55%" stopColor="#7c8188" /><stop offset="100%" stopColor="#c3c7cc" /></linearGradient>
      </defs>
      <g transform={`scale(${k})`}>
        <circle cx={cx} cy={cy + 6} r={R + 16} fill="rgba(0,0,0,0.35)" />
        <circle cx={cx} cy={cy} r={R + 14} fill="url(#ptbezel)" />
        <circle cx={cx} cy={cy} r={R} fill="url(#ptface)" />
        {ticks.map((r) => { const a = angOf(r), big = r % 500 === 0, l0 = R * (big ? 0.8 : 0.88);
          return <line key={r} x1={cx + Math.cos(a) * l0} y1={cy + Math.sin(a) * l0} x2={cx + Math.cos(a) * R * 0.95} y2={cy + Math.sin(a) * R * 0.95} stroke="#E9ECEF" strokeWidth={big ? 5 : 2} />; })}
        <line x1={cx} y1={cy} x2={gx} y2={gy} stroke="#E9ECEF" strokeWidth={6} strokeDasharray="10 9" opacity={0.55} strokeLinecap="round" />
        <line x1={cx} y1={cy} x2={nx} y2={ny} stroke={LIME} strokeWidth={9} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={16} fill="#d9dce0" />
        <text x={cx} y={cy + 92} textAnchor="middle" fontFamily={UIF} fontSize={46} fill="#FFFFFF" style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(st.rpm).toLocaleString('en-US')}</text>
      </g>
    </svg>);
    ov.push(<div key="dialcap" style={{position: 'absolute', left: (cx + R + 34) * k, top: (cy - 66) * k, opacity: dO, fontFamily: FONT, fontSize: 64 * k, lineHeight: 1.05, color: INK,
      textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.85)`}}>
      <span style={{background: 'rgba(14,30,58,0.55)', padding: `${6 * k}px ${18 * k}px`, borderRadius: 14 * k}}>WHEELS <span style={{color: LIME}}>×2</span></span>
      <div style={{fontFamily: UIF, fontSize: 44 * k, marginTop: 14 * k, opacity: 0.92, letterSpacing: 1 * k}}>RPM</div></div>);
  }
  ov.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1452 * k, fontFamily: UIF, fontSize: 30 * k, color: '#F2F4F6', opacity: 0.85,
    letterSpacing: 2 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.9)', background: 'rgba(8,16,28,0.42)', padding: `${4 * k}px ${14 * k}px`, borderRadius: 10 * k}}>SIMULATION · REAL SPEED · NO WIND</div>);

  // payoff flash: a soft sky-white bloom at lift-off; cut flashes on the two hard cuts
  const pq = t - EV.payoff;
  const flash = pq > -0.05 ? Math.exp(-Math.max(0, pq) * 2.4) * smooth((pq + 0.05) / 0.05) : 0;
  const cut = Math.min(Math.abs(t - EV.wheel_close), Math.abs(t - EV.half));
  const cutFlash = Math.exp(-Math.pow(cut / 0.05, 2));
  const wheelScr = proj(v3(X, Y, -1.25), cam);
  void wheelScr;

  return (
    <AbsoluteFill style={{background: '#9cc0e8'}}>
      {ready && <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.95}} shadows>
        <Rig c={cam} />
        {hdr && <Env hdr={hdr} />}
        <fogExp2 attach="fog" args={['#c4d4e6', 0.0011]} />
        {sky && <mesh position={camPos} scale={3000} material={sky} renderOrder={-10} frustumCulled={false}><sphereGeometry args={[1, 64, 32]} /></mesh>}
        <SunLight focus={v3(X + 1, YB, 0)} />
        <hemisphereLight args={['#DCE6F2', '#B8BBB0', 0.3]} />
        {groundM && <mesh material={groundM} rotation={[-Math.PI / 2, 0, 0]} position={[camPos.x, 0, camPos.z]} receiveShadow><planeGeometry args={[1400, 1400]} /></mesh>}
        <mesh geometry={nearG} material={nearM} frustumCulled={false} receiveShadow />
        <mesh geometry={midG} material={midM} frustumCulled={false} receiveShadow />
        {belt && <primitive object={belt} />}
        {idlers.map((m, i) => <primitive key={`id${i}`} object={m} />)}<primitive object={arrows} />
        <points geometry={dustGeo} material={dMat} frustumCulled={false} renderOrder={4} />
        {props3 && <primitive object={props3} />}
        <primitive object={plane.root} />
        <group position={[X, Y, 0]} rotation={[0, 0, st.pitch]}>
          {streaks.map((g, i) => <mesh key={i} geometry={g} material={sMat} frustumCulled={false} renderOrder={6} />)}
        </group>
      </ThreeCanvas>}
      <div style={{position: 'absolute', inset: 0}}>{ov}</div>
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 45%, rgba(255,255,240,0.7), rgba(255,255,255,0) 60%)', opacity: flash * 0.7, mixBlendMode: 'screen'}} />}
      {cutFlash > 0.01 && <div style={{position: 'absolute', inset: 0, background: '#ffffff', opacity: cutFlash * 0.3}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, transparent 60%, rgba(0,10,20,0.28) 100%)'}} />
    </AbsoluteFill>
  );
};
