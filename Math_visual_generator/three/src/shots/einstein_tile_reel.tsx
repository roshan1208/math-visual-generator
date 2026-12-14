/** einstein_tile: a 21 s vertical reel (v2), "Find where it repeats". A sunlit glazed floor under one clear glass sheet
 * that carries an amber tracing of EVERY tile. Slide the sheet: if every traced line lands on a joint again, the floor
 * repeats. Squares, hexagons and bricks snap on the beat (MATCH 100%). On the drop the floor flips to one shape, the hat:
 * eight slides, further each time, always leave red tiles that don't fit (MATCH 7.9% ... 88.4%). The best slide is
 * checked across the whole floor while the camera cranes up to top-down; on the main drop every misfit flares red out to
 * the edges: "It never repeats. Ever." Then the tracing fades and the floor's own clusters light up, one level at a time
 * (borders along real joints), as the camera pulls back: "Shapes inside shapes, forever." Held; hard cut to frame 0.
 * Every tile comes from the long video's export (et_hats.json: the authors' metatile rules, 54,289 hats); every MATCH
 * figure is computed over the whole generated floor (videos/einstein_tile/reel/timeline.py, checked in verify.py).
 * Timing, camera, glass offset and the per-tile verdicts: data/einstein_tile_reel_tl.json. */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {ShotProps, useT} from '../lib';
import {Env, HatData, IVORY, Lights, SceneBg, TEAL, THICK, glaze, tileGeometry, useBg, useHats, useJson} from './einstein_tile_common';
import TLJ from './data/einstein_tile_reel_tl.json';

// ------------------------------------------------------------------------------------------------ data
type Wave = [number, string, string, number, number, number[]];
const TL = TLJ as unknown as {
  dur: number; fps: number; F: number[]; az: number; fov: number; rc: number; rf: number; rl: number; g0: number;
  land: number; flare: number[]; fade: number[]; bloom: [number, number, number[]][]; bloomSecs: number;
  latt: Record<string, number[][]>; outline: Record<string, number[][]>;
  lat: Record<string, number[][]>; traced: number[]; mask: number[];
  tries: {t: number; v: number[]; pct: number; n: number; c: number[]}[]; slides: [number, number[]][];
  waves: Wave[]; check: number[]; cen: number[]; rmax: number; txt: Record<string, number[]>;
  cam: number[][]; u: number[][]; g: number[]; spd: number[]; rip: number[]; cnt: number[][];
};
const DUR = TL.dur, FPS = TL.fps, NF = TL.cam.length;
const KINDS = ['sq', 'hex', 'brick'] as const;
type Kind = typeof KINDS[number];

// palette: paper ivory and teal glaze (the long video's), terracotta joints, amber tracing; red only for "doesn't fit"
const INK = '#1E1B16', DIM = '#5E554A', CREAM = '#F6F0E4';
const AMBER = '#D9861C', GOLD = '#FFD46E', RED = '#D7263D', TEALT = '#0F6B64';
const GROUT = '#C49378';
const SUN_AZ = 23, SUN_EL = 20;                     // warm sun from the side-behind: glaze highlights, long soft shadows
const FONT_S = 'ETBask', FONT_L = 'ETTahoma';

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
const fi = (t: number) => Math.min(NF - 1, Math.max(0, Math.round(t * FPS)));
const W2 = (x: number, y: number) => new THREE.Vector2(x, -y);            // data (x, y) -> world (x, z)

// ------------------------------------------------------------------------------------------------ camera
const AZ = (TL.az * Math.PI) / 180;
const camAt = (t: number) => {
  const [px, py, d, el] = TL.cam[fi(t)], e = (el * Math.PI) / 180;
  const look = new THREE.Vector3(px, 0, -py);
  const pos = look.clone().add(new THREE.Vector3(Math.cos(e) * Math.cos(AZ), Math.sin(e), Math.cos(e) * Math.sin(AZ)).multiplyScalar(d));
  return {pos, look, d};
};
const FWD = new THREE.Vector2(-Math.cos(AZ), -Math.sin(AZ)).normalize();   // the camera's ground-forward axis (world x, z)
const threeCam = (t: number, w: number, h: number) => {
  const c = camAt(t);
  // the near plane follows the distance: from 400 up, a 0.1 near plane leaves too little depth precision and the grout
  // z-fights with the tile tops in bands
  const cam = new THREE.PerspectiveCamera(TL.fov, w / h, Math.max(0.1, c.d * 0.05), 4000);
  cam.position.copy(c.pos); cam.lookAt(c.look); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const Rig: React.FC<{t: number}> = ({t}) => {
  const {camera, size} = useThree();
  const p = camera as THREE.PerspectiveCamera, ref = threeCam(t, size.width, size.height);
  p.fov = ref.fov; p.near = ref.near; p.far = ref.far; p.position.copy(ref.position); p.quaternion.copy(ref.quaternion);
  p.updateProjectionMatrix(); p.updateMatrixWorld();
  return null;
};
const proj = (v: THREE.Vector3, cam: THREE.PerspectiveCamera, w: number, h: number) => {
  const p = v.clone().project(cam);
  return {x: (p.x * 0.5 + 0.5) * w, y: (-p.y * 0.5 + 0.5) * h, front: p.z < 1};
};

// ------------------------------------------------------------------------------------------------ timing helpers
const waveR = (w: Wave, t: number) => (t < w[0] ? -1 : w[3] * (t - w[0]) + 0.5 * w[4] * (t - w[0]) ** 2);
const waveC = (w: Wave) => W2(w[5][0], w[5][1]);
/** Visibility mode of a floor (and its tracing) at time t: [mode, wave index]. 0 shown, -1 hidden, 1 wave-in, 2 wave-out. */
const floorMode = (k: Kind | 'hat', t: number): [number, number] => {
  if (k === 'sq') return t < 1.5 ? [0, -1] : t < 4.0 ? [2, 0] : [-1, -1];
  if (k === 'hex') return t < 1.5 ? [-1, -1] : t < 2.5 ? [1, 0] : t < 4.0 ? [2, 1] : [-1, -1];
  if (k === 'brick') return t < 2.5 ? [-1, -1] : t < 4.0 ? [1, 1] : t < 6.0 ? [2, 2] : [-1, -1];
  return t < 4.0 ? [-1, -1] : [1, 2];
};
const WD = 2.6;                                     // flip-wave width (world units)

/** Which hat try is on the glass and how much its verdict shows (the colours clear as the next slide starts). */
const tryState = (t: number) => {
  let k = -1;
  TL.tries.forEach((tr, i) => { if (t >= tr.t) k = i; });
  if (k < 0) return {k, show: 0};
  const next = TL.tries[k + 1];
  let show = smoother((t - TL.tries[k].t) / 0.07);
  if (next) show *= 1 - smoother((t - (next.t - 0.22)) / 0.06);
  return {k, show};
};
/** The payoff flare's front (radius from the check's centre; -1 before it) and the tracing's fade before the why. */
const flareR = (t: number) => (t < TL.flare[0] ? -1 : 230 * (1 - Math.pow(1 - clamp01((t - TL.flare[0]) / TL.flare[1]), 3)));
const traceFade = (t: number) => 1 - smoother((t - TL.fade[0]) / (TL.fade[1] - TL.fade[0]));
/** Gold flash on the lattice snaps. */
const SNAPS = [TL.land, ...TL.slides.slice(0, 4).map((s) => s[0])];
const lockFlash = (t: number) => SNAPS.reduce((a, s) => a + (t >= s ? Math.exp(-(t - s) / 0.16) : 0), 0);
/** Small glints sweeping the glass after each snap and landing (the big one is the seam's). */
const snapGlint = (t: number): [number, number] => {
  for (const s of [...SNAPS, ...TL.tries.map((x) => x.t)]) {
    const k = (t - s) / 0.32;
    if (k >= 0 && k < 1) return [26 - 52 * smoother(k), Math.sin(Math.PI * k) * 0.55];
  }
  return [0, 0];
};

// ------------------------------------------------------------------------------------------------ geometry
/** Ribbon quads along a closed outline (one quad per edge; the vertex shader sets width, caps and motion smear). */
const ribbonGeo = (outline: number[][]) => {
  const n = outline.length, A: number[] = [], B: number[] = [], Q: number[] = [], idx: number[] = [];
  for (let i = 0; i < n; i++) {
    const a = outline[i], b = outline[(i + 1) % n];
    for (const [al, sd] of [[0, -1], [1, -1], [1, 1], [0, 1]]) { A.push(a[0], a[1]); B.push(b[0], b[1]); Q.push(al, sd); }
    const k = i * 4; idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 12), 3));
  g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 2));
  g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 2));
  g.setAttribute('aQ', new THREE.Float32BufferAttribute(Q, 2));
  g.setIndex(idx);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  return g;
};
/** The filled outline (for a red "doesn't fit"), lying flat (data (x, y) -> local (x, 0, -y)). */
const fillGeo = (outline: number[][]) => {
  const pts = outline.map(([x, y]) => new THREE.Vector2(x, y));
  const tri = THREE.ShapeUtils.triangulateShape(pts, []);
  const pos: number[] = [];
  pts.forEach((p) => pos.push(p.x, 0, -p.y));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(tri.flat());
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  return g;
};
const M4 = () => new THREE.Matrix4();
const baseMatrix = (x: number, y: number, ang: number) => M4().makeRotationY(ang).setPosition(x, 0, -y);

