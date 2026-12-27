/** minus_twelfth: the desk lamp on the road's black stone (step one: 1 - 1 + 1 - 1 ...), reused for the 1913 letter.
 * Brushed-steel arm, matte black shade, warm bulb; its pool of light falls on the tiles. Same tile style as the road
 * (minus_twelfth_road.tsx): positive tiles warm-white numerals, negative tiles grey numerals with an outline.
 *
 * modes: lamp (lamp section: flicks on each "on"/"off", the 1, -1, 1, -1 tiles slide in under it, "After" the flicking
 * speeds up into a flicker, "off?" freezes, "half" the bulb settles at half and a 1/2 tile slides in; the camera ends
 * straight down on the tile row for the match cut into the 2D slide), letter (doubt: an old letter under the lamp, our
 * own handwriting, the -1/12 in red; "seriously" a second envelope with a Cambridge postmark lands; corner note
 * ILLUSTRATION).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, ShotProps, cue, useT} from '../lib';
import {Env, canvasTex} from './pizza_table';
import {mtNumeral, MinusTwelfthNote} from './minus_twelfth_road';

const RED = '#FF3B30', BG = '#0A0A0A', DIM = '#8A8A8A';
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const TW = 1.5, TD = 1.0, TH = 0.16, P = 1.15;
const camAt = (look: THREE.Vector3, dist: number, az: number, el: number, fov: number): Cam => {
  const a = az * Math.PI / 180, e = el * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(dist).add(look), look, fov};
};
const mixCam = (a: Cam, b: Cam, k: number): Cam => k <= 0 ? a : k >= 1 ? b : ({pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)});

// ---------- the lamp (base at the origin, head over (0, 3.1, 1.3), shining down onto z ~ 1.6) ----------
const Lamp: React.FC<{on: number}> = ({on}) => {
  const m = React.useMemo(() => ({
    steel: new THREE.MeshPhysicalMaterial({color: '#C9CCCF', metalness: 1, roughness: 0.32, anisotropy: 0.6, clearcoat: 0.3}),
    black: new THREE.MeshStandardMaterial({color: '#141414', roughness: 0.75, metalness: 0.2, side: THREE.DoubleSide}),
    inner: new THREE.MeshStandardMaterial({color: '#EDE6DA', roughness: 0.6, side: THREE.BackSide}),
    bulb: new THREE.MeshStandardMaterial({color: '#FFF3DC', emissive: '#FFD9A0', roughness: 0.2}),
    rubber: new THREE.MeshStandardMaterial({color: '#0B0B0B', roughness: 0.9}),
  }), []);
  m.bulb.emissiveIntensity = 0.1 + 6 * on;
  m.inner.emissive = new THREE.Color('#FFD9A0'); m.inner.emissiveIntensity = 0.5 * on;
  const seg = (a: THREE.Vector3, b: THREE.Vector3, r: number) => {
    const mid = a.clone().add(b).multiplyScalar(0.5), len = a.distanceTo(b);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    return {mid, len, q, r};
  };
  const J0 = new THREE.Vector3(0, 0.25, 0), J1 = new THREE.Vector3(0.05, 2.2, -0.55), J2 = new THREE.Vector3(0.05, 3.25, 1.05);
  const arms = [seg(J0, J1, 0.055), seg(J1, J2, 0.05)];
  const spot = React.useMemo(() => {
    const l = new THREE.SpotLight('#FFD9A0', 1, 0, 0.72, 0.55, 0);
    l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -0.0003; l.shadow.radius = 4;
    l.position.set(0.05, 3.0, 1.35); l.target.position.set(0.05, 0, 1.9);
    return l;
  }, []);
  spot.intensity = 26 * on; spot.target.updateMatrixWorld();
  return (
    <group>
      <mesh position={[0, 0.06, 0]} castShadow receiveShadow material={m.black}><cylinderGeometry args={[0.62, 0.68, 0.12, 64]} /></mesh>
      <mesh position={[0, 0.005, 0]} material={m.rubber}><cylinderGeometry args={[0.64, 0.64, 0.01, 64]} /></mesh>
      <mesh position={[0.38, 0.15, 0.2]} castShadow material={m.steel}><boxGeometry args={[0.12, 0.08, 0.2]} /></mesh>
      {arms.map((a, i) => <mesh key={i} position={a.mid} quaternion={a.q} castShadow material={m.steel}><cylinderGeometry args={[a.r, a.r, a.len, 24]} /></mesh>)}
      {[J0, J1].map((j, i) => <mesh key={i} position={j} material={m.steel}><sphereGeometry args={[0.1, 24, 16]} /></mesh>)}
      <group position={J2} rotation-x={0.35}>
        <mesh position={[0, -0.05, 0.12]} castShadow material={m.black}><cylinderGeometry args={[0.16, 0.55, 0.7, 48, 1, true]} /></mesh>
        <mesh position={[0, -0.05, 0.12]} material={m.inner}><cylinderGeometry args={[0.15, 0.54, 0.69, 48, 1, true]} /></mesh>
        <mesh position={[0, -0.18, 0.12]} material={m.bulb}><sphereGeometry args={[0.17, 32, 16]} /></mesh>
      </group>
      <primitive object={spot} />
      <primitive object={spot.target} />
    </group>
  );
};

// ---------- tiles under the lamp ----------
const Tile: React.FC<{s: string; neg?: boolean; pos: [number, number, number]; o?: number}> = ({s, neg = false, pos, o = 1}) => {
  const mats = React.useMemo(() => ({
    slab: new THREE.MeshPhysicalMaterial({color: '#0E0E0F', roughness: 0.5, clearcoat: 0.5, clearcoatRoughness: 0.35}),
    num: new THREE.MeshBasicMaterial({map: mtNumeral(s, neg ? '#9A9A9A' : '#F3EBDD'), transparent: true, depthWrite: false, toneMapped: false}),
    rim: new THREE.MeshBasicMaterial({color: '#8A8A8A', toneMapped: false}),
  }), [s, neg]);
  mats.num.opacity = o;
  return (
    <group position={pos}>
      <mesh position={[0, -TH / 2, 0]} castShadow receiveShadow material={mats.slab}><boxGeometry args={[TW, TH, TD]} /></mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, 0.003, 0]} material={mats.num}><planeGeometry args={[TW * 0.86, TD * 0.58]} /></mesh>
      {neg && [[-1, 0], [1, 0], [0, -1], [0, 1]].map(([a, b], i) => (
        <mesh key={i} rotation-x={-Math.PI / 2} position={[a * (TW / 2 - 0.06), 0.004, b * (TD / 2 - 0.06)]} material={mats.rim}>
          <planeGeometry args={[a ? 0.035 : TW - 0.12, b ? 0.035 : TD - 0.12]} />
        </mesh>
      ))}
    </group>
  );
};

const Stage: React.FC<{cam: Cam; W: number; H: number; on: number; children?: React.ReactNode}> = ({cam, W, H, on, children}) => (
  <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
    gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
    <color attach="background" args={[BG]} />
    <fog attach="fog" args={[BG, 14, 40]} />
    <Env intensity={0.22} />
    <Rig cam={cam} />
    <hemisphereLight args={['#4A525C', '#080808', 0.7]} />
    <directionalLight color="#E8EEF5" intensity={1.1} position={[-6, 9, -12]} />{/* cool rim: the lamp reads with the bulb off */}
    <mesh rotation-x={-Math.PI / 2} position={[0, 0, 0]} receiveShadow>
      <planeGeometry args={[120, 120]} />
      <meshPhysicalMaterial color="#0B0B0B" roughness={0.7} clearcoat={0.25} clearcoatRoughness={0.6} />
    </mesh>
    <Lamp on={on} />
    {children}
  </ThreeCanvas>
);

