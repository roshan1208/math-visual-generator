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
import {Glow} from '../lib';

export const GM = 4 * Math.PI * Math.PI;
export const E_EARTH = 0.0167;
export const AU = 3.0;                       // scene units per AU
export const R_SUN_AU = 696000 / 149.598e6;  // the real Sun's radius, for where the fall ends
export const SERIF = "'Book Antiqua', 'Palatino Linotype', Palatino, serif";
export const MONOF = "'Lucida Sans', 'Consolas', sans-serif";

export type Pal = {BG: string; INK: string; DIM: string; AMBER: string; ICE: string; ROSE: string; LIME: string; GRID: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#0A2219', INK: p.INK ?? '#F4EBDD', DIM: p.DIM ?? '#86A898', AMBER: p.AMBER ?? '#E9C46A',
  ICE: p.ICE ?? '#8FD3C1', ROSE: p.ROSE ?? '#D9534F', LIME: p.LIME ?? '#A7D676', GRID: p.GRID ?? '#123528',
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

// ---------------- pieces ----------------
export const Sun: React.FC<{pos?: THREE.Vector3; r?: number; amber: string; o?: number; flare?: number}> = ({pos = new THREE.Vector3(), r = 0.16, amber, o = 1, flare = 0}) => (
  <group position={pos}>
    <mesh><sphereGeometry args={[r, 48, 32]} /><meshBasicMaterial color={'#FFF4D6'} transparent opacity={o} /></mesh>
    <Glow pos={new THREE.Vector3()} scale={r * 7 * (1 + 0.8 * flare)} color={amber} opacity={0.85 * o} />
    <Glow pos={new THREE.Vector3()} scale={r * 18 * (1 + 1.5 * flare)} color={amber} opacity={(0.28 + 0.5 * flare) * o} />
    <Glow pos={new THREE.Vector3()} scale={r * 3} color={'#ffffff'} opacity={0.9 * o} />
  </group>
);

export const Planet: React.FC<{pos: THREE.Vector3; r?: number; color: string; o?: number}> = ({pos, r = 0.07, color, o = 1}) => (
  <group position={pos}>
    <mesh><sphereGeometry args={[r, 32, 24]} /><meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.25} roughness={0.6} transparent opacity={o} /></mesh>
    <Glow pos={new THREE.Vector3()} scale={r * 7} color={color} opacity={0.45 * o} />
  </group>
);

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
            <stop offset="0%" stopColor="#FFF0C2" /><stop offset="35%" stopColor={P.AMBER} /><stop offset="100%" stopColor="#6E5320" />
          </radialGradient>
          <radialGradient id="face" cx="50%" cy="45%" r="60%">
            <stop offset="0%" stopColor="#143B2C" /><stop offset="100%" stopColor="#06150F" />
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

/** Felt-green space: the video's backdrop behind every 3D shot, so the cuts to Manim are seamless. */
export const backdrop = (P: Pal, width = 1920) => {
  const step = width / 14.2, g = 'rgba(8,19,15,1)';  // the Manim grid texture: +8,19,15 every ~1 scene unit
  const lines = `repeating-linear-gradient(0deg, rgba(8,19,15,0.0) 0px, rgba(8,19,15,0.0) ${step - 1}px, ${g} ${step - 1}px, ${g} ${step}px)`;
  const lines2 = lines.replace('0deg', '90deg');
  return `${lines}, ${lines2}, radial-gradient(ellipse at 43% 46%, rgb(24,78,57) 0%, rgb(12,42,31) 45%, rgb(4,20,14) 100%)`;
};
export const backdropBlend = 'screen, screen, normal';