// ------------------------------------------------------------------------------------------------ shaders
const COMMON = `
uniform int uMode; uniform vec2 uWC; uniform float uWR; uniform float uWD;
float visible(vec2 c){
  if (uMode == 0) return 1.0;
  if (uMode < 0) return 0.0;
  if (uMode == 1) return smoothstep(0.0, uWD, uWR - length(c - uWC));
  return 1.0 - smoothstep(0.0, uWD, uWR - length(c - uWC));
}
uniform float uFlR; uniform float uFade;
float flared(float d){ return step(0.0, uFlR) * (1.0 - smoothstep(uFlR - 5.0, uFlR, d)); }
float flareFront(float d){ return step(0.0, uFlR) * exp(-pow((d - uFlR) / 6.0, 2.0)); }
float bit(float m, float k){ return mod(floor(m / exp2(k) + 0.0001), 2.0); }
`;
const LINE_VERT = `
attribute vec2 aA; attribute vec2 aB; attribute vec2 aQ; attribute float aMask;
uniform float uW; uniform vec2 uSmear;
varying vec2 vC; varying float vMask; varying float vBlur; varying float vDepth;
void main(){
  mat4 M = modelMatrix * instanceMatrix;
  vec3 wa = (M * vec4(aA.x, 0.0, -aA.y, 1.0)).xyz, wb = (M * vec4(aB.x, 0.0, -aB.y, 1.0)).xyz;
  vec2 A = wa.xz, B = wb.xz, e = B - A; float len = max(length(e), 1e-5); vec2 eh = e / len, nh = vec2(-eh.y, eh.x);
  vec2 off = eh * (aQ.x * 2.0 - 1.0) * uW * 0.5 + nh * aQ.y * uW * 0.5;
  vec2 P = mix(A, B, aQ.x) + off;
  if (dot((aQ.x - 0.5) * e + off, uSmear) < 0.0) P -= uSmear;          // trailing corners stretch back: motion blur
  vBlur = (uW / (uW + abs(dot(uSmear, nh)))) * ((len + uW) / (len + uW + abs(dot(uSmear, eh))));
  vC = (M * vec4(0.0, 0.0, 0.0, 1.0)).xz; vMask = aMask;
  vec4 mv = viewMatrix * vec4(P.x, wa.y, P.y, 1.0); vDepth = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const LINE_FRAG = COMMON + `
