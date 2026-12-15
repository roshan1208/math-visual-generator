/** sunlight_age: the detector (detector -> detector:So). OUR ILLUSTRATION of a big underground water tank (Super-K
 * size: 39.3 m wide, 41.4 m tall = ~50,000 t, verify.py), cut in half so the wall of 50 cm light sensors shows
 * through the water. LIME neutrinos stream through rock and tank alike; on "tiny" one is caught: a Cherenkov ring
 * of bulbs lights on the wall. "hundreds of days": the counts pile up into a fuzzy picture of the Sun (our own
 * simulated counts map, labelled). 1 unit = 10 m.
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {FONT, Label, Note, RigS, SceneBg, Seg, clamp01, lerp, mixCam, pal, pt, smooth, smoother} from './sunlight_age_common';

const R = 1.965, HT = 4.14, Y0 = -HT / 2, Y1 = HT / 2;
const PMT_R = 0.025, GAP = 0.0707;            // 50 cm bulbs on a ~70 cm grid
const SUN_DIR = new THREE.Vector3(1, -0.55, -0.35).normalize();   // neutrinos arrive from upper left

const rand = (seed: number) => { let s = seed; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; };

/** Bulb centres and inward normals: the back half of the wall (z <= 0) and the floor. */
const usePmts = () => React.useMemo(() => {
  const pos: THREE.Vector3[] = [], nrm: THREE.Vector3[] = [];
  const nA = Math.round(Math.PI * R / GAP), nY = Math.floor(HT / GAP);
  for (let j = 0; j < nY; j++) for (let i = 0; i <= nA; i++) {
    const a = Math.PI + (i / nA) * Math.PI;   // z = R sin(a) <= 0
    pos.push(new THREE.Vector3(Math.cos(a) * (R - 0.012), Y0 + (j + 0.5) * GAP, Math.sin(a) * (R - 0.012)));
    nrm.push(new THREE.Vector3(-Math.cos(a), 0, -Math.sin(a)));
  }
  for (let x = -R; x <= R; x += GAP) for (let z = -R; z <= R; z += GAP) {
    if (x * x + z * z > (R - 0.05) ** 2) continue;
    pos.push(new THREE.Vector3(x, Y0 + 0.012, z)); nrm.push(new THREE.Vector3(0, 1, 0));
  }
  return {pos, nrm};
}, []);

const rockTex = () => {
  const n = 256, d = new Uint8Array(n * n * 4), r = rand(5);
  const g = Array.from({length: 33 * 33}, () => r());
  const at = (x: number, y: number) => g[(y % 33) * 33 + (x % 33)];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const fx = x / 8, fy = y / 8, ix = Math.floor(fx), iy = Math.floor(fy), ax = fx - ix, ay = fy - iy;
    const v = lerp(lerp(at(ix, iy), at(ix + 1, iy), ax), lerp(at(ix, iy + 1), at(ix + 1, iy + 1), ax), ay);
    const k = 0.55 + 0.45 * v + 0.12 * (r() - 0.5), i = (y * n + x) * 4;
    d[i] = 62 * k; d[i + 1] = 58 * k; d[i + 2] = 50 * k; d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4);
  t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
};

/** Caught neutrinos: start point, scattered-electron direction, time (s from the shot start). */
type Ev = {e: THREE.Vector3; d: THREE.Vector3; t: number};
const ringLight = (pmt: THREE.Vector3, ev: Ev) => {
  const v = pmt.clone().sub(ev.e).normalize();
  const ang = Math.acos(clamp01(v.dot(ev.d))) * 180 / Math.PI;
  return Math.exp(-(((ang - 41) / 2.2) ** 2));            // Cherenkov angle in water ~41 deg
};

