/** why_three "clap": the same clap in three directions and on a flat sheet.
 * A (from "In three directions"): a clap at the centre leaves as a thin shell (the 3D wave: f(t - r)/r, nothing
 *   behind the front). It sweeps through a cloud of dust motes (each lights up only while the front is on it) and
 *   past YOU once; the scope (top right) shows one spike, then flat.
 * B (from "flat sheet"): the same pulse on a 2D sheet, its height computed exactly from the 2D wave equation,
 *   u(r,t) = (1/2π) ∫ f(t - s) / sqrt(s² - r²) ds over s > r: the ring passes YOU, and the sheet inside never settles.
 *   The sheet is a dark liquid: the ripple reads through its reflections; the front is tinted ice, the wake that
 *   never settles rose. The scope shows the spike, then the long tail ("keeps arriving, fainter and fainter").
 * Heights exaggerated (labelled). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Tags, cue, orbitCam, ramp, useT, win} from '../lib';
import {DeepStars, MONOF, SceneBg, useBg, Note, pal, smooth, useDeepStars} from './why_three_common';

const V = 1.5;        // wave speed, units per second (screen time)
const SIG = 0.085;    // pulse width, s
const D = 3.0;        // YOU, distance from the clap
const f = (s: number) => Math.exp(-(s / SIG) * (s / SIG));
/** 2D wave at distance r (units) and time tau (s) after the clap, for the pulse f. */
const u2 = (r: number, tau: number) => {
  const rt = Math.max(r / V, 0.25), top = tau + 3.5 * SIG;
  if (top <= rt) return 0;
  const em = Math.acosh(top / rt), M = 44, h = em / M;
  let sum = 0;
  for (let i = 0; i <= M; i++) { const w = i === 0 || i === M ? 0.5 : 1; sum += w * f(tau - rt * Math.cosh(i * h)); }
  return sum * h / (2 * Math.PI);
};
const u3 = (r: number, tau: number) => f(tau - r / V) / (4 * Math.PI * Math.max(r / V, 0.05));
const height = (v: number) => 0.9 * Math.tanh(5 * v);   // display height (compressed so the tail stays visible)

/** Additive light that leaves the canvas alpha alone: the 3D canvas is composited over the backdrop image, and plain
 *  AdditiveBlending also accumulates alpha, so dim stars/motes and the shell's dark interior would punch black holes. */
const addOnly = <T extends THREE.Material>(m: T) => {
  m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation;
  m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
  m.transparent = true; m.depthWrite = false; m.needsUpdate = true; return m;
};

let _sky: THREE.Texture | null = null;
/** What the liquid reflects: dark space, one warm soft key high up, a cool glow low on the far side, a few stars. */
const skyTex = () => {
  if (_sky) return _sky;
  const W = 1024, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!;
  g.fillStyle = '#04060C'; g.fillRect(0, 0, W, H);
  const blob = (x: number, y: number, rx: number, ry: number, col: string) => {
    g.save(); g.translate(x, y); g.scale(rx, ry); const gr = g.createRadialGradient(0, 0, 0, 0, 0, 1);
    gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 1, 0, Math.PI * 2); g.fill(); g.restore();
  };
  blob(W * 0.30, H * 0.16, 70, 26, 'rgba(255,214,160,0.75)');    // warm key, small and high
  blob(W * 0.30, H * 0.16, 20, 8, 'rgba(255,255,240,1)');
  blob(W * 0.78, H * 0.49, 300, 16, 'rgba(110,200,255,0.6)');    // cool glow on the horizon: grazing glints only
  blob(W * 0.55, H * 0.42, 200, 40, 'rgba(120,70,160,0.18)');    // faint nebula
  let sd = 77; const r = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(255,255,255,${0.2 + 0.8 * r() ** 3})`; g.fillRect(r() * W, r() * H * 0.55, 1.3, 1.3); }
  _sky = new THREE.CanvasTexture(c); _sky.mapping = THREE.EquirectangularReflectionMapping; _sky.colorSpace = THREE.SRGBColorSpace;
  return _sky;
};

// ---------------- the shell: a glass bubble ----------------
const shellMat = (color: string) => addOnly(new THREE.ShaderMaterial({
  uniforms: {uC: {value: new THREE.Color(color)}, uA: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); vP = normalize(position); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform float uA; varying vec3 vN; varying vec3 vV; varying vec3 vP;
    float grid(float x, float n){ float f = abs(fract(x*n - 0.5) - 0.5) / (fwidth(x*n) + 1e-4); return 1.0 - clamp(f / 1.2, 0.0, 1.0); }
    void main(){
      float mu = abs(dot(normalize(vN), normalize(vV)));
      float fr = pow(1.0 - mu, 2.2);
      float lat = asin(clamp(vP.y, -1.0, 1.0)) / 3.14159, lon = atan(vP.z, vP.x) / 6.28318;
      float lines = max(grid(lat, 9.0), grid(lon, 18.0)) * (0.25 + 0.75 * fr);
      vec3 col = uC * (0.05 + 1.5 * fr) + vec3(1.0) * pow(fr, 5.0) * 0.9 + uC * lines * 0.22;
      gl_FragColor = vec4(col * uA, 1.0);
    }`,
  side: THREE.DoubleSide,
}));

