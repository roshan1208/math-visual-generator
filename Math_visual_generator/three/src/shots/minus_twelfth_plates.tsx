/** minus_twelfth: two polished aluminium plates face to face (the Casimir set-up), on the road's black stone.
 * Plates are vertical, normal along x, inner faces at x = +-G. Standing waves (modes n = 1..12) fit between them;
 * many denser waves fill the space outside. Corner note NOT TO SCALE · GAP ~1 µm (the gap is drawn huge).
 *
 * plates section: "hums" the waves fade in and breathe; "every" a counter of the modes runs to infinity; "Peel" the
 * road's fog rolls over the outside waves (they fade with distance, like far tiles); "tiny" a red 1/120 tile; "pull" the
 * plates edge together a hair, red arrows inward; "Predicted" 1948 and "Measured" 1997 as two small dated tiles.
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, ShotProps, cue, project, rng, useT} from '../lib';
import {Env, puffTex} from './pizza_table';
import {MinusTwelfthNote} from './minus_twelfth_road';

const RED = '#FF3B30', INK = '#F5F5F5', BG = '#0A0A0A';
const FONT = "'Century Gothic', 'Futura', 'Segoe UI', sans-serif";
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const G0 = 1.1, PH = 3.2, PW = 4.4, PT = 0.14;      // half gap, plate height, width (z), thickness
const camAt = (look: THREE.Vector3, dist: number, az: number, el: number, fov: number): Cam => {
  const a = az * Math.PI / 180, e = el * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(dist).add(look), look, fov};
};

type Wave = {line: THREE.Line; n: number; inside: boolean; side: number; z: number; L: number; y: number};
const NPTS = 120;

export const MinusTwelfthPlates: React.FC<ShotProps> = (p) => {
  const t = useT(p), W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'plates');
  const tHum = c('hums'), tEvery = c('every'), tPeel = c('Peel'), tTiny = c('tiny'), tPull = c('pull'), tPred = c('Predicted'), tMeas = c('Measured');
  const squeeze = 0.12 * smoother((t - tPull + 0.1) / 1.2);
  const G = G0 - squeeze;
  const waves = React.useMemo<Wave[]>(() => {
    const R = rng(5), out: Wave[] = [];
    for (let n = 1; n <= 12; n++) out.push({n, inside: true, side: 0, z: lerp(-1.7, 1.7, (n - 1) / 11), L: 0, y: 0.5 + (n - 1) / 11 * (PH - 1.0),
      line: new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({length: NPTS}, () => new THREE.Vector3())),
        new THREE.LineBasicMaterial({color: INK, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}))});
    for (let s of [-1, 1]) for (let k = 0; k < 26; k++) out.push({n: 3 + Math.floor(R() * 30), inside: false, side: s, z: lerp(-2, 2, R()),
      L: 3 + R() * 6, y: 0.3 + R() * (PH + 0.6),
      line: new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({length: NPTS}, () => new THREE.Vector3())),
        new THREE.LineBasicMaterial({color: INK, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}))});
    return out;
  }, []);
  const hum = smooth((t - tHum + 0.4) / 1.2), fog = smoother((t - tPeel) / 2.2);
  for (const w of waves) {
    const pos = w.line.geometry.attributes.position as THREE.BufferAttribute;
    const amp = (w.inside ? 0.22 : 0.12) * Math.cos(t * (1.2 + w.n * 0.12) + w.z * 3);
    for (let i = 0; i < NPTS; i++) {
      const f = i / (NPTS - 1);
      const x = w.inside ? lerp(-G, G, f) : w.side * (G + PT + 0.05 + f * w.L);
      const yy = w.inside ? amp * Math.sin(w.n * Math.PI * f) : amp * Math.sin(w.n * 0.9 * f * w.L + w.z);
      pos.setXYZ(i, x, w.y + yy, w.z);
    }
    pos.needsUpdate = true;
    (w.line.material as THREE.LineBasicMaterial).opacity = hum * (w.inside ? 0.85 : 0.5 * (1 - 0.85 * fog * clamp01(w.L / 7)));
  }
  const mats = React.useMemo(() => ({
    alu: new THREE.MeshPhysicalMaterial({color: new THREE.Color(0.91, 0.92, 0.92), metalness: 1, roughness: 0.22, anisotropy: 0.5, clearcoat: 0.5, clearcoatRoughness: 0.08}),
  }), []);
  const x0 = clamp01(t / Math.max(1, p.dur)), k = 1 - (1 - x0) * (1 - x0);      // ease-out: moving from frame 0
  const cam = camAt(new THREE.Vector3(0, 1.5, 0), lerp(11.5, 9.2, k), lerp(-28, -14, k), lerp(14, 10, k), 34);
  // overlays
  const count = smooth((t - tEvery + 0.2) / 0.4) * (1 - smooth((t - tTiny + 0.4) / 0.4));
  const nShown = Math.floor(12 * Math.pow(1e7, clamp01((t - tEvery) / 2.2) ** 2));
  const tile = smooth((t - tTiny) / 0.5);
  const arrows = smooth((t - tPull) / 0.5);
  const d1 = smooth((t - tPred + 0.1) / 0.4), d2 = smooth((t - tMeas + 0.1) / 0.4);
  const pL = project(new THREE.Vector3(-G - 1.6, 1.6, 0), cam, W, H), pR = project(new THREE.Vector3(G + 1.6, 1.6, 0), cam, W, H);
  const iL = project(new THREE.Vector3(-G - 0.3, 1.6, 0), cam, W, H), iR = project(new THREE.Vector3(G + 0.3, 1.6, 0), cam, W, H);
  const puffs = React.useMemo(() => { const R = rng(8); return Array.from({length: 40}, () => ({s: R() < 0.5 ? -1 : 1, x: 2 + R() * 6, y: R() * 4, z: -2 + R() * 4, k: 1.5 + R() * 2, ph: R() * 7})); }, []);
  const TileBox: React.FC<{o: number; s: string; col: string; size: number; dy: number}> = ({o, s, col, size, dy}) => o < 0.01 ? null : (
    <div style={{position: 'absolute', left: '50%', top: H * dy, transform: `translate(-50%,${(1 - o) * 20 * u}px)`, opacity: o,
      padding: `${10 * u}px ${34 * u}px`, borderRadius: 18 * u, background: 'linear-gradient(#1A1A1B,#0D0D0E)', border: `${2 * u}px solid #2A2A2A`,
      boxShadow: `0 ${10 * u}px ${30 * u}px rgba(0,0,0,0.7)`, fontFamily: FONT, fontWeight: 700, fontSize: size * u, color: col,
      textShadow: col === RED ? `0 0 ${26 * u}px rgba(255,59,48,0.5)` : 'none'}}>{s}</div>
  );
  return (
    <AbsoluteFill style={{background: BG}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
        <color attach="background" args={[BG]} />
        <fog attach="fog" args={[BG, 16, 40]} />
        <Env intensity={0.5} />
        <Rig cam={cam} />
        <directionalLight color="#E8EEF5" intensity={1.6} position={[2, 7, -10]} castShadow shadow-mapSize={[2048, 2048]} />
        <spotLight color="#E8EEF5" intensity={30} position={[-4, 6, 6]} angle={0.5} penumbra={0.9} decay={0} />
        <directionalLight color={RED} intensity={0.2} position={[-6, 2, 8]} />
        <hemisphereLight args={['#3A4048', '#050505', 0.3]} />
        <mesh rotation-x={-Math.PI / 2} receiveShadow><planeGeometry args={[80, 80]} />
          <meshPhysicalMaterial color="#0B0B0B" roughness={0.75} clearcoat={0.2} clearcoatRoughness={0.6} /></mesh>
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * (G + PT / 2), PH / 2 + 0.05, 0]} castShadow receiveShadow material={mats.alu}>
            <boxGeometry args={[PT, PH, PW]} />
          </mesh>
        ))}
        {waves.map((w, i) => <primitive key={i} object={w.line} />)}
        {fog > 0.01 && puffs.map((q, i) => (
          <sprite key={i} position={[q.s * (G + q.x + Math.sin(t * 0.3 + q.ph) * 0.3), q.y, q.z]} scale={[q.k * 1.8, q.k, 1]}>
            <spriteMaterial map={puffTex()} color="#A9B2BC" transparent opacity={0.3 * fog * clamp01((q.x - 1.5) / 4)} depthWrite={false} />
          </sprite>
        ))}
      </ThreeCanvas>
      {count > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.07, textAlign: 'center', fontFamily: FONT, fontWeight: 700,
          fontSize: 110 * u, color: INK, opacity: count}}>{t - tEvery > 2.4 ? '\u221E' : nShown.toLocaleString('en-US')}</div>
      )}
      <TileBox o={tile} s="1/120" col={RED} size={96} dy={0.06} />
      {arrows > 0.01 && (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: arrows}}>
          {[[pL, iL], [pR, iR]].map(([a, b], i) => (
            <g key={i}>
              <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={RED} strokeWidth={7 * u} strokeLinecap="round" />
              <polygon points={`${b.x},${b.y} ${b.x + (a.x < b.x ? -26 : 26) * u},${b.y - 15 * u} ${b.x + (a.x < b.x ? -26 : 26) * u},${b.y + 15 * u}`} fill={RED} />
            </g>
          ))}
        </svg>
      )}
      <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.56, display: 'flex', justifyContent: 'center', gap: 60 * u}}>
        {[['PREDICTED 1948', d1], ['MEASURED 1997', d2]].map(([s, o]) => (
          <div key={s as string} style={{opacity: o as number, padding: `${8 * u}px ${24 * u}px`, borderRadius: 14 * u, background: 'rgba(14,14,15,0.85)',
            border: `${2 * u}px solid #2A2A2A`, fontFamily: FONT, fontWeight: 700, fontSize: 48 * u, letterSpacing: 3 * u, color: INK}}>{s as string}</div>
        ))}
      </div>
      <MinusTwelfthNote s={'NOT TO SCALE \u00B7 GAP ~1 \u00B5m'} o={1} u={u} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '26%',
        background: 'linear-gradient(to top, rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.3) 50%, rgba(10,10,10,0) 100%)'}} />
    </AbsoluteFill>
  );
};
