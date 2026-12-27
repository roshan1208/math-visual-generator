/** bullet_drop reel hero (vertical 1080x1920): "Fired or dropped: which lands first?" (REELS_PLANS #69, standalone: reels/bullet_drop).
 *  0-2 s     a high-speed macro camera, time frozen 0.018 ms after the shot: one bullet just leaving a plain steel muzzle crown
 *            (flash, smoke ring, shock cone), its twin just let go by a solenoid drop clamp beside the muzzle; the camera sits
 *            at bullet height, so both ride the horizon line
 *  2-4       time runs (~1/21): the camera whips and trucks sideways with the fired bullet over a salt flat at dawn
 *  4-12      the frame splits: the clamp's bullet | the fired bullet downrange, each with a close camera sinking with it; a height
 *            ruler beside each (same marks both sides), range flags at 100 / 200 / 300 m, the shock cone kicking up salt near the end
 *  12        both salt bursts in the same frame (0.452 s on both halves); the photo-finish freeze
 *  14.5-20   a high view from behind the bench rest: the rig, the dashed 334 m line along the range, the far burst
 * Real time per frame, the fall and the drag-slowed downrange distance: reels/bullet_drop/make_spec.py -> data/bullet_drop_tl.json.
 * Metres; x downrange, y up, z toward the side cameras. No real place, no brand, a plain dark rifle silhouette, no people at all. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import type {HeroCtx} from '../kit/heroes';
import TLraw from './data/bullet_drop_tl.json';

const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; fps: number; g: number; h: number; v0: number; k: number; x0: number;
  t_land: number; x_land: number; r1: number; tau: number[]; flags: number[]; flag_t: number[]};
const EV = TL.ev;
const DW = 1080, DH = 1920;
const REC = '#FF5A4F', INK = '#F7F4EE';
const FONT = "'BD Franklin', 'Franklin Gothic Demi Cond', sans-serif";
const MONO = "'BD Consolas', Consolas, monospace";

const R_B = 0.00391, L_B = 0.0312;               // bullet radius and length (7.82 mm, 31.2 mm)
const HAX = TL.h + R_B;                          // bullet axis height: first contact after a 1.00 m fall
const XD = 0.10, ZD = 0.15;                      // the clamp's bullet: 15 cm beside the line of fire, 10 cm past the crown
const GRIP = 0.011;                              // the jaws hold it 11 mm behind its centre
const SUN = new THREE.Vector3(-0.93, 0.105, -0.35).normalize();   // low dawn sun from the uprange side (6 deg up): raking light
const D_CAM = 0.6, KICK_D = 1.6, CY_MIN = 0.045;  // split cameras: 0.6 m from their bullet, kick back to 1.15 m on impact

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rng = (seed: number) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };

// ---------- the true model (same formulas as make_spec.py) ----------
const tauAt = (t: number) => { const f = clamp01(t / TL.dur) * (TL.tau.length - 1), i = Math.min(TL.tau.length - 2, Math.floor(f)); return lerp(TL.tau[i], TL.tau[i + 1], f - i); };
const xFired = (tau: number) => TL.x0 + Math.log1p(TL.k * TL.v0 * tau) / TL.k;
const vFired = (tau: number) => TL.v0 / (1 + TL.k * TL.v0 * tau);
const yFall = (tau: number) => Math.max(0, TL.h - 0.5 * TL.g * tau * tau);
const rateAt = (t: number) => (tauAt(t + 1 / 120) - tauAt(t - 1 / 120)) * 60;
const machMu = (tau: number) => Math.asin(Math.min(1, 343 / vFired(tau)));
/** the clamp's bullet after first contact: a small hop (restitution 0.25) */
const yDropped = (tau: number) => {
  if (tau <= TL.t_land) return yFall(tau);
  const v = 0.25 * TL.g * TL.t_land, d = tau - TL.t_land;
  return Math.max(0, v * d - 0.5 * TL.g * d * d);
};

// ---------- cameras ----------
type Cam = {pos: THREE.Vector3; look: THREE.Vector3; fov: number};
const camFreeze = (t: number): Cam => {
  const s = 0.015 * smooth(t / 2), z = lerp(0.76, 0.65, easeOut(t / 0.8)) - 0.015 * smooth(t / 2);
  return {pos: v3(0.075 + s, HAX, z), look: v3(0.075 + s, HAX + 0.005, 0.07), fov: 24};
};
const camY = (tau: number) => Math.max(yFall(Math.min(tau, TL.t_land)) + R_B, CY_MIN);
const kick = (t: number) => (t > EV.payoff ? (KICK_D - D_CAM) * easeOut((t - EV.payoff) / 0.45) - 0.08 * smooth((t - EV.payoff - 0.6) / 2.0) : 0);
const lift = (t: number) => 0.03 * smooth((t - EV.payoff) / 0.45);
const jolt = (t: number) => { const d = t - EV.payoff; return d > 0 && d < 0.8 ? 0.004 * Math.exp(-d * 7) * Math.sin(d * 60) : 0; };
const camTruck = (t: number, tau: number): Cam => {
  const x = xFired(Math.min(tau, TL.t_land)) + 0.06 * smooth((t - EV.payoff) / 0.45), cy = camY(tau) + jolt(t) + lift(t);
  return {pos: v3(x, cy, D_CAM + kick(t)), look: v3(x, cy + 0.006, 0), fov: 24};
};
const camLeft = (t: number, tau: number): Cam => {
  const cy = camY(tau) + jolt(t) + lift(t);
  return {pos: v3(XD, cy, ZD + D_CAM + kick(t)), look: v3(XD, cy + 0.006, ZD), fov: 24};
};
const camMain = (t: number, tau: number): Cam => {
  if (t <= EV.fire) return camFreeze(t);
  const a = camFreeze(EV.fire), b = camTruck(t, tau);
  const w = smooth((t - EV.fire - 0.05) / 0.85), wl = smooth((t - EV.fire) / 0.5);
  return {pos: a.pos.clone().lerp(b.pos, w), look: a.look.clone().lerp(b.look, wl), fov: lerp(a.fov, b.fov, w)};
};
const camReveal = (t: number): Cam => {
  const u = smooth((t - EV.reveal) / (TL.dur - EV.reveal));
  return {pos: v3(lerp(-16, -14.6, u), lerp(3.5, 3.25, u), lerp(1.2, 1.15, u)), look: v3(20, 0, 0), fov: lerp(34, 33, u)};
};
const divider = (t: number) => 1 - 0.5 * smooth((t - EV.split) / 0.5);