/** Dust motes in a ball around the clap: dim, lit only while the shell front passes through them. */
const useMotes = (color: string) => React.useMemo(() => {
  let s = 4242; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const n = 1400, pos = new Float32Array(n * 3), size = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, ph = r() * Math.PI * 2, q = Math.sqrt(1 - u * u), d = 0.8 + 6.8 * Math.cbrt(r());
    pos.set([q * Math.cos(ph) * d, u * d * 0.8, q * Math.sin(ph) * d], i * 3);
    size[i] = 0.6 + 1.6 * Math.pow(r(), 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('size', new THREE.BufferAttribute(size, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: {uR: {value: 0}, uA: {value: 0}, uO: {value: 1}, uS: {value: 1}, uC: {value: new THREE.Color(color)}},
    vertexShader: `attribute float size; uniform float uR; uniform float uA; uniform float uS; varying float vL;
      void main(){ float r = length(position); vL = uA * exp(-pow((r - uR) / 0.22, 2.0));
        vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = size * uS * (1.0 + 2.2 * vL) * 60.0 / -mv.z;
        gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uC; uniform float uO; varying float vL; void main(){ vec2 d = gl_PointCoord - 0.5;
      float a = exp(-dot(d,d)*16.0); vec3 c = mix(vec3(0.55,0.6,0.7)*0.16, uC*1.6 + 0.3, clamp(vL,0.0,1.0));
      gl_FragColor = vec4(c * a * uO, 1.0); }`,
  });
  addOnly(m);
  const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
}, [color]);

// ---------------- the sheet: a dark liquid disc (polar mesh, analytic normals) ----------------
const NR = 300, NT = 256, RMAX = 8.6, R_FADE0 = 4.6;
const useSheet = () => React.useMemo(() => {
  const g = new THREE.BufferGeometry(), n = (NR + 1) * (NT + 1);
  const idx: number[] = [];
  for (let i = 0; i < NR; i++) for (let j = 0; j < NT; j++) { const a = i * (NT + 1) + j, b = a + NT + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 4), 4));
  g.setIndex(idx);
  const m = new THREE.MeshPhysicalMaterial({vertexColors: true, roughness: 0.05, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.03,
    envMap: skyTex(), envMapIntensity: 1.0, transparent: true, depthWrite: false, side: THREE.DoubleSide});
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false;
  return mesh;
}, []);
const ringR = (i: number) => RMAX * Math.pow(i / NR, 1.15);

