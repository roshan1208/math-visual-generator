/** why_three "clap": the same clap in three directions and on a flat sheet.
 * A (from "In three directions"): a clap at the centre leaves as a thin shell (the 3D wave: f(t - r)/r, nothing
 *   behind the front). It sweeps past YOU once; the scope (top right) shows one spike, then flat.
 * B (from "flat sheet"): the same pulse on a 2D sheet, its height computed exactly from the 2D wave equation,
 *   u(r,t) = (1/2π) ∫ f(t - s) / sqrt(s² - r²) ds over s > r: the ring passes YOU, and the sheet inside never settles.
 *   The scope shows the spike, then the long tail ("keeps arriving, fainter and fainter").
 * Heights exaggerated (labelled). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Tags, cue, fresnelMat, orbitCam, ramp, useT, win} from '../lib';
import {MONOF, Note, backdrop, backdropBlend, pal, smooth} from './why_three_common';

const V = 1.5;        // wave speed, units per second (screen time)
const SIG = 0.085;    // pulse width, s
const D = 3.0;        // YOU, distance from the clap
const f = (s: number) => Math.exp(-(s / SIG) * (s / SIG));
/** 2D wave at distance r (units) and time tau (s) after the clap, for the pulse f. */
const u2 = (r: number, tau: number) => {
  const rt = Math.max(r / V, 0.02), top = tau + 3.5 * SIG;
  if (top <= rt) return 0;
  const em = Math.acosh(top / rt), M = 44, h = em / M;
  let sum = 0;
  for (let i = 0; i <= M; i++) { const w = i === 0 || i === M ? 0.5 : 1; sum += w * f(tau - rt * Math.cosh(i * h)); }
  return sum * h / (2 * Math.PI);
};
const u3 = (r: number, tau: number) => f(tau - r / V) / (4 * Math.PI * Math.max(r / V, 0.05));

const Scope: React.FC<{x: number; y: number; w: number; h: number; pts: [number, number][]; P: ReturnType<typeof pal>; o: number; title: string; u: number}> =
  ({x, y, w, h, pts, P, o, title, u}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: o}}>
    <svg width={w} height={h}>
      <rect x={0} y={0} width={w} height={h} rx={14 * u} fill="#06150F" opacity={0.82} />
      <line x1={16 * u} y1={h * 0.72} x2={w - 16 * u} y2={h * 0.72} stroke={P.DIM} strokeWidth={1.5 * u} opacity={0.5} />
      <polyline fill="none" stroke={P.ICE} strokeWidth={3.2 * u} strokeLinejoin="round"
        points={pts.map(([a, b]) => `${16 * u + a * (w - 32 * u)},${h * 0.72 - b * h * 0.55}`).join(' ')} />
    </svg>
    <div style={{position: 'absolute', left: 18 * u, top: 12 * u, fontFamily: MONOF, fontSize: 17 * u, letterSpacing: 2.5 * u, color: P.DIM}}>{title}</div>
  </div>
);

