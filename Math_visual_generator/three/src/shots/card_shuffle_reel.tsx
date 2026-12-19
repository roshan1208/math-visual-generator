/** card_shuffle: a 20 s vertical reel, "Bigger or smaller?". A deck riffles on green baize under a lamp, never
 * stopping (one riffle + bridge per 4 s, five per loop). Four challengers flip in, one per bar: seconds since the Big
 * Bang, grains of sand, stars, atoms in the Earth. Is 52! bigger? On the drop its 68 digits lock in. Then a stream of
 * cards crosses the lens, and behind it everything returns to frame 0: the bridge, about to cascade.
 * Timing: data/card_shuffle_reel_tl.json (videos/card_shuffle/reel/timeline.py). */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {ShotProps, rng, useT} from '../lib';
import TLJ from './data/card_shuffle_reel_tl.json';

// ------------------------------------------------------------------------------------------------ data
const TL = TLJ as typeof TLJ;
const DUR = TL.dur, CYC = TL.cycle, PH = TL.ph;
const ORDER = TL.order, REL = TL.rel as number[], CAS = TL.cas as number[];
type Round = {n: number; suit: string; name: string; mant: string; exp: number; approx: boolean};
const ROUNDS = TL.rounds as Round[];
const FELT_BG = '#0C2A1E', CREAM = '#F4EBDD', SAGE = '#86A898', GOLD = '#E9C46A', RED = '#D9534F', BACK_RED = '#7A1F2B';
const SERIF = 'CS Palatino', SANSF = 'CS Bahnschrift';
const DEG = Math.PI / 180;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
const S = (t: number, a: number, b: number) => smoother((t - a) / (b - a));
const bump = (t: number, a: number, b: number) => (t <= a || t >= b ? 0 : Math.sin((Math.PI * (t - a)) / (b - a)) ** 2);
const easeOutBack = (x: number) => { const c = 1.9; const y = clamp01(x) - 1; return 1 + (c + 1) * y * y * y + c * y * y; };

// ------------------------------------------------------------------------------------------------ the deck
const L = 0.88, CW = 0.63, TH = 0.0032, NS = 28;       // card length (x), width (z), thickness; segments along x
const KA = -1.3, KR = 0.78;                            // bridge (arch) and riffle (thumb) curvature, 1/units
const DECK_YAW = -30 * DEG;
const DX = 0.11, PX = 0.46, SLIDE = 0.05, YAW = 6 * DEG;

/** mesh m (its stack position at the start of a cycle) -> its slot in the riffled stack */
const JOF = (() => {
  const j: number[] = new Array(52); let l = 0, r = 26;
  for (let k = 0; k < 52; k++) { if (ORDER[k] === 'L') j[l++] = k; else j[r++] = k; }
  return j;
})();
const sideOfSlot = (j: number) => (ORDER[j] === 'L' ? -1 : 1);

type Pose = {x: number; y: number; yaw: number; k: number; a0: number};
/** How far an arc of curvature k drops (or rises) over arclength d from its anchor. */
const dropAt = (k: number, d: number) => (Math.abs(k) < 1e-5 ? Math.abs(k) * d * d / 2 : (1 - Math.cos(Math.abs(k) * d)) / Math.abs(k));

/** Every card's pose at cycle time u. Cards are interchangeable from the back, so the cycle may end with a different
 * mesh in each slot than it began: the set of poses at u = 4 equals the set at u = 0. */