uniform float uTry; uniform float uShow; uniform vec2 uRipC; uniform float uRipR; uniform float uLock; uniform float uAlpha;
uniform vec3 cA; uniform vec3 cG; uniform vec3 cR; uniform vec3 uFogC; uniform float uFogD; uniform float uShadow; uniform float uQuiet;
varying vec2 vC; varying float vMask; varying float vBlur; varying float vDepth;
void main(){
  float vis = visible(vC);
  if (vis < 0.002) discard;
  vec3 col = cA;
  if (uTry >= 0.0) {
    float unc = bit(vMask, 8.0 + uTry), mis = bit(vMask, uTry);
    float d = length(vC - uRipC);
    float st = uShow * (1.0 - unc) * (1.0 - smoothstep(uRipR - 1.5, uRipR, d));
    col = mix(col, mis > 0.5 ? cR : cG, st);
    float front = exp(-pow((d - uRipR) / 1.6, 2.0)) * step(0.5, uRipR) * uShow * (1.0 - unc);
    col = mix(col, vec3(1.0, 0.97, 0.88), 0.65 * front);
    // the payoff: misfit outlines burn hotter, with a white-hot front racing out
    col = mix(col, mis > 0.5 ? vec3(1.0, 0.16, 0.2) : col, st * flared(d));
    col = mix(col, vec3(1.0, 0.93, 0.78), 0.8 * st * mis * flareFront(d));
  }
  col = mix(col, cG, clamp(uLock, 0.0, 1.0));
  col = mix(col, vec3(1.0, 0.98, 0.92), 0.35 * clamp(uLock - 0.4, 0.0, 1.0));
  float a = 0.94;
  if (uTry >= 0.0) {
    float unc = bit(vMask, 8.0 + uTry), mis = bit(vMask, uTry);
    float st = uShow * (1.0 - unc) * (1.0 - smoothstep(uRipR - 1.5, uRipR, length(vC - uRipC)));
    a *= mix(1.0, mis > 0.5 ? 1.0 : uQuiet * (1.0 - 0.5 * flared(length(vC - uRipC))), st);   // what fits goes quiet
  }
  a *= uFade;
  if (uShadow > 0.5) { col = vec3(0.30, 0.19, 0.11); a = 0.045; }
  float f = 1.0 - exp(-pow(uFogD * vDepth, 2.0));
  col = mix(col, uFogC, f);
  gl_FragColor = vec4(col, a * vis * vBlur * uAlpha);
}`;
const FILL_VERT = `
attribute float aMask; varying vec2 vC; varying float vMask; varying float vDepth;
void main(){
  mat4 M = modelMatrix * instanceMatrix;
  vC = (M * vec4(0.0, 0.0, 0.0, 1.0)).xz; vMask = aMask;
  vec4 mv = viewMatrix * M * vec4(position, 1.0); vDepth = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const FILL_FRAG = COMMON + `
uniform float uTry; uniform float uShow; uniform vec2 uRipC; uniform float uRipR; uniform vec3 cR; uniform vec3 cG;
uniform vec3 uFogC; uniform float uFogD; uniform float uFillA;
varying vec2 vC; varying float vMask; varying float vDepth;
void main(){
  if (uTry < 0.0 || uShow < 0.002) discard;
  float vis = visible(vC);
  float unc = bit(vMask, 8.0 + uTry), mis = bit(vMask, uTry);
  float st = uShow * vis * (1.0 - unc) * (1.0 - smoothstep(uRipR - 1.5, uRipR, length(vC - uRipC)));
  if (st < 0.002) discard;
  vec3 col = mis > 0.5 ? cR : cG;
  float a = mis > 0.5 ? uFillA : 0.05;
  // the payoff: misfits go from a tint to solid, saturated red; what fits warms to gold; a bright front leads
  float dd = length(vC - uRipC), fl = flared(dd), fr = flareFront(dd);
  a = mix(a, mis > 0.5 ? 0.9 : 0.16, fl);
  col = mix(col, mis > 0.5 ? vec3(0.93, 0.06, 0.14) : cG, fl);
  col = mix(col, vec3(1.0, 0.94, 0.8), 0.85 * fr * mis);
  a = max(a, 0.6 * fr * mis);
  float f = 1.0 - exp(-pow(uFogD * vDepth, 2.0));
  gl_FragColor = vec4(mix(col, uFogC, f), a * st * uFade);
}`;
/** The glass sheet: a faint Fresnel sheen, the reflection of a tall window (mullions), and the sweeping sun glints. */
const GLASS_VERT = `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const GLASS_FRAG = `
uniform vec3 uCam; uniform vec2 uFwd;
uniform float uSF; uniform float uSI; uniform vec2 uSRef; uniform float uSheen; uniform float uSkyAz;
varying vec3 vW;
void main(){
  vec3 V = normalize(vW - uCam);
  float c = abs(V.y);
  float F = 0.04 + 0.96 * pow(1.0 - c, 5.0);
  vec3 R = reflect(V, vec3(0.0, 1.0, 0.0));
  float az = atan(R.z, R.x), el = asin(clamp(R.y, -1.0, 1.0));
  // a soft patch of bright sky reflected ahead of the camera
  float wx = (az - uSkyAz) / 0.55, wy = (el - 0.55) / 0.45;
  float win = smoothstep(1.0, 0.2, length(vec2(wx, wy)));
  float s2 = dot(vW.xz - uSRef, uFwd);
  float snap = exp(-pow((s2 - uSF) / 1.4, 2.0)) * uSI;
  float g = 0.55 * snap;
  float sheen = uSheen * (F * 1.6 + F * 3.0 * win);
  vec3 col = vec3(1.0, 0.985, 0.95);
  float a = clamp(sheen + g, 0.0, 1.0);
  gl_FragColor = vec4(col, a);
}`;

const lineMat = (shadow = false) => new THREE.ShaderMaterial({
  vertexShader: LINE_VERT, fragmentShader: LINE_FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: {
    uW: {value: 0.06}, uSmear: {value: new THREE.Vector2()}, uMode: {value: 0}, uWC: {value: new THREE.Vector2()}, uWR: {value: 0},
    uWD: {value: WD}, uFlR: {value: -1}, uFade: {value: 1}, uTry: {value: -1}, uShow: {value: 0},
    uRipC: {value: new THREE.Vector2()}, uRipR: {value: 0}, uLock: {value: 0}, uAlpha: {value: 1}, uShadow: {value: shadow ? 1 : 0}, uQuiet: {value: 0.42},
    cA: {value: new THREE.Color(AMBER).convertLinearToSRGB()}, cG: {value: new THREE.Color(GOLD).convertLinearToSRGB()},
    cR: {value: new THREE.Color(RED).convertLinearToSRGB()}, uFogC: {value: new THREE.Color('#F3ECE0').convertLinearToSRGB()}, uFogD: {value: 0},
  },
});
const fillMat = () => new THREE.ShaderMaterial({
  vertexShader: FILL_VERT, fragmentShader: FILL_FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: {
    uMode: {value: 0}, uWC: {value: new THREE.Vector2()}, uWR: {value: 0}, uWD: {value: WD},
    uFlR: {value: -1}, uFade: {value: 1}, uTry: {value: -1}, uShow: {value: 0}, uRipC: {value: new THREE.Vector2()}, uRipR: {value: 0},
    cR: {value: new THREE.Color(RED).convertLinearToSRGB()}, cG: {value: new THREE.Color(GOLD).convertLinearToSRGB()},
    uFogC: {value: new THREE.Color('#F3ECE0').convertLinearToSRGB()}, uFogD: {value: 0}, uFillA: {value: 0.25},
  },
});
const glassMat = () => new THREE.ShaderMaterial({
  vertexShader: GLASS_VERT, fragmentShader: GLASS_FRAG, transparent: true, depthWrite: false,
  uniforms: {uCam: {value: new THREE.Vector3()}, uFwd: {value: FWD.clone()},
    uSF: {value: 0}, uSI: {value: 0}, uSRef: {value: new THREE.Vector2()}, uSheen: {value: 1}, uSkyAz: {value: Math.atan2(FWD.y, FWD.x)}},
});

/** The floor's own cluster borders (export_clusters.py: joint segments between hats of different level-k clusters).
 * Drawn on the tile tops; each level lights up as a wave from the look point, a warm front leading. */
const BORDER_VERT = `
attribute vec2 aA; attribute vec2 aB; attribute vec2 aQ;
uniform float uW; uniform float uY; uniform vec2 uC;
varying float vD; varying float vDepth;
void main(){
  vec2 A = vec2(aA.x, -aA.y), B = vec2(aB.x, -aB.y), e = B - A; float len = max(length(e), 1e-5); vec2 eh = e / len, nh = vec2(-eh.y, eh.x);
  vec2 P = mix(A, B, aQ.x) + eh * (aQ.x * 2.0 - 1.0) * uW * 0.5 + nh * aQ.y * uW * 0.5;
  vD = length(0.5 * (A + B) - uC);
  vec4 mv = viewMatrix * vec4(P.x, uY, P.y, 1.0); vDepth = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const BORDER_FRAG = `
uniform float uR; uniform float uFront; uniform float uAlpha; uniform vec3 cL; uniform vec3 uFogC; uniform float uFogD;
varying float vD; varying float vDepth;
void main(){
  float on = 1.0 - smoothstep(uR - 6.0, uR, vD);
  if (on < 0.002) discard;
  float fr = exp(-pow((vD - uR) / 10.0, 2.0)) * uFront;
  vec3 col = mix(cL, vec3(1.0, 0.95, 0.78), 0.85 * fr);
  float f = 1.0 - exp(-pow(uFogD * vDepth, 2.0));
  gl_FragColor = vec4(mix(col, uFogC, f), uAlpha * on);
}`;
const segGeo = (flat: number[]) => {
  const n = flat.length / 4, A = new Float32Array(n * 8), B = new Float32Array(n * 8), Q = new Float32Array(n * 8);
  const idx = new Uint32Array(n * 6);
  for (let i = 0; i < n; i++) {
    const q = [[0, -1], [1, -1], [1, 1], [0, 1]];
    for (let v = 0; v < 4; v++) {
      const o = (i * 4 + v) * 2;
      A[o] = flat[4 * i]; A[o + 1] = flat[4 * i + 1]; B[o] = flat[4 * i + 2]; B[o + 1] = flat[4 * i + 3];
      Q[o] = q[v][0]; Q[o + 1] = q[v][1];
    }
    const k = i * 4; idx.set([k, k + 1, k + 2, k, k + 2, k + 3], i * 6);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 12), 3));
  g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 2));
  g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 2));
  g.setAttribute('aQ', new THREE.Float32BufferAttribute(Q, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  return g;
};
const borderMat = (col: string) => new THREE.ShaderMaterial({
  vertexShader: BORDER_VERT, fragmentShader: BORDER_FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: {uW: {value: 0.1}, uY: {value: THICK + 0.016}, uC: {value: new THREE.Vector2()}, uR: {value: -1}, uFront: {value: 0},
    uAlpha: {value: 1}, cL: {value: new THREE.Color(col).convertLinearToSRGB()}, uFogC: {value: new THREE.Color('#F3ECE0').convertLinearToSRGB()},
    uFogD: {value: 0}},
});
// level 1..4: line width (px at 1080 wide) and colour, deepening and thickening with size; a soft glow under each line
const LEVELS = [
  {px: 3.4, col: '#D4913F'}, {px: 5.0, col: '#D9861C'}, {px: 7.2, col: '#B8620E'}, {px: 11.5, col: '#8A3F05'},
];
type ClusterData = Record<string, number[]>;
const useClusters = () => useJson<ClusterData>('et_reel_clusters.json');
const bloomState = (lv: number, t: number, d: number) => {
  const [tb, , c] = TL.bloom[lv];
  const k = clamp01((t - tb) / TL.bloomSecs);
  const R = t < tb ? -1 : 0.55 * d * (1 - Math.pow(1 - k, 3)) + (k >= 1 ? 1e4 : 0);
  // a level steps back as each bigger one lands, so the hierarchy reads biggest-first
  let alpha = 1;
  for (let j = lv + 1; j < TL.bloom.length; j++) alpha *= 1 - 0.28 * smoother((t - TL.bloom[j][0]) / 0.5);
  return {R, front: 1 - smoother(k), alpha, c: W2(c[0], c[1])};
};

// ------------------------------------------------------------------------------------------------ the scene
type Floor = {mesh: THREE.InstancedMesh; base: THREE.Matrix4[]; c: THREE.Vector2[]; pivot: THREE.Vector3[]; col: THREE.Color[]};
const floorOf = (geo: THREE.BufferGeometry, mat: THREE.Material, items: number[][], pivots: number[][], base: string, seed: number): Floor => {
  const mesh = new THREE.InstancedMesh(geo, mat, Math.max(1, items.length));
  const col = new THREE.Color(), b = new THREE.Color(base);
  let s = seed;
  const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const out: Floor = {mesh, base: [], c: [], pivot: [], col: []};
  items.forEach(([x, y, a], i) => {
    const m = baseMatrix(x, y, a); out.base.push(m); out.c.push(W2(pivots[i][0], pivots[i][1]));
    out.pivot.push(new THREE.Vector3(pivots[i][0], THICK / 2, -pivots[i][1]));
    mesh.setMatrixAt(i, m);
    const k = 1 + (r() - 0.5) * 0.09, w = (r() - 0.5) * 0.05;
    col.setRGB(b.r * k + w * 0.3, b.g * k, b.b * k - w * 0.3); mesh.setColorAt(i, col); out.col.push(col.clone());
  });
  mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false;
  return out;
};
const ZERO = M4().makeScale(0, 0, 0);
const _q = new THREE.Quaternion(), _ax = new THREE.Vector3(), _m = M4(), _t1 = M4(), _t2 = M4();
/** Pose every tile of a floor for its visibility mode: flipping over at the wavefront. */
const poseFloor = (f: Floor, mode: number, wi: number, t: number, look: THREE.Vector2, R: number) => {
  // only the tiles near the camera's footprint go to the GPU (the floors hold ~110k tiles; a frame shows a few thousand)
  f.mesh.visible = mode >= 0;
  if (mode < 0) { f.mesh.count = 0; return; }
  const w = wi >= 0 ? TL.waves[wi] : null, wc = w ? waveC(w) : null, wr = w ? waveR(w, t) : 0;
  let j = 0;
  f.base.forEach((m, i) => {
    if (Math.abs(f.c[i].x - look.x) > R || Math.abs(f.c[i].y - look.y) > R) return;
    let out: THREE.Matrix4 = m;
    if (mode === 1 || mode === 2) {
      const c = f.c[i], dx = c.x - wc!.x, dz = c.y - wc!.y, r = Math.hypot(dx, dz);
      const k = clamp01((wr - r) / WD);
      const vis = mode === 1 ? k >= 0.5 : k < 0.5;
      if (!vis) out = ZERO;
      else if (k > 0 && k < 1) {
        // the old tile tips a little and sinks away; the new one rises out of the joint bed, settling with a small bounce
        const e = mode === 1 ? (k - 0.5) / 0.5 : k / 0.5;
        const ang = mode === 1 ? -(1 - e) * 0.45 : e * 0.45;
        const sc = mode === 1 ? 0.55 + 0.45 * smoother(e) : 1 - 0.45 * smoother(e);
        const y = mode === 1 ? 0.12 * Math.sin(Math.PI * e) : -0.25 * e;
        _ax.set(-dz, 0, dx).normalize(); _q.setFromAxisAngle(_ax, ang);
        const pv = f.pivot[i];
        _t1.makeTranslation(pv.x, pv.y + y, pv.z); _t2.makeTranslation(-pv.x, -pv.y, -pv.z);
        out = _m.copy(_t1).multiply(M4().makeRotationFromQuaternion(_q)).multiply(M4().makeScale(sc, sc, sc)).multiply(_t2).multiply(m);
      }
    }
    if (out === ZERO) return;
    f.mesh.setMatrixAt(j, out); f.mesh.setColorAt(j, f.col[i]); j++;
  });
  f.mesh.count = j;
  f.mesh.instanceMatrix.needsUpdate = true; if (f.mesh.instanceColor) f.mesh.instanceColor.needsUpdate = true;
};

/** A tracing: instanced outlines (and fills) sharing one item list; culled per frame like the floors. */
type Trace = {meshes: THREE.InstancedMesh[]; shadows: THREE.InstancedMesh[]; base: THREE.Matrix4[]; c: THREE.Vector2[]; mask: Float32Array};
const cullTrace = (tr: Trace, off: number[], look: THREE.Vector2, R: number) => {
  const ox = off[0], oz = -off[1];
  let j = 0;
  const attrs = tr.meshes.map((m) => m.geometry.getAttribute('aMask') as THREE.InstancedBufferAttribute);
  for (let i = 0; i < tr.base.length; i++) {
    if (Math.abs(tr.c[i].x + ox - look.x) > R || Math.abs(tr.c[i].y + oz - look.y) > R) continue;
    tr.meshes.forEach((m, k) => { m.setMatrixAt(j, tr.base[i]); (attrs[k].array as Float32Array)[j] = tr.mask[i]; });
    j++;
  }
  tr.meshes.forEach((m, k) => { m.count = j; m.instanceMatrix.needsUpdate = true; attrs[k].needsUpdate = true; });
  tr.shadows.forEach((m) => { m.count = j; });
};

/** Half-size of the square (world x, z around the look point) holding everything the camera sees on the floor. */
const viewHalf = (t: number, margin: number) => {
  const cam = threeCam(t, 9, 16), look = camAt(t).look;
  let r = 0;
  for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    const v = new THREE.Vector3(x, y, 0.5).unproject(cam).sub(cam.position).normalize();
    const k = v.y < -0.02 ? (THICK - cam.position.y) / v.y : 400;
    const p = cam.position.clone().addScaledVector(v, Math.min(k, 400));
    r = Math.max(r, Math.abs(p.x - look.x), Math.abs(p.z - look.z));
  }
  return r + margin;
};

