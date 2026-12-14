/** why_three shared kit: the brass dimension dial (HUD), the Sun, the Earth with its trail, honest corner notes, and
 * exact orbit formulas.
 *
 * Gravity in n directions: the pull spreads over the (n-1)-sphere, so F = k / r^(n-1). Units: AU, years, GM = 4π².
 * The dial switch keeps the pull equal at the switch point (k4 = GM·r_switch). For F = k/r³ with angular momentum L,
 * the radial equation is r'' = (L² - k)/r³, solved exactly:
 *   from rest in r (aphelion/perihelion/circular) at r0:   r(τ)² = r0² + c τ² / r0²,   c = L² - k
 *   θ(τ) = (L/√|c|) · atan(√c τ/r0²)  (c > 0, flies off)   or   (L/√|c|) · atanh(√|c| τ/r0²)  (c < 0, falls in)
 * These are the same curves verify.py integrates numerically (7.43 laps, 15.2 months for the July switch). */
import React from 'react';
import * as THREE from 'three';
import {Img, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Glow, fresnelMat} from '../lib';

export const GM = 4 * Math.PI * Math.PI;
export const E_EARTH = 0.0167;
export const AU = 3.0;                       // scene units per AU
export const R_SUN_AU = 696000 / 149.598e6;  // the real Sun's radius, for where the fall ends
export const SERIF = "'Book Antiqua', 'Palatino Linotype', Palatino, serif";
export const MONOF = "'Lucida Sans', 'Consolas', sans-serif";

export type Pal = {BG: string; INK: string; DIM: string; AMBER: string; ICE: string; ROSE: string; LIME: string; GRID: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#0B0E14', INK: p.INK ?? '#ECE8E1', DIM: p.DIM ?? '#7C869A', AMBER: p.AMBER ?? '#FFB13B',
  ICE: p.ICE ?? '#7FD8FF', ROSE: p.ROSE ?? '#FF5D73', LIME: p.LIME ?? '#B5E86A', GRID: p.GRID ?? '#1A2230',
});

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const a = clamp01(x); return a * a * (3 - 2 * a); };

// ---------------- orbits ----------------
/** Earth on its real (3D-gravity) ellipse: position at time τ (years) after aphelion. */
export const kepler = (tau: number, a = 1, e = E_EARTH): [number, number] => {
  const M = Math.PI + 2 * Math.PI * tau;           // mean anomaly; aphelion at M = π
  let E = M;
  for (let i = 0; i < 8; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  const x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E);
  return [x, y];
};

/** 4D-gravity orbit starting at radius r0, angle th0, moving prograde with no radial speed, where L²/k = q.
 *  q < 1 falls in (ends at rEnd), q > 1 flies off. Returns position at τ, or null after the fall ends. */
export const orbit4 = (tau: number, r0: number, q: number, k: number, th0 = 0): {x: number; y: number; r: number; done: boolean} => {
  const L = Math.sqrt(q * k), c = L * L - k;
  if (Math.abs(c) < 1e-12) return {x: r0 * Math.cos(th0 + L / (r0 * r0) * tau), y: r0 * Math.sin(th0 + L / (r0 * r0) * tau), r: r0, done: false};
  const s = Math.sqrt(Math.abs(c));
  let r2 = r0 * r0 + c * tau * tau / (r0 * r0), th: number, done = false;
  if (c > 0) th = (L / s) * Math.atan(s * tau / (r0 * r0));
  else {
    const T = r0 * r0 / s;                          // time to reach r = 0
    const tt = Math.min(tau, T * (1 - 1e-9));
    r2 = r0 * r0 + c * tt * tt / (r0 * r0);
    th = (L / s) * Math.atanh(s * tt / (r0 * r0));
    if (Math.sqrt(r2) <= R_SUN_AU) done = true;
  }
  const r = Math.sqrt(Math.max(r2, 0));
  return {x: r * Math.cos(th0 + th), y: r * Math.sin(th0 + th), r, done};
};