export const WhyThreeClap: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'clap');
  const tA = c('clap', 1) - 0.1;            // the 3D clap, on the spoken word
  const tB = c('sheet', 1) - 0.6;           // switch to the sheet
  const tB0 = c('ripple') - 0.6;            // the sheet clap
  const tauA = t - tA, tauB = t - tB0;
  const m = smooth((t - tB + 0.2) / 1.2);  // 0 = 3D view, 1 = sheet view
  const bg = useBg();
  const stars = useDeepStars(1800, 40, 160, 11);
  React.useMemo(() => addOnly(stars.material as THREE.Material), [stars]);

  // ---------- A: the shell ----------
  const outer = React.useMemo(() => shellMat(P.ICE), [P.ICE]);
  const inner = React.useMemo(() => shellMat(P.ICE), [P.ICE]);
  const rs = Math.max(0.001, V * tauA);
  const shellO = (tauA > 0 ? Math.min(1, 1.9 / Math.max(rs, 0.7)) : 0) * (1 - smooth((rs - 7.5) / 2)) * (1 - m);
  outer.uniforms.uA.value = shellO; inner.uniforms.uA.value = 0.4 * shellO;
  const passA = Math.exp(-Math.abs(tauA - D / V) / 0.18);
  const motes = useMotes(P.ICE);
  const mm = motes.material as THREE.ShaderMaterial;
  mm.uniforms.uR.value = rs; mm.uniforms.uA.value = tauA > 0 ? Math.min(1, 2.4 / Math.max(rs, 1)) : 0;
  mm.uniforms.uO.value = 1 - m; mm.uniforms.uS.value = u;

  // ---------- B: the sheet ----------
  const sheet = useSheet();
  const sheetMat = sheet.material as THREE.MeshPhysicalMaterial;
  sheetMat.opacity = m;
  if (m > 0.001) {
    // the wave depends on r only: one radial profile per frame, then the polar mesh
    const hs = new Float32Array(NR + 1), vs = new Float32Array(NR + 1);
    for (let i = 0; i <= NR; i++) { const v = tauB > 0 ? u2(ringR(i), tauB) : 0; vs[i] = v; hs[i] = height(v); }
    const pos = sheet.geometry.getAttribute('position') as THREE.BufferAttribute;
    const nor = sheet.geometry.getAttribute('normal') as THREE.BufferAttribute;
    const col = sheet.geometry.getAttribute('color') as THREE.BufferAttribute;
    const base = new THREE.Color('#10203F'), ice = new THREE.Color(P.ICE), rose = new THREE.Color(P.ROSE), cc = new THREE.Color();
    const front = V * tauB;
    for (let i = 0; i <= NR; i++) {
      const r = ringR(i), a = Math.max(0, i - 1), b = Math.min(NR, i + 1);
      const dh = (hs[b] - hs[a]) / Math.max(1e-4, ringR(b) - ringR(a));
      const alpha = 1 - smooth((r - R_FADE0) / (RMAX - R_FADE0));
      const v = vs[i], behind = smooth((front - r - 0.35) / 0.6);
      const ring = i % 15 === 0 && i > 0 ? 1 : 0;          // faint guide rings: the flat sheet reads in perspective
      cc.copy(base).lerp(ice, Math.min(0.85, Math.tanh(9 * v)) * (1 - behind) + 0.3 * ring);
      cc.lerp(rose, Math.min(0.65, v / 0.02 * 0.5) * behind);   // the wake: tinted by its true (decaying) amplitude
      const al = alpha * Math.min(1, 0.3 + 0.7 * Math.tanh(30 * v) + 0.3 * ring);
      for (let j = 0; j <= NT; j++) {
        const th = (j / NT) * Math.PI * 2, cx = Math.cos(th), cz = Math.sin(th), k = i * (NT + 1) + j;
        pos.setXYZ(k, r * cx, hs[i], r * cz);
        const nx = -dh * cx, nz = -dh * cz, l = Math.hypot(nx, 1, nz);
        nor.setXYZ(k, nx / l, 1 / l, nz / l);
        col.setXYZW(k, cc.r, cc.g, cc.b, al);
      }
    }
    pos.needsUpdate = true; nor.needsUpdate = true; col.needsUpdate = true;
  }

  // ---------- scope ----------
  const span = 3.4, n = 220;
  const sig: [number, number][] = [];
  const now = m < 0.5 ? tauA : tauB, fn = m < 0.5 ? (s: number) => u3(D, s) * 12 : (s: number) => u2(D, s) * 9.5;
  const s0 = D / V - 0.5;
  for (let i = 0; i <= n; i++) { const s = s0 + span * i / n; if (s > now) break; sig.push([i / n, Math.min(1.1, fn(s))]); }
  const scopeO = win(t, tA + 0.6, p.dur + 5, 0.4) * (m < 0.5 ? 1 - smooth((t - tB + 0.6) / 0.4) : smooth((t - tB0) / 0.4));

  // ---------- camera: low and oblique on the bubble, then high over the liquid, both slowly orbiting ----------
  const camA = orbitCam(new THREE.Vector3(1.3, 0.2, 0), 11.5 - 1.2 * ramp(t, 0, tB), (-74 + 16 * ramp(t, 0, tB)) * DEG, (22 - 4 * ramp(t, 0, tB)) * DEG, 40);
  const camB = orbitCam(new THREE.Vector3(1.0, 0, 0), 15.5 - 1.8 * ramp(t, tB, p.dur), (-66 + 14 * ramp(t, tB, p.dur)) * DEG, 34 * DEG, 40);
  const cam = {pos: camA.pos.clone().lerp(camB.pos, m), look: camA.look.clone().lerp(camB.look, m), fov: 40};

  const you = new THREE.Vector3(D, m > 0.5 ? height(tauB > 0 ? u2(D, tauB) : 0) + 0.1 : 0, 0);
  const youGlow = m < 0.5 ? passA : Math.min(1, 9 * (tauB > 0 ? u2(D, tauB) : 0));
  const clapA = Math.exp(-Math.max(0, tauA) / 0.15) * (tauA > 0 ? 1 : 0) * (1 - m);
  const clapB = Math.exp(-Math.max(0, tauB) / 0.15) * (tauB > 0 ? 1 : 0);
  const clap = clapA + clapB;
  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} o={0.9} u={u} />
        <ambientLight intensity={0.12} />
        <directionalLight position={[3, 7, -9]} intensity={1.0} color={'#FFE6C8'} />
        <directionalLight position={[8, 3, -9]} intensity={1.1} color={P.ICE} />
        <pointLight position={[0, 0.6, 0]} intensity={40 * clap} distance={0} decay={1.5} color={P.AMBER} />
        <primitive object={motes} />
        {shellO > 0.003 && <mesh scale={rs} material={outer}><sphereGeometry args={[1, 128, 96]} /></mesh>}
        {shellO > 0.003 && rs > 0.2 && <mesh scale={Math.max(0.01, rs - V * SIG * 1.4)} material={inner}><sphereGeometry args={[1, 96, 64]} /></mesh>}
        <primitive object={sheet} />
        <Glow pos={new THREE.Vector3(0, 0.05, 0)} scale={0.35 + 3.2 * clap} color={P.AMBER} opacity={0.55 + 0.45 * Math.min(1, clap)} />
        <Glow pos={new THREE.Vector3(0, 0.05, 0)} scale={0.12 + 0.9 * clap} color={'#ffffff'} opacity={0.5 + 0.5 * Math.min(1, clap)} />
        <mesh position={you}><sphereGeometry args={[0.1, 32, 24]} />
          <meshStandardMaterial color={P.AMBER} emissive={P.AMBER} emissiveIntensity={0.6 + 2.5 * youGlow} roughness={0.25} metalness={0.2} /></mesh>
        <Glow pos={you} scale={0.55 + 2.0 * youGlow} color={P.AMBER} opacity={0.45 + 0.55 * youGlow} />
      </ThreeCanvas>}
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: you.clone().add(new THREE.Vector3(0, 0.28, 0)), text: 'YOU', color: P.AMBER, o: win(t, 0.4, p.dur + 5, 0.4)},
        {at: new THREE.Vector3(0, 0.4, 0), text: 'CLAP', color: P.INK, o: win(t, 0.2, tA + 1.4, 0.3) + win(t, tB0 - 0.2, tB0 + 1.4, 0.3)},
        {at: new THREE.Vector3(Math.min(rs, 6) * 0.62, Math.min(rs, 6) * 0.78, 0), text: 'THIN SHELL', sub: 'SILENT BEHIND IT', color: P.ICE,
         o: (1 - m) * win(t, tA + 1.0, tB - 0.2, 0.4)},
        {at: new THREE.Vector3(0.6, 0.45, 0.4), text: 'NEVER SETTLES', color: P.ROSE, o: win(t, tB0 + D / V + 1.2, p.dur + 5, 0.5)},
      ]} />
      <Scope x={p.width - 470 * u} y={150 * u} w={420 * u} h={190 * u} pts={sig} P={P} o={scopeO} u={u}
        color={m < 0.5 ? P.ICE : P.ROSE} title={m < 0.5 ? 'AT YOU: 3 DIRECTIONS' : 'AT YOU: FLAT SHEET'} />
      <Note P={P} u={u} o={win(t, 0.4, p.dur + 5, 0.5)} lines={m < 0.5 ? ['SIMULATED: THE 3D WAVE'] : ['SIMULATED: THE 2D WAVE', 'HEIGHT EXAGGERATED']} />
    </AbsoluteFill>
  );
};