/** Representative of offset u modulo a lattice (the tracing of a periodic floor only depends on u mod the lattice). */
const latticeRep = (k: Kind, u: number[]) => {
  const [[ax, ay], [bx, by]] = TL.latt[k];
  const det = ax * by - bx * ay, i = (u[0] * by - u[1] * bx) / det, j = (ax * u[1] - ay * u[0]) / det;
  let best = [u[0], u[1]], bd = 1e9;
  for (const di of [0, 1]) for (const dj of [0, 1]) {
    const ii = Math.floor(i) + di, jj = Math.floor(j) + dj, x = u[0] - ii * ax - jj * bx, y = u[1] - ii * ay - jj * by;
    if (Math.hypot(x, y) < bd) { bd = Math.hypot(x, y); best = [x, y]; }
  }
  return best;
};

const centroid = (ol: number[][]) => { let x = 0, y = 0; ol.forEach((p) => { x += p[0]; y += p[1]; }); return [x / ol.length, y / ol.length]; };

const useWorld = (d: HatData | null, cl: ClusterData | null) => useMemo(() => {
  if (!d || !cl) return null;
  const hatOl = d.outline.map(([x, y]) => [x * d.s, y * d.s]);
  const hatOlM = hatOl.map(([x, y]) => [x, -y]).reverse();
  const cen = centroid(hatOl), cenM = [cen[0], -cen[1]];
  // ---- floors
  const lat = {} as Record<Kind, Floor>;
  KINDS.forEach((k, j) => {
    const items = TL.lat[k].map(([x, y]) => [x, y, 0]);
    lat[k] = floorOf(tileGeometry(TL.outline[k], 1), glaze(IVORY, 0.3), items, TL.lat[k], IVORY, 11 + j);
  });
  const piv = (x: number, y: number, a: number, refl: number) => {
    const [cx, cy] = refl ? cenM : cen;
    return [x + Math.cos(a) * cx - Math.sin(a) * cy, y + Math.sin(a) * cx + Math.cos(a) * cy];
  };
  const ordI: number[][] = [], mirI: number[][] = [], ordP: number[][] = [], mirP: number[][] = [];
  for (let i = 0; i < d.n; i++) {
    const [x, y, a, r] = d.h.slice(4 * i, 4 * i + 4);
    if (Math.hypot(x, y) > TL.rf) continue;
    (r ? mirI : ordI).push([x, y, a]); (r ? mirP : ordP).push(piv(x, y, a, r));
  }
  const hatO = floorOf(tileGeometry(d.outline, d.s, false), glaze(IVORY, 0.3), ordI, ordP, IVORY, 21);
  const hatM = floorOf(tileGeometry(d.outline, d.s, true), glaze(TEAL, 0.24), mirI, mirP, TEAL, 23);
  // ---- tracings (instanced ribbons; hats also get fills for the red verdict)
  const traceOf = (geos: THREE.BufferGeometry[], mats: THREE.Material[], items: number[][], masks?: number[]): Trace => {
    const n = Math.max(1, items.length);
    const meshes = geos.map((geo, k) => {
      geo.setAttribute('aMask', new THREE.InstancedBufferAttribute(new Float32Array(n), 1));
      const m = new THREE.InstancedMesh(geo, mats[k], n); m.frustumCulled = false; m.count = 0; return m;
    });
    const shadows = [new THREE.InstancedMesh(meshes[0].geometry, lineMat(true), n)];
    shadows[0].instanceMatrix = meshes[0].instanceMatrix; shadows[0].frustumCulled = false; shadows[0].count = 0;
    const mask = new Float32Array(n); if (masks) mask.set(masks);
    return {meshes, shadows, base: items.map(([x, y, a]) => baseMatrix(x, y, a)), c: items.map(([x, y]) => W2(x, y)), mask};
  };
  const latTr = {} as Record<Kind, Trace>;
  KINDS.forEach((k) => { latTr[k] = traceOf([ribbonGeo(TL.outline[k])], [lineMat()], TL.lat[k].map(([x, y]) => [x, y, 0])); });
  const tO: number[][] = [], tM: number[][] = [], mO: number[] = [], mM: number[] = [];
  TL.traced.forEach((i, j) => {
    const [x, y, a, r] = d.h.slice(4 * i, 4 * i + 4);
    (r ? tM : tO).push([x, y, a]); (r ? mM : mO).push(TL.mask[j]);
  });
  // [outline, fill] per handedness
  const hatTr = [traceOf([ribbonGeo(hatOl), fillGeo(hatOl)], [lineMat(), fillMat()], tO, mO),
                 traceOf([ribbonGeo(hatOlM), fillGeo(hatOlM)], [lineMat(), fillMat()], tM, mM)];
  const latLines = {} as Record<Kind, THREE.InstancedMesh>, latShadow = {} as Record<Kind, THREE.InstancedMesh>;
  KINDS.forEach((k) => { latLines[k] = latTr[k].meshes[0]; latShadow[k] = latTr[k].shadows[0]; });
  const hatLines = hatTr.map((x) => x.meshes[0]), hatFills = hatTr.map((x) => x.meshes[1]), hatShadow = hatTr.map((x) => x.shadows[0]);
  // one mirror hat for the "mirror image" label: the one nearest the clear upper-middle of the picture mid-label,
  // away from the floor's name and the readout below
  const camM = threeCam(5.4, 1080, 1920);
  let mirror = mirP[0], best = 1e9;
  mirP.forEach((p) => {
    const q = proj(new THREE.Vector3(p[0], THICK, -p[1]), camM, 1080, 1920);
    const dd = Math.hypot(q.x - 380, q.y - 840);
    if (q.front && dd < best) { best = dd; mirror = p; }
  });
  // ---- the floor's cluster borders, levels 1-4: [line, glow] per level
  const borders = LEVELS.map((L, j) => {
    const geo = segGeo(cl[`b${j + 1}`]);
    const line = new THREE.Mesh(geo, borderMat(L.col)), glow = new THREE.Mesh(geo, borderMat(GOLD));
    line.frustumCulled = false; glow.frustumCulled = false; line.renderOrder = 3 + j * 2; glow.renderOrder = 2 + j * 2;
    return {line, glow};
  });
  return {lat, hatO, hatM, latTr, hatTr, latLines, latShadow, hatLines, hatShadow, hatFills, mirror, borders, glass: glassMat()};
}, [d, cl]);