/** Time for the July (aphelion) 4D fall to reach the real Sun's surface, and to reach r = 0. */
export const julyFall = () => {
  const ra = 1 + E_EARTH, k = GM * ra, q = 1 - E_EARTH, c = (q - 1) * k, s = Math.sqrt(-c);
  const T0 = ra * ra / s;
  const rS = R_SUN_AU;
  const tSun = Math.sqrt((ra * ra - rS * rS) * ra * ra / -c);
  return {ra, k, q, T0, tSun};
};

/** 3D-gravity orbit from a circular start nudged by speed factor f (velocity Verlet, precomputed, sampled by τ). */
export const nudged3 = (r0: number, f: number, years: number, dt = 1e-4) => {
  const n = Math.ceil(years / dt);
  const xs = new Float32Array(n + 1), ys = new Float32Array(n + 1);
  let x = r0, y = 0, vx = 0, vy = Math.sqrt(GM / r0) * f;
  const acc = (x: number, y: number) => { const r = Math.hypot(x, y); return [-GM * x / r ** 3, -GM * y / r ** 3]; };
  let [ax, ay] = acc(x, y);
  for (let i = 0; i <= n; i++) {
    xs[i] = x; ys[i] = y;
    vx += 0.5 * dt * ax; vy += 0.5 * dt * ay; x += dt * vx; y += dt * vy;
    [ax, ay] = acc(x, y); vx += 0.5 * dt * ax; vy += 0.5 * dt * ay;
  }
  return (tau: number): [number, number] => { const i = Math.min(n, Math.max(0, Math.round(tau / dt))); return [xs[i], ys[i]]; };
};

/** World point in the orbital plane (x, y in AU) -> scene (orbit plane = XZ, y up). */
export const W = (x: number, y: number, s = AU, cx = 0) => new THREE.Vector3(cx + x * s, 0, -y * s);

// ---------------- the energy well ----------------
/** Gravity's potential energy in the orbit plane, as a height (the surface the planet rides on). law blends 3 -> 4:
 *  3D: φ = -1/r;  4D with the same pull at r = 1 AU: φ = -1/(2r²). Height = WELL_D·(φ(r) - φ(1)), so the orbit at
 *  1 AU sits at y = 0; below WELL_FLOOR it eases into a soft floor (only the last instants of a fall get there). */
export const WELL_D = 0.55, WELL_FLOOR = -3.2;
export const wellH = (rAU: number, law = 3) => {
  const r = Math.max(rAU, 0.03);
  const h3 = 1 - 1 / r, h4 = 0.5 - 1 / (2 * r * r);
  const raw = WELL_D * (h3 + (h4 - h3) * clamp01(law - 3));
  return raw > -1.6 ? raw : -1.6 + (WELL_FLOOR + 1.6) * Math.tanh((raw + 1.6) / (WELL_FLOOR + 1.6));
};
/** Orbit-plane point (AU) -> scene, riding on the well (lift = extra height, e.g. the planet's radius). */
export const WH = (x: number, y: number, law = 3, lift = 0, s = AU, cx = 0) =>
  new THREE.Vector3(cx + x * s, wellH(Math.hypot(x, y), law) + lift, -y * s);