const deckPoses = (u: number): Pose[] => {
  const out: Pose[] = [];
  if (u < PH.split[0]) {                                 // A: the bridge cascades flat and squares up
    for (let m = 0; m < 52; m++) {
      const s = sideOfSlot(m), rc = CAS[m];
      const q = S(u, rc, rc + 0.1), q2 = S(u, rc + 0.02, rc + 0.32);
      const k = KA * (1 - q), off = s * DX * (1 - q2);
      out.push({x: off, y: m * TH + dropAt(k, L / 2 + Math.abs(off)), yaw: 0, k, a0: -off});
    }
    return out;
  }
  if (u < PH.bend[0]) {                                  // B: split; the top half travels over to the right
    const p = S(u, PH.split[0], PH.split[1]);
    for (let m = 0; m < 52; m++) {
      const s = m < 26 ? -1 : 1;
      const y = s < 0 ? m * TH : lerp(m * TH, (m - 26) * TH, p) + 0.13 * Math.sin(Math.PI * p);
      out.push({x: s * PX * p, y, yaw: -s * YAW * p, k: 0, a0: 0});
    }
    return out;
  }
  if (u < PH.push[0]) {                                  // C + D: the inner ends bend up; cards drop alternately
    const bendIn = S(u, PH.bend[0], PH.bend[1]);
    const rel = REL.map((r) => S(u, r, r + 0.05));
    let nRel = 0, nRelL = 0, nRelR = 0;
    rel.forEach((v, j) => { nRel += v; if (ORDER[j] === 'L') nRelL += v; else nRelR += v; });
    for (let m = 0; m < 52; m++) {
      const s = m < 26 ? -1 : 1, rank = s < 0 ? m : m - 26, j = JOF[m], q = rel[j];
      const yUn = (nRel + rank - (s < 0 ? nRelL : nRelR)) * TH;
      const k = KR * bendIn * (0.85 + 0.3 * (1 - rank / 25)) * (1 - q);
      out.push({x: s * (PX - SLIDE * q), y: lerp(yUn, j * TH, q), yaw: -s * YAW, k, a0: s * L / 2});
    }
    return out;
  }
  if (u < PH.bow[0]) {                                   // E: push the interleaved halves together
    const p = S(u, PH.push[0], PH.push[1]);
    for (let m = 0; m < 52; m++) {
      const s = m < 26 ? -1 : 1;
      out.push({x: s * lerp(PX - SLIDE, DX, p), y: JOF[m] * TH, yaw: -s * YAW * (1 - p), k: 0, a0: 0});
    }
    return out;
  }
  const b = S(u, PH.bow[0], PH.bow[1]);                  // F: bow into the bridge and hold it (a slow squeeze)
  const k = KA * b * (1 + 0.06 * bump(u, PH.bow[1], CYC));
  for (let m = 0; m < 52; m++) {
    const s = m < 26 ? -1 : 1;
    out.push({x: s * DX, y: JOF[m] * TH + dropAt(k, L / 2 + DX), yaw: 0, k, a0: -s * DX});
  }
  return out;
};

/** A bendable card: a thin slab along x, rebuilt every frame from its pose. Groups: top (back), bottom (face), edges. */
const makeCardGeo = () => {
  const n = NS + 1, nv = 8 * n + 8;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(nv * 3), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nv * 3), 3));
  const uv = new Float32Array(nv * 2);
  for (let i = 0; i < n; i++) for (let f = 0; f < 4; f++) for (let e = 0; e < 2; e++) {
    const v = f * 2 * n + i * 2 + e;
    uv[v * 2] = i / NS; uv[v * 2 + 1] = e;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const idx: number[] = [];
  const strip = (f: number, flip: boolean) => {
    for (let i = 0; i < NS; i++) {
      const a = f * 2 * n + i * 2, b = a + 1, c = a + 2, d = a + 3;
      if (flip) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
    }
  };
  strip(0, false); strip(1, true);                       // top, bottom
  const sides0 = idx.length;
  strip(2, true); strip(3, false);                       // the two long edges
  const c0 = 8 * n;
  idx.push(c0, c0 + 1, c0 + 2, c0 + 1, c0 + 3, c0 + 2, c0 + 4, c0 + 6, c0 + 5, c0 + 5, c0 + 6, c0 + 7);
  g.setIndex(idx);
  g.addGroup(0, 6 * NS, 0); g.addGroup(6 * NS, 6 * NS, 1); g.addGroup(sides0, idx.length - sides0, 2);
  return g;
};