type WorldT = NonNullable<ReturnType<typeof useWorld>>;

const setShared = (m: THREE.ShaderMaterial, mode: number, wi: number, t: number, fogD: number) => {
  const u = m.uniforms;
  u.uMode.value = mode;
  if (wi >= 0) { const w = TL.waves[wi]; u.uWC.value.copy(waveC(w)); u.uWR.value = waveR(w, t); }
  u.uFogD.value = fogD; u.uFlR.value = flareR(t); u.uFade.value = traceFade(t);
};

const Scene: React.FC<{t: number; w: WorldT}> = ({t, w}) => {
  const i = fi(t), c = camAt(t), d = c.d;
  const u = TL.u[i], g = TL.g[i];
  const fogFar = d * 6, fogD = 1.6 / fogFar;
  // glass offset velocity -> the lines' motion smear (180-degree shutter: half a frame of travel)
  const u0 = TL.u[Math.max(0, i - 1)], u1 = TL.u[Math.min(NF - 1, i + 1)];
  const smear = new THREE.Vector2((u1[0] - u0[0]) / 2, -(u1[1] - u0[1]) / 2).multiplyScalar(0.5);
  if (i === 0 || i === NF - 1) smear.set(0, 0);
  const lw = 0.072 * Math.pow(d / 18, 0.38);
  const ts = tryState(t), lock = lockFlash(t);
  const tr = ts.k >= 0 ? TL.tries[ts.k] : null;
  const ripC = ts.k === 7 ? W2(TL.cen[0], TL.cen[1]) : tr ? W2(tr.c[0], tr.c[1]) : new THREE.Vector2();
  const ripR = ts.k === 7 ? TL.rip[i] : tr ? 60 * smoother((t - tr.t) / 0.22) : 0;
  const gh = THICK + g + 0.012;
  // the sun's direction (Lights: az -38, el 22) -> where a line's shadow falls on the tiles
  const sunAz = (SUN_AZ * Math.PI) / 180, sunEl = (SUN_EL * Math.PI) / 180;
  const sx = Math.cos(sunEl) * Math.cos(sunAz), sy = Math.sin(sunEl), sz = Math.cos(sunEl) * Math.sin(sunAz);
  const shOff = [-sx * (g + 0.01) / sy, -sz * (g + 0.01) / sy];
  const shadowA = 0;                          // line shadows read as a third grid: left out

  // floors and tracings, culled to the camera's footprint (+ margin for flips, smear and line shadows)
  const look2 = new THREE.Vector2(c.look.x, c.look.z);
  const RV = viewHalf(t, 5 + smear.length() + Math.hypot(shOff[0], shOff[1]));
  KINDS.forEach((k) => { const [mo, wi] = floorMode(k, t); poseFloor(w.lat[k], mo, wi, t, look2, RV); });
  const [hm, hw] = floorMode('hat', t);
  poseFloor(w.hatO, hm, hw, t, look2, RV); poseFloor(w.hatM, hm, hw, t, look2, RV);

  // tracings
  const lines: React.ReactNode[] = [];
  KINDS.forEach((k) => {
    const [mo, wi] = floorMode(k, t);
    if (mo < 0) return;
    const rep = latticeRep(k, u);
    cullTrace(w.latTr[k], rep, look2, RV);
    const m = w.latLines[k].material as THREE.ShaderMaterial, sm = w.latShadow[k].material as THREE.ShaderMaterial;
    for (const mm of [m, sm]) {
      setShared(mm, mo, wi, t, fogD);
      mm.uniforms.uW.value = mm === sm ? lw * 2.4 : lw; mm.uniforms.uSmear.value.copy(smear);
      mm.uniforms.uTry.value = -1; mm.uniforms.uLock.value = mm === sm ? 0 : clamp01(lock);
      mm.uniforms.uAlpha.value = mm === sm ? shadowA : 1;
    }
    // shadows are drawn at the tile tops, under the glass; their wave tests use the line's own position
    lines.push(<group key={k} position={[rep[0], gh, -rep[1]]}><primitive object={w.latLines[k]} /></group>);
    if (shadowA > 0) lines.push(<group key={k + 's'} position={[rep[0] + shOff[0], THICK + 0.004, -rep[1] + shOff[1]]}><primitive object={w.latShadow[k]} /></group>);
  });
  if (hm >= 0 && traceFade(t) > 0.001) {
    w.hatTr.forEach((tr) => cullTrace(tr, u, look2, RV));
    const all = [...w.hatLines, ...w.hatShadow, ...w.hatFills];
    all.forEach((mesh) => {
      const mm = mesh.material as THREE.ShaderMaterial, sh = (w.hatShadow as THREE.InstancedMesh[]).includes(mesh as THREE.InstancedMesh);
      setShared(mm, hm, hw, t, fogD);
      mm.uniforms.uTry.value = sh ? -1 : ts.k; mm.uniforms.uShow.value = ts.show;
      mm.uniforms.uRipC.value.copy(ripC); mm.uniforms.uRipR.value = ripR;
      if (mm.uniforms.uFillA) mm.uniforms.uFillA.value = 0.22 + 0.33 * clamp01((d - 20) / 120);
      if (mm.uniforms.uQuiet) mm.uniforms.uQuiet.value = 0.45 - 0.25 * clamp01((d - 20) / 120);
      if (mm.uniforms.uW) {
        mm.uniforms.uW.value = sh ? lw * 2.4 : lw; mm.uniforms.uSmear.value.copy(smear); mm.uniforms.uLock.value = 0;
        mm.uniforms.uAlpha.value = sh ? shadowA : 1;
      }
    });
    lines.push(<group key="hat" position={[u[0], gh, -u[1]]}>
      {ts.show > 0.002 && w.hatFills.map((m, j) => <primitive key={'f' + j} object={m} />)}
      {w.hatLines.map((m, j) => <primitive key={'l' + j} object={m} />)}
    </group>);
    if (shadowA > 0) lines.push(<group key="hats" position={[u[0] + shOff[0], THICK + 0.004, -u[1] + shOff[1]]}>
      {w.hatShadow.map((m, j) => <primitive key={j} object={m} />)}</group>);
  }

  // the glass: sheen, window reflection, and a small glint sweeping it after every snap
  const gu = w.glass.uniforms;
  gu.uCam.value.copy(c.pos);
  const [sf, si] = snapGlint(t);
  gu.uSF.value = sf * Math.max(1, d / 19); gu.uSI.value = si; gu.uSRef.value.set(c.look.x, c.look.z);
  gu.uSheen.value = 1;

  // the why: cluster borders, a constant width on screen (px at 1080 wide -> world units at this distance)
  const pxW = (2 * d * Math.tan((TL.fov * Math.PI) / 360) * (9 / 16)) / 1080;
  const borderNodes: React.ReactNode[] = [];
  if (t >= TL.bloom[0][0]) LEVELS.forEach((L, j) => {
    const b = bloomState(j, t, d), {line, glow} = w.borders[j];
    if (b.R < 0) return;
    for (const [m, wpx, a] of [[line, L.px, b.alpha], [glow, L.px * 3.2, 0.16 * b.alpha]] as [THREE.Mesh, number, number][]) {
      const mu = (m.material as THREE.ShaderMaterial).uniforms;
      mu.uW.value = wpx * pxW; mu.uC.value.copy(b.c); mu.uR.value = b.R; mu.uFront.value = b.front; mu.uAlpha.value = a; mu.uFogD.value = fogD;
    }
    borderNodes.push(<primitive key={'g' + j} object={glow} />, <primitive key={'b' + j} object={line} />);
  });

  const span = Math.max(14, d * 0.75);
  return (
    <>
      <Lights focus={c.look.clone()} span={span} az={SUN_AZ} el={SUN_EL} power={4.3} fill={0.55} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[c.look.x, 0.002, c.look.z]} receiveShadow>
        <planeGeometry args={[3000, 3000]} />
        <meshStandardMaterial color={GROUT} roughness={0.95} metalness={0} />
      </mesh>
      {KINDS.map((k) => <primitive key={k} object={w.lat[k].mesh} />)}
      <primitive object={w.hatO.mesh} />
      <primitive object={w.hatM.mesh} />
      {lines}
      {borderNodes}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[c.look.x, gh + 0.02, c.look.z]} renderOrder={5}>
        <planeGeometry args={[2400, 2400]} />
        <primitive object={w.glass} attach="material" />
      </mesh>
      {/* fog follows the camera height: a soft haze far up the floor in the low shots, none from above */}
      <FogSet density={fogD} />
    </>
  );
};
const FogSet: React.FC<{density: number}> = ({density}) => {
  const {scene} = useThree();
  if (scene.fog instanceof THREE.FogExp2) scene.fog.density = density;
  return null;
};