export const MinusTwelfthLamp: React.FC<ShotProps> = (p) => (p.mode === 'letter' ? <Letter {...p} /> : <LampShot {...p} />);

/** Row under the lamp: tiles at x = -1.7 + k * P (k = 0..4), z = 2.0. */
const ROW = (k: number): [number, number, number] => [-2.3 + k * P, 0.002, 2.0];

const LampShot: React.FC<ShotProps> = (p) => {
  const t = useT(p), W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'lamp');
  const flips = [c('on'), c('off'), c('on', 2), c('off', 2)];
  const tForever = c('forever'), tAfter = c('After'), tFreeze = c('off', 4), tHalf = c('half'), tCall = c('Call');
  const rowT = [c('minus') - 0.38, c('minus'), c('plus'), c('minus', 2)];
  // bulb state: flips on the words, then a flicker (faster and faster) until the freeze, then it settles at half
  let on = 0.04;
  flips.forEach((f, i) => { if (t >= f) on = i % 2 === 0 ? 1 : 0.04; });
  if (t > tForever) {
    const rate = t < tAfter ? 3 : lerp(3, 14, clamp01((t - tAfter) / Math.max(0.5, tFreeze - tAfter)));
    const ph = t < tFreeze + 0.1 ? t : tFreeze + 0.1;
    on = Math.sin(ph * rate * Math.PI * 2 * (1 + 0.15 * Math.sin(ph * 3))) > 0 ? 1 : 0.04;
  }
  const settle = smoother((t - tHalf + 0.1) / 0.8);
  on = lerp(on, 0.5, settle);
  const near = camAt(new THREE.Vector3(0, 1.75, 1.2), 8.4, 32, 16, 34);
  const wide = camAt(new THREE.Vector3(-0.2, 0.9, 1.9), 9.4, 14, 30, 34);
  const top: Cam = {pos: new THREE.Vector3(0.0, 9.2, 2.0001), look: new THREE.Vector3(0.0, 0, 2.0), fov: 34};
  let cam = mixCam(near, wide, smooth((rowT[0] - t + 0.0) < 0 ? (t - rowT[0] + 0.6) / 1.6 : 0));
  cam = mixCam(cam, top, smoother((t - tCall - 0.2) / Math.max(0.8, p.dur - tCall - 0.3)));
  const slideIn = (t0: number) => smoother((t - t0 + 0.15) / 0.45);
  const vals: [string, boolean][] = [['1', false], ['\u22121', true], ['1', false], ['\u22121', true]];
  return (
    <AbsoluteFill style={{background: BG}}>
      <Stage cam={cam} W={W} H={H} on={on}>
        {vals.map(([s, neg], k) => {
          const a = slideIn(rowT[k]); if (a <= 0) return null;
          const [x, y, z] = ROW(k);
          return <Tile key={k} s={s} neg={neg} pos={[x, y, z + (1 - a) * 3.5]} o={a} />;
        })}
        {settle > 0 && <Tile s={'\u00BD'} pos={[ROW(4)[0], 0.002, 2.0 + (1 - slideIn(tHalf + 0.3)) * 3.5]} o={slideIn(tHalf + 0.3)} />}
      </Stage>
    </AbsoluteFill>
  );
};