const writeCard = (g: THREE.BufferGeometry, p: Pose) => {
  const P = g.getAttribute('position') as THREE.BufferAttribute, Nn = g.getAttribute('normal') as THREE.BufferAttribute;
  const pa = P.array as Float32Array, na = Nn.array as Float32Array;
  const n = NS + 1, h = TH / 2, cy = Math.cos(p.yaw), sy = Math.sin(p.yaw);
  const put = (v: number, x: number, y: number, z: number, nx: number, ny: number, nz: number) => {
    pa[v * 3] = p.x + x * cy + z * sy; pa[v * 3 + 1] = p.y + h + y; pa[v * 3 + 2] = -x * sy + z * cy;
    na[v * 3] = nx * cy + nz * sy; na[v * 3 + 1] = ny; na[v * 3 + 2] = -nx * sy + nz * cy;
  };
  const ends: number[][] = [];
  for (let i = 0; i < n; i++) {
    const s = -L / 2 + (L * i) / NS, d = s - p.a0, th = p.k * d;
    let x: number, y: number;
    if (Math.abs(p.k) < 1e-5) { x = s; y = (p.k * d * d) / 2; } else { x = p.a0 + Math.sin(th) / p.k; y = (1 - Math.cos(th)) / p.k; }
    const tx = Math.cos(th), ty = Math.sin(th), nx = -ty, ny = tx;
    for (let e = 0; e < 2; e++) {
      const z = (e ? 1 : -1) * CW / 2;
      put(0 * 2 * n + i * 2 + e, x + nx * h, y + ny * h, z, nx, ny, 0);
      put(1 * 2 * n + i * 2 + e, x - nx * h, y - ny * h, z, -nx, -ny, 0);
      const yy = (e ? 1 : -1) * h;
      put(2 * 2 * n + i * 2 + e, x + nx * yy, y + ny * yy, -CW / 2, 0, 0, -1);
      put(3 * 2 * n + i * 2 + e, x + nx * yy, y + ny * yy, CW / 2, 0, 0, 1);
    }
    if (i === 0 || i === NS) ends.push([x, y, nx, ny, tx, ty]);
  }
  ends.forEach(([x, y, nx, ny, tx, ty], c) => {
    const sg = c ? 1 : -1;
    for (let q = 0; q < 4; q++) {
      const yy = (q & 1 ? 1 : -1) * h, z = (q & 2 ? 1 : -1) * CW / 2;
      put(8 * n + c * 4 + q, x + nx * yy, y + ny * yy, z, sg * tx, sg * ty, 0);
    }
  });
  P.needsUpdate = true; Nn.needsUpdate = true;
  g.computeBoundingSphere();
};