// ------------------------------------------------------------------------------------------------ 2D
const GLOW = '0 0 22px rgba(246,240,228,0.98), 0 0 9px rgba(246,240,228,0.98), 0 1px 2px rgba(246,240,228,0.95)';
/** Trace-on: the words are drawn left to right behind a soft edge, with an amber underline tracing ahead; they leave
 * with a quick fade. */
const trace = (t: number, a: number, b: number, dur = 0.42) => {
  const len = b - a, k = t - a;
  if (k < 0 || k > len + 0.28) return null;
  const rev = smoother(k / dur), line = clamp01(k / (dur * 0.8)) * (1 - smoother((k - dur) / 0.35));
  const o = k > len ? 1 - smoother((k - len) / 0.28) : 1;
  return {rev, line, o};
};
/** Already drawn at frame 0 (frame 0 is the feed thumbnail), leaving with the same quick fade at b. */
const held = (t: number, b: number) => (t > b + 0.28 ? null : {rev: 1, line: 0, o: t > b ? 1 - smoother((t - b) / 0.28) : 1});
const Txt: React.FC<{st: ReturnType<typeof trace>; x: number; y: number; size: number; font?: string; weight?: number; color?: string;
  spacing?: number; under?: boolean; panel?: boolean; children: React.ReactNode}> = ({st, x, y, size, font = FONT_S, weight = 400, color = INK, spacing = 0, under = true, panel = false, children}) => {
  if (!st || st.o <= 0.003) return null;
  const e = st.rev * 112 - 8;
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', opacity: st.o, whiteSpace: 'nowrap'}}>
      {panel && <div style={{position: 'absolute', left: '-12%', right: '-12%', top: '-55%', bottom: '-60%', borderRadius: size, opacity: Math.min(1, st.rev * 2.5),
        background: 'radial-gradient(ellipse at 50% 50%, rgba(246,240,228,0.92) 0%, rgba(246,240,228,0.75) 45%, rgba(246,240,228,0) 72%)'}} />}
      <div style={{fontFamily: font, fontSize: size, fontWeight: weight, color, letterSpacing: spacing, textShadow: GLOW, lineHeight: 1.08,
                   fontVariantNumeric: 'tabular-nums', WebkitMaskImage: `linear-gradient(90deg, #000 ${e}%, rgba(0,0,0,0) ${e + 8}%)`,
                   maskImage: `linear-gradient(90deg, #000 ${e}%, rgba(0,0,0,0) ${e + 8}%)`}}>{children}</div>
      {under && st.line > 0.01 && <div style={{position: 'absolute', left: 0, bottom: -size * 0.06, height: Math.max(2, size * 0.035),
        width: `${Math.min(100, st.rev * 104)}%`, background: AMBER, opacity: st.line, boxShadow: `0 0 10px ${AMBER}`}} />}
    </div>
  );
};