let _letter: THREE.Texture | null = null;
const letterTex = () => _letter ?? (_letter = canvasTex(1400, 1800, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 1400, 1800); gr.addColorStop(0, '#E9DFC8'); gr.addColorStop(1, '#D8CBB0');
  g.fillStyle = gr; g.fillRect(0, 0, 1400, 1800);
  for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(120,96,60,${r() * 0.06})`; g.beginPath(); g.arc(r() * 1400, r() * 1800, 2 + r() * 30, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(120,96,60,0.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 900); g.lineTo(1400, 905); g.stroke();   // fold
  // ink: fill + a same-colour stroke so the strokes stay thick enough to read at 480p
  const ink = (txt: string, x: number, y: number, size: number, col = '#15151F', w = 3) => {
    g.font = `${size}px 'Ink Free', 'Segoe Script', cursive`; g.fillStyle = col; g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round';
    g.strokeText(txt, x, y); g.fillText(txt, x, y); return g.measureText(txt).width;
  };
  ['Madras, 1913', '', 'Dear Sir,', 'I have found results on', 'series that diverge...'].forEach((s, i) => ink(s, 120, 200 + i * 105, 74, '#0E0E16', 6));
  ink('1 + 2 + 3 + 4 + \u00B7\u00B7\u00B7 =', 90, 990, 96, '#0E0E16', 7);          // the red -1/12 is its own unlit layer (redTex)
  ['under my theory.', '', 'Yours truly,'].forEach((s, i) => ink(s, 120, 1160 + i * 105, 74, '#0E0E16', 6));
}, 13));
/** The letter's -1/12 in red ink, drawn as its own unlit layer so the warm lamp can't turn it orange. */
let _red: THREE.Texture | null = null;
const redTex = () => _red ?? (_red = canvasTex(512, 200, (g) => {
  g.clearRect(0, 0, 512, 200);
  g.font = "138px 'Ink Free', 'Segoe Script', cursive"; g.fillStyle = '#E3231A'; g.strokeStyle = '#E3231A'; g.lineWidth = 9; g.lineJoin = 'round';
  g.textBaseline = 'middle'; g.strokeText('\u22121/12', 20, 104); g.fillText('\u22121/12', 20, 104);
}, 5));
let _env: THREE.Texture | null = null;
const envTex = () => _env ?? (_env = canvasTex(1200, 700, (g, r) => {
  g.fillStyle = '#D9CDB2'; g.fillRect(0, 0, 1200, 700);
  for (let k = 0; k < 500; k++) { g.fillStyle = `rgba(110,90,60,${r() * 0.05})`; g.beginPath(); g.arc(r() * 1200, r() * 700, 2 + r() * 24, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(40,40,60,0.7)'; g.lineWidth = 6; g.beginPath(); g.arc(950, 190, 120, 0, 7); g.stroke();
  g.beginPath(); g.arc(950, 190, 96, 0, 7); g.stroke();
  g.fillStyle = 'rgba(40,40,60,0.75)'; g.font = "bold 40px 'Century Gothic', sans-serif"; g.textAlign = 'center';
  g.fillText('CAMBRIDGE', 950, 180); g.fillText('1913', 950, 230);
  g.textAlign = 'left'; g.fillStyle = '#15151F'; g.strokeStyle = '#15151F'; g.lineWidth = 3; g.font = "66px 'Ink Free', 'Segoe Script', cursive";
  g.strokeText('S. Ramanujan', 260, 430); g.fillText('S. Ramanujan', 260, 430); g.strokeText('Madras, India', 260, 520); g.fillText('Madras, India', 260, 520);
}, 17));

const Letter: React.FC<ShotProps> = (p) => {
  const t = useT(p), W = p.width, H = p.height, u = W / 1920;
  const tSer = cue(p, 'seriously', 1, 'doubt');
  const k = smooth(t / Math.max(1, p.dur));
  const cam = camAt(new THREE.Vector3(0.1, 0, 1.95), lerp(6.2, 4.6, k), lerp(-8, 6, k), lerp(62, 70, k), 34);
  const land = smoother((t - tSer + 0.6) / 0.8);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Stage cam={cam} W={W} H={H} on={0.62}>
        <mesh rotation-x={-Math.PI / 2} rotation-z={0.06} position={[0.1, 0.004, 1.95]} castShadow receiveShadow>
          <planeGeometry args={[2.1, 2.7]} /><meshStandardMaterial map={letterTex()} color="#E4DCCD" roughness={0.85} />
          <mesh position={[0.62, -0.17, 0.002]}>
            <planeGeometry args={[0.72, 0.28]} /><meshBasicMaterial map={redTex()} transparent depthWrite={false} toneMapped={false} />
          </mesh>
        </mesh>
        {land > 0 && (
          <mesh rotation-x={-Math.PI / 2} rotation-z={-0.18 + (1 - land) * 0.5} position={[1.5, 0.012 + (1 - land) * 2.2, 3.05]} castShadow receiveShadow>
            <planeGeometry args={[1.7, 1.0]} /><meshStandardMaterial map={envTex()} color="#E4DCCD" roughness={0.85} />
          </mesh>
        )}
      </Stage>
      <MinusTwelfthNote s="ILLUSTRATION" o={1} u={u} />
    </AbsoluteFill>
  );
};
