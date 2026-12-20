/** iss_falling reel hero (vertical 1080x1920): "Is there gravity on the ISS?" (REELS_PLANS #37, standalone: reels/iss_falling).
 * 0-3 s   split: top, NASA's real photo of an apple floating at the Cupola window (ISS038-E-029068, unaltered, slow push);
 *         bottom, the same kind of apple (Poly Haven scan) dropped on a sunlit lawn (Pexels plate + a 3D grass fringe).
 *         It falls from rest (baked: free fall, thud on the 0.5 s beat, one small hop); the camera follows it down.
 * 3-20.6  orbit: true-scale Earth (km units; MODIS 21 Mar 2023 over Florida on the Blue Marble), a raymarched atmosphere,
 *         an imagined 420 km tower at Cape Canaveral, an elevator car climbing it (time-lapsed), the ISS on its real
 *         orbit (r = R + 420 km) passing just behind the tower top, a pull-out to the whole orbit (falling + missing),
 *         then a push back in to the station.
 * 20.2-22 the real photo again, full frame (the apple falls with the station, so it floats).
 * All numbers: reels/iss_falling/bake.py -> data/iss_falling.json (checked in verify.py). */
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
const SPLIT = 1100;                                   // the split seam (design px)
const R = D.R, HI = D.h_iss, RI = R + HI;
const EV = D.events as Record<string, number>;
const C = {INK: '#FFFFFF', ICE: '#7FE3FF', GOLD: '#FFB13B'};
const LAB = "'Segoe UI Semibold', 'Segoe UI', Arial, sans-serif";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));

// ---------- photo geometry (ISS038-E-029068, 4288 x 2848; the apple's centre and width measured on the original) ----------
const PH = {w: 4288, h: 2848, ax: 2148, ay: 1428};

// ---------- the Earth frame: world +y = up at Cape Canaveral, +x = east, +z = south; Earth's centre at (0, -R, 0) ----------
const CTR = new THREE.Vector3(0, -R, 0);
const geoBasis = () => {
  const la = D.tower.lat * Math.PI / 180, lo = D.tower.lon * Math.PI / 180;
  // geo cartesian: X = cos(lat) cos(lon), Y = sin(lat), Z = -cos(lat) sin(lon)  (Y north, longitude east-positive)
  const U = new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo));
  const E = new THREE.Vector3(-Math.sin(lo), 0, -Math.cos(lo));
  const N = new THREE.Vector3(-Math.sin(la) * Math.cos(lo), Math.cos(la), Math.sin(la) * Math.sin(lo));
  return new THREE.Matrix3().set(E.x, U.x, -N.x, E.y, U.y, -N.y, E.z, U.z, -N.z);    // columns E, U, -N: world dir -> geo dir
};
const GEO = geoBasis();
const SUN = new THREE.Vector3(0.55, 0.62, 0.56).normalize();   // from the east-south-east, ~40 deg up at the tower (morning, like the MODIS pass)

// ---------- the ISS orbit: a great circle of radius RI through a point 15 km behind the tower top, moving east ----------
const ORB_U = new THREE.Vector3(0, RI, -15).normalize();
const ORB_F = new THREE.Vector3(1, 0, 0);
const OMEGA = D.iss.v_ms / 1000 / RI;                 // rad/s, real
/** time-lapse factor: x30 for the pass, x150 for the orbit view, easing back to x8 for the push-in */
const warp = (t: number) => {
  let k = 30;
  k = lerp(k, 150, smoother((t - EV.why) / 1.6));
  k = lerp(k, 8, smoother((t - (EV.back - 0.2)) / 1.3));
  return k;
};
const thetaAt = (t: number) => {
  if (t <= EV.payoff) return (t - EV.payoff) * OMEGA * 30;
  let th = 0;
  const n = Math.ceil((t - EV.payoff) * 240);
  const dt = (t - EV.payoff) / Math.max(1, n);
  for (let i = 0; i < n; i++) th += OMEGA * warp(EV.payoff + (i + 0.5) * dt) * dt;
  return th;
};
const orbitAt = (th: number) => CTR.clone().add(ORB_U.clone().multiplyScalar(RI * Math.cos(th))).add(ORB_F.clone().multiplyScalar(RI * Math.sin(th)));
const orbitVel = (th: number) => ORB_U.clone().multiplyScalar(-Math.sin(th)).add(ORB_F.clone().multiplyScalar(Math.cos(th)));

const carH = (t: number) => HI * smoother((t - EV.go) / (EV.top - EV.go));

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
    l.load(staticFile(file), (r) => setG(r.scene), undefined, (e) => cancelRender(e)); }, [file]);
  React.useEffect(() => { if (g) continueRender(h); }, [g, h]);
  return g;
};

