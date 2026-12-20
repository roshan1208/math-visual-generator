/** antipodes reel hero (vertical 1080x1920): "Dig down from the US: China?" (REELS_PLANS #46).
 * A lacquered desk globe (NASA Blue Marble) on a brass stand in a plum study. A steel needle is pushed straight through
 * the centre: from Kansas it comes out in the Indian Ocean (the globe spins on its stand while it digs, carrying the exit
 * to the front); flicked round, from Argentina it comes out in China (the payoff). Then the globe peels flat into a map
 * and a tracing-paper copy of the land flips about the equator and slides half a world: every place lands on its
 * opposite (antipode = (-lat, lon + 180)). Masks and numbers: videos/antipodes/reel/bake.py (Natural Earth 1:50m).
 * Times come from shots.json events (vars). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cam, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Flash, Glow} from './sunlight_age_common';
import AP from './data/antipodes_reel.json';

const C = {BG: '#160C1C', INK: '#F2E8F5', DIM: '#9A87A6', MAG: '#FF5FA8', ICE: '#B49BFF', ROSE: '#FF8E6B'};
const FONT = "'Segoe UI Semibold', 'Segoe UI', Arial, sans-serif";
const DH = 1920;
const D2R = Math.PI / 180;
const UP = new THREE.Vector3(0, 1, 0);
const TILT = -23.4 * D2R;                       // a desk globe leans on its stand like the real axis
const R_IC = 1221.5 / 6371, R_OC = 3480 / 6371; // inner / outer core radii (PREM), true scale
const KEY = new THREE.Vector3(-0.55, 0.62, 0.62).normalize();
const RIM = new THREE.Vector3(0.75, 0.25, -0.62).normalize();
const DESK_Y = -1.46;
const MAP_W = 3.0, MAP_H = 1.5;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const backOut = (x: number, c = 1.3) => { const t = clamp01(x), y = t - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');
const ease = (t: number, a: number, b: number) => smoother((t - a) / (b - a));

/** Same convention as antipodes_common / three's SphereGeometry uv: lon 0 -> +x, lon 90 -> -z, north +y. */
const geo = (lat: number, lon: number, r = 1) => {
  const la = lat * D2R, lo = lon * D2R;
  return new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo)).multiplyScalar(r);
};
const city = (k: keyof typeof AP.cities) => AP.cities[k];
const KANSAS = geo(city('kansas').lat, city('kansas').lon);
const BEIJING = geo(city('beijing').lat, city('beijing').lon);
const ARG = BEIJING.clone().negate();          // Beijing's antipode: Argentina, near Bahía Blanca
const US_C = geo(39.0, -98.5), CN_C = geo(35.5, 103.5);
const mapPt = (lat: number, lon: number) => new THREE.Vector3((lon / 360) * MAP_W, (lat / 180) * MAP_H, 0);

// ---------- camera ----------
const frame = (target: THREE.Vector3, azDeg: number, elDeg: number, ppu: number, fov: number, sx: number, sy: number): Cam => {
  const az = azDeg * D2R, el = elDeg * D2R;
  const d = (DH / 2) / (ppu * Math.tan(fov * Math.PI / 360));
  const back = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  const fwd = back.clone().negate();
  const right = fwd.clone().cross(UP).normalize(), up = right.clone().cross(fwd).normalize();
  const look = target.clone().add(right.multiplyScalar(-(sx - 540) / ppu)).add(up.multiplyScalar((sy - 960) / ppu));
  return {pos: look.clone().add(back.multiplyScalar(d)), look, fov};
};
type Pose = [number, number, number, number, number];   // az, el, ppu, sx, sy
const poseAt = (t: number, keys: [number, Pose][]): Pose => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, p1] = keys[i], [t0, p0] = keys[i - 1];
    if (t <= t1) { const k = smoother((t - t0) / (t1 - t0)); return p0.map((v, j) => lerp(v, p1[j], k)) as Pose; }
  }
  return keys[keys.length - 1][1];
};
const shake = (c: Cam, t: number, t0: number, amp: number): Cam => {
  const k = t - t0; if (k < 0 || k > 0.8) return c;
  const d = c.pos.distanceTo(c.look), a = amp * d * 0.004 * Math.exp(-k * 6) * Math.sin(k * 55);
  const v = new THREE.Vector3(a, a * 0.6, 0);
  return {pos: c.pos.clone().add(v), look: c.look.clone().add(v), fov: c.fov};
};
const Rig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = cam.fov; c.near = 0.05; c.far = 100;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
const Env: React.FC = () => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const tx = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return tx; }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 0.55;
  scene.background = null;
  return null;
};