// ---------- geometry helpers ----------
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true, repeat = false) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 16; t.needsUpdate = true;
  return t;
};
const woodTex = () => canvasTex(1024, 256, (g) => {
  g.fillStyle = '#6d5a48'; g.fillRect(0, 0, 1024, 256);
  const R = rng(5);
  for (let i = 0; i < 260; i++) {
    const y = R() * 256, a = 0.05 + 0.12 * R();
    g.strokeStyle = R() > 0.5 ? `rgba(40,28,18,${a})` : `rgba(190,170,150,${a * 0.7})`; g.lineWidth = 1 + 2 * R();
    g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= 1024; x += 32) g.lineTo(x, y + 3 * Math.sin(x / 90 + i) + 2 * (R() - 0.5));
    g.stroke();
  }
  for (let i = 0; i < 4; i++) { g.fillStyle = 'rgba(20,14,10,0.6)'; g.fillRect(i * 256 + 254, 0, 3, 256); }
}, true, true);
const clothTex = () => canvasTex(256, 256, (g) => {
  g.fillStyle = '#7d7457'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 256; i += 3) { g.fillStyle = 'rgba(40,36,24,0.18)'; g.fillRect(i, 0, 1, 256); g.fillRect(0, i, 256, 1); }
}, true, true);
const flagTex = (label: string) => canvasTex(512, 332, (g) => {
  g.fillStyle = '#ff6a26'; g.fillRect(0, 0, 512, 332);
  g.fillStyle = 'rgba(0,0,0,0.12)'; for (let x = 0; x < 512; x += 6) g.fillRect(x, 0, 2, 332);
  if (label) { g.fillStyle = '#ffffff'; g.font = 'bold 190px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, 256, 176); }
}, true);
const discTex = (stops: [number, string][]) => canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  stops.forEach(([o, c]) => gr.addColorStop(o, c));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
}, true);
const bulletGeo = () => {
  const pts: THREE.Vector2[] = [new THREE.Vector2(0, 0), new THREE.Vector2(0.0032, 0), new THREE.Vector2(0.00391, 0.0045), new THREE.Vector2(0.00391, 0.0145)];
  for (let i = 1; i <= 28; i++) { const u = i / 28; pts.push(new THREE.Vector2(Math.max(0.0003, R_B * Math.pow(Math.cos(u * Math.PI / 2), 0.72)), 0.0145 + u * (L_B - 0.0145))); }
  pts.push(new THREE.Vector2(0, L_B));
  const g = new THREE.LatheGeometry(pts, 96);
  g.translate(0, -L_B / 2, 0); g.rotateZ(-Math.PI / 2);
  return g;
};

// ---------- shaders ----------
const LDV = '#include <common>\n#include <logdepthbuf_pars_vertex>\n', LDF = '#include <common>\n#include <logdepthbuf_pars_fragment>\n';
const SKY_GLSL = `
uniform vec3 uSun;
float h1(float x){ return fract(sin(x * 127.1) * 43758.5453); }
float n1(float x){ float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(i), h1(i + 1.0), f); }
float ridge(float az){ float a = 0.0, w = 0.5, f = 1.0; for (int i = 0; i < 6; i++){ a += w * (1.0 - abs(n1(az * f) * 2.0 - 1.0)); f *= 2.13; w *= 0.5; } return a; }
vec3 sky(vec3 d){
  d = normalize(d);
  float e = degrees(asin(clamp(d.y, -1.0, 1.0)));
  float az = atan(d.z, d.x);
  float cs = dot(d, uSun);
  float sunSide = pow(max(0.0, dot(normalize(vec3(d.x, 0.0, d.z)), normalize(vec3(uSun.x, 0.0, uSun.z)))), 1.5);
  vec3 zen = vec3(0.02, 0.045, 0.18), blue = vec3(0.05, 0.12, 0.4);
  vec3 pale = mix(vec3(0.85, 0.66, 0.55), vec3(1.0, 0.72, 0.5), sunSide);
  vec3 gold = mix(vec3(1.35, 0.78, 0.45), vec3(2.3, 1.15, 0.42), sunSide);
  vec3 c = mix(gold, pale, smoothstep(0.3, 4.0, e));
  c = mix(c, blue, smoothstep(3.0, 11.0, e));
  c = mix(c, zen, smoothstep(12.0, 70.0, e));
  c += vec3(2.0, 1.0, 0.35) * pow(max(cs, 0.0), 300.0) + vec3(1.0, 0.55, 0.25) * pow(max(cs, 0.0), 20.0) * 0.3;
  c += vec3(40.0, 26.0, 12.0) * smoothstep(0.99990, 0.99995, cs);
  float m1 = 0.25 + 2.0 * ridge(az * 3.0 + 1.7), m2 = 0.12 + 1.1 * ridge(az * 5.0 + 7.3);
  vec3 haze = mix(vec3(0.42, 0.36, 0.46), vec3(0.5, 0.32, 0.28), sunSide);
  if (e < m1 && e > -0.1) c = mix(c, haze, 0.84) + vec3(1.6, 0.8, 0.3) * sunSide * smoothstep(m1 - 0.08, m1, e) * 0.6;
  if (e < m2 && e > -0.1) c = mix(c, haze * 0.82 + vec3(0.06, 0.04, 0.04), 0.72);
  if (e <= -0.1) c = mix(vec3(0.86, 0.8, 0.74), gold * 0.7, 0.35);
  return c;
}`;
const SKY_V = `${LDV}varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
#include <logdepthbuf_vertex>
}`;
const SKY_F = `${LDF}${SKY_GLSL} varying vec3 vD;
void main(){
  #include <logdepthbuf_fragment>
  gl_FragColor = vec4(sky(vD), 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const PUFF_V = `${LDV}attribute vec3 aC; attribute float aS; attribute float aA; attribute float aW;
varying vec2 vUv; varying float vA; varying float vW;
void main(){
  vUv = uv; vA = aA; vW = aW;
  vec3 camR = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
  vec3 camU = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  vec3 wp = aC + (camR * position.x + camU * position.y) * aS;
  gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
  #include <logdepthbuf_vertex>
}`;
// vW: 0-0.15 = soft dust (gaussian), 0.2-0.4 = a salt grain (crisp disc), >0.8 = a crust fleck (crisp, darker)
const PUFF_F = `${LDF}varying vec2 vUv; varying float vA; varying float vW; uniform vec3 uSunV; uniform float uFwd;
void main(){
  #include <logdepthbuf_fragment>
  vec2 q = vUv * 2.0 - 1.0; float r2 = dot(q, q); if (r2 > 1.0) discard;
  bool crisp = vW > 0.18;
  float a = vA * (crisp ? smoothstep(1.0, 0.55, r2) : (exp(-r2 * 3.0) - 0.0498) / 0.9502);
  vec3 n = crisp ? vec3(q, sqrt(1.0 - r2)) : normalize(vec3(q * 0.6, 1.0));
  float dif = clamp(dot(n, uSunV) * 0.5 + 0.5, 0.0, 1.0);
  vec3 base = mix(vec3(0.97, 0.95, 0.91), vec3(0.72, 0.68, 0.62), clamp((vW - 0.5) * 2.0, 0.0, 1.0));
  vec3 c = base * mix(vec3(0.55, 0.55, 0.62), vec3(1.25, 1.08, 0.88), dif) + vec3(1.2, 0.7, 0.35) * uFwd * pow(1.0 - n.z, 1.3) * 0.5;
  gl_FragColor = vec4(c * a, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/** the salt crust: irregular polygons (~0.6 m) with raised white ridges lit by the raking sun, finer cracks, warm white salt,
 *  a wet mirror sheen only far off (toward the horizon), motion blur along x (uBlur m) for the trucking camera */
const saltMaterial = () => {
  const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.75, metalness: 0, envMapIntensity: 0.22});
  const uniforms = {uBlur: {value: 0}};
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uBlur = uniforms.uBlur;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform float uBlur; float gRidge; float gWet; vec2 gGrad;
uint hu(uvec2 v){ v = v * 1664525u + 1013904223u; v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> 16u; v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> 16u; return v.x ^ v.y; }
vec2 h2(ivec2 c){ uint a = hu(uvec2(c + 32768)); return vec2(float(a & 65535u), float(a >> 16u)) / 65535.0; }
float hn(vec2 p){ ivec2 i = ivec2(floor(p)); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h2(i).x, h2(i + ivec2(1, 0)).x, f.x), mix(h2(i + ivec2(0, 1)).x, h2(i + ivec2(1, 1)).x, f.x), f.y); }
vec3 voro(vec2 p){ ivec2 c = ivec2(floor(p)); vec2 f = fract(p); float d1 = 8.0, d2 = 8.0; float id = 0.0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){ ivec2 o = ivec2(i, j); vec2 r = vec2(o) + h2(c + o) - f; float d = dot(r, r);
    if (d < d1){ d2 = d1; d1 = d; id = h2(c + o + 7).x; } else if (d < d2) d2 = d; }
  return vec3(sqrt(d1), sqrt(d2) - sqrt(d1), id); }