/** Our simulated counts map: a fuzzy Sun (the real one is blurred by the electron's scattering) plus background. */
const MAP = (() => {
  const n = 23, r = rand(17), cells: {l: number; z: number}[] = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = (i - (n - 1) / 2) / 4.2, y = (j - (n - 1) / 2) / 4.2;
    const u1 = Math.max(r(), 1e-6), u2 = r();
    cells.push({l: 90 * Math.exp(-(x * x + y * y) / 2) + 14, z: Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2)});
  }
  return {n, cells};
})();

const CountsMap: React.FC<{x: number; y: number; size: number; f: number; o: number; color: string; u: number}> = ({x, y, size, f, o, color, u}) => {
  if (o <= 0.01) return null;
  const n = MAP.n, s = size / n;
  const counts = MAP.cells.map((c) => Math.max(0, c.l * f + c.z * Math.sqrt(Math.max(c.l * f, 1e-6))));
  const top = 104 * Math.max(f, 0.05);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: size, height: size, opacity: o, background: 'rgba(6,20,14,0.85)',
      border: `${2 * u}px solid rgba(167,214,118,0.35)`, borderRadius: 8 * u, overflow: 'hidden'}}>
      {counts.map((v, k) => (
        <div key={k} style={{position: 'absolute', left: (k % n) * s, top: Math.floor(k / n) * s, width: s - 1.5 * u, height: s - 1.5 * u,
          background: color, opacity: Math.min(1, Math.pow(v / top, 1.3))}} />
      ))}
    </div>
  );
};