const useFonts = () => {
  const [ok, setOk] = React.useState(false);
  const [h] = React.useState(() => delayRender('fonts', {timeoutInMilliseconds: 60000}));
  React.useEffect(() => {
    Promise.all([new FontFace(FONT_S, `url(${staticFile('et_bask.ttf')})`).load(),
      new FontFace(FONT_L, `url(${staticFile('et_tahoma.ttf')})`, {weight: '400'}).load(),
      new FontFace(FONT_L, `url(${staticFile('et_tahomab.ttf')})`, {weight: '700'}).load()])
      .then((fs) => { fs.forEach((f) => document.fonts.add(f)); setOk(true); continueRender(h); })
      .catch((e) => cancelRender(e));
  }, [h]);
  return ok;
};

export const EinsteinTileReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const W = p.width, H = p.height, s = W / 1080;
  const fontsOk = useFonts();
  const d = useHats(), bg = useBg();
  const cl = useClusters();
  const w = useWorld(d, cl);
  if (!w || !bg || !fontsOk) return <AbsoluteFill style={{background: CREAM}} />;
  const cam = threeCam(t, W, H);
  const T = TL.txt, X = 470 * s;

  // the readout: MATCH on every landing; the live check of the best slide; then its final figure
  const ts = tryState(t);
  const lat = t >= TL.land && t < 4.0;
  let pct = '';
  if (lat) pct = '100%';
  else if (ts.k >= 0 && ts.k < 7) pct = `${TL.tries[ts.k].pct.toFixed(1)}%`;
  else if (ts.k === 7) {
    const [n, v] = TL.cnt[fi(t)];
    pct = `${(n && t < TL.check[1] ? v : TL.tries[7].pct).toFixed(1)}%`;
  }
  const lastLand = lat ? SNAPS.filter((x) => t >= x).slice(-1)[0] : ts.k >= 0 ? TL.tries[ts.k].t : 0;
  const ro = trace(t, T.readout[0], T.readout[1], 0.3);
  const bump = 1 + 0.08 * Math.exp(-(t - lastLand) / 0.09);
  // on the lattice floors the figure stays 100% from the first snap on; on the hat floor each new figure fades up
  const numSt = ro && pct ? {rev: lat && t >= SNAPS[1] ? 1 : smoother((t - lastLand) / 0.16), line: 0, o: ro.o} : null;
  const fl = (k: string) => (k === 'sq' ? held(t, T.sq[1]) : trace(t, T[k][0], T[k][1], 0.32));
  const mir = proj(new THREE.Vector3(w.mirror[0], THICK, -w.mirror[1]), cam, W, H);
  const mirSt = trace(t, T.mirror[0], T.mirror[1], 0.3);
  const topScrim = smoother((t - 11.8) / 0.3);
  const flash = t >= TL.flare[0] ? Math.exp(-(t - TL.flare[0]) / 0.22) : 0;   // the payoff's warm flash
  const LBL = {size: 46 * s, font: FONT_L, weight: 700, color: DIM, spacing: 8 * s, under: false};

  return (
    <AbsoluteFill style={{background: CREAM}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.08}}
        shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBg tex={bg} fogNear={10} fogFar={120} />
        <Env intensity={0.55 - 0.5 * clamp01((TL.cam[fi(t)][3] - 55) / 30)} />
        <Rig t={t} />
        <Scene t={t} w={w} />
      </ThreeCanvas>
      {/* a warm vignette, and a soft paper scrim behind the top lines over the busy top-down floor */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(80,50,25,0.3) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 120 * s, height: 480 * s, opacity: topScrim * 0.6,
                   background: 'linear-gradient(180deg, rgba(246,240,228,0.0) 0%, rgba(246,240,228,0.78) 22%, rgba(246,240,228,0.62) 62%, rgba(246,240,228,0) 100%)'}} />
      {flash > 0.003 && <div style={{position: 'absolute', inset: 0, opacity: 0.42 * flash, mixBlendMode: 'screen',
                   background: 'radial-gradient(ellipse at 50% 55%, rgba(255,236,200,1) 0%, rgba(255,190,150,0.6) 45%, rgba(255,160,120,0) 80%)'}} />}

      {/* frame 0's line (spans the seam) and the rule */}
      <Txt st={held(t, T.main[1])} x={X} y={330 * s} size={100 * s} panel>Find where it repeats</Txt>
      <Txt st={trace(t, T.sub[0], T.sub[1], 0.4)} x={X} y={452 * s} size={50 * s} font={FONT_L} color={DIM} under={false}>Slide it till it fits</Txt>

      {/* the floor's name */}
      <Txt st={fl('sq')} x={X} y={1200 * s} {...LBL}>SQUARES</Txt>
      <Txt st={fl('hex')} x={X} y={1200 * s} {...LBL}>HEXAGONS</Txt>
      <Txt st={fl('brick')} x={X} y={1200 * s} {...LBL}>BRICKS</Txt>
      <Txt st={fl('hat')} x={X} y={1200 * s} {...LBL}>ONE SHAPE</Txt>

      {/* MATCH readout */}
      {ro && pct && <>
        <Txt st={ro} x={X} y={1272 * s} size={44 * s} font={FONT_L} weight={700} color={INK} spacing={8 * s} under={false}>MATCH</Txt>
        <div style={{position: 'absolute', left: X, top: 1370 * s, transform: `translate(-50%,-50%) scale(${bump})`}}>
          <Txt st={numSt} x={0} y={0} size={104 * s} font={FONT_L} weight={700} color={pct === '100%' ? TEALT : RED} under={false}>{pct}</Txt>
        </div>
      </>}

      {/* mirror image label, pinned to a teal tile */}
      {mirSt && mir.front && <>
        <div style={{position: 'absolute', left: mir.x, top: mir.y, width: 12 * s, height: 12 * s, borderRadius: '50%', border: `${3 * s}px solid ${TEALT}`,
                     transform: 'translate(-50%,-50%)', opacity: mirSt.o * mirSt.rev, boxShadow: GLOW}} />
        <Txt st={mirSt} x={mir.x + 150 * s} y={mir.y - 70 * s} size={46 * s} font={FONT_L} weight={700} color={TEALT} under={false}>mirror image</Txt>
      </>}

      {/* the payoff, then the one-picture why, held to the end; the full video is a quiet extra */}
      <Txt st={trace(t, T.payoff[0], T.payoff[1], 0.45)} x={X} y={330 * s} size={100 * s}>It never repeats.</Txt>
      <Txt st={trace(t, T.payoff[0] + 0.5, T.payoff[1], 0.3)} x={X} y={450 * s} size={100 * s} color={RED}>Ever.</Txt>
      <Txt st={trace(t, T.why[0], T.why[1], 0.5)} x={X} y={330 * s} size={96 * s} panel>Shapes inside shapes,</Txt>
      <Txt st={trace(t, T.why[0] + 0.5, T.why[1], 0.35)} x={X} y={445 * s} size={96 * s} color={'#6E3406'} panel>forever.</Txt>
      <Txt st={trace(t, T.fullvideo[0], T.fullvideo[1], 0.35)} x={X} y={1400 * s} size={44 * s} font={FONT_L} color={TEALT} under={false} panel>Full story → full video</Txt>
    </AbsoluteFill>
  );
};