vec2 warp(vec2 p){ return p + 0.18 * vec2(hn(p * 1.3) - 0.5, hn(p * 1.3 + 9.0) - 0.5); }
float ridgeH(vec2 p){ vec3 v = voro(warp(p) * 1.6); vec3 w = voro(warp(p) * 4.6 + 3.0);
  return (1.0 - smoothstep(0.0, 0.065, v.y)) + 0.3 * (1.0 - smoothstep(0.0, 0.04, w.y)); }`)
      .replace('#include <map_fragment>', `
  {
    vec2 P = vWP.xz;
    float fw = length(fwidth(P));
    float det = 1.0 - smoothstep(0.012, 0.14, fw);
    int nt = uBlur > 0.02 ? 10 : 1;
    float rid = 0.0, cell = 0.0, grain = 0.0;
    for (int i = 0; i < 10; i++){
      if (i >= nt) break;
      float s = nt > 1 ? (float(i) + 0.5) / float(nt) - 0.5 : 0.0;
      vec2 q = P + vec2(uBlur * s, 0.0);
      rid += ridgeH(q);
      cell += voro(warp(q) * 1.6).z;
      grain += hn(q * 90.0);
    }
    rid = clamp(rid / float(nt), 0.0, 1.0) * det; cell /= float(nt); grain /= float(nt);
    gGrad = vec2(0.0);
    if (nt == 1 && det > 0.01) {   // raised ridges (a few cm): the raking sun lights one flank and leaves the other in shadow
      float e = 0.006;
      float h0 = ridgeH(P), hx = ridgeH(P + vec2(e, 0.0)), hz = ridgeH(P + vec2(0.0, e));
      gGrad = vec2(hx - h0, hz - h0) / e * 0.03 * det;
    }
    float dist = length(vWP - cameraPosition);
    gWet = smoothstep(25.0, 140.0, dist) * (0.55 + 0.45 * hn(P * 0.02));
    gRidge = rid;
    vec3 salt = mix(vec3(0.91, 0.88, 0.83), vec3(0.96, 0.93, 0.88), mix(0.5, cell, det));
    salt *= 0.93 + 0.1 * mix(0.5, grain, det);
    salt = mix(salt, vec3(1.0, 0.98, 0.95), rid * 0.55);
    salt = mix(salt, salt * 0.82, gWet * 0.6);
    diffuseColor.rgb *= salt;
  }`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = mix(mix(0.72, 0.85, gRidge), 0.1, gWet);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  normal = normalize((viewMatrix * vec4(normalize(vec3(-gGrad.x, 1.0, -gGrad.y)), 0.0)).xyz);`);
  };
  return {m, uniforms};
};

// ---------- particles (deterministic; d = real seconds since each one's birth) ----------
type Pt = {p0: THREE.Vector3; v: THREE.Vector3; td: number; te: number; s0: number; sg: number; a: number; w: number; g: number};
const makeBurst = (seed: number, n: number, at: THREE.Vector3, fired: boolean): Pt[] => {
  const R = rng(seed), out: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const k = R();
    const fleck = k < 0.14, grain = !fleck && k < (fired ? 0.8 : 0.7);
    if (fired) {
      // a grazing hit at ~650 m/s: a crown of salt grains and crust flecks thrown forward and up from a short furrow, dust at the root
      const fwd = Math.pow(R(), grain ? 0.9 : 1.4), ang = (R() - 0.5) * 1.6;
      const sp = fleck ? 1.5 + 4 * R() : grain ? 1.2 + 5 * R() : 0.4 + 2 * R();
      out.push({p0: at.clone().add(v3(0.06 * R() - 0.02, 0.002, (R() - 0.5) * 0.02)),
        v: v3(sp * Math.cos(ang * 0.4) + 8 * fwd * (grain ? 1 : 0.3), sp * (0.5 + 0.9 * R()), sp * Math.sin(ang) * 0.6),
        td: fleck ? 1 : grain ? 0.08 + 0.1 * R() : 0.02 + 0.03 * R(), te: 0.0008 * R(),
        s0: fleck ? 0.0018 + 0.002 * R() : grain ? 0.0009 + 0.0012 * R() : 0.008 + 0.012 * R(), sg: fleck || grain ? 0 : 0.3 + 0.5 * R(),
        a: fleck ? 1 : grain ? 0.95 : 0.05 + 0.06 * R(), w: fleck ? 0.9 : grain ? 0.3 : 0.1 * R(), g: fleck || grain ? TL.g : 0.3});
    } else {
      // a bullet dropped 1 m (4.4 m/s): a small ring of grains and a little dust
      const ang = R() * Math.PI * 2, sp = fleck ? 0.6 + 0.8 * R() : grain ? 0.3 + 1.0 * R() : 0.15 + 0.4 * R();
      out.push({p0: at.clone().add(v3(0, 0.002, 0)), v: v3(Math.cos(ang) * sp, (grain || fleck ? 0.5 + 0.9 * R() : 0.15 + 0.3 * R()), Math.sin(ang) * sp * 0.8),
        td: fleck || grain ? 1 : 0.04 + 0.04 * R(), te: 0.001 * R(), s0: fleck ? 0.0013 : grain ? 0.0007 + 0.0008 * R() : 0.005 + 0.007 * R(),
        sg: fleck || grain ? 0 : 0.2 + 0.3 * R(), a: fleck ? 1 : grain ? 0.9 : 0.08 + 0.1 * R(), w: fleck ? 0.9 : grain ? 0.3 : 0.1 * R(), g: fleck || grain ? TL.g : 0.2});
    }
  }
  return out;
};
const puffGeo = (n: number) => {
  const g = new THREE.InstancedBufferGeometry();
  const base = new THREE.PlaneGeometry(1, 1);
  g.index = base.index; g.setAttribute('position', base.attributes.position); g.setAttribute('uv', base.attributes.uv);
  g.setAttribute('aC', new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('aS', new THREE.InstancedBufferAttribute(new Float32Array(n), 1));
  g.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(n), 1));
  g.setAttribute('aW', new THREE.InstancedBufferAttribute(new Float32Array(n), 1));
  g.instanceCount = n;
  return g;
};
const updatePts = (g: THREE.InstancedBufferGeometry, ps: Pt[], dt: number) => {
  const C = g.attributes.aC as THREE.InstancedBufferAttribute, S = g.attributes.aS as THREE.InstancedBufferAttribute,
    A = g.attributes.aA as THREE.InstancedBufferAttribute, Wt = g.attributes.aW as THREE.InstancedBufferAttribute;
  ps.forEach((p, i) => {
    const d = dt - p.te;
    if (d <= 0) { S.setX(i, 0); A.setX(i, 0); C.setXYZ(i, 0, -100, 0); Wt.setX(i, p.w); return; }
    const f = p.td >= 1 ? d : p.td * (1 - Math.exp(-d / p.td));
    const y = p.p0.y + p.v.y * f - 0.5 * p.g * d * d;
    const landed = y < 0.001;
    C.setXYZ(i, p.p0.x + p.v.x * f, Math.max(0.001, y), p.p0.z + p.v.z * f);
    S.setX(i, p.s0 + p.sg * Math.sqrt(d) * 0.12);
    A.setX(i, landed && p.g > 1 ? p.a * 0.6 : p.a * smooth(d / 0.0008));
    Wt.setX(i, p.w);
  });
  C.needsUpdate = S.needsUpdate = A.needsUpdate = Wt.needsUpdate = true;
};
/** the shock cone kicks up salt where its foot sweeps the ground (only once the bullet is low): births from the true cone */
const makeWake = (seed: number, n: number): Pt[] => {
  const R = rng(seed), out: Pt[] = [];
  const foot = (tau: number) => xFired(tau) - (yFall(tau) + R_B) / Math.tan(machMu(tau));
  const tA = Math.sqrt(2 * (TL.h - 0.12) / TL.g);        // the bullet 12 cm above the salt
  const xa = foot(tA), xb = xFired(TL.t_land);
  for (let i = 0; i < n; i++) {
    const x = lerp(xa, xb, Math.pow(R(), 0.7));
    let lo = tA, hi = TL.t_land + 0.01;
    for (let j = 0; j < 40; j++) { const m = (lo + hi) / 2; if (foot(m) < x) lo = m; else hi = m; }
    const grain = R() < 0.6;
    out.push({p0: v3(x, 0.001, (R() - 0.5) * 0.08), v: v3(2 + 6 * R(), grain ? 0.4 + 1.2 * R() : 0.2 + 0.5 * R(), (R() - 0.5) * 0.8),
      td: grain ? 1 : 0.04, te: (lo + hi) / 2 - TL.t_land, s0: grain ? 0.0007 + 0.0007 * R() : 0.006 + 0.008 * R(), sg: grain ? 0 : 0.25,
      a: grain ? 0.8 : 0.06 + 0.06 * R(), w: grain ? 0.3 : 0.08, g: grain ? TL.g : 0.2});
  }
  return out;
};