export const WhyThreeClap: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'clap');
  const tA = 0.35;                          // the 3D clap
  const tB = c('sheet', 1) - 0.6;           // switch to the sheet
  const tB0 = c('ripple') - 0.6;            // the sheet clap
  const tauA = t - tA, tauB = t - tB0;
  const m = smooth((t - tB + 0.2) / 1.2);  // 0 = 3D view, 1 = sheet view

  // ---------- A: the shell ----------
  const rim = React.useMemo(() => fresnelMat(P.ICE, 2.2, 1.4), [P.ICE]);
  const rs = Math.max(0.001, V * tauA);
  const shellO = (tauA > 0 ? Math.min(1, 1.6 / Math.max(rs, 0.6)) : 0) * (1 - m);
  (rim.uniforms.uA as {value: number}).value = shellO;
  const passA = Math.exp(-Math.abs(tauA - D / V) / 0.18);

  // ---------- B: the sheet ----------
  const N = 190, S = 13;
  const sheet = React.useMemo(() => {
    const g = new THREE.PlaneGeometry(S, S, N, N); g.rotateX(-Math.PI / 2);
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count * 3), 3));
    return g;
  }, []);
  const AMP = 3.2;
  if (m > 0.001) {
    const pos = sheet.getAttribute('position') as THREE.BufferAttribute, col = sheet.getAttribute('color') as THREE.BufferAttribute;
    const base = new THREE.Color(P.BG).lerp(new THREE.Color('#1D5A43'), 0.55), hi = new THREE.Color(P.ICE), cc = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i), r = Math.hypot(x, z);
      const v = tauB > 0 ? u2(r, tauB) : 0;
      const edge = smooth((S / 2 - Math.max(Math.abs(x), Math.abs(z))) / 1.2);
      pos.setY(i, AMP * v * edge);
      cc.copy(base).lerp(hi, Math.min(1, 9 * v) * edge);
      col.setXYZ(i, cc.r, cc.g, cc.b);
    }
    pos.needsUpdate = true; col.needsUpdate = true; sheet.computeVertexNormals();
  }

  // ---------- scope ----------
  const span = 3.4, n = 220;
  const sig: [number, number][] = [];
  const now = m < 0.5 ? tauA : tauB, fn = m < 0.5 ? (s: number) => u3(D, s) * 12 : (s: number) => u2(D, s) * 9.5;
  const s0 = D / V - 0.5;
  for (let i = 0; i <= n; i++) { const s = s0 + span * i / n; if (s > now) break; sig.push([i / n, Math.min(1.1, fn(s))]); }
  const scopeO = win(t, tA + 0.6, p.dur + 5, 0.4) * (m < 0.5 ? 1 - smooth((t - tB + 0.6) / 0.4) : smooth((t - tB0) / 0.4));

  // ---------- camera ----------
  const camA = orbitCam(new THREE.Vector3(1.2, 0, 0), 9.5, (-70 + 8 * ramp(t, 0, tB)) * DEG, 16 * DEG, 40);
  const camB = orbitCam(new THREE.Vector3(1.0, -0.2, 0), 10.5, (-62 + 10 * ramp(t, tB, p.dur)) * DEG, 34 * DEG, 40);
  const cam = {pos: camA.pos.clone().lerp(camB.pos, m), look: camA.look.clone().lerp(camB.look, m), fov: 40};

  const you = new THREE.Vector3(D, m > 0.5 ? AMP * (tauB > 0 ? u2(D, tauB) : 0) : 0, 0);
  const youGlow = m < 0.5 ? passA : Math.min(1, 9 * (tauB > 0 ? u2(D, tauB) : 0));
  const clapA = Math.exp(-Math.max(0, tauA) / 0.15) * (tauA > 0 ? 1 : 0) * (1 - m);
  const clapB = Math.exp(-Math.max(0, tauB) / 0.15) * (tauB > 0 ? 1 : 0);
  return (
    <AbsoluteFill style={{background: backdrop(P, p.width), backgroundBlendMode: backdropBlend}}>
      <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <Rig cam={cam} />
        <ambientLight intensity={0.35} />
        <directionalLight position={[-3, 6, 4]} intensity={1.6} />
        {shellO > 0.003 && <mesh scale={rs}><sphereGeometry args={[1, 96, 64]} /><primitive object={rim} attach="material" /></mesh>}
        {m > 0.001 && <mesh geometry={sheet}><meshStandardMaterial vertexColors roughness={0.55} metalness={0.05} transparent opacity={m} side={THREE.DoubleSide} /></mesh>}
        <Glow pos={new THREE.Vector3()} scale={0.3 + 2.4 * (clapA + clapB)} color={P.AMBER} opacity={0.5 + 0.5 * (clapA + clapB)} />
        <mesh position={you}><sphereGeometry args={[0.09, 24, 16]} /><meshBasicMaterial color={P.AMBER} /></mesh>
        <Glow pos={you} scale={0.5 + 1.6 * youGlow} color={P.AMBER} opacity={0.4 + 0.6 * youGlow} />
      </ThreeCanvas>
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={[
        {at: you.clone().add(new THREE.Vector3(0, 0.25, 0)), text: 'YOU', color: P.AMBER, o: win(t, 0.4, p.dur + 5, 0.4)},
        {at: new THREE.Vector3(0, 0.35, 0), text: 'CLAP', color: P.INK, o: win(t, 0.2, tA + 1.4, 0.3) + win(t, tB0 - 0.2, tB0 + 1.4, 0.3)},
        {at: new THREE.Vector3(Math.min(rs, 6) * 0.7, Math.min(rs, 6) * 0.72, 0), text: 'THIN SHELL', sub: 'SILENT BEHIND IT', color: P.ICE,
         o: (1 - m) * win(t, tA + 1.0, tB - 0.2, 0.4)},
        {at: new THREE.Vector3(0.8, 0.5, 0), text: 'NEVER SETTLES', color: P.ICE, o: win(t, tB0 + D / V + 1.2, p.dur + 5, 0.5)},
      ]} />
      <Scope x={p.width - 470 * u} y={150 * u} w={420 * u} h={190 * u} pts={sig} P={P} o={scopeO} u={u}
        title={m < 0.5 ? 'AT YOU: 3 DIRECTIONS' : 'AT YOU: FLAT SHEET'} />
      <Note P={P} u={u} o={win(t, 0.4, p.dur + 5, 0.5)} lines={m < 0.5 ? ['SIMULATED: THE 3D WAVE'] : ['SIMULATED: THE 2D WAVE', 'HEIGHT EXAGGERATED']} />
    </AbsoluteFill>
  );
};