const Scope: React.FC<{x: number; y: number; w: number; h: number; pts: [number, number][]; P: ReturnType<typeof pal>; o: number; title: string; u: number; color: string}> =
  ({x, y, w, h, pts, P, o, title, u, color}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: o, borderRadius: 14 * u,
               background: 'linear-gradient(180deg, rgba(16,22,38,0.86), rgba(6,8,14,0.9))', border: `${1.5 * u}px solid rgba(127,216,255,0.22)`,
               boxShadow: `0 ${10 * u}px ${40 * u}px rgba(0,0,0,0.55)`}}>
    <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0}}>
      <defs><filter id="scopeGlow"><feGaussianBlur stdDeviation={3 * u} /></filter></defs>
      <line x1={16 * u} y1={h * 0.72} x2={w - 16 * u} y2={h * 0.72} stroke={P.DIM} strokeWidth={1.5 * u} opacity={0.45} />
      {[0.25, 0.5, 0.75].map((k) => <line key={k} x1={16 * u + k * (w - 32 * u)} y1={h * 0.3} x2={16 * u + k * (w - 32 * u)} y2={h * 0.8}
        stroke={P.DIM} strokeWidth={1 * u} opacity={0.15} />)}
      {[6, 3.2].map((sw, i) => <polyline key={i} fill="none" stroke={color} strokeWidth={sw * u} strokeLinejoin="round" opacity={i ? 1 : 0.5}
        filter={i ? undefined : 'url(#scopeGlow)'}
        points={pts.map(([a, b]) => `${16 * u + a * (w - 32 * u)},${h * 0.72 - b * h * 0.55}`).join(' ')} />)}
    </svg>
    <div style={{position: 'absolute', left: 18 * u, top: 12 * u, fontFamily: MONOF, fontSize: 17 * u, letterSpacing: 2.5 * u, color: P.DIM}}>{title}</div>
  </div>
);