export const SunlightAgeTank: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'detector');
  const tJapan = c('Japan'), tFifty = c('fifty'), tKm = c('kilometre'), tTiny = c('tiny'), tHund = c('hundreds'), tPic = c('picture');
  const pm = usePmts();
  const rock = React.useMemo(rockTex, []);

  // camera: slow dolly in, tank on the left third; drifts right when the picture arrives
  const far: Cam = {pos: new THREE.Vector3(3.4, 3.3, 11.2), look: new THREE.Vector3(1.9, -0.3, 0), fov: 30};
  const near: Cam = {pos: new THREE.Vector3(2.6, 2.4, 9.2), look: new THREE.Vector3(1.7, -0.25, 0), fov: 30};
  const cam = mixCam(far, near, smoother(t / Math.max(4, tPic)));

  // caught neutrinos: the first on "tiny", more while counting
  const evs: Ev[] = React.useMemo(() => [
    {e: new THREE.Vector3(-0.5, 0.6, -0.4), d: new THREE.Vector3(0.45, -0.3, -1).normalize(), t: tTiny + 0.1},
    {e: new THREE.Vector3(0.6, -0.2, -0.3), d: new THREE.Vector3(-0.2, -0.45, -1).normalize(), t: tHund + 0.2},
    {e: new THREE.Vector3(-0.2, -0.6, -0.5), d: new THREE.Vector3(-0.6, 0.15, -1).normalize(), t: tHund + 1.3},
    {e: new THREE.Vector3(0.3, 0.9, -0.2), d: new THREE.Vector3(0.2, -0.6, -1).normalize(), t: tPic - 0.6},
  ], [tTiny, tHund, tPic]);

  // bulbs and their glow discs: built once, matrices written during render (effects run too late for stills)
  const inst = React.useMemo(() => {
    const n = pm.pos.length;
    const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(PMT_R, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2),
      new THREE.MeshStandardMaterial({color: '#d2a04a', metalness: 0.75, roughness: 0.25, emissive: '#3a2608', emissiveIntensity: 0.6}), n);
    const glows = new THREE.InstancedMesh(new THREE.CircleGeometry(PMT_R * 1.15, 16),
      new THREE.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}), n);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), z = new THREE.Vector3(0, 0, 1), one = new THREE.Vector3(1, 1, 1);
    const qs = pm.nrm.map((v) => new THREE.Quaternion().setFromUnitVectors(z, v));
    pm.pos.forEach((v, i) => { q.copy(qs[i]); bulbs.setMatrixAt(i, m4.compose(v, q, one)); });
    for (let i = 0; i < n; i++) glows.setColorAt(i, new THREE.Color(0, 0, 0));
    bulbs.frustumCulled = false; glows.frustumCulled = false; glows.renderOrder = 11;
    return {bulbs, glows, qs, gpos: pm.pos.map((v, i) => v.clone().addScaledVector(pm.nrm[i], 0.03))};
  }, [pm, P.LIME]);
  {
    const m4 = new THREE.Matrix4(), sv = new THREE.Vector3(), col = new THREE.Color(), lime = new THREE.Color(P.LIME);
    pm.pos.forEach((v, i) => {
      let L = 0;
      for (const ev of evs) { const age = t - ev.t; if (age >= 0 && age < 2.2) L = Math.max(L, ringLight(v, ev) * Math.exp(-age * 1.6)); }
      const s = L > 0.02 ? 1.3 : 0;
      inst.glows.setMatrixAt(i, m4.compose(inst.gpos[i], inst.qs[i], sv.set(s, s, s)));
      inst.glows.setColorAt(i, col.copy(lime).multiplyScalar(0.85 * L));
    });
    inst.glows.instanceMatrix.needsUpdate = true;
    if (inst.glows.instanceColor) inst.glows.instanceColor.needsUpdate = true;
  }

  // neutrino streaks: parallel, everywhere, through rock and water alike (speed slowed, labelled)
  const streaks = React.useMemo(() => {
    const r = rand(23), perp1 = new THREE.Vector3(0, 1, 0).cross(SUN_DIR).normalize(), perp2 = SUN_DIR.clone().cross(perp1);
    return Array.from({length: 34}, () => ({o: perp1.clone().multiplyScalar((r() - 0.5) * 12).addScaledVector(perp2, (r() - 0.5) * 9), ph: r() * 3}));
  }, []);
  const SPEED = 7, SPAN = 18;
  const nuO = smooth((t - 0.3) / 0.8);

  const mapF = clamp01((t - tHund) / Math.max(2, p.dur - 0.5 - tHund));
  const days = Math.round(500 * smooth(mapF));
  const mapO = smooth((t - tHund + 0.2) / 0.5);
  const top0 = pt(new THREE.Vector3(-R, Y1, 0), cam, W, H), top1 = pt(new THREE.Vector3(R, Y1, 0), cam, W, H);
  const bot = pt(new THREE.Vector3(R + 0.25, Y0, 0), cam, W, H), topR = pt(new THREE.Vector3(R + 0.25, Y1, 0), cam, W, H);
  const dimO = smooth((t - tFifty + 0.2) / 0.5) * (1 - smooth((t - tHund) / 0.6));
  const ev0 = pt(evs[0].e, cam, W, H);
  const RX = 1240 * u, MS = 520 * u;

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <SceneBg color={P.BG} />
        <RigS cam={cam} />
        <hemisphereLight args={['#9fc8d8', '#1a140e', 0.9]} />
        <directionalLight position={[4, 7, 6]} intensity={1.6} color="#fff1dc" />
        <directionalLight position={[-6, 2, -3]} intensity={0.7} color={P.ICE} />
        <pointLight position={[0, 1.2, 1.5]} intensity={14} distance={9} decay={2} color="#cfe8ff" />
        {/* the cavern: back wall and floor of rock */}
        <mesh position={[0, 1.5, -3.2]}><planeGeometry args={[26, 14]} /><meshStandardMaterial map={rock} roughness={1} /></mesh>
        <mesh position={[0, Y0 - 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[26, 14]} /><meshStandardMaterial map={rock} roughness={1} color="#9a948a" /></mesh>
        {/* steel shell (back half) and the black backing behind the bulbs */}
        <mesh><cylinderGeometry args={[R + 0.06, R + 0.06, HT + 0.08, 160, 1, true, Math.PI / 2, Math.PI]} />
          <meshStandardMaterial color="#7d8186" metalness={0.9} roughness={0.38} side={THREE.FrontSide} /></mesh>
        <mesh><cylinderGeometry args={[R, R, HT, 160, 1, true, Math.PI / 2, Math.PI]} />
          <meshStandardMaterial color="#0c0d0f" roughness={0.6} side={THREE.BackSide} /></mesh>
        <mesh position={[0, Y0 + 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R, 160]} /><meshStandardMaterial color="#0c0d0f" roughness={0.6} /></mesh>
        <primitive object={inst.bulbs} />
        <primitive object={inst.glows} />
        {/* the water: the cut face and the surface, faint blue */}
        <mesh position={[0, 0, 0.001]}><planeGeometry args={[2 * R, HT - 0.06]} />
          <meshPhysicalMaterial color="#2a7f9e" transparent opacity={0.07} roughness={0.05} ior={1.33} depthWrite={false} /></mesh>
        <mesh position={[0, Y1 - 0.06, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R - 0.01, 160, 0, Math.PI]} />
          <meshPhysicalMaterial color="#3a8fae" transparent opacity={0.3} roughness={0.08} metalness={0.2} ior={1.33} depthWrite={false} side={THREE.DoubleSide} /></mesh>
        {/* caught: the scattered electron's short track */}
        {evs.map((ev, i) => {
          const age = t - ev.t;
          return <Seg key={`e${i}`} a={ev.e} b={ev.e.clone().addScaledVector(ev.d, 0.45)} k={smooth(age / 0.15)} o={age >= 0 ? Math.exp(-Math.max(age, 0) * 1.2) : 0}
            color={P.LIME} W={W} H={H} width={5 * u} additive />;
        })}
        {streaks.map((s, i) => {
          const head = ((t * SPEED + s.ph * SPAN) % SPAN) - SPAN / 2;
          const a = s.o.clone().addScaledVector(SUN_DIR, head - 1.3), b = s.o.clone().addScaledVector(SUN_DIR, head);
          return <Seg key={i} a={a} b={b} k={1} o={0.75 * nuO * clamp01((SPAN / 2 - Math.abs(head)) / 2)} color={P.LIME} W={W} H={H} width={2.4 * u} additive />;
        })}
      </ThreeCanvas>
      <Label x={60 * u} y={130 * u} text="↑ 1 km of rock" o={smooth((t - tKm + 0.2) / 0.4)} color={P.INK} u={u} size={44} sub="Kamioka, Japan" subColor={P.DIM} />
      <Label x={(top0.x + top1.x) / 2} y={Math.min(top0.y, top1.y) - 40 * u} text="39 m" o={dimO} color={P.INK} u={u} size={40} align="center" />
      <Label x={bot.x + 24 * u} y={(bot.y + topR.y) / 2} text="41 m" o={dimO} color={P.INK} u={u} size={40} />
      <Label x={RX} y={330 * u} text="50,000 t of water" o={dimO} color={P.INK} u={u} size={56} sub="walls: 50 cm light sensors" subColor={P.DIM} />
      <Label x={ev0.x - 330 * u} y={ev0.y - 40 * u} text="caught one" o={smooth((t - tTiny) / 0.3) * (1 - smooth((t - tHund + 0.3) / 0.5))} color={P.LIME} u={u} size={44} align="center" />
      <div style={{position: 'absolute', left: RX, top: 160 * u, opacity: mapO, fontFamily: FONT}}>
        <div style={{fontSize: 24 * u, letterSpacing: 4 * u, color: P.DIM}}>THE SUN, IN NEUTRINOS</div>
        <div style={{fontSize: 40 * u, fontWeight: 700, color: P.INK, fontVariantNumeric: 'tabular-nums'}}>{days} days counted</div>
      </div>
      <CountsMap x={RX} y={270 * u} size={MS} f={mapF} o={mapO} color={P.LIME} u={u} />
      <Label x={RX} y={270 * u + MS + 30 * u} text="our illustration, not the real data" o={mapO * 0.8} color={P.DIM} u={u} size={26} weight={400} />
      <Note text="Illustration · neutrinos slowed" o={1} P={P} u={u} />
    </AbsoluteFill>
  );
};