/** The well: a polar grid of glowing lines on a faint gradient skin, fading out at its rim. Rebuilt when law changes. */
export const Well: React.FC<{law: number; color: string; o?: number; cx?: number; rMax?: number; rMin?: number}> = ({law, color, o = 1, cx = 0, rMax = 2.1, rMin = 0.07}) => {
  const NR = 90, NT = 180;
  const mesh = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array((NR + 1) * (NT + 1) * 3), uv = new Float32Array((NR + 1) * (NT + 1) * 2), idx: number[] = [];
    for (let i = 0; i <= NR; i++) for (let j = 0; j <= NT; j++) uv.set([i / NR, j / NT], (i * (NT + 1) + j) * 2);
    for (let i = 0; i < NR; i++) for (let j = 0; j < NT; j++) {
      const a = i * (NT + 1) + j, b = a + NT + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
    const m = new THREE.ShaderMaterial({
      uniforms: {uC: {value: new THREE.Color(color)}, uO: {value: 1}, uRings: {value: 16}, uSpokes: {value: 28}},
      vertexShader: `varying vec2 vUv; varying float vY; void main(){ vUv = uv; vY = position.y; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
      fragmentShader: `uniform vec3 uC; uniform float uO; uniform float uRings; uniform float uSpokes; varying vec2 vUv; varying float vY;
        float grid(float x, float n, float w){ float f = abs(fract(x*n - 0.5) - 0.5) / (fwidth(x*n) + 1e-4); return 1.0 - clamp(f / w, 0.0, 1.0); }
        void main(){
          float rim = smoothstep(0.98, 0.42, vUv.x);
          float lines = max(grid(vUv.x, uRings, 1.1), grid(vUv.y, uSpokes, 1.1));
          float deep = clamp(-vY / 3.0, 0.0, 1.0);
          vec3 col = uC * (0.035 + 0.2 * deep) + uC * lines * (0.22 + 0.5 * deep) + vec3(1.0, 0.85, 0.6) * lines * deep * 0.3;
          gl_FragColor = vec4(col * rim * uO, 1.0);
        }`,
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    });
    const mm = new THREE.Mesh(g, m); mm.frustumCulled = false; return mm;
  }, [color]);
  const P = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i <= NR; i++) {
    const r = rMin + (rMax - rMin) * Math.pow(i / NR, 1.35), h = wellH(r, law);
    for (let j = 0; j <= NT; j++) {
      const th = (j / NT) * Math.PI * 2;
      P.setXYZ(i * (NT + 1) + j, cx + r * Math.cos(th) * AU, h, -r * Math.sin(th) * AU);
    }
  }
  P.needsUpdate = true;
  (mesh.material as THREE.ShaderMaterial).uniforms.uO.value = o;
  return <primitive object={mesh} />;
};

// ---------------- the Sun ----------------
const NOISE = `
  float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float vnoise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
    return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y), f.z); }
  float fbm(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++){ s += a*vnoise(p); p *= 2.03; a *= 0.5; } return s; }`;

const sunMat = () => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uHot: {value: 0}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); vP = normalize(position); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform float uT; uniform float uHot; varying vec3 vN; varying vec3 vV; varying vec3 vP; ${NOISE}
    void main(){
      float mu = clamp(dot(normalize(vN), normalize(vV)), 0.0, 1.0);
      float g = fbm(vP*6.0 + vec3(0.0, uT*0.05, uT*0.03)); float c = fbm(vP*22.0 - vec3(uT*0.08));
      float gran = 0.55*g + 0.45*c;
      vec3 deep = vec3(1.0, 0.42, 0.08), mid = vec3(1.0, 0.72, 0.30), hot = vec3(1.0, 0.97, 0.86);
      vec3 col = mix(deep, mid, smoothstep(0.25, 0.65, gran)); col = mix(col, hot, smoothstep(0.55, 0.85, gran)*0.7 + pow(mu, 3.0)*0.5);
      col *= 0.55 + 0.6*pow(mu, 0.45);                       // limb darkening
      col = mix(col, vec3(1.0), uHot);
      gl_FragColor = vec4(col*1.25, 1.0);
    }`,
});