// ---------- the renderer: one canvas, one or two views (the split), per-view blur and shadow ----------
type View = {cam: THREE.PerspectiveCamera; x0: number; x1: number; blur: number; focus: THREE.Vector3; box: number};
const Views: React.FC<{views: View[]; sun: THREE.DirectionalLight; salt: {uBlur: {value: number}}; flags: THREE.Group;
  puffMats: THREE.ShaderMaterial[]}> = ({views, sun, salt, flags, puffMats}) => {
  useFrame(({gl, scene, size}) => {
    gl.autoClear = false;
    gl.setScissorTest(false);
    gl.setViewport(0, 0, size.width, size.height);
    gl.clear();
    gl.setScissorTest(true);
    for (const v of views) {
      const x = Math.round(v.x0 * size.width), w = Math.max(1, Math.round(v.x1 * size.width) - x);
      gl.setViewport(x, 0, w, size.height); gl.setScissor(x, 0, w, size.height);
      v.cam.aspect = w / size.height; v.cam.updateProjectionMatrix(); v.cam.updateMatrixWorld();
      salt.uBlur.value = v.blur;
      flags.children.forEach((fl) => { fl.scale.x = 1 + v.blur / 1.0; ((fl as THREE.Group).userData.mats as THREE.MeshStandardMaterial[]).forEach((m) => { m.opacity = Math.min(1, 1.0 / (1.0 + v.blur)); }); });
      const c = sun.shadow.camera as THREE.OrthographicCamera;
      c.left = -v.box; c.right = v.box; c.top = v.box; c.bottom = -v.box; c.updateProjectionMatrix();
      sun.position.copy(v.focus).addScaledVector(SUN, 80); sun.target.position.copy(v.focus); sun.target.updateMatrixWorld();
      const sv = SUN.clone().transformDirection(v.cam.matrixWorldInverse);
      const fwd = Math.pow(Math.max(0, v.cam.getWorldDirection(new THREE.Vector3()).dot(SUN)), 3);
      puffMats.forEach((m) => { m.uniforms.uSunV.value.copy(sv); m.uniforms.uFwd.value = 0.2 + 0.8 * fwd; });
      gl.render(scene, v.cam);
    }
    gl.setScissorTest(false);
  }, 1);
  return null;
};
/** the scene's sky env; plus a warmer copy for the bullets only (a high-speed shoot's warm bounce card: copper reads as copper) */
const SkyEnv: React.FC<{warm: THREE.MeshPhysicalMaterial[]}> = ({warm}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const mk = (expr: string) => {
      const s = new THREE.Scene();
      s.add(new THREE.Mesh(new THREE.SphereGeometry(900, 64, 32), new THREE.ShaderMaterial({vertexShader: SKY_V, fragmentShader: SKY_F.replace('vec4(sky(vD), 1.0)', expr),
        uniforms: {uSun: {value: SUN}}, side: THREE.BackSide, depthWrite: false})));
      const pm = new THREE.PMREMGenerator(gl);
      const rt = pm.fromScene(s, 0, 1, 2000); pm.dispose();
      return rt.texture;
    };
    return {sky: mk('vec4(min(sky(vD), vec3(20.0)), 1.0)'),
      warm: mk('vec4(min(mix(sky(vD), vec3(1.5, 1.0, 0.68) * (0.55 + 0.6 * smoothstep(-0.2, 0.4, normalize(vD).y)), 0.6), vec3(12.0)), 1.0)')};
  }, [gl]);
  scene.environment = env.sky; scene.environmentIntensity = 1.0;
  warm.forEach((m) => { if (m.envMap !== env.warm) { m.envMap = env.warm; m.needsUpdate = true; } });
  return null;
};
const useFont = (name: string, file: string) => {
  const [ok, setOk] = React.useState(false);
  const [h] = React.useState(() => delayRender(name));
  React.useEffect(() => {
    new FontFace(name, `url(${staticFile(file)})`, {weight: '100 900'}).load()
      .then((f) => { document.fonts.add(f); setOk(true); continueRender(h); }).catch((e) => cancelRender(e));
  }, [h, name, file]);
  return ok;
};