// ---------- atmosphere (single scattering, Rayleigh + Mie; km units) drawn on one shell that traces ground and sky ----------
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
      if (g.x > 0.0) continue;                          // in Earth's shadow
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
    uDay: {value: null}, uClouds: {value: null}, uPatch: {value: null}, uMask: {value: null}, uT: {value: 0}},
  depthWrite: false,
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `${ATMO_GLSL}
    uniform vec3 uCam; uniform mat3 uGeo; uniform sampler2D uDay; uniform sampler2D uClouds; uniform sampler2D uPatch; uniform sampler2D uMask; uniform float uT;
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
      vec3 alb = texture2D(uDay, uv).rgb;
      float cl = texture2D(uClouds, uv + vec2(uT * 2e-6, 0.0)).r;
      float latd = degrees(lat), lond = degrees(lon);
      vec2 puv = vec2((lond + 94.0) / 34.0, (latd - 12.0) / 26.0);
      float m = 0.0;
      if (puv.x > 0.0 && puv.x < 1.0 && puv.y > 0.0 && puv.y < 1.0) m = texture2D(uMask, puv).r;
      vec3 base = mix(alb, alb * 0.8 + vec3(0.0), 0.0);
      base = mix(base, vec3(0.9), smoothstep(0.25, 0.9, cl) * 0.85 * (1.0 - m));
      if (m > 0.0) base = mix(base, texture2D(uPatch, puv).rgb, m);
      // the photos already carry the sun's shading of clouds and land: light only by the large-scale incidence
      vec3 V = -rd, L = normalize(uSun);
      float ndl = dot(N, L);
      float lum = dot(base, vec3(0.3, 0.59, 0.11));
      float water = smoothstep(0.12, 0.05, lum) * step(base.r, base.b);
      vec3 Hh = normalize(L + V); float nh = max(dot(N, Hh), 0.0);
      float a = 0.18, a2 = a * a, dd = nh * nh * (a2 - 1.0) + 1.0;
      float spec = a2 / (3.14159 * dd * dd) * (0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0));
      vec3 lit = pow(base, vec3(1.18)) * 1.25 * smoothstep(-0.05, 0.35, ndl) * (0.25 + 0.75 * clamp(ndl * 1.6, 0.0, 1.0)) * sunTrans(P);
      lit += vec3(1.0, 0.93, 0.8) * spec * 0.6 * water * step(0.0, ndl);
      vec3 ins, tr;
      atmo(uCam, rd, hit.x, ins, tr);
      vec3 col = lit * tr + ins;
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});

// ---------- grass fringe around the dropped apple: thin curved blades, backlit tips ----------
const grassGeo = (() => {
  const g = new THREE.BufferGeometry();
  const seg = 5, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= seg; i++) {
    const v = i / seg, w = 0.5 * (1 - v * 0.92);
    pos.push(-w, v, 0, w, v, 0); uv.push(0, v, 1, v);
    if (i < seg) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  return g;
});
const grassMat = () => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uKey: {value: new THREE.Vector3(0.1, 0.55, -0.83).normalize()}},
  vertexShader: `attribute vec4 aBlade; attribute float aCol; varying vec2 vUv; varying float vCol; varying vec3 vWn; uniform float uT;
    void main(){ vUv = uv; vCol = aCol;
      float h = aBlade.z, w = aBlade.w; vec3 p = position; p.x *= w; p.y *= h;
      float bend = (0.25 + 0.5 * fract(aCol * 13.1)) * p.y * p.y / max(h, 1e-4) + 0.004 * sin(uT * 1.7 + aCol * 40.0) * p.y / max(h, 1e-4);
      float ang = aCol * 6.2831;
      vec3 q = vec3(p.x * cos(ang), p.y, p.x * sin(ang)) + vec3(cos(ang + 1.57), 0.0, sin(ang + 1.57)) * bend;
      q.xz += aBlade.xy;
      vWn = normalize(vec3(cos(ang + 1.57), 0.3, sin(ang + 1.57)));
      gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(q, 1.0); }`,
  fragmentShader: `varying vec2 vUv; varying float vCol; varying vec3 vWn; uniform vec3 uKey;
    void main(){
      float edge = abs(vUv.x - 0.5) * 2.0; if (edge > 1.0) discard;
      vec3 dark = vec3(0.03, 0.075, 0.015), mid = vec3(0.16, 0.32, 0.05), tip = vec3(0.95, 0.85, 0.35);
      vec3 c = mix(dark, mid, smoothstep(0.0, 0.6, vUv.y));
      c = mix(c, c * (0.7 + 0.6 * fract(vCol * 7.3)), 0.6);
      // backlight: the sun is behind the blades, so their tips glow through (translucency)
      float back = pow(vUv.y, 2.2) * (0.6 + 0.4 * fract(vCol * 3.7));
      c += tip * back * 0.9;
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }`,
  side: THREE.DoubleSide,
});
const grassField = (geo: THREE.BufferGeometry, n: number) => {
  const g = new THREE.InstancedBufferGeometry();
  g.index = geo.index; g.setAttribute('position', geo.getAttribute('position')); g.setAttribute('uv', geo.getAttribute('uv'));
  const b = new Float32Array(n * 4), c = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const r = 0.035 + 0.16 * Math.pow(hash(i * 3.1), 0.7), th = hash(i * 7.7) * Math.PI * 2;
    const x = r * Math.cos(th), z = r * Math.sin(th) * 0.8 + 0.06;
    b[i * 4] = x; b[i * 4 + 1] = z; b[i * 4 + 2] = 0.008 + 0.018 * hash(i * 1.3) * (1 - 0.5 * clamp01((r - 0.05) / 0.15)); b[i * 4 + 3] = 0.0012 + 0.0012 * hash(i * 5.3);
    c[i] = hash(i * 11.9);
  }
  g.setAttribute('aBlade', new THREE.InstancedBufferAttribute(b, 4)); g.setAttribute('aCol', new THREE.InstancedBufferAttribute(c, 1));
  g.instanceCount = n;
  return g;
};

// ---------- the ISS model: NASA's untextured mesh, shaded by part (arrays, radiators, modules) ----------
const shadeIss = (root: THREE.Group) => {
  const panel = new THREE.MeshStandardMaterial({color: new THREE.Color('#2a2410'), metalness: 0.6, roughness: 0.32, emissive: new THREE.Color('#1a1204')});
  const rad = new THREE.MeshStandardMaterial({color: new THREE.Color('#e9ebee'), metalness: 0.1, roughness: 0.45});
  const mod = new THREE.MeshStandardMaterial({color: new THREE.Color('#d8d4cb'), metalness: 0.15, roughness: 0.6});
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.geometry.computeBoundingBox();
    const s = new THREE.Vector3(); m.geometry.boundingBox!.getSize(s);
    const dims = [s.x, s.y, s.z].sort((a, b) => a - b);
    const flat = dims[0] < 0.06 * dims[2];
    m.material = flat ? panel : mod;
  });
  const box = new THREE.Box3().setFromObject(root), c = new THREE.Vector3(), s = new THREE.Vector3();
  box.getCenter(c); box.getSize(s);
  root.position.sub(c);
  return {size: Math.max(s.x, s.y, s.z)};          // NASA's mesh is ~45 units across; the real truss is 109 m
};

// ---------- cameras ----------
type CamS = {pos: THREE.Vector3; tgt: THREE.Vector3; up: THREE.Vector3; fov: number; near: number; far: number; sx?: number; sy?: number};   // sx, sy: lens shift (design px) of the aim point from the frame centre
/** a point `arc` km along the surface from the tower toward bearing `az` (0 = south (+z), +pi/2 = east), `alt` km up */
const surf = (arc: number, az: number, alt: number) => {
  const a = arc / R;
  const dir = new THREE.Vector3(Math.sin(a) * Math.sin(az), Math.cos(a), Math.sin(a) * Math.cos(az));
  return CTR.clone().add(dir.multiplyScalar(R + alt));
};
const towerCam = (t: number): CamS => {
  const u = clamp01((t - EV.tower) / (EV.why - EV.tower));
  const arc = lerp(1150, 980, smooth(u));
  const alt = lerp(215, 285, smoother(u));
  const az = 0.16 + 0.05 * Math.sin(t * 0.21);
  const pos = surf(arc, az, alt);
  const tgt = new THREE.Vector3(0, lerp(200, 300, smoother((t - EV.go) / (EV.top - EV.go + 1.5))), 0);
  return {pos, tgt, up: pos.clone().sub(CTR).normalize(), fov: 46, near: 5, far: 3e5};
};
/** the why view: face-on to the orbit, rolling with the station so it stays at 12 o'clock (design 500, 700) just above
 *  Earth's curve; its motion is always "right" and gravity always "down" */
const WHY_PPU = 0.09;                                  // px per km
const whyCam = (iss: THREE.Vector3, th: number): CamS => {
  const up = iss.clone().sub(CTR).normalize(), right = orbitVel(th);
  const n = right.clone().cross(up).normalize();
  const D = (DH / 2) / (WHY_PPU * Math.tan(20 * Math.PI / 180));
  return {pos: iss.clone().add(n.multiplyScalar(D)), tgt: iss.clone(), up, fov: 40, near: 50, far: 2e5, sx: -40, sy: -260};
};
const blendCam = (a: CamS, b: CamS, k: number, tDelay = 0, tLead = 0, ease = false, turnLate = 0): CamS => {
  // tDelay: the aim starts moving late (pull-outs); tLead: the aim gets there early (push-ins, so the camera never cuts through Earth)
  const kt = tLead > 0 ? smoother(k / tLead) : smoother((k - tDelay) / (1 - tDelay));
  const tgt = a.tgt.clone().lerp(b.tgt, kt);
  const da = a.pos.clone().sub(a.tgt), db = b.pos.clone().sub(b.tgt);
  const la = da.length(), lb = db.length();
  const qa = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), da.clone().normalize());
  const qb = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), db.clone().normalize());
  const q = qa.clone().slerp(qb, smoother((k - turnLate) / (1 - turnLate)));
  const kd = ease ? 1 - (1 - k) * (1 - k) : k;
  const dist = Math.exp(lerp(Math.log(la), Math.log(lb), kd));   // log dolly
  const pos = tgt.clone().add(new THREE.Vector3(0, 0, 1).applyQuaternion(q).multiplyScalar(dist));
  return {pos, tgt, up: a.up.clone().lerp(b.up, smoother(k)).normalize(), fov: lerp(a.fov, b.fov, k), near: Math.max(1e-4, dist * 0.002), far: Math.max(a.far, b.far),
    sx: lerp(a.sx ?? 0, b.sx ?? 0, kt), sy: lerp(a.sy ?? 0, b.sy ?? 0, kt)};
};
const issCam = (t: number, iss: THREE.Vector3, th: number): CamS => {
  // the station from behind, a little above and to the side, looking ahead along its path: Earth's limb and blue air behind it
  const up = iss.clone().sub(CTR).normalize(), fwd = orbitVel(th), n = fwd.clone().cross(up).normalize();
  const dir = fwd.clone().multiplyScalar(-0.82).add(up.clone().multiplyScalar(0.22)).add(n.multiplyScalar(0.5)).normalize();
  return {pos: iss.clone().add(dir.multiplyScalar(0.24)), tgt: iss.clone(), up, fov: 40, near: 1e-4, far: 2e5, sx: 0, sy: -120};
};
const camAt = (t: number, issPos: THREE.Vector3, th: number): CamS => {
  if (t < EV.why) return towerCam(t);
  if (t < EV.back) return blendCam(towerCam(EV.why), whyCam(issPos, th), clamp01((t - EV.why) / 2.0), 0.3);
  // both ends aim at the station (lens shift frames it), so the camera only ever closes in from outside the orbit
  return blendCam(whyCam(issPos, th), issCam(t, issPos, th), clamp01((t - EV.back) / (EV.photo - EV.back - 0.25)), 0, 0, true, 0.45);
};
const makeCam = (s: CamS, W: number, H: number) => {
  const c = new THREE.PerspectiveCamera(s.fov, W / H, s.near, s.far);
  c.position.copy(s.pos); c.up.copy(s.up); c.lookAt(s.tgt); c.updateProjectionMatrix();
  c.projectionMatrix.elements[8] = -2 * (s.sx ?? 0) / DW; c.projectionMatrix.elements[9] = 2 * (s.sy ?? 0) / DH;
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
  const v = p.clone().project(c);
  return {x: (v.x + 1) / 2 * DW, y: (1 - v.y) / 2 * DH, front: v.z < 1 && v.z > -1};
};
/** is point p hidden behind the Earth from camera position o? */
const hidden = (p: THREE.Vector3, o: THREE.Vector3) => {
  const d = p.clone().sub(o), L = d.length(); d.normalize();
  const oc = o.clone().sub(CTR), b = oc.dot(d), c = oc.lengthSq() - R * R, disc = b * b - c;
  if (disc < 0) return false;
  const t0 = -b - Math.sqrt(disc);
  return t0 > 0 && t0 < L;
};

// ---------- ground scene (metres): camera follows the dropped apple ----------
const G_PPM = DH / (2 * 1.2 * Math.tan(15 * Math.PI / 180));     // px per metre at the apple (fov 30, 1.2 m away)
const appleY = (t: number) => {
  const a = D.apple, i = t * D.hz;
  if (i <= 0) { const s = t - a.t_release; return Math.max(0, a.h0 - 0.5 * 9.80665 * s * s); }
  const i0 = Math.floor(i);
  if (i0 >= a.y.length - 1) return 0;
  return lerp(a.y[i0], a.y[i0 + 1], i - i0);
};
/** camera height above its rest height: follows 95.6% of the fall, stops dead at the thud */
const groundCamDy = (t: number) => (t < EV.thud ? appleY(t) * 0.956 : 0);

export const IssFallingReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const day = useTex('gtr_earth.jpg');
  const clouds = useTex('sf_clouds.jpg', false);
  const patch = useTex('if_modis.jpg');
  const mask = useTex('if_modis_mask.png', false);
  const issG = useGltf('if_iss.glb');
  const appleG = useGltf('if_apple/apple.gltf');
  const earth = React.useMemo(earthMat, []);
  const sphere = React.useMemo(() => new THREE.SphereGeometry(1, 512, 256), []);
  const grass = React.useMemo(() => ({g: grassField(grassGeo(), 900), m: grassMat()}), []);
  const issInfo = React.useMemo(() => (issG ? shadeIss(issG) : null), [issG]);
  React.useMemo(() => {
    appleG?.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { const mm = m.material as THREE.MeshStandardMaterial; mm.envMapIntensity = 1.0; } });
  }, [appleG]);

  if (!day || !clouds || !patch || !mask || !issG || !appleG || !issInfo) return null;

  const ground = t < EV.tower;
  const orbit = !ground && t < EV.photo + 0.3;
  const th = thetaAt(t);
  const issPos = orbitAt(th);

  // ---------------- orbit scene state ----------------
  let cam: THREE.PerspectiveCamera;
  if (ground) {
    const dy = groundCamDy(t);
    cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 50);
    const push = 1 - 0.04 * smooth((t - EV.thud) / 2.5);
    cam.position.set(0.02, 0.19 + dy, 1.2 * push); cam.lookAt(0.02, 0.19 + dy, 0); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  } else {
    cam = makeCam(camAt(t, issPos, th), W, H);
  }
  earth.uniforms.uCam.value.copy(cam.position); earth.uniforms.uDay.value = day; earth.uniforms.uClouds.value = clouds;
  earth.uniforms.uPatch.value = patch; earth.uniforms.uMask.value = mask; earth.uniforms.uT.value = t;
  grass.m.uniforms.uT.value = t;

  // ISS orientation: long truss across the velocity, modules along it, arrays facing up-ish (sun-tracking stylised)
  const issUp = issPos.clone().sub(CTR).normalize(), issF = orbitVel(th);
  const issBasis = new THREE.Matrix4().makeBasis(issF.clone().cross(issUp).normalize().negate(), issUp, issF.clone().negate());
  const issScale = 0.109 / issInfo.size;                 // the truss's true 109 m, in km

  // ---------------- 2D overlay (orbit) ----------------
  const ov: React.ReactNode[] = [];
  if (orbit) {
    const camPos = cam.position;
    // the tower's car: glow + altitude tag
    const ch = carH(t);
    const car = proj(new THREE.Vector3(0, ch, 0), cam);
    const carO = win(t, EV.tower + 0.1, EV.why + 0.4, 0.3);
    if (carO > 0.01 && car.front) {
      ov.push(<div key="carglow" style={{position: 'absolute', left: (car.x - 60) * k, top: (car.y - 60) * k, width: 120 * k, height: 120 * k, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(200,245,255,0.95) 0%, rgba(127,227,255,0.55) 14%, rgba(127,227,255,0.12) 40%, rgba(127,227,255,0) 70%)', opacity: carO}} />);
      const tagO = carO * (1 - smooth((t - EV.payoff + 0.3) / 0.3));
      if (tagO > 0.01) ov.push(<div key="cartag" style={{position: 'absolute', left: (car.x + 44) * k, top: car.y * k, transform: 'translateY(-50%)', opacity: tagO,
        fontFamily: LAB, fontWeight: 600, fontSize: 46 * k, color: C.INK, letterSpacing: 1 * k, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap',
        textShadow: '0 2px 10px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.6)'}}>{Math.round(ch)} km</div>);
    }
    // orbit trail behind the ISS (and, in the orbit view, the full circle ahead, faint)
    const trailLen = lerp(0.05, 1.6, smoother((t - EV.why) / 2.0));
    const segs: string[] = [];
    const n = 90;
    let path = '', vis0 = false;
    for (let i = 0; i <= n; i++) {
      const a = th - trailLen * (1 - i / n);
      const q = orbitAt(a), s = proj(q, cam), vis = s.front && !hidden(q, camPos);
      if (vis) path += `${vis0 ? 'L' : 'M'}${(s.x * k).toFixed(1)},${(s.y * k).toFixed(1)} `;
      vis0 = vis;
    }
    segs.push(path);
    const ringO = win(t, EV.why + 0.8, EV.back + 0.5, 0.5);
    let ring = '';
    if (ringO > 0.01) {
      let v0 = false;
      for (let i = 0; i <= 240; i++) {
        const q = orbitAt(th + (i / 240) * Math.PI * 2), s = proj(q, cam), vis = s.front && !hidden(q, camPos);
        if (vis) ring += `${v0 ? 'L' : 'M'}${(s.x * k).toFixed(1)},${(s.y * k).toFixed(1)} `;
        v0 = vis;
      }
    }
    // the why: a straight line along the velocity (no gravity) and the drop back to the circle (gravity)
    const whyO = win(t, EV.why + 1.0, EV.back + 0.3, 0.35);
    const issS = proj(issPos, cam);
    let tan: React.ReactNode = null;
    if (whyO > 0.01) {
      const L = RI * 0.6 * smoother((t - EV.why - 1.0) / 0.9);
      const end = issPos.clone().add(issF.clone().multiplyScalar(L));
      const e = proj(end, cam);
      const dropK = smoother((t - EV.why - 1.9) / 0.8);
      const onCircle = CTR.clone().add(end.clone().sub(CTR).normalize().multiplyScalar(RI));
      const d = proj(end.clone().lerp(onCircle, dropK), cam);
      tan = (
        <g opacity={whyO}>
          <line x1={issS.x * k} y1={issS.y * k} x2={e.x * k} y2={e.y * k} stroke="#ffffff" strokeWidth={4 * k} strokeDasharray={`${14 * k} ${12 * k}`} opacity={0.85} />
          {dropK > 0.02 && <line x1={e.x * k} y1={e.y * k} x2={d.x * k} y2={d.y * k} stroke={C.GOLD} strokeWidth={6 * k} strokeLinecap="round" />}
          {dropK > 0.6 && (() => { const ang = Math.atan2(d.y - e.y, d.x - e.x), hl = 22 * k;
            const p1 = [d.x * k - hl * Math.cos(ang - 0.45), d.y * k - hl * Math.sin(ang - 0.45)], p2 = [d.x * k - hl * Math.cos(ang + 0.45), d.y * k - hl * Math.sin(ang + 0.45)];
            return <path d={`M${p1[0]},${p1[1]} L${d.x * k},${d.y * k} L${p2[0]},${p2[1]}`} stroke={C.GOLD} strokeWidth={6 * k} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={smooth((dropK - 0.6) / 0.2)} />; })()}
        </g>
      );
    }
    const issVis = issS.front && !hidden(issPos, camPos);
    const dotO = (1 - smooth((t - EV.back - 0.6) / 0.5)) * (issVis ? 1 : 0) * smooth((t - 11.6) / 0.3);
    const pass = Math.exp(-Math.abs(t - EV.payoff) * 2.2);
    ov.push(
      <svg key="orb" width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs><filter id="ifglow"><feGaussianBlur stdDeviation={5 * k} /></filter>
          <radialGradient id="ifflare"><stop offset="0" stopColor="#ffffff" stopOpacity="1" /><stop offset="0.25" stopColor="#FFE2A8" stopOpacity="0.85" /><stop offset="1" stopColor="#FFB13B" stopOpacity="0" /></radialGradient></defs>
        {ring && <path d={ring} stroke={C.ICE} strokeWidth={3 * k} fill="none" opacity={0.45 * ringO} strokeDasharray={`${3 * k} ${9 * k}`} />}
        {segs.map((s, i) => <g key={i}>
          <path d={s} stroke={C.ICE} strokeWidth={10 * k} fill="none" opacity={0.35 * smooth((t - 11.8) / 0.4)} filter="url(#ifglow)" />
          <path d={s} stroke={C.ICE} strokeWidth={3.5 * k} fill="none" opacity={0.95 * smooth((t - 11.8) / 0.4)} strokeLinecap="round" />
        </g>)}
        {tan}
        {t > EV.payoff - 0.05 && t < EV.payoff + 1.2 && (() => {
          const top = proj(new THREE.Vector3(0, HI, 0), cam), q = t - EV.payoff, e = 1 - Math.pow(1 - clamp01(q / 0.9), 3);
          return <g>
            <circle cx={top.x * k} cy={top.y * k} r={(30 + 330 * e) * k} fill="none" stroke={C.GOLD} strokeWidth={(10 * (1 - e) + 1.5) * k} opacity={0.9 * (1 - e)} />
            <circle cx={top.x * k} cy={top.y * k} r={(20 + 170 * e) * k} fill="none" stroke="#ffffff" strokeWidth={4 * k} opacity={0.7 * (1 - e)} />
            <circle cx={top.x * k} cy={top.y * k} r={150 * k} fill="url(#ifflare)" opacity={Math.exp(-Math.max(0, q) * 3.5) * smooth((q + 0.05) / 0.05)} />
          </g>; })()}
        {dotO > 0.01 && <g opacity={dotO}>
          <circle cx={issS.x * k} cy={issS.y * k} r={(26 + 30 * pass) * k} fill="rgba(255,255,255,0.18)" filter="url(#ifglow)" />
          <circle cx={issS.x * k} cy={issS.y * k} r={(7 + 3 * pass) * k} fill="#ffffff" />
        </g>}
      </svg>);
    const labO = dotO * win(t, 11.9, EV.payoff + 0.45, 0.25);
    if (labO > 0.01) ov.push(<div key="isslab" style={{position: 'absolute', left: issS.x * k, top: (issS.y - 46) * k, transform: 'translate(-50%,-100%)', opacity: labO,
      fontFamily: "'Segoe UI Black', 'Segoe UI', sans-serif", fontWeight: 900, fontSize: 54 * k, color: C.INK, letterSpacing: 3 * k,
      textShadow: '0 2px 10px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.6)'}}>ISS</div>);
  }

  // ---------------- photo layers ----------------
  const photo = (o: number, scale: number, ax: number, ay: number, extra?: React.CSSProperties) => (
    <img src={staticFile('if_photo.jpg')} style={{position: 'absolute', left: (ax - PH.ax * scale) * k, top: (ay - PH.ay * scale) * k,
      width: PH.w * scale * k, height: PH.h * scale * k, opacity: o, maxWidth: 'none', ...extra}} />
  );
  // whip at the cut: the split world drops away (camera tilts up to space); the orbit view comes down into place
  const whipOut = smoother((t - (EV.tower - 0.16)) / 0.16), whipIn = 1 - smoother((t - EV.tower) / 0.24);
  const splitY = whipOut * 340;
  const sTop = 0.426 * (1 + 0.035 * smooth(t / EV.tower));
  const dyCam = groundCamDy(t);
  const plateScale = DW / 2000, plateH = 3000 * plateScale;
  const plateTop = (DH - plateH) + dyCam * G_PPM * 0.12 + (1 - smooth((t - EV.thud) / 2.4)) * 0 - 18 * smooth((t - EV.thud) / 2.5);
  const fallBlur = t < EV.thud ? Math.min(14, Math.abs(9.80665 * (t - D.apple.t_release)) * 2.4) : 0;
  const shake = t > EV.thud && t < EV.thud + 0.35 ? 7 * Math.exp(-(t - EV.thud) * 14) * Math.sin((t - EV.thud) * 70) : 0;
  const endO = t >= EV.photo - 0.02 ? 1 : 0;
  const flash = Math.exp(-Math.pow((t - (EV.photo - 0.02)) / 0.09, 2));
  const sEnd = 0.70 * (1 + 0.05 * smooth((t - EV.photo + 0.3) / (D.dur - EV.photo + 0.3)));

  // apple shadow on the grass: tighter and darker as it nears the ground
  const ay = appleY(t);
  const shO = ground ? smooth(1 - ay / 0.5) * 0.75 : 0;

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {/* the split world (0-3 s) */}
      {t < EV.tower + 0.05 && (
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${(splitY + shake) * k}px)`, opacity: 1 - whipOut, filter: whipOut > 0.02 ? `url(#ifwhip) brightness(${1 + 0.6 * whipOut})` : undefined}}>
          <div style={{position: 'absolute', left: 0, top: SPLIT * k, width: W, height: (DH - SPLIT) * k, overflow: 'hidden'}}>
            <svg width={0} height={0} style={{position: 'absolute'}}><filter id="vblur"><feGaussianBlur stdDeviation={`0 ${(fallBlur * k).toFixed(2)}`} /></filter></svg>
            <img src={staticFile('if_lawn.jpg')} style={{position: 'absolute', left: 0, top: (plateTop - SPLIT) * k, width: W, height: plateH * k, maxWidth: 'none',
              filter: fallBlur > 0.3 ? 'url(#vblur)' : undefined}} />
            <div style={{position: 'absolute', left: (500 - 170) * k, top: (1408 - SPLIT - 20) * k, width: 340 * k, height: 60 * k, borderRadius: '50%',
              background: 'radial-gradient(ellipse, rgba(10,18,4,0.85) 0%, rgba(10,18,4,0.4) 45%, rgba(10,18,4,0) 72%)', opacity: shO}} />
          </div>
          <div style={{position: 'absolute', left: 0, top: 0, width: W, height: SPLIT * k, overflow: 'hidden', background: '#05060a'}}>
            {photo(1, sTop, 500, 860, {WebkitMaskImage: `linear-gradient(to bottom, rgba(0,0,0,0) ${(252 * k).toFixed(0)}px, #000 ${(360 * k).toFixed(0)}px)`,
              maskImage: `linear-gradient(to bottom, rgba(0,0,0,0) ${(252 * k).toFixed(0)}px, #000 ${(360 * k).toFixed(0)}px)`})}
          </div>
        </div>
      )}

      {(ground || orbit) && (
        <div style={{position: 'absolute', inset: 0, transform: ground ? `translateY(${(splitY + shake) * k}px)` : `translateY(${(-whipIn * 280) * k}px)`, opacity: ground ? 1 - whipOut : 1 - 0.75 * whipIn,
          filter: !ground && whipIn > 0.02 ? `url(#ifwhip2) brightness(${1 + 0.5 * whipIn})` : undefined,
          clipPath: ground ? `inset(${(SPLIT * k).toFixed(1)}px 0 0 0)` : undefined}}>
          <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: ground ? 1.0 : 0.95}}>
            <Rig c={cam} />
            {ground && (
              <group>
                <hemisphereLight args={['#fff1c9', '#3d5a14', 1.6]} />
                <directionalLight position={[0.4, 1.4, -2.0]} intensity={4.2} color="#ffd89a" />
                <directionalLight position={[-1.2, 0.8, 1.5]} intensity={2.2} color="#fff0dc" />
                <directionalLight position={[0.0, -0.4, 1.2]} intensity={0.35} color="#9bc25a" />
                <group position={[0.02, appleY(t), 0]} rotation={[0.15 + (t < EV.thud ? (t - D.apple.t_release) * 1.6 : 0.88 + 0.06 * Math.exp(-(t - EV.thud) * 5) * Math.sin((t - EV.thud) * 22)),
                  0.6 + t * 0.15, (t < EV.thud ? -(t - D.apple.t_release) * 0.7 : -0.38)]}>
                  <group position={[0, -0.0425, 0]}><primitive object={appleG} /></group>
                </group>
                <mesh geometry={grass.g} material={grass.m} />
              </group>
            )}
            {orbit && (
              <group>
                <color attach="background" args={['#000000']} />
                <mesh geometry={sphere} material={earth} position={CTR} scale={R + 100} renderOrder={1} />
                {/* the tower: a slender white mast, true height, with a cross-bar every 100 km */}
                <mesh position={[0, HI / 2, 0]} renderOrder={3}><cylinderGeometry args={[0.55, 1.4, HI, 12]} /><meshStandardMaterial color="#e8ecf2" emissive="#59636e" metalness={0.3} roughness={0.5} /></mesh>
                {[100, 200, 300].map((h) => <mesh key={h} position={[0, h, 0]} renderOrder={3}><boxGeometry args={[9, 0.8, 0.8]} /><meshStandardMaterial color="#e8ecf2" emissive="#59636e" /></mesh>)}
                <mesh position={[0, HI, 0]} renderOrder={3}><boxGeometry args={[14, 1.0, 1.0]} /><meshStandardMaterial color="#ffffff" emissive="#7a8590" /></mesh>
                <mesh position={[0, carH(t), 0]} renderOrder={4}><boxGeometry args={[3.2, 4.4, 3.2]} /><meshStandardMaterial color="#bff3ff" emissive="#7FE3FF" emissiveIntensity={2.2} /></mesh>
                <ambientLight intensity={0.25} />
                <directionalLight position={SUN.clone().multiplyScalar(1000).toArray()} intensity={3.2} color="#fff6ea" />
                <group position={issPos} matrixAutoUpdate={true} quaternion={new THREE.Quaternion().setFromRotationMatrix(issBasis)} scale={issScale}>
                  <primitive object={issG} />
                </group>
              </group>
            )}
          </ThreeCanvas>
        </div>
      )}
      {orbit && <div style={{position: 'absolute', inset: 0, transform: `translateY(${(-whipIn * 280) * k}px)`, opacity: 1 - whipIn}}>{ov}</div>}
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <filter id="ifwhip"><feGaussianBlur stdDeviation={`0 ${(60 * whipOut * k).toFixed(1)}`} /></filter>
        <filter id="ifwhip2"><feGaussianBlur stdDeviation={`0 ${(60 * whipIn * k).toFixed(1)}`} /></filter>
      </svg>

      {/* the seam between the two worlds */}
      {t < EV.tower && <div style={{position: 'absolute', left: 0, top: (SPLIT - 2 + splitY) * k, width: W, height: 4 * k, background: 'rgba(255,255,255,0.85)',
        boxShadow: `0 0 ${18 * k}px rgba(255,255,255,0.5)`}} />}

      {/* the end: the real photo, full frame */}
      {endO > 0.001 && photo(endO, sEnd, 500, 1000)}
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 52%, #ffffff 0%, #eaf6ff 45%, #bfe3ff 100%)', opacity: 0.95 * flash}} />}
      {t > EV.tower + 0.2 && t < EV.back + 0.4 && <div style={{position: 'absolute', left: 52 * k, top: 1452 * k, opacity: 0.8 * win(t, EV.tower + 0.3, EV.back, 0.3),
        fontFamily: LAB, fontWeight: 600, fontSize: 38 * k, color: '#D5DEE8', letterSpacing: 1 * k, textShadow: '0 2px 8px rgba(0,0,0,0.9)',
        background: 'rgba(0,6,16,0.55)', padding: `${4 * k}px ${16 * k}px`, borderRadius: 10 * k}}>imagined tower · time sped up</div>}
    </AbsoluteFill>
  );
};