let _rays: THREE.Texture | null = null;
const raysTex = () => {
  if (_rays) return _rays;
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!;
  g.translate(256, 256);
  let s = 9;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let i = 0; i < 90; i++) {
    const a = rnd() * Math.PI * 2, L = 90 + rnd() * 160, w = 1 + rnd() * 3.5;
    const gr = g.createLinearGradient(0, 0, Math.cos(a) * L, Math.sin(a) * L);
    gr.addColorStop(0, `rgba(255,255,255,${0.10 + rnd() * 0.18})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.strokeStyle = gr; g.lineWidth = w; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * L, Math.sin(a) * L); g.stroke();
  }
  _rays = new THREE.CanvasTexture(c); return _rays;
};

/** The Sun: a churning, limb-darkened photosphere, a soft corona and slow rays, plus the light every planet sees. */
export const Sun: React.FC<{pos?: THREE.Vector3; r?: number; amber: string; o?: number; flare?: number; t?: number; light?: number}> = ({pos = new THREE.Vector3(), r = 0.16, amber, o = 1, flare = 0, t = 0, light = 1}) => {
  const mat = React.useMemo(sunMat, []);
  mat.uniforms.uT.value = t; mat.uniforms.uHot.value = Math.min(1, flare * 0.8);
  return (
    <group position={pos}>
      <mesh material={mat}><sphereGeometry args={[r, 64, 48]} /></mesh>
      <Glow pos={new THREE.Vector3()} scale={r * 3.2} color={'#FFE2A8'} opacity={0.75 * o} />
      <Glow pos={new THREE.Vector3()} scale={r * 7 * (1 + 0.8 * flare)} color={amber} opacity={0.75 * o} />
      <Glow pos={new THREE.Vector3()} scale={r * 20 * (1 + 1.5 * flare)} color={amber} opacity={(0.22 + 0.5 * flare) * o} />
      <Glow pos={new THREE.Vector3()} scale={r * 46} color={'#FF7A2E'} opacity={0.07 * o} />
      <sprite scale={[r * 15, r * 15, 1]} material-rotation={t * 0.02}>
        <spriteMaterial map={raysTex()} color={'#FFD08A'} transparent opacity={0.55 * o} depthWrite={false} blending={THREE.AdditiveBlending} rotation={t * 0.02} />
      </sprite>
      <pointLight intensity={light * 9} distance={0} decay={0.6} color={'#FFE9C4'} />
    </group>
  );
};

// ---------------- the Earth ----------------
let _earth: {day: THREE.Texture; clouds: THREE.Texture} | null = null;
/** A procedural Earth (seeded fractal continents, ice caps, cloud bands): no image files, same every render. */
const earthTex = () => {
  if (_earth) return _earth;
  const W2 = 1024, H2 = 512;
  const vn = (() => {
    const perm = new Uint8Array(512); let s = 1234;
    const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    const p = Array.from({length: 256}, (_, i) => i); for (let i = 255; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
    for (let i = 0; i < 512; i++) perm[i] = p[i & 255];
    const h = (x: number, y: number, z: number) => perm[(perm[(perm[x & 255] + y) & 255] + z) & 255] / 255;
    const f = (t: number) => t * t * (3 - 2 * t);
    return (x: number, y: number, z: number) => {
      const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), xf = f(x - xi), yf = f(y - yi), zf = f(z - zi);
      const l = (a: number, b: number, t: number) => a + (b - a) * t;
      return l(l(l(h(xi, yi, zi), h(xi + 1, yi, zi), xf), l(h(xi, yi + 1, zi), h(xi + 1, yi + 1, zi), xf), yf),
               l(l(h(xi, yi, zi + 1), h(xi + 1, yi, zi + 1), xf), l(h(xi, yi + 1, zi + 1), h(xi + 1, yi + 1, zi + 1), xf), yf), zf);
    };
  })();
  const fbm = (x: number, y: number, z: number, o = 6) => { let a = 0.5, s = 0, f = 1; for (let i = 0; i < o; i++) { s += a * vn(x * f, y * f, z * f); f *= 2.02; a *= 0.5; } return s; };
  const mk = () => { const c = document.createElement('canvas'); c.width = W2; c.height = H2; return c; };
  const cd = mk(), cc = mk(); const gd = cd.getContext('2d')!, gc = cc.getContext('2d')!;
  const D = gd.createImageData(W2, H2), C = gc.createImageData(W2, H2);
  for (let j = 0; j < H2; j++) {
    const lat = (0.5 - j / H2) * Math.PI;
    for (let i = 0; i < W2; i++) {
      const lon = (i / W2) * Math.PI * 2;
      const x = Math.cos(lat) * Math.cos(lon), y = Math.sin(lat), z = Math.cos(lat) * Math.sin(lon);
      const e = fbm(x * 1.6 + 7, y * 1.6 + 3, z * 1.6 + 11);
      const land = e > 0.53, al = Math.abs(lat) / (Math.PI / 2);
      let r: number, g: number, b: number;
      if (land) {
        const dry = fbm(x * 4 + 2, y * 4, z * 4 + 5, 4), k = Math.min(1, (e - 0.53) * 6);
        r = 52 + 110 * dry * k; g = 92 + 60 * dry - 20 * k; b = 44 + 30 * dry * k;
      } else { const d = Math.min(1, (0.53 - e) * 5); r = 12 - 6 * d; g = 52 - 22 * d; b = 108 - 30 * d; }
      if (al > 0.86 - 0.05 * fbm(x * 5, y * 5, z * 5, 3)) { r = 232; g = 240; b = 248; }
      const o = (j * W2 + i) * 4; D.data.set([r, g, b, 255], o);
      const cl = fbm(x * 3 + 20, y * 6 + 1, z * 3 + 9, 6), band = 0.6 + 0.4 * Math.cos(lat * 6);
      const a = Math.max(0, Math.min(1, (cl * band - 0.42) * 3.2));
      C.data.set([255, 255, 255, Math.round(a * 235)], o);
    }
  }
  gd.putImageData(D, 0, 0); gc.putImageData(C, 0, 0);
  const day = new THREE.CanvasTexture(cd), clouds = new THREE.CanvasTexture(cc);
  day.colorSpace = THREE.SRGBColorSpace; day.anisotropy = 4;
  _earth = {day, clouds}; return _earth;
};

/** The Earth, lit by the Sun's point light (a real day and night side), with clouds and a thin blue atmosphere rim. */
export const Earth: React.FC<{pos: THREE.Vector3; r?: number; o?: number; spin?: number; rim?: string}> = ({pos, r = 0.1, o = 1, spin = 0, rim = '#7FD8FF'}) => {
  const tx = earthTex();
  const atm = React.useMemo(() => fresnelMat(rim, 4.0, 0.85), [rim]);
  atm.uniforms.uA.value = o;
  return (
    <group position={pos}>
      <group rotation={[0.41, spin, 0]}>
        <mesh><sphereGeometry args={[r, 64, 48]} /><meshStandardMaterial map={tx.day} roughness={0.75} metalness={0} transparent={o < 1} opacity={o} emissive={'#0A1A30'} emissiveIntensity={0.35} /></mesh>
        <mesh rotation={[0, spin * 0.3, 0]}><sphereGeometry args={[r * 1.015, 64, 48]} /><meshStandardMaterial map={tx.clouds} transparent opacity={0.9 * o} depthWrite={false} roughness={1} /></mesh>
      </group>
      <mesh material={atm}><sphereGeometry args={[r * 1.04, 48, 32]} /></mesh>
      <Glow pos={new THREE.Vector3()} scale={r * 3.6} color={rim} opacity={0.14 * o} />
    </group>
  );
};

/** The Sun's light as the planets see it: from the centre of the orbit plane (where the Sun really is), even when the
 *  drawn Sun sits at the bottom of the energy-well plot. Use with <Sun light={0}> on a well. */
export const PlaneLight: React.FC<{cx?: number; i?: number}> = ({cx = 0, i = 1}) =>
  <pointLight position={[cx, 0.25, 0]} intensity={9 * i} distance={0} decay={0.6} color={'#FFE9C4'} />;

/** Any other lit body (a test planet): glossy, Sun-lit, with a coloured rim so it reads at small sizes. */
export const Planet: React.FC<{pos: THREE.Vector3; r?: number; color: string; o?: number}> = ({pos, r = 0.07, color, o = 1}) => {
  const atm = React.useMemo(() => fresnelMat(color, 2.2, 1.4), [color]);
  atm.uniforms.uA.value = o;
  return (
    <group position={pos}>
      <mesh><sphereGeometry args={[r, 48, 32]} /><meshStandardMaterial color={color} roughness={0.35} metalness={0.1} emissive={color} emissiveIntensity={0.08} transparent opacity={o} /></mesh>
      <mesh material={atm}><sphereGeometry args={[r * 1.08, 32, 24]} /></mesh>
      <Glow pos={new THREE.Vector3()} scale={r * 5} color={color} opacity={0.3 * o} />
    </group>
  );
};

// ---------------- space ----------------
/** Stars with real depth: a near shell (parallax as the camera moves) of varied sizes and tints, round and soft. */
export const useDeepStars = (n = 2400, rMin = 30, rMax = 160, seed = 3) => React.useMemo(() => {
  let s = seed * 9973 + 1; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), size = new Float32Array(n);
  const tints = [[1, 0.9, 0.8], [0.82, 0.9, 1], [1, 1, 1], [1, 0.75, 0.6]];
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, ph = r() * Math.PI * 2, q = Math.sqrt(1 - u * u), d = rMin + (rMax - rMin) * Math.pow(r(), 0.7);
    pos.set([q * Math.cos(ph) * d, u * d, q * Math.sin(ph) * d], i * 3);
    const tt = tints[Math.floor(r() * 4)], b = 0.35 + 0.65 * Math.pow(r(), 2);
    col.set([tt[0] * b, tt[1] * b, tt[2] * b], i * 3);
    size[i] = 1.2 + 3.8 * Math.pow(r(), 5);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('size', new THREE.BufferAttribute(size, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: {uO: {value: 1}, uS: {value: 1}},
    vertexShader: `attribute float size; attribute vec3 color; varying vec3 vC; uniform float uS;
      void main(){ vC = color; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = size*uS; gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vC; uniform float uO; void main(){ vec2 d = gl_PointCoord - 0.5; float a = exp(-dot(d,d)*18.0);
      gl_FragColor = vec4(vC*a*uO, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
}, [n, rMin, rMax, seed]);
export const DeepStars: React.FC<{pts: THREE.Points; o?: number; u?: number}> = ({pts, o = 1, u = 1}) => {
  const m = pts.material as THREE.ShaderMaterial; m.uniforms.uO.value = o; m.uniforms.uS.value = u;
  return <primitive object={pts} />;
};

/** Studio reflections for glossy objects (rope, glass), from three's built-in RoomEnvironment: no files. */
export const Env: React.FC<{intensity?: number}> = ({intensity = 0.6}) => {
  const {gl, scene} = useThree();
  React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = intensity;
  }, [gl, scene, intensity]);
  return null;
};

/** The video's backdrop image (the same starfield the Manim scenes sit on), so cuts are seamless. */
export const Backdrop: React.FC<{o?: number}> = ({o = 1}) =>
  <Img src={staticFile('wt_bg.png')} style={{position: 'absolute', width: '100%', height: '100%', opacity: o}} />;

/** A trail: a THREE.Line whose points are rewritten every frame (pure function of the frame). */
export const useTrail = (color: string, opacity = 0.9) => React.useMemo(() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * 4096), 3));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(3 * 4096), 3));
  const m = new THREE.LineBasicMaterial({vertexColors: true, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending});
  const l = new THREE.Line(g, m); l.frustumCulled = false;
  return {line: l, base: new THREE.Color(color)};
}, [color, opacity]);