// ---------- the hero ----------
export const BulletDropReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const f1 = useFont('BD Franklin', 'bullet_drop/bd_franklin.ttf'), f2 = useFont('BD Consolas', 'bullet_drop/bd_consolas.ttf');
  const tau = tauAt(t);
  const tex = React.useMemo(() => ({wood: woodTex(), cloth: clothTex(),
    flash: discTex([[0, 'rgba(255,252,240,1)'], [0.25, 'rgba(255,214,120,0.85)'], [0.6, 'rgba(255,130,40,0.25)'], [1, 'rgba(0,0,0,0)']]),
    smoke: discTex([[0, 'rgba(232,228,222,0.6)'], [0.5, 'rgba(210,204,198,0.28)'], [1, 'rgba(0,0,0,0)']])}), []);
  const salt = React.useMemo(saltMaterial, []);
  const mats = React.useMemo(() => {
    const copper = new THREE.MeshPhysicalMaterial({metalness: 1, roughness: 0.16, envMapIntensity: 1.25, clearcoat: 0.25, clearcoatRoughness: 0.1});
    copper.color.setRGB(0.96, 0.66, 0.5, THREE.LinearSRGBColorSpace);   // measured reflectance of copper (VISUAL_CARD 3)
    return {
      copper,
      steel: new THREE.MeshPhysicalMaterial({color: '#3a3d42', metalness: 1, roughness: 0.3, envMapIntensity: 1.1}),
      crown: new THREE.MeshPhysicalMaterial({color: '#6b6f76', metalness: 1, roughness: 0.18, envMapIntensity: 1.2}),
      stock: new THREE.MeshPhysicalMaterial({color: '#2a2b2e', metalness: 0, roughness: 0.6, envMapIntensity: 0.8}),
      wood: new THREE.MeshStandardMaterial({map: tex.wood, roughness: 0.82, envMapIntensity: 0.6}),
      bag: new THREE.MeshStandardMaterial({map: tex.cloth, roughness: 0.95, envMapIntensity: 0.5}),
      alu: new THREE.MeshPhysicalMaterial({color: '#b9bec6', metalness: 1, roughness: 0.32, envMapIntensity: 1.0}),
      black: new THREE.MeshPhysicalMaterial({color: '#141518', metalness: 0.3, roughness: 0.42, envMapIntensity: 0.9, clearcoat: 0.4}),
      jaw: new THREE.MeshPhysicalMaterial({color: '#c9ced6', metalness: 1, roughness: 0.22, envMapIntensity: 1.1}),
      coil: new THREE.MeshPhysicalMaterial({color: '#b4643a', metalness: 1, roughness: 0.35, envMapIntensity: 1.0}),
      flagPole: new THREE.MeshStandardMaterial({color: '#e0e0e0', roughness: 0.5, transparent: true}),
    };
  }, [tex]);
  const bGeo = React.useMemo(bulletGeo, []);
  const fired = React.useMemo(() => { const m = new THREE.Mesh(bGeo, mats.copper); m.castShadow = true; return m; }, [bGeo, mats]);
  const dropped = React.useMemo(() => { const m = new THREE.Mesh(bGeo, mats.copper); m.castShadow = true; return m; }, [bGeo, mats]);

  // the rifle: a plain silhouette with a machined steel crown; muzzle at the origin, pointing +x
  const rifle = React.useMemo(() => {
    const g = new THREE.Group();
    const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.0095, 0.0128, 0.64, 64), mats.steel);
    barrel.rotation.z = Math.PI / 2; barrel.position.set(-0.32, HAX, 0); barrel.castShadow = true; g.add(barrel);
    const face = new THREE.Mesh(new THREE.RingGeometry(0.0043, 0.0088, 64), mats.crown); face.rotation.y = Math.PI / 2; face.position.set(-0.0004, HAX, 0); g.add(face);
    const edge = new THREE.Mesh(new THREE.TorusGeometry(0.0091, 0.0006, 12, 64), mats.crown); edge.rotation.y = Math.PI / 2; edge.position.set(-0.0006, HAX, 0); g.add(edge);
    const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.0039, 0.0039, 0.02, 32, 1, true), new THREE.MeshBasicMaterial({color: '#050505', side: THREE.DoubleSide}));
    bore.rotation.z = Math.PI / 2; bore.position.set(-0.01, HAX, 0); g.add(bore);
    const action = new THREE.Mesh(new THREE.CylinderGeometry(0.0175, 0.0175, 0.22, 48), mats.steel);
    action.rotation.z = Math.PI / 2; action.position.set(-0.74, HAX, 0); action.castShadow = true; g.add(action);
    const s = new THREE.Shape();
    s.moveTo(-0.5, -0.012); s.lineTo(-0.5, -0.05); s.lineTo(-0.86, -0.058); s.quadraticCurveTo(-0.9, -0.11, -0.95, -0.12);
    s.lineTo(-1.0, -0.075); s.lineTo(-1.42, -0.15); s.lineTo(-1.44, -0.012); s.lineTo(-1.0, 0.006); s.lineTo(-0.88, -0.012); s.closePath();
    const stock = new THREE.Mesh(new THREE.ExtrudeGeometry(s, {depth: 0.044, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 4, curveSegments: 16}), mats.stock);
    stock.position.set(0, HAX, -0.022); stock.castShadow = true; g.add(stock);
    return g;
  }, [mats]);
  const bench = React.useMemo(() => {
    const g = new THREE.Group();
    const top = new THREE.Mesh(new RoundedBoxGeometry(1.15, 0.05, 0.72, 3, 0.008), mats.wood); top.position.set(-1.0, 0.74, -0.02); top.castShadow = top.receiveShadow = true; g.add(top);
    for (const [x, z] of [[-1.5, -0.3], [-1.5, 0.26], [-0.5, -0.3], [-0.5, 0.26]]) {
      const leg = new THREE.Mesh(new RoundedBoxGeometry(0.07, 0.72, 0.07, 2, 0.006), mats.wood); leg.position.set(x, 0.36, z); leg.castShadow = true; g.add(leg);
    }
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.13, 16), mats.steel); post.position.set(-0.55, 0.83, 0); post.castShadow = true; g.add(post);
    const front = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.06, 0.12, 4, 0.025), mats.bag); front.position.set(-0.55, HAX - 0.08, 0); front.castShadow = true; g.add(front);
    const rear = new THREE.Mesh(new RoundedBoxGeometry(0.14, 0.085, 0.14, 4, 0.03), mats.bag); rear.position.set(-1.33, 0.807, 0); rear.castShadow = true; g.add(rear);
    return g;
  }, [mats]);
  // the drop clamp: a stand beside the barrel (never in the line of fire), an arm, a solenoid and two steel jaws that spring apart
  const JX = XD - GRIP;
  const clamp = React.useMemo(() => {
    const g = new THREE.Group(), PX = XD - 0.3, top = HAX + 0.12;
    const add = (m: THREE.Mesh) => { m.castShadow = true; g.add(m); return m; };
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, top, 24), mats.alu)).position.set(PX, top / 2, ZD);
    for (let i = 0; i < 3; i++) { const a = i * 2.094 + 0.4, leg = add(new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.36, 12), mats.alu));
      leg.position.set(PX + 0.13 * Math.cos(a), 0.11, ZD + 0.13 * Math.sin(a)); leg.lookAt(PX, 0.24, ZD); leg.rotateX(Math.PI / 2); }
    add(new THREE.Mesh(new RoundedBoxGeometry(0.31, 0.014, 0.014, 2, 0.003), mats.alu)).position.set((PX + JX) / 2, top, ZD);
    add(new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.03, 0.03, 2, 0.004), mats.black)).position.set(PX, top, ZD);
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.06, 12), mats.alu)).position.set(JX, top - 0.03, ZD);
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.0085, 0.0085, 0.028, 32), mats.black)).position.set(JX, HAX + 0.046, ZD);
    add(new THREE.Mesh(new THREE.CylinderGeometry(0.0089, 0.0089, 0.01, 32), mats.coil)).position.set(JX, HAX + 0.046, ZD);
    add(new THREE.Mesh(new RoundedBoxGeometry(0.012, 0.008, 0.02, 2, 0.0015), mats.alu)).position.set(JX, HAX + 0.028, ZD);
    return g;
  }, [mats, JX]);
  const jaws = React.useMemo(() => [-1, 1].map(() => { const m = new THREE.Mesh(new RoundedBoxGeometry(0.004, 0.024, 0.0018, 2, 0.0006), mats.jaw); m.castShadow = true; return m; }), [mats]);
  const open = smooth(tau / 0.012);
  jaws.forEach((m, i) => {
    const s = i ? 1 : -1;
    m.position.set(JX, HAX + 0.012, ZD + s * (R_B + 0.0011 + 0.006 * open));
    m.rotation.set(s * 0.35 * open, 0, 0);
  });
  const flags = React.useMemo(() => {
    const g = new THREE.Group();
    for (let x = 50; x <= 850; x += 50) {
      const fl = new THREE.Group(), lab = [100, 200, 300].includes(x) ? `${x}` : '';
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 2.2, 10), mats.flagPole); pole.position.y = 1.1; pole.castShadow = true;
      const fm = new THREE.MeshStandardMaterial({map: flagTex(lab), roughness: 0.7, side: THREE.DoubleSide, transparent: true, emissive: '#ffffff', emissiveMap: flagTex(lab), emissiveIntensity: 0.15});
      const cloth = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.65), fm); cloth.position.set(0.5, 1.85, 0); cloth.castShadow = true;
      fl.add(pole, cloth); fl.position.set(x, 0, -6.0); fl.userData.mats = [mats.flagPole, fm];
      g.add(fl);
    }
    return g;
  }, [mats]);
  const ground = React.useMemo(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(5000, 5000, 1, 1), salt.m); m.rotation.x = -Math.PI / 2; m.position.set(400, 0, 0); m.receiveShadow = true; return m; }, [salt]);
  const sun = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#FFB46A', 6.0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.006;
    const c = l.shadow.camera as THREE.OrthographicCamera; c.near = 1; c.far = 200;
    return l;
  }, []);
  const burstD = React.useMemo(() => makeBurst(31, 420, v3(XD, 0, ZD), false), []);
  const burstF = React.useMemo(() => makeBurst(37, 2200, v3(TL.x_land, 0, 0), true), []);
  const wake = React.useMemo(() => makeWake(41, 500), []);
  const geoD = React.useMemo(() => puffGeo(burstD.length), [burstD]);
  const geoF = React.useMemo(() => puffGeo(burstF.length), [burstF]);
  const geoW = React.useMemo(() => puffGeo(wake.length), [wake]);
  const puffMat = React.useMemo(() => new THREE.ShaderMaterial({vertexShader: PUFF_V, fragmentShader: PUFF_F, transparent: true, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: {uSunV: {value: new THREE.Vector3()}, uFwd: {value: 0.5}}}), []);
  // the muzzle flash (a cone of burning gas at the crown) and a smoke ring rolling out around the muzzle
  const flashSpr = React.useMemo(() => {
    const g = new THREE.Group();
    const R = rng(3);
    for (let i = 0; i < 9; i++) {
      const u = i / 8;
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: tex.flash, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true,
        color: new THREE.Color().setRGB(lerp(2.6, 1.3, u), lerp(2.0, 0.65, u), lerp(1.3, 0.25, u))}));
      sp.userData = {dx: 0.002 + 0.028 * u, dy: (R() - 0.5) * 0.006 * u, dz: (R() - 0.5) * 0.006 * u, s: lerp(0.02, 0.032, u) * (0.85 + 0.3 * R())}; g.add(sp);
    }
    for (let i = 0; i < 18; i++) {
      const a = (i / 18) * Math.PI * 2;
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: tex.smoke, depthWrite: false, transparent: true, color: new THREE.Color(1, 1, 1)}));
      sp.userData = {a, s: 0.009 + 0.004 * R(), ring: true}; g.add(sp);
    }
    return g;
  }, [tex]);
  const flashLight = React.useMemo(() => new THREE.PointLight('#ffb060', 0, 0.6, 2), []);

  // ---- state at this frame ----
  const xb = xFired(tau), yb = yFall(tau) + R_B, landed = tau >= TL.t_land;
  fired.position.set(xb, yb, 0); fired.rotation.set(tau * 2400, 0, -Math.atan2(TL.g * tau, vFired(tau)));
  fired.visible = !landed;
  const dTau = tau - TL.t_land;
  dropped.position.set(XD, yDropped(tau) + R_B, ZD);
  dropped.rotation.set(0.0, 0.0, landed ? -0.5 * Math.min(1, dTau / 0.05) : -0.06 * tau);
  updatePts(geoD, burstD, dTau);
  updatePts(geoF, burstF, dTau);
  updatePts(geoW, wake, dTau);
  const flash = Math.exp(-Math.max(0, tau - 6e-5) / 2.0e-4);
  const ringR = 0.011 + 2.4 * Math.sqrt(tau), ringX = 0.008 + 1.6 * Math.sqrt(tau);
  flashSpr.children.forEach((c, i) => {
    const sp = c as THREE.Sprite, u = sp.userData as {dx?: number; dy?: number; dz?: number; s: number; a?: number; ring?: boolean};
    if (u.ring) {
      sp.position.set(ringX, HAX + ringR * Math.sin(u.a!), ringR * Math.cos(u.a!));
      sp.scale.setScalar(u.s * (1 + 30 * Math.sqrt(tau)));
      (sp.material as THREE.SpriteMaterial).opacity = 0.55 * clamp01(1.2 - tau * 3) * smooth(tau / 1e-5);
    } else {
      const grow = 1 + 400 * tau;
      sp.position.set(u.dx!, HAX + u.dy! * grow, u.dz! * grow);
      sp.scale.setScalar(u.s * grow);
      (sp.material as THREE.SpriteMaterial).opacity = flash * (0.55 + 0.15 * Math.sin(i * 7.3 + t * 9));
    }
  });
  flashLight.position.set(0.02, HAX, 0.03); flashLight.intensity = 0.25 * flash;

  // ---- views ----
  const split = t >= EV.split && t < EV.reveal;
  const reveal = t >= EV.reveal;
  const mk = (c: Cam, aspect: number) => { const cam = new THREE.PerspectiveCamera(c.fov, aspect, 0.003, 30000); cam.position.copy(c.pos); cam.lookAt(c.look); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); return cam; };
  const blurTruck = vFired(tau) * rateAt(t) / 60;
  const views: View[] = [];
  const dv = divider(t);
  if (reveal) views.push({cam: mk(camReveal(t), W / H), x0: 0, x1: 1, blur: 0, focus: v3(-0.6, 0, 0.1), box: 3});
  else if (split) {
    views.push({cam: mk(camLeft(t, tau), (1 - dv) * W / H), x0: 0, x1: 1 - dv, blur: 0, focus: v3(XD, 0.3, ZD), box: 1.5});
    views.push({cam: mk(camTruck(t, tau), dv * W / H), x0: 1 - dv, x1: 1, blur: landed ? 0 : blurTruck, focus: v3(xFired(Math.min(tau, TL.t_land)), 0.3, 0), box: 1.5});
  } else {
    const w = smooth((t - EV.fire - 0.05) / 0.85);
    views.push({cam: mk(camMain(t, tau), W / H), x0: 0, x1: 1, blur: t > EV.fire ? blurTruck * w : 0, focus: t > EV.fire + 0.6 ? v3(xb, 0.3, 0) : v3(-0.1, 0.5, 0.1), box: t > EV.fire + 0.6 ? 1.5 : 1.8});
  }

  // ---- overlays (design px) ----
  const proj = (vw: View, p: THREE.Vector3) => {
    const q = p.clone().project(vw.cam), z = -p.clone().applyMatrix4(vw.cam.matrixWorldInverse).z;
    return {x: (vw.x0 + (q.x + 1) / 2 * (vw.x1 - vw.x0)) * DW, y: (1 - q.y) / 2 * DH, front: z > 0};
  };
  const ov: React.ReactNode[] = [];
  const pill = (key: string, txt: React.ReactNode, x: number, y: number, o: number, size = 64, font = FONT) => o > 0.01 && ov.push(
    <div key={key} style={{position: 'absolute', left: x * k, top: y * k, transform: `translate(-50%, -50%) scale(${0.92 + 0.08 * o})`, opacity: o, whiteSpace: 'nowrap',
      fontFamily: font, fontSize: size * k, lineHeight: 1.0, color: INK, letterSpacing: 1 * k, background: 'rgba(12,18,34,0.62)',
      padding: `${8 * k}px ${20 * k}px ${6 * k}px`, borderRadius: 12 * k, borderLeft: `${6 * k}px solid ${REC}`, textShadow: `0 ${2 * k}px ${10 * k}px rgba(0,0,0,0.8)`}}>{txt}</div>);
  const ring = (key: string, x: number, y: number, r: number, o: number, sw = 4) => o > 0.01 && ov.push(
    <svg key={key} width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>
      <circle cx={x * k} cy={y * k} r={r * k} fill="none" stroke={REC} strokeWidth={sw * k} />
      <circle cx={x * k} cy={y * k} r={(r + 9) * k} fill="none" stroke="rgba(255,255,255,0.6)" strokeWidth={1.5 * k} />
    </svg>);
  const svg = (key: string, o: number, body: React.ReactNode) => o > 0.01 && ov.push(<svg key={key} width={W} height={H} style={{position: 'absolute', inset: 0, opacity: o}}>{body}</svg>);
  const fmtH = (y: number) => `${Math.max(0, y).toFixed(2)} m`;

  const vM = views[0];
  if (!split && !reveal) {
    // frame 0 - fire: a thin dashed level line joins the two bullets (the same height)
    const pf = proj(vM, fired.position), pd = proj(vM, dropped.position);
    const o0 = 1 - smooth((t - EV.fire + 0.1) / 0.3);
    svg('lvl0', o0 * 0.8, <line x1={(pf.x + 115) * k} y1={pf.y * k} x2={(pd.x - 135) * k} y2={pd.y * k} stroke="#ffffff" strokeWidth={3 * k} strokeDasharray={`${14 * k} ${10 * k}`} />);
    const ot = win(t, EV.truck - 0.3, EV.split + 0.1, 0.3);
    pill('dist', <>{Math.round(xb - TL.x0)}<span style={{fontSize: 44 * k}}> m</span></>, pf.x, pf.y - 260, ot);
  }
  if (split) {
    const L = views[0], Rv = views[1];
    const pd = proj(L, dropped.position), pf = proj(Rv, landed ? v3(TL.x_land, R_B, 0) : fired.position);
    const oS = smooth((t - EV.split - 0.3) / 0.4) * (1 - smooth((t - EV.payoff + 0.05) / 0.2));
    // height rulers: the same marks (every 5 cm, labelled every 10 cm in the pill) at each bullet's depth
    const ruler = (vw: View, x: number, z: number, key: string) => {
      const ticks: React.ReactNode[] = [];
      const x0 = vw.x0 * DW + 34;
      for (let i = 0; i <= 20; i++) {
        const h = i * 0.05, p = proj(vw, v3(x, h + R_B, z));
        if (p.y < 0 || p.y > DH) continue;
        const major = i % 2 === 0;
        ticks.push(<line key={i} x1={x0 * k} y1={p.y * k} x2={(x0 + (major ? 70 : 38)) * k} y2={p.y * k} stroke="#ffffff" strokeWidth={(major ? 4 : 2.5) * k} />);
      }
      const top = proj(vw, v3(x, 1.0 + R_B, z)), bot = proj(vw, v3(x, R_B, z));
      const y0 = Math.max(-10, top.y), y1 = Math.min(DH + 10, bot.y);
      ov.push(<svg key={key} width={W} height={H} style={{position: 'absolute', inset: 0, opacity: oS}}>
        <rect x={(x0 - 8) * k} y={y0 * k} width={82 * k} height={Math.max(0, y1 - y0) * k} fill="rgba(12,18,34,0.22)" rx={6 * k} />
        <line x1={x0 * k} y1={y0 * k} x2={x0 * k} y2={y1 * k} stroke="#ffffff" strokeWidth={4 * k} />{ticks}</svg>);
    };
    ruler(L, XD - 0.03, ZD, 'rulL'); ruler(Rv, (landed ? TL.x_land : xb) - 0.03, 0, 'rulR');
    svg('lvl', oS * 0.75, <line x1={0} y1={pd.y * k} x2={W} y2={pf.y * k} stroke={REC} strokeWidth={3 * k} strokeDasharray={`${16 * k} ${12 * k}`} />);
    // the height moments: both read the same (true heights at this frame)
    const hy = yFall(Math.min(tau, TL.t_land));
    for (const [a, key] of [[EV.half, 'h1'], [EV.low + 0.3, 'h2']] as [number, string][]) {
      const o = win(t, a, a + 1.1, 0.2);
      pill(key, <>{fmtH(hy)} <span style={{color: REC}}>|</span> {fmtH(hy)}</>, DW / 2, 780, o, 64);
    }
    // range flags passed (true pass times from the model)
    TL.flags.forEach((X, i) => { const o = win(t, TL.flag_t[i], TL.flag_t[i] + 1.1, 0.12); pill(`f${i}`, <>{X} m <span style={{fontSize: 44 * k}}>PASSED</span></>, Math.min(745, (1 - dv / 2) * DW), 780, o, 64); });
    // payoff: the photo-finish stamps, 0.452 s on both halves
    const so = smooth((t - EV.payoff) / 0.12) * (1 - smooth((t - EV.reveal + 0.15) / 0.15));
    for (const [cx, key] of [[(1 - dv) / 2 * DW, 'sL'], [Math.min(735, (1 - dv / 2) * DW), 'sR']] as [number, string][]) if (so > 0.01) ov.push(
      <div key={key} style={{position: 'absolute', left: cx * k, top: 1400 * k, transform: 'translate(-50%, -50%)', opacity: so, fontFamily: MONO, fontWeight: 700, fontSize: 60 * k,
        color: '#ffffff', background: 'rgba(10,12,20,0.72)', padding: `${8 * k}px ${18 * k}px`, borderRadius: 10 * k, whiteSpace: 'nowrap',
        boxShadow: `0 0 0 ${3 * k}px ${REC}`}}><span style={{color: REC}}>●</span> {TL.t_land.toFixed(3)} s</div>);
  }
  // the shock cone: half-angle asin(343 / v) at this frame's speed (true model), from the nose backwards
  const machView = split ? views[1] : (!reveal ? views[0] : null);
  if (machView && !landed) {
    const mu = machMu(tau), nose = v3(xb + L_B / 2, yb, 0), Lm = 0.05;
    const n = proj(machView, nose), a = proj(machView, nose.clone().add(v3(-Lm * Math.cos(mu), Lm * Math.sin(mu), 0))),
      b = proj(machView, nose.clone().add(v3(-Lm * Math.cos(mu), -Lm * Math.sin(mu), 0)));
    const om = split ? smooth((t - EV.split - 0.2) / 0.4) : (t < EV.fire + 0.1 ? 0.8 : 1 - smooth((t - EV.split + 0.25) / 0.2));
    const xa = machView.x0 * DW, xb2 = machView.x1 * DW;
    svg('mach', om, <>
      <defs><linearGradient id="mg" gradientUnits="userSpaceOnUse" x1={n.x * k} y1={n.y * k} x2={a.x * k} y2={n.y * k}>
        <stop offset="0" stopColor="#ffffff" stopOpacity="0.85" /><stop offset="1" stopColor="#ffffff" stopOpacity="0" /></linearGradient>
        <clipPath id="mclip"><rect x={xa * k} y={0} width={(xb2 - xa) * k} height={H} /></clipPath></defs>
      <g clipPath="url(#mclip)" stroke="url(#mg)" strokeWidth={3 * k} fill="none" strokeLinecap="round">
        <polyline points={`${a.x * k},${a.y * k} ${n.x * k},${n.y * k} ${b.x * k},${b.y * k}`} />
      </g></>);
  }
  const pq = t - EV.payoff;
  const pflash = pq > -0.02 && pq < 1.2 ? Math.exp(-Math.max(0, pq) * 3.2) * smooth((pq + 0.04) / 0.04) : 0;
  if (reveal) {
    const vw = views[0];
    const a = proj(vw, v3(XD, 0.03, ZD)), b = proj(vw, v3(TL.x_land + 0.8, 0.2, 0));
    const o = smooth((t - EV.reveal - 0.3) / 0.5);
    const pulse = 1 + 0.08 * Math.sin((t - EV.reveal) * 5);
    ring('ra', a.x, a.y, 40 * pulse, o); ring('rb', b.x, b.y, 38 * pulse, o);
    const pts = Array.from({length: 48}, (_, i) => { const u = i / 47; return proj(vw, v3(lerp(XD + 0.4, TL.x_land - 2, u), 0.02, lerp(ZD, 0, u))); });
    const dl = smooth((t - EV.reveal - 0.5) / 1.2);
    svg('dash', o * 0.95, <polyline points={pts.slice(0, Math.max(2, Math.round(48 * dl))).map((p) => `${p.x * k},${p.y * k}`).join(' ')} fill="none" stroke="#ffffff" strokeWidth={3.5 * k} strokeDasharray={`${12 * k} ${9 * k}`} />);
    const mid = pts[20];
    pill('d334', <>{Math.round(TL.x_land - TL.x0)}<span style={{fontSize: 44 * k}}> m</span></>, Math.min(820, mid.x + 140), mid.y, smooth((t - EV.reveal - 1.4) / 0.4), 64);
  }
  const spO = win(t, EV.payoff + 1.4, TL.dur + 1, 0.4);
  if (spO > 0.01) ov.push(<div key="small" style={{position: 'absolute', left: 50 * k, top: 532 * k, width: 870 * k, textAlign: 'center', opacity: 0.92 * spO}}>
    <span style={{fontFamily: FONT, fontSize: 46 * k, color: INK, letterSpacing: 1 * k, background: 'rgba(12,18,32,0.55)', padding: `${6 * k}px ${18 * k}px`, borderRadius: 10 * k,
      textShadow: `0 ${2 * k}px ${8 * k}px rgba(0,0,0,0.85)`}}>≈ SAME TIME (AIR DRAG)</span></div>);
  let bloom: React.ReactNode = null;
  if (!split && !reveal && flash > 0.01) {
    const m = proj(vM, v3(0.012, HAX, 0));
    const r = 260 * (0.9 + 0.1 * Math.sin(t * 7));
    bloom = <div style={{position: 'absolute', left: (m.x - r) * k, top: (m.y - r) * k, width: 2 * r * k, height: 2 * r * k, borderRadius: '50%', mixBlendMode: 'screen', opacity: 0.38 * flash,
      background: 'radial-gradient(circle, rgba(255,240,200,0.7) 0%, rgba(255,170,70,0.3) 18%, rgba(255,110,30,0.08) 42%, transparent 68%)'}} />;
  }

  const ready = f1 && f2;
  return (
    <AbsoluteFill style={{background: '#1B2740'}}>
      {ready && <div style={{position: 'absolute', inset: 0, filter: 'saturate(1.1) contrast(1.1)'}}>
        <ThreeCanvas width={W} height={H} gl={{antialias: true, logarithmicDepthBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}} shadows="soft">
          <SkyEnv warm={[mats.copper]} />
          <Views views={views} sun={sun} salt={salt.uniforms} flags={flags} puffMats={[puffMat]} />
          <mesh renderOrder={-1} frustumCulled={false}><sphereGeometry args={[20000, 64, 32]} />
            <shaderMaterial vertexShader={SKY_V} fragmentShader={SKY_F} uniforms={{uSun: {value: SUN}}} side={THREE.BackSide} depthWrite={false} /></mesh>
          <primitive object={ground} />
          <primitive object={flags} />
          <primitive object={bench} />
          <primitive object={rifle} />
          <primitive object={clamp} />
          {jaws.map((m, i) => <primitive key={`j${i}`} object={m} />)}
          <primitive object={fired} />
          <primitive object={dropped} />
          <primitive object={flashSpr} />
          <primitive object={flashLight} />
          <mesh geometry={geoD} material={puffMat} frustumCulled={false} renderOrder={2} />
          <mesh geometry={geoF} material={puffMat} frustumCulled={false} renderOrder={2} />
          <mesh geometry={geoW} material={puffMat} frustumCulled={false} renderOrder={2} />
          <primitive object={sun} />
          <primitive object={sun.target} />
          <hemisphereLight args={['#d8d0c8', '#f4e8d8', 0.2]} />
          <directionalLight position={[0.25, 0.55, 1.0]} intensity={2.4} color="#ffe0bc" />
        </ThreeCanvas></div>}
      {bloom}
      {split && <div style={{position: 'absolute', left: ((1 - dv) * DW - 3) * k, top: 0, width: 6 * k, height: H, background: pflash > 0.02 ? REC : 'rgba(255,255,255,0.9)',
        boxShadow: `0 0 ${(10 + 50 * pflash) * k}px ${pflash > 0.02 ? REC : 'rgba(0,0,0,0.6)'}`}} />}
      <div style={{position: 'absolute', inset: 0}}>{ov}</div>
      {pflash > 0.01 && <div style={{position: 'absolute', inset: 0, background: '#ffffff', opacity: 0.35 * pflash, mixBlendMode: 'screen'}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, transparent 66%, rgba(8,10,24,0.26) 100%)'}} />
    </AbsoluteFill>
  );
};