// ------------------------------------------------------------------------------------------------ textures
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
};
const rrect = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
};
/** The card back, landscape (the card's long side runs along x): cream border, deep red field, fine lattice, gold frame. */
const backTex = () => canvasTex(1024, 734, (g) => {
  const W = 1024, H = 734;
  rrect(g, 0, 0, W, H, 46); g.fillStyle = '#F3EBDC'; g.fill();
  rrect(g, 34, 34, W - 68, H - 68, 22); g.fillStyle = BACK_RED; g.fill(); g.save(); g.clip();
  g.strokeStyle = 'rgba(255,214,196,0.16)'; g.lineWidth = 2.2;
  for (let i = -H; i < W + H; i += 24) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + H, H); g.stroke(); g.beginPath(); g.moveTo(i + H, 0); g.lineTo(i, H); g.stroke(); }
  const vg = g.createRadialGradient(W / 2, H / 2, 40, W / 2, H / 2, W * 0.62);
  vg.addColorStop(0, 'rgba(255,170,150,0.10)'); vg.addColorStop(1, 'rgba(40,0,8,0.30)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
  g.restore();
  g.strokeStyle = '#C9A24E'; g.lineWidth = 3.5; rrect(g, 52, 52, W - 104, H - 104, 14); g.stroke();
  g.lineWidth = 1.5; rrect(g, 60, 60, W - 120, H - 120, 10); g.stroke();
  g.save(); g.translate(W / 2, H / 2);
  g.fillStyle = BACK_RED; g.beginPath(); g.ellipse(0, 0, 118, 150, 0, 0, Math.PI * 2); g.fill();
  g.lineWidth = 3.5; g.beginPath(); g.ellipse(0, 0, 118, 150, 0, 0, Math.PI * 2); g.stroke();
  g.lineWidth = 1.5; g.beginPath(); g.ellipse(0, 0, 104, 136, 0, 0, Math.PI * 2); g.stroke();
  g.fillStyle = '#C9A24E'; g.beginPath(); g.moveTo(0, -78); g.lineTo(52, 0); g.lineTo(0, 78); g.lineTo(-52, 0); g.closePath(); g.fill();
  g.fillStyle = BACK_RED; g.beginPath(); g.moveTo(0, -52); g.lineTo(34, 0); g.lineTo(0, 52); g.lineTo(-34, 0); g.closePath(); g.fill();
  g.restore();
});
const RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'], SUITS = ['♠', '♥', '♦', '♣'];
/** Plain generic faces (index + pips), portrait. */
const faceTex = (rank: string, suit: string) => canvasTex(360, 504, (g) => {
  const red = suit === '♥' || suit === '♦', col = red ? '#C42A2A' : '#1B1B1F';
  rrect(g, 0, 0, 360, 504, 18); g.fillStyle = '#FBF6EC'; g.fill();
  g.fillStyle = col; g.textAlign = 'center'; g.font = 'bold 70px "CS Palatino"'; g.fillText(rank, 50, 80);
  g.font = '58px "Segoe UI Symbol"'; g.fillText(suit, 50, 140);
  g.save(); g.translate(310, 424); g.rotate(Math.PI); g.font = 'bold 70px "CS Palatino"'; g.fillText(rank, 0, 0); g.font = '58px "Segoe UI Symbol"'; g.fillText(suit, 0, 60); g.restore();
  g.font = '170px "Segoe UI Symbol"'; g.fillText(suit, 180, 318);
});
const plainFace = () => canvasTex(512, 367, (g) => { rrect(g, 0, 0, 512, 367, 23); g.fillStyle = '#FBF6EC'; g.fill(); });
const feltTex = () => {
  const t = canvasTex(1024, 1024, (g) => {
    g.fillStyle = '#17543A'; g.fillRect(0, 0, 1024, 1024);
    const q = rng(7);
    for (let i = 0; i < 160000; i++) {
      const v = (q() - 0.5) * 60, a = q() * Math.PI, len = 2 + q() * 5;
      g.strokeStyle = `rgba(${128 + v},${140 + v},${130 + v},0.05)`; g.lineWidth = 0.8;
      const x = q() * 1024, y = q() * 1024; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len); g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 10); return t;
};

// ------------------------------------------------------------------------------------------------ camera
type Cam = {pos: THREE.Vector3; look: THREE.Vector3; fov: number};
/** A slow orbit (periodic over the loop), a push-in for the drop. */
const camAt = (t: number): Cam => {
  const w = (2 * Math.PI * t) / DUR;
  const az = (60 + 8 * (1 - Math.cos(w)) + 2.5 * Math.sin(2 * w)) * DEG;
  const el = (23 + 3 * Math.sin(w + 0.6) - 2 * Math.sin(0.6)) * DEG;
  // frame-0 hook: starts 25% closer and pushes out over 0.5 s; the same pull-in at the very end closes the loop
  const dist = 8.2 * (1 - 0.07 * bump(t, 10.5, 17.5) + 0.012 * Math.sin(2 * w) - 0.25 * (1 - S(t, 0, 0.5)) - 0.25 * S(t, DUR - 0.5, DUR));
  const look = new THREE.Vector3(0, 0.07, 0);
  return {pos: new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(look), look, fov: 21.2};
};
const SHIFT_X = 72 / 1080, SHIFT_Y = 75 / 1920;
const Rig: React.FC<{c: Cam}> = ({c}) => {
  const {camera, size} = useThree();
  const p = camera as THREE.PerspectiveCamera;
  p.fov = c.fov; p.near = 0.05; p.far = 200; p.position.copy(c.pos); p.lookAt(c.look);
  p.setViewOffset(size.width, size.height, SHIFT_X * size.width, SHIFT_Y * size.height, size.width, size.height);
  p.updateProjectionMatrix(); p.updateMatrixWorld();
  return null;
};
const Env: React.FC<{k: number}> = ({k}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
    scene.environmentIntensity = k;
  }, [gl, scene, k]);
  return null;
};