export const setTrail = (tr: {line: THREE.Line; base: THREE.Color}, pts: THREE.Vector3[], fade = true) => {
  const g = tr.line.geometry as THREE.BufferGeometry;
  const P = g.getAttribute('position') as THREE.BufferAttribute, C = g.getAttribute('color') as THREE.BufferAttribute;
  const n = Math.min(pts.length, 4096);
  for (let i = 0; i < n; i++) {
    const a = fade ? Math.pow((i + 1) / n, 1.6) : 1;
    P.setXYZ(i, pts[i].x, pts[i].y, pts[i].z);
    C.setXYZ(i, tr.base.r * a, tr.base.g * a, tr.base.b * a);
  }
  P.needsUpdate = true; C.needsUpdate = true;
  g.setDrawRange(0, n);
};

/** The brass dimension dial, as a crisp SVG HUD. value = pointer position (in dial numbers, fractional while turning);
 *  struck[d] in 0..1 = how far digit d is crossed out; lit = glow on the pointed digit. */
export const Dial: React.FC<{x: number; y: number; size: number; value: number; P: Pal; o?: number; struck?: Record<number, number>;
  lit?: number; label?: string}> = ({x, y, size, value, P, o = 1, struck = {}, lit = 0, label = 'SPACE'}) => {
  const R = size / 2, ang = (d: number) => (-135 + d * 30) * Math.PI / 180;   // 0..9 over 270°
  const pt = (d: number, rr: number) => [R + rr * Math.sin(ang(d)), R - rr * Math.cos(ang(d))];
  const [px, py] = pt(value, R * 0.5);
  const near = Math.round(value);
  return (
    <div style={{position: 'absolute', left: x - R, top: y - R, width: size, height: size, opacity: o, pointerEvents: 'none'}}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} style={{overflow: 'visible'}}>
        <defs>
          <radialGradient id="brass" cx="38%" cy="32%" r="75%">
            <stop offset="0%" stopColor="#FFF0C2" /><stop offset="35%" stopColor={P.AMBER} /><stop offset="100%" stopColor="#7A4E12" />
          </radialGradient>
          <radialGradient id="face" cx="50%" cy="45%" r="60%">
            <stop offset="0%" stopColor="#1E2A44" /><stop offset="100%" stopColor="#070A12" />
          </radialGradient>
          <filter id="soft"><feGaussianBlur stdDeviation={size * 0.012} /></filter>
        </defs>
        <circle cx={R + size * 0.015} cy={R + size * 0.03} r={R * 0.98} fill="#000" opacity={0.45} filter="url(#soft)" />
        <circle cx={R} cy={R} r={R * 0.98} fill="url(#brass)" />
        <circle cx={R} cy={R} r={R * 0.86} fill="url(#face)" />
        {Array.from({length: 10}, (_, d) => {
          const [tx, ty] = pt(d, R * 0.67), [a1, b1] = pt(d, R * 0.84), [a2, b2] = pt(d, R * 0.78);
          const s = struck[d] ?? 0, on = d === near ? lit : 0;
          const col = on > 0.01 ? P.AMBER : P.INK;
          return (
            <g key={d}>
              <line x1={a1} y1={b1} x2={a2} y2={b2} stroke={P.AMBER} strokeWidth={size * 0.012} opacity={0.8} />
              {on > 0.01 && <circle cx={tx} cy={ty} r={size * 0.09} fill={P.AMBER} opacity={0.22 * on} filter="url(#soft)" />}
              <text x={tx} y={ty} textAnchor="middle" dominantBaseline="central" fontFamily={SERIF} fontSize={size * (0.105 + 0.03 * on)}
                fill={col} opacity={1 - 0.6 * s}>{d}</text>
              {s > 0.01 && <line x1={tx - size * 0.06} y1={ty + size * 0.05} x2={tx - size * 0.06 + size * 0.12 * s} y2={ty + size * 0.05 - size * 0.1 * s}
                stroke={P.ROSE} strokeWidth={size * 0.018} strokeLinecap="round" />}
            </g>
          );
        })}
        <line x1={R} y1={R} x2={px} y2={py} stroke={P.AMBER} strokeWidth={size * 0.035} strokeLinecap="round" />
        <circle cx={R} cy={R} r={size * 0.07} fill="url(#brass)" />
        <text x={R} y={R + R * 0.33} textAnchor="middle" fontFamily={MONOF} fontSize={size * 0.052} letterSpacing={size * 0.01} fill={P.DIM}>{label}</text>
      </svg>
    </div>
  );
};