// ---------- assets ----------
const useTex = (file: string, srgb: boolean) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.wrapS = THREE.RepeatWrapping; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// ---------- the globe: lacquered print, x-ray glass, country fills, ripple, and the peel to a flat map ----------
const globeMat = (back: boolean) => new THREE.ShaderMaterial({
  uniforms: {uDay: {value: null}, uMask: {value: null}, uCam: {value: new THREE.Vector3()}, uGlass: {value: 0},
    uUS: {value: 0}, uCN: {value: 0}, uAR: {value: 0}, uExit: {value: new THREE.Vector3()}, uRip: {value: -1}, uStrike: {value: new THREE.Vector3()},
    uSk: {value: -1}, uMorph: {value: 0}, uFrontU: {value: 0.5}, uMapX: {value: new THREE.Vector3(1, 0, 0)}, uMapY: {value: new THREE.Vector3(0, 1, 0)},
    uMapC: {value: new THREE.Vector3()}, uDim: {value: 0}, uKey: {value: KEY.clone()}, uRim: {value: RIM.clone()}},
  vertexShader: `uniform float uMorph; uniform float uFrontU; uniform vec3 uMapX; uniform vec3 uMapY; uniform vec3 uMapC;
    varying vec2 vUv; varying vec3 vN; varying vec3 vW; varying vec3 vL; varying float vKm;
    void main(){
      vUv = uv; vL = normalize(position);
      vec3 sp = (modelMatrix * vec4(position, 1.0)).xyz;
      vec3 pl = uMapC + (uv.x - 0.5) * ${MAP_W.toFixed(3)} * uMapX + (uv.y - 0.5) * ${MAP_H.toFixed(3)} * uMapY;
      float du = abs(uv.x - uFrontU); du = min(du, 1.0 - du);
      float km = clamp(uMorph * 1.7 - du * 1.4, 0.0, 1.0); km = km * km * (3.0 - 2.0 * km);
      vKm = km;
      vec3 w = mix(sp, pl, km);
      vec3 ns = normalize(mat3(modelMatrix) * normal), np = normalize(cross(uMapX, uMapY));
      vN = normalize(mix(ns, np, km));
      vW = w;
      gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
    }`,
  fragmentShader: `uniform sampler2D uDay; uniform sampler2D uMask; uniform vec3 uCam; uniform float uGlass;
    uniform float uUS; uniform float uCN; uniform float uAR; uniform vec3 uExit; uniform float uRip; uniform vec3 uStrike; uniform float uSk;
    uniform float uDim; uniform vec3 uKey; uniform vec3 uRim;
    varying vec2 vUv; varying vec3 vN; varying vec3 vW; varying vec3 vL; varying float vKm;
    vec3 msk(vec2 o){ return texture2D(uMask, vUv + o).rgb; }
    void main(){
      vec3 N = normalize(vN); ${back ? 'N = -N;' : ''}
      vec3 V = normalize(uCam - vW);
      vec3 day = texture2D(uDay, vUv).rgb;
      vec3 m = msk(vec2(0.0));
      // outline: the largest change over a ring of taps (~5 texels), so borders read at globe size
      float d = 0.0011; vec3 e = vec3(0.0);
      for (int i = 0; i < 8; i++) { float a = float(i) * 0.785398; vec3 s = msk(vec2(cos(a) * d * 0.5, sin(a) * d)); e = max(e, abs(s - m)); }
      float lat = vUv.y - 0.5;
      // lacquered print: warm key + lilac rim + plum ambient; clearcoat glint from the lamp
      // a printed satellite globe: the dark Blue Marble sea is inked a deep lacquer blue (sea-floor shading kept)
      float sea = 1.0 - m.r;
      float lum = dot(day, vec3(0.3, 0.5, 0.2));
      vec3 ink = mix(vec3(0.035, 0.125, 0.24), vec3(0.075, 0.26, 0.40), clamp(lum * 5.0, 0.0, 1.0));
      day = mix(day * 1.12, ink, sea * 0.92);
      float nl = (max(dot(N, uKey), 0.0) + 0.3 * max(dot(N, uKey) + 0.6, 0.0)) / 1.3;
      vec3 col = day * (vec3(0.26, 0.18, 0.28) + vec3(1.15, 1.0, 0.88) * nl);
      float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0);
      col += day * vec3(0.55, 0.45, 0.95) * fres * max(dot(N, uRim) + 0.35, 0.0) * 0.9;
      vec3 H = normalize(uKey + V);
      col += vec3(1.0, 0.9, 0.78) * (pow(max(dot(N, H), 0.0), 420.0) * 0.6 + pow(max(dot(N, H), 0.0), 40.0) * 0.03) * (1.0 - vKm);
      col += vec3(0.55, 0.42, 0.85) * fres * 0.10;
      // country fills (magenta = the answer, lilac = the US) + bright borders
      vec3 MAG = vec3(1.0, 0.37, 0.66), ICE = vec3(0.71, 0.61, 1.0);
      float cn = m.b * (lat > 0.0 ? uCN : uAR), us = m.g * uUS;
      col = mix(col, col * 0.45 + MAG * 0.62, cn * 0.75) + MAG * e.b * (lat > 0.0 ? uCN : uAR) * 1.4;
      col = mix(col, col * 0.5 + ICE * 0.5, us * 0.7) + ICE * e.g * uUS * 1.3;
      // splash: rings running out from the exit point (local frame, so they turn with the globe)
      if (uRip >= 0.0) {
        float ang = acos(clamp(dot(vL, uExit), -1.0, 1.0));
        float r = ang - uRip * 0.55;
        float ring = exp(-pow(r * 60.0, 2.0)) + 0.6 * exp(-pow((r + 0.06) * 60.0, 2.0)) + 0.35 * exp(-pow((r + 0.12) * 60.0, 2.0));
        col += vec3(0.75, 0.92, 1.0) * ring * exp(-uRip * 1.6) * step(0.0, ang - 0.004) * 1.3;
      }
      if (uSk >= 0.0) {
        float ang = acos(clamp(dot(vL, uStrike), -1.0, 1.0));
        float r = ang - uSk * 0.7;
        col += MAG * exp(-pow(r * 40.0, 2.0)) * exp(-uSk * 1.8) * 1.6;
      }
      col *= mix(1.0, 0.62, uDim * vKm);
      // x-ray glass: the print thins to a tinted shell; edges stay brighter (fresnel)
      float g = uGlass * (1.0 - vKm);
      float alpha = mix(1.0, ${back ? '0.18' : '0.34'} + 0.45 * fres, g);
      col = mix(col, col * 0.85 + vec3(0.10, 0.05, 0.12) * fres, g);
      gl_FragColor = vec4(col, alpha);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true, side: back ? THREE.BackSide : THREE.FrontSide,
});

// ---------- the tracing paper: a copy of the land that flips about the equator and slides half a world ----------
const ghostMat = () => new THREE.ShaderMaterial({
  uniforms: {uMask: {value: null}, uShift: {value: 0}, uO: {value: 0}, uFlip: {value: 0}, uMatch: {value: 0}, uLit: {value: 0}},
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform sampler2D uMask; uniform float uShift; uniform float uO; uniform float uFlip; uniform float uMatch; uniform float uLit;
    varying vec2 vUv;
    void main(){
      vec2 uv = vec2(vUv.x - uShift, vUv.y);   // no fract: the mask repeats in u, and fract's jump would pick the smallest mip (a seam line)
      vec3 m = texture2D(uMask, uv).rgb;
      float d = 0.0014; vec3 e = vec3(0.0);
      for (int i = 0; i < 8; i++) { float a = float(i) * 0.785398; vec3 s = texture2D(uMask, vec2(uv.x + cos(a) * d * 0.5, uv.y + sin(a) * d)).rgb; e = max(e, abs(s - m)); }
      vec3 MAG = vec3(1.0, 0.37, 0.66), ICE = vec3(0.71, 0.61, 1.0), PAPER = vec3(0.98, 0.9, 0.96);
      float isCN = m.b * step(0.5, vUv.y);           // only China's copy (Argentina's sits in the south half)
      vec3 col = PAPER * (m.r * 0.16 + e.r * 0.85);
      col = mix(col, ICE * (0.35 + 1.2 * e.g) , clamp(m.g * uLit + e.g * uLit, 0.0, 1.0));
      col = mix(col, MAG * (0.45 + 1.3 * e.b), clamp((isCN + e.b * step(0.5, vUv.y)) * uLit, 0.0, 1.0));
      float a = clamp(m.r * 0.32 + e.r * 0.9 + (m.g + isCN) * 0.45 * uLit, 0.0, 1.0);
      // where the copy lands on real land (the screen point's real land: mirrored back when flipped)
      float real = texture2D(uMask, vec2(vUv.x, mix(vUv.y, 1.0 - vUv.y, step(0.5, uFlip)))).r;
      float hit = m.r * real * uMatch;
      col = mix(col, vec3(1.0, 0.56, 0.42), hit * 0.9); a = max(a, hit * 0.9);
      gl_FragColor = vec4(col * 1.25, a * uO);
      #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide,
});

// walnut desk, procedural grain (no texture to credit)
const deskMat = () => new THREE.ShaderMaterial({
  uniforms: {uO: {value: 1}},
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform float uO; varying vec3 vW;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    void main(){
      vec2 p = vW.xz;
      float g = n(vec2(p.x * 0.7, p.y * 9.0)) * 0.6 + n(vec2(p.x * 2.0, p.y * 30.0)) * 0.4;
      float ring = sin((p.y + 0.35 * n(p * 1.3)) * 22.0) * 0.5 + 0.5;
      vec3 col = mix(vec3(0.13, 0.065, 0.05), vec3(0.24, 0.13, 0.085), g * 0.7 + ring * 0.3);
      // lamp pool (warm, upper left) and the globe's soft contact shadow
      float pool = exp(-dot(p - vec2(-0.9, 0.6), p - vec2(-0.9, 0.6)) * 0.12);
      float sh = 1.0 - 0.72 * exp(-dot(p - vec2(0.25, -0.1), p - vec2(0.25, -0.1)) * 1.4);
      col *= (0.35 + 1.1 * pool) * sh;
      // glossy sheen toward the back
      col += vec3(0.20, 0.11, 0.16) * smoothstep(-1.0, -5.0, p.y) * 0.5;
      float fade = smoothstep(9.0, 3.0, length(p));
      gl_FragColor = vec4(col, uO * fade);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false,
});

const glowLine = () => new THREE.ShaderMaterial({
  uniforms: {uO: {value: 0}},
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform float uO; varying vec2 vUv;
    void main(){ float a = uO * (0.55 + 0.45 * sin(vUv.y * 40.0)); gl_FragColor = vec4(vec3(1.0, 0.45, 0.72) * a * 1.8, a); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
});

/** Deterministic burst particles: splash droplets (fall back to the sea) or strike sparks (fly out, drag). */
const Burst: React.FC<{q: THREE.Quaternion; at: THREE.Vector3; t: number; n: number; color: string; speed: number; fall: number; size: number; seed: number}> =
  ({q, at, t, n, color, speed, fall, size, seed}) => {
  const geom = React.useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); return g; }, [n]);
  if (t < 0 || t > 1.6) return null;
  const nrm = at.clone().normalize();
  const tA = new THREE.Vector3().crossVectors(nrm, Math.abs(nrm.y) < 0.9 ? UP : new THREE.Vector3(1, 0, 0)).normalize();
  const tB = new THREE.Vector3().crossVectors(nrm, tA);
  const P = geom.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < n; i++) {
    const a = hash(i * 1.7 + seed) * Math.PI * 2, s = Math.pow(hash(i * 3.1 + seed), 0.6), up = 0.35 + 0.65 * hash(i * 5.3 + seed);
    const v = nrm.clone().multiplyScalar(up).addScaledVector(tA, Math.cos(a) * s * 0.8).addScaledVector(tB, Math.sin(a) * s * 0.8).multiplyScalar(speed * (0.5 + hash(i * 7.9 + seed)));
    const tt = t * (0.8 + 0.4 * hash(i * 2.2 + seed));
    const p = at.clone().addScaledVector(v, (1 - Math.exp(-tt * 3)) / 3).addScaledVector(nrm, -fall * tt * tt);
    p.applyQuaternion(q);
    P.setXYZ(i, p.x, p.y, p.z);
  }
  P.needsUpdate = true;
  return (
    <points geometry={geom} renderOrder={9}>
      <pointsMaterial color={color} size={size} sizeAttenuation transparent opacity={Math.max(0, 1 - t / 1.4)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </points>
  );
};

// ---------- the reel ----------
export const AntipodesReel: React.FC<HeroCtx> = ({p: props, t, k, vars: v}) => {
  const W = props.width, H = props.height;
  const day = useTex('gtr_earth.jpg', true);
  const mask = useTex('ap_reel_mask.png', false);
  const front = React.useMemo(() => globeMat(false), []);
  const backM = React.useMemo(() => globeMat(true), []);
  const ghost = React.useMemo(ghostMat, []);
  const desk = React.useMemo(deskMat, []);
  const trail = React.useMemo(glowLine, []);
  const sphere = React.useMemo(() => new THREE.SphereGeometry(1, 320, 160), []);

  // ---- the needle: which dig, and how deep (p = tip position along the entry axis, 1 = surface, -1 = far side) ----
  const dig2 = t >= v.flip + 0.75;
  const entry = dig2 ? ARG : KANSAS;
  let pTip: number;
  if (!dig2) {
    pTip = t < v.plunge ? 1.0 + 0.22 * Math.pow(1 - t / v.plunge, 1.6)
      : t < v.centre ? lerp(1.0, 0.0, Math.pow(clamp01((t - v.plunge) / (v.centre - v.plunge)), 1.25))
      : t < v.splash - 0.15 ? lerp(0.0, -0.985, (t - v.centre) / (v.splash - 0.15 - v.centre))
      : lerp(-0.985, -1.12, smoother((t - v.splash + 0.15) / 0.3));
    pTip = lerp(pTip, 2.2, Math.pow(clamp01((t - v.flip) / 0.45), 2));            // withdrawn back out through Kansas
  } else {
    pTip = t < v.plunge2 ? lerp(1.9, 1.0, smoother((t - v.aim) / (v.plunge2 - v.aim)))
      : t < v.centre2 ? lerp(1.0, 0.0, Math.pow(clamp01((t - v.plunge2) / (v.centre2 - v.plunge2)), 1.15))
      : t < v.china - 0.12 ? lerp(0.0, -0.985, (t - v.centre2) / (v.china - 0.12 - v.centre2))
      : lerp(-0.985, -1.16, smoother((t - v.china + 0.12) / 0.3));
  }
  const needleO = dig2 ? smooth((t - v.aim + 0.1) / 0.35) * (1 - smooth((t - v.unroll) / 0.4)) : 1 - smooth((t - v.flip - 0.05) / 0.3);
  const depthKm = clamp01((1 - pTip) / 2) * AP.diameter_km;

  // ---- the globe spins on its stand (facing longitude F: the meridian toward the camera), westward throughout ----
  // segments (deg of facing longitude): drift, dig-1 spin, drift, the flick (overshoots), dig-2 spin, drift, the unroll to lon 0
  const F = -168 - 9.2 * (1 - Math.pow(1 - clamp01(t / (v.plunge + 0.5)), 2.2))
    - 84.8 * ease(t, v.plunge + 0.5, v.splash - 0.2)
    - 2.0 * clamp01((t - v.splash) / (v.flip + 0.4 - v.splash))
    - 219.6 * backOut((t - v.flip - 0.4) / 1.5, 0.9)
    - 100 * ease(t, v.plunge2 + 0.2, v.china)
    - 1.25 * clamp01((t - v.china) / (v.unroll - v.china))
    - 135.15 * ease(t, v.unroll, v.trace);
  const jolt = t > v.china ? 0.06 * Math.exp(-(t - v.china) * 4) * Math.sin((t - v.china) * 26) : 0;
  const tilt = TILT * (1 - ease(t, v.unroll, v.trace)) + jolt;
  const rot = new THREE.Euler(0, -(90 + F) * D2R, 0, 'XYZ');
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), tilt).multiply(new THREE.Quaternion().setFromEuler(rot));
  const wp = (local: THREE.Vector3) => local.clone().applyQuaternion(q);

  // ---- states ----
  const glass = smooth((t - v.plunge) / 0.5) * (1 - smooth((t - v.splash - 0.6) / 0.6))
    + smooth((t - v.plunge2) / 0.4) * (0.85 - 0.25 * smooth((t - v.china - 0.3) / 0.8) - 0.6 * smooth((t - v.unroll) / 0.5));
  const usO = (1 - smooth((t - v.plunge - 0.8) / 0.6)) * 0.9;
  const cnO = clamp01(0.8 * (1 - smooth((t - v.plunge) / 0.5)) + 0.85 * smooth((t - v.splash - 0.4) / 0.5) * (1 - smooth((t - v.flip) / 0.5)) + smooth((t - v.china) / 0.15))
    * (1 - smooth((t - v.unroll - 0.4) / 0.6));
  const arO = smooth((t - v.aim) / 0.4) * (1 - smooth((t - v.unroll) / 0.6));
  const morph = smoother((t - v.unroll) / (v.trace - v.unroll));
  const dim = smooth((t - v.trace) / 0.5) * 0.3;
  const standO = 1 - smooth(morph / 0.18);

  // ---- camera ----
  const pose = poseAt(t, [
    [0, [90, 46, 296, 540, 1010]], [v.plunge, [90, 41, 322, 540, 1010]],
    [v.splash, [90, 3, 352, 540, 990]], [v.flip, [90, 2, 340, 540, 995]],
    [v.plunge2, [90, -7, 338, 540, 1000]], [v.china, [90, 13, 380, 560, 1010]], [v.unroll, [90, 12, 392, 560, 1010]],
    [v.trace, [90, 0, 330, 540, 980]], [v.slide, [90, 0, 336, 540, 980]], [v.land + 0.6, [90, 0, 530, 452, 905]], [v.dur, [90, 0, 545, 449, 905]],
  ]);
  const drift = Math.sin(t * 0.7) * 1.2;
  let cam = frame(new THREE.Vector3(0, 0, 0), pose[0] + drift, pose[1], pose[2], 30, pose[3], pose[4]);
  cam = shake(cam, t, v.splash, 1.0); cam = shake(cam, t, v.china, 1.8); cam = shake(cam, t, v.centre, 0.4); cam = shake(cam, t, v.land, 0.6);
  const camD = cam.pos.distanceTo(cam.look);
  const ppu = (DH / 2) / (camD * Math.tan(cam.fov * Math.PI / 360));
  // map frame: faces the camera, through the globe's centre
  const fwd = cam.look.clone().sub(cam.pos).normalize();
  const mX = fwd.clone().cross(UP).normalize(), mY = mX.clone().cross(fwd).normalize();

  for (const m of [front, backM]) {
    const u = m.uniforms;
    u.uDay.value = day; u.uMask.value = mask; u.uCam.value.copy(cam.pos); u.uGlass.value = glass;
    u.uUS.value = usO; u.uCN.value = cnO; u.uAR.value = arO;
    u.uExit.value.copy(KANSAS).negate(); u.uRip.value = t >= v.splash - 0.1 && t < v.splash + 3 ? t - v.splash + 0.1 : -1;
    u.uStrike.value.copy(BEIJING); u.uSk.value = t >= v.china - 0.05 && t < v.china + 2.5 ? t - v.china + 0.05 : -1;
    u.uMorph.value = morph; u.uFrontU.value = 0.875; u.uMapX.value.copy(mX); u.uMapY.value.copy(mY); u.uMapC.value.set(0, 0, 0); u.uDim.value = dim;
  }
  // tracing paper
  const flipK = smoother((t - v.flipg) / 0.75), slideK = smoother((t - v.slide) / (v.land - v.slide));
  ghost.uniforms.uMask.value = mask; ghost.uniforms.uO.value = smooth((t - v.trace) / 0.4); ghost.uniforms.uFlip.value = flipK;
  ghost.uniforms.uShift.value = 0.5 * slideK; ghost.uniforms.uMatch.value = smooth((t - v.land - 0.1) / 0.4);
  ghost.uniforms.uLit.value = smooth((t - v.slide - 0.6) / 0.5);
  desk.uniforms.uO.value = 1 - smooth((t - v.unroll) / 0.8) * 0.85;

  // needle geometry (world)
  const axisW = wp(entry);
  const tipW = axisW.clone().multiplyScalar(pTip);
  const L = 2.4;
  const tailW = axisW.clone().multiplyScalar(pTip + L);
  const mid = tipW.clone().add(tailW).multiplyScalar(0.5);
  const needleQ = new THREE.Quaternion().setFromUnitVectors(UP, axisW.clone().normalize());
  const tipQ = new THREE.Quaternion().setFromUnitVectors(UP, axisW.clone().normalize().negate());
  const trailFrom = axisW.clone().multiplyScalar(1.0), trailTo = axisW.clone().multiplyScalar(Math.max(-1, Math.min(1, pTip)));
  const trailLen = trailFrom.distanceTo(trailTo);
  trail.uniforms.uO.value = glass * 0.9 * (pTip < 1 ? 1 : 0) * needleO;

  if (!day || !mask) return null;

  // ---- 2D anchors ----
  const pt = (p: THREE.Vector3) => project(p, cam, W, H);
  const facing = (local: THREE.Vector3) => wp(local).dot(cam.pos.clone().normalize()) > 0.12;
  const usP = pt(wp(US_C).multiplyScalar(1.02)), cnP = pt(wp(CN_C).multiplyScalar(1.02));
  const exitP = pt(wp(KANSAS.clone().negate()).multiplyScalar(1.02)), bjP = pt(wp(BEIJING).multiplyScalar(1.02)), arP = pt(wp(ARG).multiplyScalar(1.02));
  const centreP = pt(new THREE.Vector3());
  const counterO = (smooth((t - v.plunge) / 0.3) * (1 - smooth((t - v.splash - 0.6) / 0.4))) + (smooth((t - v.plunge2 - 0.2) / 0.3) * (1 - smooth((t - v.china - 0.5) / 0.4)));
  const atCentre = (Math.abs(pTip) < 0.12 && needleO > 0.5);
  const slam = (t0: number) => (t >= t0 ? 0.18 * Math.exp(-(t - t0) * 9) : 0);
  const mapLab = (lat: number, lon: number) => pt(mX.clone().multiplyScalar(mapPt(lat, lon).x).add(mY.clone().multiplyScalar(mapPt(lat, lon).y)));
  const usGhostP = mapLab(-39.0, 81.5), cnGhostP = mapLab(-35.5, -76.5);
  const tagO = smooth((t - v.land - 0.15) / 0.3) * (1 - smooth((t - v.cta + 0.1) / 0.35));

  const pin = (p: {x: number; y: number}, text: string, color: string, o: number, side: 'l' | 'r', sub?: string, size = 46) => o <= 0.01 ? null : (
    <div style={{position: 'absolute', left: p.x, top: p.y, opacity: o, textAlign: side === 'l' ? 'right' : 'left', fontFamily: FONT, whiteSpace: 'nowrap',
      transform: side === 'l' ? `translate(calc(-100% - ${30 * k}px),-50%)` : `translate(${30 * k}px,-50%)`}}>
      <div style={{position: 'absolute', [side === 'l' ? 'right' : 'left']: -30 * k, top: '50%', width: 20 * k, height: 3 * k, background: color, boxShadow: `0 0 ${8 * k}px ${color}`}} />
      <div style={{fontSize: size * k, letterSpacing: 3 * k, color, textShadow: '0 2px 14px rgba(0,0,0,0.95), 0 0 30px rgba(0,0,0,0.7)'}}>{text}</div>
      {sub && <div style={{fontSize: size * 0.82 * k, color: C.INK, opacity: 0.9, marginTop: 2 * k, textShadow: '0 2px 14px rgba(0,0,0,0.95)'}}>{sub}</div>}
    </div>
  );

  return (
    <AbsoluteFill style={{background: C.BG}}>
      {/* the study: plum wall, a warm lamp up left, dusk window light from the right, a few out-of-focus lights */}
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse 85% 60% at 50% 44%, #3b1e4a 0%, #26122f 42%, #160C1C 72%, #0b060e 100%)`}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 8% 18%, rgba(255,186,120,${0.30 * (1 - dim)}) 0%, rgba(255,160,110,0.08) 22%, rgba(0,0,0,0) 45%)`}} />
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(to left, rgba(180,155,255,0.16) 0%, rgba(180,155,255,0.04) 26%, rgba(0,0,0,0) 45%)`}} />
      {[[140, 560, 70, 0.10, '#ffbf8a'], [930, 420, 110, 0.07, '#c9b2ff'], [820, 640, 46, 0.12, '#ff9fc8'], [230, 760, 36, 0.09, '#ffd2a0'], [990, 820, 64, 0.06, '#b49bff'], [60, 360, 90, 0.06, '#ffb680']].map(([x, y, r, a, c], i) => (
        <div key={i} style={{position: 'absolute', left: ((x as number) - (r as number)) * k, top: ((y as number) - (r as number) + 8 * Math.sin(t * 0.4 + i)) * k, width: 2 * (r as number) * k, height: 2 * (r as number) * k,
          borderRadius: '50%', background: `radial-gradient(circle, ${c} 0%, ${c} 55%, rgba(0,0,0,0) 72%)`, opacity: (a as number) * (1 - 0.6 * dim), filter: `blur(${2 * k}px)`}} />
      ))}
      <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.08}}>
        <Env />
        <Rig cam={cam} />
        <directionalLight position={KEY.clone().multiplyScalar(10)} intensity={2.6} color="#ffd9b0" />
        <directionalLight position={RIM.clone().multiplyScalar(10)} intensity={1.3} color="#b49bff" />
        <ambientLight intensity={0.12} color="#5a3a6a" />
        {/* desk + brass stand */}
        <mesh position={[0, DESK_Y, 0]} rotation={[-Math.PI / 2, 0, 0]} material={desk} renderOrder={1}>
          <planeGeometry args={[22, 22]} />
        </mesh>
        <group visible={morph < 0.6} position={[0, -3 * smooth(morph / 0.45), 0]}>
          <mesh position={[0, DESK_Y + 0.05, 0]}><cylinderGeometry args={[0.62, 0.7, 0.1, 96]} /><meshStandardMaterial color="#c99a4a" metalness={1} roughness={0.28} transparent opacity={standO} /></mesh>
          <mesh position={[0, DESK_Y + 0.27, 0]}><cylinderGeometry args={[0.07, 0.11, 0.38, 48]} /><meshStandardMaterial color="#d6a957" metalness={1} roughness={0.24} transparent opacity={standO} /></mesh>
          <mesh position={[0, -1.03, 0]}><sphereGeometry args={[0.1, 32, 16]} /><meshStandardMaterial color="#d6a957" metalness={1} roughness={0.22} transparent opacity={standO} /></mesh>
        </group>
        {/* the inside: true-scale core, seen through the glass */}
        {glass > 0.01 && <>
          <mesh scale={R_OC}><sphereGeometry args={[1, 96, 48]} /><meshBasicMaterial color="#ff7a45" transparent opacity={0.34 * glass} depthWrite={false} toneMapped={false} /></mesh>
          <mesh scale={R_IC}><sphereGeometry args={[1, 64, 32]} /><meshBasicMaterial color="#ffd3a1" toneMapped={false} /></mesh>
          <Glow pos={new THREE.Vector3()} scale={1.5} color="#ff8e6b" o={0.55 * glass} order={4} />
        </>}
        {/* the needle: polished steel, the dug path glows */}
        {needleO > 0.01 && <>
          <mesh position={mid} quaternion={needleQ}>
            <cylinderGeometry args={[0.022, 0.022, L, 32]} />
            <meshStandardMaterial color="#e8e2ee" metalness={1} roughness={0.12} transparent opacity={needleO} />
          </mesh>
          <mesh position={tipW.clone().addScaledVector(axisW, 0.06)} quaternion={tipQ}>
            <coneGeometry args={[0.022, 0.12, 32]} />
            <meshStandardMaterial color="#ffffff" metalness={1} roughness={0.1} transparent opacity={needleO} />
          </mesh>
          {trailLen > 0.01 && <mesh position={trailFrom.clone().add(trailTo).multiplyScalar(0.5)} quaternion={needleQ} renderOrder={5} material={trail}>
            <cylinderGeometry args={[0.045, 0.045, trailLen, 24, 1, true]} />
          </mesh>}
          <Glow pos={tipW} scale={0.42} color={C.MAG} o={needleO * (pTip < 1.0 ? 0.85 : 0.35)} order={8} />
        </>}
        {/* globe: back shell (only while glassy), then the front */}
        <group quaternion={q}>
          {glass > 0.01 && morph < 0.001 && <mesh geometry={sphere} material={backM} renderOrder={3} />}
          <mesh geometry={sphere} material={front} renderOrder={6} />
        </group>
        {/* tracing paper over the map */}
        {t > v.trace - 0.1 && (
          <group position={fwd.clone().multiplyScalar(-0.012)} quaternion={new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(mX, mY, fwd.clone().negate()))}>
            <group rotation={[Math.PI * flipK, 0, 0]}>
              <mesh material={ghost} renderOrder={8}><planeGeometry args={[MAP_W, MAP_H, 1, 1]} /></mesh>
            </group>
          </group>
        )}
        {/* splash + strike */}
        <Burst q={q} at={KANSAS.clone().negate().multiplyScalar(1.01)} t={t - v.splash + 0.05} n={140} color="#cfeeff" speed={0.9} fall={0.9} size={0.022} seed={3} />
        <Burst q={q} at={BEIJING.clone().multiplyScalar(1.01)} t={t - v.china + 0.05} n={200} color="#ff8cc4" speed={1.5} fall={0.25} size={0.026} seed={11} />
        <Glow pos={wp(BEIJING).multiplyScalar(1.05)} scale={1.4} color={C.MAG} o={Math.exp(-Math.max(0, t - v.china) * 2.2) * (t > v.china - 0.05 ? 1 : 0) * (1 - morph)} order={9} />
      </ThreeCanvas>

      {/* depth counter */}
      {counterO > 0.01 && (
        <div style={{position: 'absolute', left: 140 * k, width: 800 * k, top: 1290 * k, textAlign: 'center', opacity: Math.min(1, counterO), fontFamily: FONT, textShadow: '0 3px 18px rgba(0,0,0,0.95)'}}>
          <div style={{fontSize: 42 * k, letterSpacing: 6 * k, color: atCentre ? C.ROSE : C.DIM}}>{atCentre ? 'CENTRE OF THE EARTH' : 'STRAIGHT DOWN'}</div>
          <div style={{fontSize: 84 * k, color: C.INK, lineHeight: 1.05, fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + slam(v.centre) + slam(v.centre2)})`}}>{fmt(depthKm)} km</div>
        </div>
      )}
      {/* pins */}
      {pin(usP, 'USA', C.ICE, (1 - smooth((t - v.plunge - 0.9) / 0.4)) * (facing(US_C) ? 1 : 0), 'r')}
      {pin(cnP, 'CHINA', C.MAG, (1 - smooth((t - v.plunge - 0.9) / 0.4)) * (facing(CN_C) ? 1 : 0), 'l')}
      {pin(cnP, 'CHINA', C.MAG, smooth((t - v.miss) / 0.35) * (1 - smooth((t - v.flip) / 0.3)) * (facing(CN_C) ? 1 : 0), 'r', `${fmt(Math.round(AP.exit_to_beijing_km / 50) * 50)} km away`)}
      {pin(arP, 'ARGENTINA', C.MAG, smooth((t - v.flip - 1.1) / 0.3) * (1 - smooth((t - v.plunge2 - 0.05) / 0.25)) * (facing(ARG) ? 1 : 0), 'l')}
      {pin(bjP, 'CHINA', C.MAG, smooth((t - v.china - 0.1) / 0.25) * (1 - smooth((t - v.unroll) / 0.3)), 'l', undefined, 54)}
      {/* map tags: each copy, where it landed */}
      {pin(usGhostP, 'USA', C.ICE, tagO, 'r', undefined, 44)}
      {pin(cnGhostP, 'CHINA', C.MAG, tagO, 'r', undefined, 44)}
      <Flash t={t} t0={v.splash} x={exitP.x} y={exitP.y} W={W} H={H} color="#d7f2ff" power={0.35} />
      <Flash t={t} t0={v.china} x={bjP.x} y={bjP.y} W={W} H={H} color="#ffc2e0" power={1.0} />
      <Flash t={t} t0={v.centre} x={centreP.x} y={centreP.y} W={W} H={H} color="#ffb48a" power={0.25} />
      {/* calm the Shorts UI zones (bottom 420 px) */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1400 * k, bottom: 0, background: 'linear-gradient(to bottom, rgba(22,12,28,0) 0%, rgba(22,12,28,0.72) 22%, rgba(22,12,28,0.9) 45%, rgba(22,12,28,0.92) 100%)'}} />
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', background: 'radial-gradient(ellipse 75% 60% at 50% 50%, rgba(0,0,0,0) 55%, rgba(8,3,10,0.45) 100%)'}} />
    </AbsoluteFill>
  );
};