// ------------------------------------------------------------------------------------------------ 3D
const Table: React.FC<{t: number}> = ({t}) => {
  const geos = useMemo(() => Array.from({length: 52}, makeCardGeo), []);
  const back = useMemo(() => backTex(), []), face = useMemo(() => plainFace(), []), felt = useMemo(feltTex, []);
  const mats = useMemo(() => {
    const b = new THREE.MeshPhysicalMaterial({map: back, roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.28, alphaTest: 0.5});
    const f = new THREE.MeshStandardMaterial({map: face, roughness: 0.5, alphaTest: 0.5});
    return Array.from({length: 52}, (_, i) => [b, f, new THREE.MeshStandardMaterial({color: new THREE.Color('#EDE4D2').multiplyScalar(0.9 + 0.1 * ((i * 37) % 7) / 6), roughness: 0.75})]);
  }, [back, face]);
  const feltMat = useMemo(() => new THREE.MeshPhysicalMaterial({map: felt, color: '#FFFFFF', roughness: 1, sheen: 0.7, sheenRoughness: 0.5, sheenColor: new THREE.Color('#4E9C74')}), [felt]);
  const spot = useMemo(() => {
    const l = new THREE.SpotLight('#FFE2BC', 115, 0, 0.5, 0.9, 2);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.00008; l.shadow.normalBias = 0.0015; l.shadow.radius = 3;
    l.shadow.camera.near = 2; l.shadow.camera.far = 9;
    return l;
  }, []);
  spot.position.set(-1.1, 4.6, 1.9); spot.target.position.set(0, 0, 0); spot.target.updateMatrixWorld();
  const u = ((t % CYC) + CYC) % CYC;
  const poses = deckPoses(u);
  poses.forEach((p, i) => writeCard(geos[i], p));
  return (
    <group rotation={[0, DECK_YAW, 0]}>
      <primitive object={spot} /><primitive object={spot.target} />
      <directionalLight position={[2.6, 1.6, -3.4]} intensity={1.1} color={'#FFD7A8'} />
      <hemisphereLight args={['#F2E2CC', '#0A2219', 0.4]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={feltMat}><planeGeometry args={[30, 30]} /></mesh>
      {geos.map((g, i) => <mesh key={i} geometry={g} material={mats[i]} castShadow receiveShadow />)}
    </group>
  );
};

/** The wipe: a stream of cards flies across the lens, tumbling (faces and backs), with motion-blur ghosts. */
const Stream: React.FC<{t: number; c: Cam; aspect: number}> = ({t, c, aspect}) => {
  const back = useMemo(() => backTex(), []);
  const mats = useMemo(() => {
    const deck = SUITS.flatMap((s) => RANKS.map((r) => [r, s]));
    const b = new THREE.MeshStandardMaterial({map: back, roughness: 0.4, alphaTest: 0.5});
    const e = new THREE.MeshStandardMaterial({color: '#EDE4D2', roughness: 0.7});
    return deck.map(([r, s]) => [e, e, b, new THREE.MeshStandardMaterial({map: faceTex(r, s), roughness: 0.45, alphaTest: 0.5}), e, e]);
  }, [back]);
  const ghostMats = useMemo(() => mats.map((m) => m.map((x) => { const y = (x as THREE.MeshStandardMaterial).clone(); y.transparent = true; y.opacity = 0.17; y.depthWrite = false; y.alphaTest = 0.02; return y; })), [mats]);
  const cards = useMemo(() => { const q = rng(31); return Array.from({length: 52}, (_, i) => ({
    t0: TL.wipe[0] + 0.78 * (i / 51) + 0.05 * (q() - 0.5), d: 3.9 + 3.4 * q(), y0: -0.95 + 1.7 * ((i * 0.618) % 1), arc: 0.25 + 0.35 * q(),
    r0: [q() * 6.28, q() * 6.28, q() * 6.28], w: [(q() - 0.5) * 14, (q() - 0.5) * 6, (q() - 0.5) * 10], fly: 0.5 + 0.12 * q()})); }, []);
  if (t < TL.wipe[0] - 0.05 || t > TL.wipe[1] + 0.1) return null;
  const fwd = c.look.clone().sub(c.pos).normalize(), right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
  const up = new THREE.Vector3().crossVectors(right, fwd);
  const tf = Math.tan((c.fov * DEG) / 2);
  const at = (cd: typeof cards[0], tt: number) => {
    const s = (tt - cd.t0) / cd.fly;
    if (s < 0 || s > 1) return null;
    const hh = cd.d * tf, hw = hh * aspect;
    const x = lerp(-1.75 * hw, 1.75 * hw, s), y = hh * (cd.y0 + cd.arc * Math.sin(Math.PI * s) - 0.15 * s);
    const pos = c.pos.clone().addScaledVector(fwd, cd.d).addScaledVector(right, x).addScaledVector(up, y);
    const e = new THREE.Euler(cd.r0[0] + cd.w[0] * s, cd.r0[1] + cd.w[1] * s, cd.r0[2] + cd.w[2] * s);
    return {pos, e};
  };
  return (
    <group>
      {cards.map((cd, i) => {
        const main = at(cd, t);
        const ghosts = [-2, -1.2, -0.4, 0.4, 1.2, 2].map((k) => at(cd, t + k / 300));
        return (
          <group key={i}>
            {main && <mesh position={main.pos} rotation={main.e} material={mats[i]}><boxGeometry args={[CW, 0.004, L]} /></mesh>}
            {ghosts.map((g, k) => g && <mesh key={k} position={g.pos} rotation={g.e} material={ghostMats[i]}><boxGeometry args={[CW, 0.004, L]} /></mesh>)}
          </group>
        );
      })}
    </group>
  );
};

// ------------------------------------------------------------------------------------------------ 2D
const shadow = '0 2px 16px rgba(0,0,0,0.85), 0 0 3px rgba(0,0,0,0.55)';
/** Card-flip text: flips up into place (rotateX, a little overshoot) and flips away. windows: [in, out] seconds;
 * a window starting at 0 or ending at DUR spans the seam, so it neither flips in at 0 nor out at the end. */
const flipState = (t: number, wins: number[][], din = 0.34, dout = 0.2) => {
  for (const [a, b] of wins) {
    if (t < a || t >= b) continue;
    const pin = a <= 0 ? 1 : clamp01((t - a) / din), pout = b >= DUR ? 0 : clamp01((t - (b - dout)) / dout);
    const ang = pout > 0 ? 88 * pout * pout : -95 * (1 - easeOutBack(pin));
    return {o: Math.min(clamp01(pin * 3), 1 - pout * pout), ang};
  }
  return null;
};
const Flip: React.FC<{t: number; wins: number[][]; x: number; y: number; children: React.ReactNode; style?: React.CSSProperties; din?: number}> =
  ({t, wins, x, y, children, style, din}) => {
  const st = flipState(t, wins, din);
  if (!st || st.o <= 0.003) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) perspective(900px) rotateX(${st.ang}deg)`,
                 opacity: st.o, whiteSpace: 'nowrap', textShadow: shadow, lineHeight: 1.0, ...style}}>{children}</div>
  );
};
const Pow: React.FC<{r: Round | {mant: string; exp: number; approx: boolean}}> = ({r}) => (
  <span>{r.approx ? '~' : ''}{r.mant ? `${r.mant} × ` : ''}10<span style={{fontSize: '0.56em', position: 'relative', top: '-0.78em', marginLeft: '0.04em'}}>{r.exp}</span></span>
);
const hash = (a: number) => { let x = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16; return (x >>> 0) / 4294967296; };

const useFonts = () => {
  const [ok, setOk] = React.useState(false);
  const [h] = React.useState(() => delayRender('fonts', {timeoutInMilliseconds: 60000}));
  React.useEffect(() => {
    Promise.all([new FontFace(SERIF, `url(${staticFile('cs_palab.ttf')})`, {weight: '700'}).load(),
      new FontFace(SERIF, `url(${staticFile('cs_palai.ttf')})`, {style: 'italic'}).load(),
      new FontFace(SERIF, `url(${staticFile('cs_pala.ttf')})`).load(),
      new FontFace(SANSF, `url(${staticFile('cs_bahn.ttf')})`, {weight: '300 700'}).load()])
      .then((fs) => { fs.forEach((f) => document.fonts.add(f)); setOk(true); continueRender(h); })
      .catch((e) => cancelRender(e));
  }, [h]);
  return ok;
};

// ------------------------------------------------------------------------------------------------ the shot
export const CardShuffleReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const W = p.width, H = p.height, s = W / 1080, X = 470 * s;
  const fontsOk = useFonts();
  if (!fontsOk) return <AbsoluteFill style={{background: FELT_BG}} />;
  const c = camAt(t);
  const RT = TL.round_t, WIPE_OUT = 17.2, WIPE_IN = 17.4;

  // the digits block: 23 groups of three (the first is "80"), 4 groups per row
  const D = TL.digits, groups: string[] = [];
  for (let i = D.length; i > 0; i -= 3) groups.unshift(D.slice(Math.max(0, i - 3), i));
  const rows: string[][] = []; for (let i = 0; i < groups.length; i += 4) rows.push(groups.slice(i, i + 4));
  const blockSt = flipState(t, [[TL.spin, WIPE_OUT]], 0.4);
  const frame = Math.round(t * 60);
  let di = 0;
  const scrim = blockSt ? blockSt.o : 0;

  return (
    <AbsoluteFill style={{background: FELT_BG}}>
      <ThreeCanvas width={W} height={H} shadows="percentage" gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.95}}>
        <Env k={0.22} />
        <Rig c={c} />
        <Table t={t} />
      </ThreeCanvas>
      {/* lamp falloff: the far felt and the text bands sink into shadow */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 95% 46% at 44% 47%, rgba(4,14,10,0) 45%, rgba(4,14,10,0.3) 75%, rgba(3,10,7,0.62) 100%)'}} />
      <AbsoluteFill style={{opacity: scrim * 0.86, background: 'radial-gradient(ellipse 62% 24% at 44% 46%, rgba(5,16,12,0.92) 0%, rgba(5,16,12,0.8) 60%, rgba(5,16,12,0) 100%)'}} />

      {/* frame 0's three lines (always on, except the question during the payoff) */}
      <div style={{position: 'absolute', left: X, top: 282 * s, transform: 'translate(-50%,-50%)', fontFamily: SANSF, fontWeight: 400, fontSize: 31 * s,
                   letterSpacing: 6 * s, color: '#A9C4B4', whiteSpace: 'nowrap', textShadow: shadow}}>WAYS TO SHUFFLE 52 CARDS</div>
      <div style={{position: 'absolute', left: X, top: 392 * s, transform: 'translate(-50%,-50%)', fontFamily: SERIF, fontWeight: 700, fontSize: 158 * s,
                   color: GOLD, whiteSpace: 'nowrap', lineHeight: 1, textShadow: `0 0 34px rgba(233,196,106,0.35), ${shadow}`}}>52!</div>
      <Flip t={t} wins={[[0, 14.3], [WIPE_IN, DUR]]} x={X} y={515 * s} style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 74 * s, color: CREAM}}>Bigger or smaller?</Flip>
      <Flip t={t} wins={[[TL.payoff, WIPE_OUT]]} x={X} y={515 * s} style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 70 * s, color: CREAM}}>
        Bigger than <span style={{color: GOLD}}>all</span> of them.</Flip>

      {/* the challengers */}
      {ROUNDS.map((r, i) => {
        const wins = [[RT[i], i < 3 ? RT[i + 1] : TL.drop]];
        return (
          <React.Fragment key={r.n}>
            <Flip t={t} wins={wins} x={X} y={1222 * s} style={{fontFamily: SANSF, fontWeight: 600, fontSize: 32 * s, letterSpacing: 4 * s, color: '#D8E4DA'}}>
              <span style={{color: r.suit === '♥' || r.suit === '♦' ? RED : CREAM, fontFamily: 'Segoe UI Symbol', marginRight: 14 * s}}>{r.suit}</span>{r.name}</Flip>
            <Flip t={t} wins={wins} x={X} y={1318 * s} style={{fontFamily: SANSF, fontWeight: 600, fontSize: 104 * s, color: CREAM}}><Pow r={r} /></Flip>
          </React.Fragment>
        );
      })}

      {/* the four suit pips: one lights per round; at the payoff each shows its challenger's size */}
      <div style={{position: 'absolute', left: X, top: 1418 * s, transform: 'translate(-50%,-50%)', display: 'flex', gap: 34 * s, alignItems: 'center'}}>
        {ROUNDS.map((r, i) => {
          const lit = t >= RT[i] && t < WIPE_OUT ? S(t, RT[i], RT[i] + 0.25) * (1 - S(t, WIPE_OUT - 0.25, WIPE_OUT)) : 0;
          const ex = flipState(t, [[TL.payoff + 0.125 * i, WIPE_OUT]], 0.28);
          const red = r.suit === '♥' || r.suit === '♦';
          return (
            <div key={r.n} style={{display: 'flex', alignItems: 'center', gap: 8 * s}}>
              <span style={{fontFamily: 'Segoe UI Symbol', fontSize: 40 * s, color: red ? RED : CREAM, opacity: 0.32 + 0.68 * lit,
                            transform: `scale(${1 + 0.25 * bump(t, RT[i], RT[i] + 0.35)})`, textShadow: lit > 0.5 ? `0 0 14px ${red ? 'rgba(217,83,79,0.6)' : 'rgba(244,235,221,0.5)'}` : shadow}}>{r.suit}</span>
              {ex && <span style={{fontFamily: SANSF, fontWeight: 600, fontSize: 34 * s, color: CREAM, opacity: ex.o, textShadow: shadow,
                                   display: 'inline-block', transform: `perspective(600px) rotateX(${ex.ang}deg)`}}><Pow r={{mant: '', exp: r.exp, approx: false}} /></span>}
            </div>
          );
        })}
      </div>

      {/* 52!'s 68 digits: spin from 0:10, lock in 4 per 16th from the drop */}
      {blockSt && (
        <div style={{position: 'absolute', left: X, top: 912 * s, transform: `translate(-50%,-50%) perspective(1200px) rotateX(${blockSt.ang}deg)`,
                     opacity: blockSt.o, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 * s}}>
          {rows.map((row, ri) => (
            <div key={ri} style={{display: 'flex', gap: 22 * s}}>
              {row.map((gr, gi) => (
                <div key={gi} style={{display: 'flex'}}>
                  {gr.split('').map((ch) => {
                    const i = di++, lockT = TL.locks[Math.floor(i / TL.lock_per)], locked = t >= lockT;
                    const pop = locked ? 1 + 0.35 * Math.exp(-(t - lockT) * 14) : 1;
                    const shown = locked ? ch : String(Math.floor(hash(i * 7919 + frame * 31) * 10));
                    return (
                      <span key={i} style={{display: 'inline-block', width: 47 * s, textAlign: 'center', fontFamily: SANSF, fontWeight: 600, fontSize: 78 * s,
                                            color: locked ? GOLD : 'rgba(244,235,221,0.42)', transform: `scale(${pop})`,
                                            textShadow: locked ? `0 0 ${18 + 30 * (pop - 1)}px rgba(233,196,106,0.45), ${shadow}` : shadow}}>{shown}</span>
                    );
                  })}
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
      <Flip t={t} wins={[[TL.locks[TL.locks.length - 1] + 0.1, WIPE_OUT]]} x={X} y={1248 * s}
            style={{fontFamily: SANSF, fontWeight: 400, fontSize: 31 * s, letterSpacing: 4 * s, color: SAGE}}>
        68 DIGITS  ·  <span style={{color: GOLD, fontWeight: 600, letterSpacing: 0}}><Pow r={{mant: '≈ 8.07', exp: 67, approx: false}} /></span></Flip>
      <Flip t={t} wins={[[TL.cta, WIPE_OUT]]} x={X} y={1482 * s} style={{fontFamily: SANSF, fontWeight: 400, fontSize: 31 * s, color: CREAM}}>
        Has a shuffle ever repeated? <span style={{fontWeight: 600}}>Full video</span></Flip>

      {/* the wipe: a stream of cards in front of everything */}
      {t > TL.wipe[0] - 0.05 && t < TL.wipe[1] + 0.1 && (
        <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}} style={{position: 'absolute', inset: 0}}>
          <Env k={0.4} />
          <Rig c={c} />
          <directionalLight position={[-1.1, 4.6, 1.9]} intensity={1.3} color={'#FFE6C4'} />
          <Stream t={t} c={c} aspect={W / H} />
        </ThreeCanvas>
      )}
    </AbsoluteFill>
  );
};