/** A small honest note in the top-right corner ("SIMULATED", "SPED UP"). */
export const Note: React.FC<{lines: string[]; o: number; P: Pal; u: number; right?: number; top?: number}> = ({lines, o, P, u, right = 44, top = 36}) => (
  <div style={{position: 'absolute', right: right * u, top: top * u, opacity: o, textAlign: 'right', fontFamily: MONOF, color: P.DIM,
               fontSize: 19 * u, letterSpacing: 2.5 * u, lineHeight: 1.5}}>
    {lines.map((l, i) => <div key={i}>{l}</div>)}
  </div>
);

/** Kept for old callers: the starfield backdrop is now an image (see Backdrop); this is its flat fallback colour. */
export const backdrop = (_P: Pal, _width = 1920) => 'radial-gradient(ellipse at 50% 45%, rgb(20,26,42) 0%, rgb(4,5,10) 100%)';
export const backdropBlend = 'normal';

/** The starfield as the 3D scene's own background (scene.background), not a DOM image under a transparent canvas:
 *  additive materials write alpha = 1, which punches black holes through a DOM backdrop. Mount the canvas only once
 *  the texture exists: {bg && <ThreeCanvas>...<SceneBg tex={bg} />...}. */
export const useBg = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('wt_bg'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('wt_bg.png'), (t) => { t.colorSpace = THREE.SRGBColorSpace; setTex(t); }, undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
export const SceneBg: React.FC<{tex: THREE.Texture}> = ({tex}) => { const {scene} = useThree(); scene.background = tex; return null; };
