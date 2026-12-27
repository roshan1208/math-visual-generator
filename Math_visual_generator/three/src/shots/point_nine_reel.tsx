/** point_nine reel v2 hero (vertical 1080x1920): "Is 0.999… less than 1?" (REELS_PLANS #15 v2, planned blind 2026-12-23).
 * A bank vault; on a black plinth a steel rack between two bookends, "0" (left) and "1" (right), 1 m apart. Nine gold
 * plates (0.9) fill it except the last tenth, which glows cyan. Each nine drops 9 plates 10x thinner into 9 of the 10
 * slots left and the camera dives x10 into the last one. A real object sits in each gap (pencil, sand grain, hair, red
 * blood cell, bacterium, virus) until the plates squeeze it out. Near 1 nm the gold turns into atoms; the plates after
 * that are thinner than an atom, so they are drawn as light (maths, not metal), and a gold atom can't fit the last gap.
 * Then one long pull-back while the nines stream on, the seams melt, and the rack is one solid gold bar stamped "1".
 *
 * Self-similar rendering: the world (metres) is scaled by sc = U * 10^z about the "1" wall's top inner edge (X = 0, Y = 0),
 * so the current gap always sits in the same place and every number stays inside float precision. A plate of level L is
 * 10^-L m thick; plate k (0..8) sits at X = -(9.5 - k) * 10^-L * sc. Lights are directional / env (scale-free); the gap
 * light follows the open gap. Times come from the events (shots.json). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {Cam, Rig, project, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';

const U = 10;                                   // render units per metre at z = 0
const BG = '#06080C', CYAN = '#56E6FF', INK = '#F4F1EA', GOLD_UI = '#FFC65A';
const LAB = "Bahnschrift, 'Segoe UI Semibold', 'Segoe UI', sans-serif";
const BOX_H = 0.30, BOX_D = 0.20, WALL = 0.03, CLAMP = 3000;
const A_AU = 0.288e-9, A_FE = 0.248e-9;         // atom diameters (nearest-neighbour distance): gold, iron
const DROP = 0.22, STAG = 0.055;                // plate fall time, stagger between the 9 plates of a cascade
const FRENZY = 0.125, N_FRENZY = 24;            // after the atom: a cascade every 16th, too small to see

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const win = (t: number, a: number, b: number, f = 0.2) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const cl = (x: number) => Math.min(x, CLAMP);

/** Monotone cubic through knots (Fritsch-Carlson): the zoom never overshoots between levels. */
const monotone = (xs: number[], ys: number[]) => {
  const n = xs.length, d: number[] = [], m: number[] = [];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m.push(d[0]);
  for (let i = 1; i < n - 1; i++) m.push(d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2);
  m.push(d[n - 2]);
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const tau = 3 / Math.sqrt(s); m[i] = tau * a * d[i]; m[i + 1] = tau * b * d[i]; }
  }
  return (x: number) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0; while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], s = (x - xs[i]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * ys[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * ys[i + 1] + (s3 - s2) * h * m[i + 1];
  };
};

// ---------- the schedule (all from the events) ----------
type V = Record<string, number>;
/** Cascade start of level L (L = 1: the frame-0 plate; 2..10 named events; 11+ the frenzy after the atom). */
const cascadeAt = (v: V, L: number) => (L <= 1 ? -1 : L <= 10 ? v[`c${L}`] : v.back + FRENZY * (L - 11));
const landAt = (v: V, L: number, k: number) => {
  if (L === 1) return k < 8 ? -9 : 0;                                 // 8 plates already in; the 9th lands on frame 0
  if (L > 10) return cascadeAt(v, L) + 0.011 * k;
  return cascadeAt(v, L) + STAG * k;
};
const lastLevel = (v: V) => 10 + N_FRENZY;
/** Open gap (m) at time t: the slot between the last landed plate and the "1" wall. */
const openGap = (v: V, t: number) => {
  let g = 0.1;
  for (let L = 2; L <= lastLevel(v); L++) {
    let m = 0;
    for (let k = 0; k < 9; k++) if (landAt(v, L, k) <= t) m++;
    if (m === 0) break;
    g = Math.pow(10, -(L - 1)) - m * Math.pow(10, -L);
  }
  return g;
};
const zoomOf = (v: V) => monotone(
  [0, v.dive, v.c2, v.c3, v.c4, v.c5, v.c6, v.c7, v.c8, v.c9, v.atom, v.back, v.payoff, v.dur],
  [0.30, 0.36, 1.25, 2.25, 3.25, 4.25, 5.25, 6.25, 7.25, 8.25, 9.15, 9.3, 0.28, 0.20]);

// ---------- textures + environment ----------
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, r: () => number) => void, seed: number, srgb = true) => {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  draw(cv.getContext('2d')!, rng(seed));
  const t = new THREE.CanvasTexture(cv); t.anisotropy = 16;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

/** A dark vault for the reflections: a big warm softbox overhead, cool strips at the sides, a faint floor bounce. */
const VaultEnv: React.FC<{intensity: number}> = ({intensity}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const s = new THREE.Scene();
    const room = new THREE.Mesh(new THREE.BoxGeometry(40, 16, 40), new THREE.MeshBasicMaterial({color: '#07080B', side: THREE.BackSide}));
    s.add(room);
    const panel = (w: number, h: number, color: string, k: number, pos: [number, number, number], rot: [number, number, number]) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(color).multiplyScalar(k), side: THREE.DoubleSide}));
      m.position.set(...pos); m.rotation.set(...rot); s.add(m);
    };
    panel(22, 16, '#FFE2B8', 0.75, [0, 7.9, -4], [Math.PI / 2, 0, 0]);     // big overhead softbox (gold mirrors it: keep it below white)
    panel(8, 5, '#FFF0D8', 2.4, [3, 7.85, 2], [Math.PI / 2, 0, 0]);         // one brighter hot spot for a crisp highlight
    panel(30, 7, '#FFC880', 0.9, [0, 4, -19.9], [0, 0, 0]);                 // warm wall glow behind (what the plate tops mirror)
    panel(24, 5, '#FFE2B8', 1.1, [0, 2, 19.9], [0, Math.PI, 0]);            // soft fill from the camera side (plate fronts)
    panel(1.2, 12, '#A9D4FF', 6, [-19.9, 2, -4], [0, Math.PI / 2, 0]);      // cool side strips (edge highlights)
    panel(1.2, 12, '#A9D4FF', 5, [19.9, 2, 6], [0, -Math.PI / 2, 0]);
    panel(40, 40, '#3A2A18', 1.2, [0, -7.9, 0], [-Math.PI / 2, 0, 0]);      // warm floor bounce
    const pm = new THREE.PMREMGenerator(gl); const t = pm.fromScene(s, 0.02).texture; pm.dispose();
    return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = intensity;
  return null;
};

const useBrushed = () => React.useMemo(() => canvasTex(1024, 1024, (g, r) => {
  g.fillStyle = '#808080'; g.fillRect(0, 0, 1024, 1024);
  for (let n = 0; n < 2600; n++) {                       // fine brushed streaks along u
    const y = r() * 1024, a = 0.03 + r() * 0.08;
    g.strokeStyle = r() < 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`; g.lineWidth = 0.5 + r() * 1.4;
    g.beginPath(); g.moveTo(0, y); g.lineTo(1024, y + (r() - 0.5) * 6); g.stroke();
  }
}, 41, false), []);

const useStone = () => React.useMemo(() => {
  const t = canvasTex(1024, 1024, (g, r) => {
    g.fillStyle = '#121316'; g.fillRect(0, 0, 1024, 1024);
    for (let n = 0; n < 60; n++) {                         // faint marble veins
      g.strokeStyle = `rgba(190,180,165,${0.03 + r() * 0.06})`; g.lineWidth = 0.6 + r() * 2;
      g.beginPath(); let x = r() * 1024, y = r() * 1024; g.moveTo(x, y);
      for (let s = 0; s < 30; s++) { x += (r() - 0.3) * 50; y += (r() - 0.5) * 50; g.lineTo(x, y); }
      g.stroke();
    }
  }, 17);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3);
  return t;
}, []);

const useGlyph = (s: string) => React.useMemo(() => canvasTex(512, 512, (g) => {
  g.clearRect(0, 0, 512, 512);
  g.font = `700 440px Bahnschrift, 'Segoe UI', sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = 'rgba(255,230,170,1)'; g.shadowBlur = 30; g.fillStyle = '#FFFFFF'; g.fillText(s, 256, 276);
}, 3), [s]);

const useGapGlow = () => React.useMemo(() => canvasTex(16, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, 'rgba(86,230,255,0.0)'); gr.addColorStop(0.08, 'rgba(86,230,255,0.85)');
  gr.addColorStop(0.45, 'rgba(40,150,210,0.35)'); gr.addColorStop(1, 'rgba(10,40,80,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 16, 256);
}, 1), []);

const useCuticle = () => React.useMemo(() => {
  const t = canvasTex(512, 512, (g, r) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512);
    for (let row = 0; row < 26; row++) {                  // overlapping cuticle scales around the hair
      const y = row * 20 + r() * 6;
      g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2.2;
      g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= 512; x += 16) g.lineTo(x, y + Math.sin(x * 0.02 + row) * 5 + (r() - 0.5) * 3);
      g.stroke();
      g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, y + 3);
      for (let x = 0; x <= 512; x += 16) g.lineTo(x, y + 3 + Math.sin(x * 0.02 + row) * 5);
      g.stroke();
    }
  }, 9, false);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 60);
  return t;
}, []);

// ---------- geometry ----------
const CAP_H = 0.2, CAP_R = 0.09;
/** The rounded top of a plate: unit width (x -0.5..0.5), height CAP_H (y -CAP_H..0), depth 1 (z -0.5..0.5). */
const CAP = (() => {
  const s = new THREE.Shape();
  s.moveTo(-0.5, -CAP_H); s.lineTo(0.5, -CAP_H); s.lineTo(0.5, -CAP_R);
  s.quadraticCurveTo(0.5, 0, 0.5 - CAP_R, 0); s.lineTo(-0.5 + CAP_R, 0); s.quadraticCurveTo(-0.5, 0, -0.5, -CAP_R); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false, curveSegments: 10});
  g.translate(0, 0, -0.5);
  return g;
})();
const BOX = new THREE.BoxGeometry(1, 1, 1);
const ATOM = new THREE.IcosahedronGeometry(0.5, 2);
const BALL = new THREE.SphereGeometry(0.5, 96, 64);       // the one atom seen up close: no facets
const BAR = (() => { const g = new RoundedBoxGeometry(1.0, BOX_H, BOX_D, 6, 0.008); g.translate(0, -BOX_H / 2, 0); return g; })();

/** Red blood cell (Evans & Fung 1972 thickness profile, D = 7.82 um), unit = 1 um, axis along y. */
const RBC = (() => {
  const R = 3.91, pts: THREE.Vector2[] = [];
  const T = (x: number) => { const q = (x / R) ** 2; return Math.sqrt(Math.max(0, 1 - q)) * (0.81 + 7.83 * q - 4.39 * q * q); };
  for (let i = 0; i <= 48; i++) { const x = R * Math.sin((i / 48) * Math.PI / 2); pts.push(new THREE.Vector2(x, -T(x) / 2)); }
  for (let i = 47; i >= 0; i--) { const x = pts[i].x; pts.push(new THREE.Vector2(x, T(x) / 2)); }
  pts[0].x = 0.0001; pts[pts.length - 1].x = 0.0001;
  const g = new THREE.LatheGeometry(pts, 96); g.computeVertexNormals();
  return g;
})();

/** A sand grain: a lumpy quartz-like pebble, unit radius 1. */
const GRAIN = (() => {
  const g = new THREE.IcosahedronGeometry(1, 5), p = g.attributes.position, R = rng(5);
  const bumps = Array.from({length: 9}, () => [v3(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), 0.08 + R() * 0.16] as const);
  const q = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    q.fromBufferAttribute(p, i).normalize();
    let s = 1 - 0.12 * Math.abs(q.y) + 0.1 * q.x;
    for (const [d, a] of bumps) s -= a * Math.max(0, q.dot(d) - 0.55) * 2.2;   // flat-ish facets
    s += 0.025 * Math.sin(q.x * 17 + q.y * 11) * Math.cos(q.z * 13);
    q.multiplyScalar(s); p.setXYZ(i, q.x, q.y, q.z);
  }
  g.computeVertexNormals();
  return g;
})();

// ---------- materials ----------
const useMats = () => {
  const brushed = useBrushed(), stone = useStone(), cut = useCuticle();
  return React.useMemo(() => ({
    gold: new THREE.MeshPhysicalMaterial({color: new THREE.Color(1.0, 0.77, 0.34), metalness: 1, roughness: 0.42,
      roughnessMap: brushed, clearcoat: 0.25, clearcoatRoughness: 0.12}),
    goldAtom: new THREE.MeshPhysicalMaterial({color: new THREE.Color(1.0, 0.72, 0.30), metalness: 1, roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.1}),
    steel: new THREE.MeshPhysicalMaterial({color: new THREE.Color(0.42, 0.44, 0.48), metalness: 1, roughness: 0.3, roughnessMap: brushed}),
    steelAtom: new THREE.MeshPhysicalMaterial({color: new THREE.Color(0.62, 0.68, 0.78), metalness: 0.85, roughness: 0.3, clearcoat: 0.6}),
    stone: new THREE.MeshPhysicalMaterial({map: stone, color: '#8A8A8A', roughness: 0.75, clearcoat: 0.15, clearcoatRoughness: 0.4}),
    floor: new THREE.MeshPhysicalMaterial({color: '#0D0F13', roughness: 0.35, metalness: 0.2, clearcoat: 0.5}),
    wall: new THREE.MeshStandardMaterial({color: '#15181E', roughness: 0.55, metalness: 0.7, roughnessMap: brushed}),
    door: new THREE.MeshPhysicalMaterial({color: new THREE.Color(0.55, 0.57, 0.6), metalness: 1, roughness: 0.22, roughnessMap: brushed}),
    sheet: new THREE.MeshBasicMaterial({color: new THREE.Color('#FFB84A').multiplyScalar(0.8), transparent: true, opacity: 0.1,
      blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}),
    seam: new THREE.MeshBasicMaterial({color: new THREE.Color('#FFE2A0').multiplyScalar(2.2), transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}),
    paint: new THREE.MeshPhysicalMaterial({color: '#D99A00', roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.3}),
    wood: new THREE.MeshStandardMaterial({color: '#B98650', roughness: 0.8}),
    lead: new THREE.MeshPhysicalMaterial({color: '#2B2B2E', roughness: 0.35, metalness: 0.6}),
    sand: new THREE.MeshPhysicalMaterial({color: '#B98F55', roughness: 0.45, clearcoat: 0.3, clearcoatRoughness: 0.4, sheen: 0.25, sheenColor: new THREE.Color('#FFE2B0')}),
    hair: new THREE.MeshPhysicalMaterial({color: '#3A2416', roughness: 0.38, clearcoat: 0.8, clearcoatRoughness: 0.2, bumpMap: cut, bumpScale: 1.2}),
    rbc: new THREE.MeshPhysicalMaterial({color: '#B0141C', roughness: 0.36, clearcoat: 0.5, clearcoatRoughness: 0.25, sheen: 0.5, sheenColor: new THREE.Color('#FF6A6A')}),
    bact: new THREE.MeshPhysicalMaterial({color: '#7CC79A', roughness: 0.45, clearcoat: 0.4, transparent: true, opacity: 0.94}),
    flag: new THREE.MeshStandardMaterial({color: '#B8E6C8', roughness: 0.6}),
    virus: new THREE.MeshPhysicalMaterial({color: '#AEB9C4', roughness: 0.5, clearcoat: 0.3}),
    spike: new THREE.MeshPhysicalMaterial({color: '#D8464A', roughness: 0.4, clearcoat: 0.4}),
  }), [brushed, stone, cut]);
};
type Mats = ReturnType<typeof useMats>;

// ---------- the plates ----------
const Plate: React.FC<{x: number; y: number; w: number; h: number; d: number; mat: THREE.Material; squash?: number}> = ({x, y, w, h, d, mat, squash = 0}) => {
  const ww = 0.965 * w, capH = Math.min(CAP_H * w, h);
  return (
    <group position={[x, y, 0]} scale={[1 + 0.04 * squash, 1 - 0.06 * squash, 1]}>
      <mesh geometry={CAP} material={mat} scale={[ww, w, d]} castShadow receiveShadow />
      {h > capH && <mesh geometry={BOX} material={mat} scale={[ww, h - capH, d]} position={[0, -capH - (h - capH) / 2, 0]} castShadow receiveShadow />}
    </group>
  );
};

const Plates: React.FC<{t: number; v: V; sc: number; m: Mats; fused: number; heat: number}> = ({t, v, sc, m, fused, heat}) => {
  if (fused >= 1) return null;
  const out: React.ReactNode[] = [];
  const h = cl(BOX_H * sc), d = cl(BOX_D * sc);
  for (let L = 1; L <= lastLevel(v); L++) {
    const w = Math.pow(10, -L) * sc;
    if (w < 0.03) break;                                   // smaller than ~1/1000 of the frame: invisible
    if (w > 4000) continue;                                // far off-frame to the left
    for (let k = 0; k < 9; k++) {
      const tk = landAt(v, L, k);
      const fall = L > 10 ? 0.12 : DROP;
      if (t < tk - fall) continue;
      const q = clamp01((tk - t) / fall);
      const y = q * q * (L === 1 ? 30 : 16 * w);           // gravity-like: falls fast into the slot
      const sq = pulse(t, tk, 0.06) * (t >= tk ? 1 : 0);
      const x = -(9.5 - k) * w;
      out.push(<Plate key={`${L}-${k}`} x={x} y={y} w={w} h={L > 9 ? Math.min(h, 5 * w) : h} d={d} mat={L >= 10 ? m.sheet : m.gold} squash={sq} />);
      if (heat > 0.01 && w > 0.08 && k < 8 && t >= tk)    // the seams heat up before they melt (payoff)
        out.push(<mesh key={`s${L}-${k}`} geometry={BOX} material={m.seam} position={[x + w / 2, 0.002 * w, 0]} scale={[0.05 * w, 0.02 * w, d]} />);
    }
  }
  m.seam.opacity = heat;
  return <>{out}</>;
};

/** Landing flashes and a few sparks at each plate's top edge. */
const Flashes: React.FC<{t: number; v: V; sc: number}> = ({t, v, sc}) => {
  const out: React.ReactNode[] = [];
  for (let L = 1; L <= 10; L++) {
    const w = Math.pow(10, -L) * sc;
    if (w < 0.08 || w > 400) continue;
    for (let k = 0; k < 9; k++) {
      const tk = landAt(v, L, k), o = pulse(t, tk, 0.09) * (t >= tk ? 1 : 0);
      if (o < 0.02) continue;
      out.push(<sprite key={`${L}-${k}`} position={[-(9.5 - k) * w, 0.05 * w, 0.3 * w]} scale={[3.2 * w, 1.6 * w, 1]}>
        <spriteMaterial map={glowTex()} color={L >= 10 ? '#FFE3A0' : '#FFE9C2'} transparent opacity={0.9 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </sprite>);
    }
  }
  return <>{out}</>;
};

let _glow: THREE.Texture | null = null;
const glowTex = () => {
  if (_glow) return _glow;
  _glow = canvasTex(256, 256, (g) => {
    const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, 'rgba(255,255,255,0.5)');
    gr.addColorStop(0.55, 'rgba(255,255,255,0.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }, 1, false);
  return _glow;
};

// ---------- atoms (the surfaces near the gap, once a plate is only a few nm thick) ----------
const MAX_ATOMS = 4000;
const Atoms: React.FC<{z: number; sc: number; gold: THREE.Material; steel: THREE.Material; edge: number; look: THREE.Vector3}> = ({z, sc, gold, steel, edge, look}) => {
  const meshes = React.useMemo(() => [gold, steel].map((mat) => {
    const mesh = new THREE.InstancedMesh(ATOM, mat, MAX_ATOMS); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; return mesh;
  }), [gold, steel]);
  const fa = smooth((z - 8.3) / 0.8);
  if (fa < 0.01) return null;
  const dummy = new THREE.Object3D();
  const fill = (mesh: THREE.InstancedMesh, a: number, x0: number, dir: number, xSpan: number) => {
    let n = 0;
    const zr = Math.min(80, Math.max(8, a * 26));
    const fall = (x: number, y: number, zz: number) => smooth((1 - Math.hypot((x - look.x) / 26, (zz - look.z) / zr, y / 30)) / 0.35);
    const put = (x: number, y: number, zz: number) => {
      if (n >= MAX_ATOMS) return;
      const s = a * fa * fall(x, y, zz);
      if (s < 0.02 * a) return;
      dummy.position.set(x, y, zz); dummy.scale.setScalar(s); dummy.updateMatrix(); mesh.setMatrixAt(n++, dummy.matrix);
    };
    const half = Math.ceil(zr / (a * 0.866));
    for (let j = -half; j <= half; j++) {
      const zz = j * a * 0.866, off = (j & 1) * 0.5 * a;
      for (let i = 0; i * a < xSpan; i++) put(x0 + dir * ((i + 0.5) * a + off), -0.15 * a, zz);        // top surface
      for (let r = 1; r <= 6; r++) put(x0 + dir * 0.5 * a, -0.15 * a - r * a * 0.866, zz + ((r & 1) ? 0.5 * a : 0));   // the face into the gap
    }
    mesh.count = n; mesh.instanceMatrix.needsUpdate = true;
  };
  fill(meshes[0], A_AU * sc, edge, -1, 30);
  fill(meshes[1], A_FE * sc, 0, 1, 12);
  return <><primitive object={meshes[0]} /><primitive object={meshes[1]} /></>;
};

// ---------- the objects in the gaps ----------
type Obj = {n: number; size: number; label: string; word: string};
/** gap n (10^-n m) holds this object; size = its width across the gap (m). Checked in reel/verify.py. */
export const OBJECTS: Obj[] = [
  {n: 2, size: 0.007, label: 'A PENCIL FITS', word: 'PENCIL'},
  {n: 3, size: 0.0007, label: 'A GRAIN OF SAND FITS', word: 'SAND'},
  {n: 4, size: 0.00007, label: 'A HAIR FITS', word: 'HAIR'},
  {n: 5, size: 7.8e-6, label: 'A BLOOD CELL FITS', word: 'BLOOD CELL'},
  {n: 6, size: 0.5e-6, label: 'A BACTERIUM FITS', word: 'BACTERIUM'},
  {n: 7, size: 70e-9, label: 'A VIRUS FITS', word: 'VIRUS'},
];

const Pencil: React.FC<{s: number; m: Mats}> = ({s, m}) => {     // s = width across flats (units)
  const R = s / 2 / Math.cos(Math.PI / 6), L = cl(25 * s);
  return <group rotation-x={Math.PI / 2}>
    <mesh material={m.paint} position={[0, -L / 2, 0]} castShadow><cylinderGeometry args={[R, R, L, 6, 1]} /></mesh>
    <mesh material={m.wood} position={[0, 1.4 * s, 0]} castShadow><cylinderGeometry args={[0.18 * s, R * 0.98, 2.8 * s, 6, 1]} /></mesh>
    <mesh material={m.lead} position={[0, 3.05 * s, 0]} castShadow><cylinderGeometry args={[0.01 * s, 0.18 * s, 0.5 * s, 16, 1]} /></mesh>
  </group>;
};
const Hair: React.FC<{s: number; m: Mats}> = ({s, m}) => {
  const L = cl(200 * s);
  return <mesh material={m.hair} rotation-x={Math.PI / 2} position={[0, 0, -L / 2 + 6 * s]} castShadow><cylinderGeometry args={[s / 2, s / 2, L, 48, 1]} /></mesh>;
};
const Bacterium: React.FC<{s: number; m: Mats; t: number}> = ({s, m, t}) => {
  const flag = React.useMemo(() => [0, 1, 2].map((i) => {
    const pts = Array.from({length: 40}, (_, j) => { const u = j / 39; return v3(0.12 * Math.cos(u * 14 + i * 2), 0.12 * Math.sin(u * 14 + i * 2) + (i - 1) * 0.25, -2 - u * 2.2); });
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.02, 6, false);
  }), []);
  return <group scale={s} rotation-z={0.15 * Math.sin(t * 2)}>
    <mesh material={m.bact} rotation-x={Math.PI / 2} castShadow><capsuleGeometry args={[0.5, 3, 16, 48]} /></mesh>
    {flag.map((g, i) => <mesh key={i} geometry={g} material={m.flag} rotation-z={t * 6 + i} />)}
  </group>;
};
const Virus: React.FC<{s: number; m: Mats}> = ({s, m}) => {
  const dirs = React.useMemo(() => {
    const N = 90, out: THREE.Vector3[] = [];
    for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + 0.5) / N, r = Math.sqrt(1 - y * y), a = i * 2.39996; out.push(v3(Math.cos(a) * r, y, Math.sin(a) * r)); }
    return out;
  }, []);
  const up = v3(0, 1, 0);
  return <group scale={s / 2}>
    <mesh material={m.virus} castShadow><icosahedronGeometry args={[0.72, 4]} /></mesh>
    {dirs.map((d, i) => <group key={i} position={d.clone().multiplyScalar(0.72)} quaternion={new THREE.Quaternion().setFromUnitVectors(up, d)}>
      <mesh material={m.spike} position={[0, 0.11, 0]}><cylinderGeometry args={[0.025, 0.035, 0.22, 8]} /></mesh>
      <mesh material={m.spike} position={[0, 0.24, 0]}><sphereGeometry args={[0.06, 12, 8]} /></mesh>
    </group>)}
  </group>;
};

const ObjectInGap: React.FC<{o: Obj; t: number; v: V; sc: number; m: Mats}> = ({o, t, v, sc, m}) => {
  const tin = cascadeAt(v, o.n) + 0.3, tout = cascadeAt(v, o.n + 1) + 0.12;
  if (t < tin - 0.4 || t > tout + 0.45) return null;
  const gap = Math.pow(10, -o.n) * sc, s = o.size * sc;
  const arrive = smoother((t - tin + 0.4) / 0.4);
  const push = smooth((t - tout) / 0.4);
  const x = -gap / 2 + push * gap * 0.3;
  const yRest = o.n === 5 ? -0.08 * gap : -0.62 * s;
  const y = yRest + (1 - arrive) * 1.6 * gap + push * push * 7 * gap;
  const z = o.n === 5 ? 0.15 * gap : 0.25 * gap;
  const spin = push * 1.6, sway = Math.sin(t * 1.7 + o.n) * 0.08;
  const obj = o.n === 2 ? <Pencil s={s} m={m} /> : o.n === 3 ? <mesh geometry={GRAIN} material={m.sand} scale={s / 2} castShadow /> :
    o.n === 4 ? <Hair s={s} m={m} /> : o.n === 5 ? <mesh geometry={RBC} material={m.rbc} scale={s / 7.82} rotation-x={Math.PI / 2 - 0.25} castShadow /> :
    o.n === 6 ? <Bacterium s={s} m={m} t={t} /> : <Virus s={s} m={m} />;
  if (push >= 0.999) return null;
  return <group position={[x, y, z - push * 1.5 * gap]} rotation={[spin * 0.7 + sway * 0.3, sway + (o.n === 3 ? t * 0.4 : 0), spin]}>{obj}</group>;
};

/** The last try: a gold atom drops onto the slot that is now thinner than it, bounces, and stays on top. */
const LastAtom: React.FC<{t: number; v: V; sc: number; mat: THREE.Material}> = ({t, v, sc, mat}) => {
  const t0 = v.atom + 0.5, a = A_AU * sc, gap = 1e-10 * sc;
  if (t < t0 - 0.35 || t > v.back + 0.8) return null;
  const q = (t - t0);
  let y: number;
  if (q < 0) y = a * 0.42 + (q / -0.35) ** 2 * 4 * a;          // falling
  else { const b = [0.28, 0.16, 0.08], h = [0.55, 0.18, 0.05]; let tt = q, i = 0; y = a * 0.42;
    while (i < 3 && tt > b[i]) { tt -= b[i]; i++; }
    if (i < 3) y += h[i] * a * 4 * (tt / b[i]) * (1 - tt / b[i]); }
  const away = smooth((t - v.back) / 0.6);
  return <mesh geometry={BALL} material={mat} position={[-gap / 2, y + away * 3 * a, 1.0 + away * 2 * a]} scale={a} castShadow />;
};

// ---------- the vault ----------
const Vault: React.FC<{sc: number; m: Mats; doorOpen: number; flood: number}> = ({sc, m, doorOpen, flood}) => {
  if (sc > 400) return null;
  const s = sc;
  return <group scale={s}>
    {/* plinth + rack base + bookends */}
    <mesh material={m.stone} position={[-0.5, -0.79, 0]} castShadow receiveShadow><boxGeometry args={[1.5, 0.9, 0.62]} /></mesh>
    <mesh material={m.steel} position={[-0.5, -0.32, 0]} castShadow receiveShadow><boxGeometry args={[1.0 + 2 * WALL + 0.04, 0.04, BOX_D + 0.06]} /></mesh>
    <mesh material={m.floor} rotation-x={-Math.PI / 2} position={[0, -1.24, 0]} receiveShadow><planeGeometry args={[30, 30]} /></mesh>
    {/* back wall with panel seams and lamp strips */}
    <mesh material={m.wall} position={[0, 1.5, -3.6]} receiveShadow><planeGeometry args={[30, 6]} /></mesh>
    {[-6, -4, -2, 0, 2, 4, 6].map((x) => <mesh key={x} position={[x + 0.7, 1.5, -3.59]}><planeGeometry args={[0.03, 6]} />
      <meshBasicMaterial color="#05060A" /></mesh>)}
    {[-5.2, 2.2].map((x) => <mesh key={`l${x}`} position={[x, 2.9, -3.58]}><planeGeometry args={[1.6, 0.05]} />
      <meshBasicMaterial color={new THREE.Color('#FFD7A0').multiplyScalar(2.2)} toneMapped={false} /></mesh>)}
    {/* the round vault door, hinged on its right edge; bright light behind it at the payoff */}
    <mesh position={[-1.9, 0.35, -3.62]}><circleGeometry args={[1.32, 96]} />
      <meshBasicMaterial color={new THREE.Color('#FFD89A').multiplyScalar(0.15 + 2.6 * flood)} toneMapped={false} /></mesh>
    <mesh position={[-1.9, 0.35, -3.58]} material={m.steel}><torusGeometry args={[1.38, 0.08, 16, 120]} /></mesh>
    <group position={[-1.9 + 1.32, 0.35, -3.45]} rotation-y={-1.25 * doorOpen}>
      <group position={[-1.32, 0, 0]}>
        <mesh material={m.door} rotation-x={Math.PI / 2} castShadow><cylinderGeometry args={[1.3, 1.3, 0.24, 96]} /></mesh>
        <mesh material={m.steel} position={[0, 0, 0.13]}><torusGeometry args={[1.0, 0.05, 12, 96]} /></mesh>
        <mesh material={m.steel} position={[0, 0, 0.13]}><torusGeometry args={[0.55, 0.04, 12, 72]} /></mesh>
        {Array.from({length: 24}, (_, i) => { const a = (i / 24) * Math.PI * 2; return (
          <mesh key={i} material={m.steel} position={[1.15 * Math.cos(a), 1.15 * Math.sin(a), 0.13]} rotation-x={Math.PI / 2}>
            <cylinderGeometry args={[0.045, 0.045, 0.06, 16]} /></mesh>); })}
        {[0, 1, 2].map((i) => <mesh key={`s${i}`} material={m.steel} position={[0, 0, 0.2]} rotation-z={i * Math.PI / 3}>
          <boxGeometry args={[1.0, 0.06, 0.06]} /></mesh>)}
        <mesh material={m.steel} position={[0, 0, 0.22]} rotation-x={Math.PI / 2}><cylinderGeometry args={[0.16, 0.16, 0.1, 32]} /></mesh>
      </group>
    </group>
    {/* side walls fade into the dark */}
    <mesh material={m.wall} position={[4.5, 1.5, 0]} rotation-y={-Math.PI / 2}><planeGeometry args={[12, 6]} /></mesh>
    <mesh material={m.wall} position={[-6.5, 1.5, 0]} rotation-y={Math.PI / 2}><planeGeometry args={[12, 6]} /></mesh>
  </group>;
};

/** The two bookends ("0" left, "1" right, the right one at X = 0) and, at the payoff, the fused bar. */
const Rack: React.FC<{sc: number; m: Mats; fused: number}> = ({sc, m, fused}) => {
  const h = cl(BOX_H * sc), d = cl((BOX_D + 0.03) * sc), w = cl(WALL * sc);
  const left = -1 * sc;
  return <>
    <mesh material={m.steel} position={[w / 2, -h / 2 + 0.0001 * sc, 0]} scale={[w, h, d]} geometry={BOX} castShadow receiveShadow />
    {sc < 4000 && <mesh material={m.steel} position={[left - w / 2, -h / 2, 0]} scale={[w, h, d]} geometry={BOX} castShadow receiveShadow />}
    {fused > 0 && sc < 4000 && <mesh geometry={BAR} material={m.gold} position={[-0.5 * sc, 0, 0]} scale={sc} castShadow receiveShadow />}
  </>;
};

/** The stamped "1" inlay on the fused bar's front face. */
const Stamp: React.FC<{sc: number; t: number; v: V}> = ({sc, t, v}) => {
  const tex = useGlyph('1');
  const t0 = v.payoff + 0.18, k = smooth((t - t0) / 0.12);
  if (k <= 0) return null;
  const s = (1 + 0.5 * (1 - k)) * 0.3 * sc, glow = 1.05 + 1.8 * pulse(t, t0, 0.35);
  return <mesh position={[-0.5 * sc, -0.15 * sc, (BOX_D / 2 + 0.001) * sc]} scale={[s, s, 1]}>
    <planeGeometry args={[1, 1]} />
    <meshBasicMaterial map={tex} color={new THREE.Color('#FFE7B0').multiplyScalar(glow)} transparent opacity={k} depthWrite={false} toneMapped={false} />
  </mesh>;
};

/** The open gap's cyan glow: a soft light curtain inside it and a point light that rims whatever sits in it. */
const GapGlow: React.FC<{gap: number; sc: number; o: number}> = ({gap, sc, o}) => {
  const tex = useGapGlow();
  const g = gap * sc;
  if (g < 0.05 || o < 0.01) return null;
  const depth = Math.min(cl(BOX_H * sc), 6 * g), d = Math.min(cl(BOX_D * sc), 200);
  return <>
    <mesh position={[-g / 2, -depth / 2, 0]} scale={[g * 0.96, depth, d]}>
      <boxGeometry args={[1, 1, 1]} />
      <meshBasicMaterial map={tex} color={new THREE.Color(CYAN).multiplyScalar(1.3)} transparent opacity={0.55 * o} blending={THREE.AdditiveBlending}
        depthWrite={false} toneMapped={false} side={THREE.FrontSide} />
    </mesh>
    <pointLight color={CYAN} intensity={5 * o} distance={g * 7} decay={0} position={[-g / 2, -0.45 * g, 0.25 * g]} />
  </>;
};

const Key: React.FC<{look: THREE.Vector3; flood: number}> = ({look, flood}) => {
  const key = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#FFE4BC', 2.6);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03; l.shadow.radius = 4;
    const c = l.shadow.camera as THREE.OrthographicCamera; c.left = -60; c.right = 60; c.top = 60; c.bottom = -60; c.near = 1; c.far = 600;
    return l;
  }, []);
  key.position.copy(look).add(v3(-90, 220, 120)); key.target.position.copy(look); key.target.updateMatrixWorld();
  key.intensity = 3.0 + 2.0 * flood;
  return <>
    <primitive object={key} /><primitive object={key.target} />
    <directionalLight color="#8EC7FF" intensity={0.55} position={[look.x + 200, look.y + 60, look.z - 160]} />
    <directionalLight color="#FFC98A" intensity={4.5 * flood} position={[look.x - 40, look.y + 40, look.z - 200]} />
  </>;
};

// ---------- camera ----------
type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: v3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look), look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
// wide: the rack spans X -20..0 at z = 0.3 (sc ~ 20)
const WIDE0: CP = {look: v3(-9.8, -3.0, 0), dist: 66, az: 66, el: 21, fov: 40};
const WIDE1: CP = {look: v3(-9.2, -2.6, 0), dist: 61, az: 69, el: 24, fov: 40};
const DIVE: CP = {look: v3(-5.0, -1.0, 2.0), dist: 42, az: 86, el: 62, fov: 40};
const DEEP: CP = {look: v3(-0.6, 3.5, 1.0), dist: 24, az: 80, el: 30, fov: 40};
const END0: CP = {look: v3(-9.4, -3.0, 0), dist: 56, az: 74, el: 18, fov: 40};
const END1: CP = {look: v3(-9.6, -2.9, 0), dist: 53, az: 68, el: 20, fov: 40};

const Label: React.FC<{text: string; word: string; o: number; k: number; x: number; y: number}> = ({text, word, o, k, x, y}) => {
  if (o < 0.01) return null;
  const parts = text.split(word);
  return <div style={{position: 'absolute', left: x * k, top: y * k, transform: `translate(-50%,-50%) translateY(${(1 - o) * 18 * k}px)`, opacity: o,
    fontFamily: LAB, fontWeight: 700, fontSize: 66 * k, letterSpacing: 1.5 * k, color: INK, whiteSpace: 'nowrap',
    textShadow: `0 ${3 * k}px ${14 * k}px rgba(0,0,0,0.95), 0 0 ${34 * k}px rgba(0,0,0,0.75)`}}>
    {parts[0]}<span style={{color: CYAN}}>{word}</span>{parts[1]}
  </div>;
};

export const PointNineReel: React.FC<HeroCtx> = ({p, t, k, vars}) => {
  const v = vars as V;
  const W = p.width, H = p.height;
  const m = useMats();
  const zf = React.useMemo(() => zoomOf(v), [v.c2, v.back, v.payoff, v.dur]);   // eslint-disable-line react-hooks/exhaustive-deps

  const z = zf(t), sc = U * Math.pow(10, z);
  const gap = openGap(v, t);

  // ---- camera: wide -> dive rig (1 s) -> deep rig near the atoms -> long pull-back to the hero angle -> slow arc
  let cp = mixCP(WIDE0, WIDE1, smooth(t / v.dive));
  cp = mixCP(cp, DIVE, smoother((t - v.dive) / (v.c2 - v.dive)));
  cp = mixCP(cp, DEEP, smoother((t - v.c9) / (v.atom - v.c9)));
  cp = mixCP(cp, END0, smoother((t - v.back - 0.4) / (v.payoff - v.back - 0.4)));
  cp = mixCP(cp, END1, smooth((t - v.payoff) / (v.dur - v.payoff)));
  // a small jolt when each cascade lands
  let jolt = 0;
  for (let L = 2; L <= 10; L++) jolt += pulse(t, cascadeAt(v, L) + 8 * STAG, 0.1) * (t >= cascadeAt(v, L) + 8 * STAG ? 1 : 0);
  jolt += pulse(t, 0, 0.12) * 1.4 + pulse(t, v.payoff, 0.18) * (t >= v.payoff ? 1.6 : 0);
  cp = {...cp, look: cp.look.clone().add(v3(0, -0.22 * jolt * Math.cos(t * 70), 0)), dist: cp.dist * (1 + 0.012 * jolt)};
  const cam = camOf(cp);

  // ---- payoff: seams heat, flash, one solid bar, the "1" stamp, the vault door swings open
  const heat = smooth((t - v.payoff + 0.8) / 0.75) * (1 - smooth((t - v.payoff) / 0.15));
  const fused = t >= v.payoff ? 1 : 0;
  const doorOpen = smoother((t - v.payoff - 0.1) / 1.4), flood = smooth((t - v.payoff) / 0.8);
  // the glow dims while each cascade fills its gap (and the box is never seen edge-on mid-fill), then relights in the new gap
  let filling = 0;
  for (let L = 2; L <= 10; L++) filling = Math.max(filling, win(t, cascadeAt(v, L) - 0.05, cascadeAt(v, L) + 8 * STAG + 0.05, 0.08));
  const gapO = (1 - smooth((t - v.back) / 0.8)) * (1 - 0.85 * filling);

  // ---- labels: the object in the gap, "0" and "1" on the bookends
  const obj = OBJECTS.find((o) => t >= cascadeAt(v, o.n) + 0.15 && t < cascadeAt(v, o.n + 1) + 0.3);
  const objO = obj ? win(t, cascadeAt(v, obj.n) + 0.25, cascadeAt(v, obj.n + 1) + 0.15, 0.12) : 0;
  const atomO = win(t, v.atom + 0.45, v.back + 0.1, 0.2);
  const endsO = win(t, v.tag, v.dive + 0.25, 0.18) + smooth((t - v.payoff - 0.7) / 0.4);
  const p0 = project(v3(-1.0 * sc - WALL * sc / 2, 0.035 * sc, 0), cam, W, H), p1 = project(v3(WALL * sc / 2, 0.035 * sc, 0), cam, W, H);
  const burst = pulse(t, v.payoff, 0.35) * smooth((t - v.payoff + 0.03) / 0.05);
  const pb = project(v3(-0.5 * sc, 0, 0), cam, W, H);

  return (
    <AbsoluteFill style={{background: BG}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0 + 0.3 * flood}}>
        <color attach="background" args={[BG]} />
        <fog attach="fog" args={[BG, 140, 520]} />
        <VaultEnv intensity={1.0 + 0.9 * flood} />
        <Rig cam={cam} />
        <Key look={cam.look} flood={flood} />
        <Vault sc={sc} m={m} doorOpen={doorOpen} flood={flood} />
        <Rack sc={sc} m={m} fused={fused} />
        <Plates t={t} v={v} sc={sc} m={m} fused={fused} heat={heat} />
        <Flashes t={t} v={v} sc={sc} />
        <GapGlow gap={gap} sc={sc} o={gapO} />
        <Atoms z={z} sc={sc} gold={m.goldAtom} steel={m.steelAtom} edge={-Math.max(gap, 1e-9) * sc} look={cam.look} />
        <LastAtom t={t} v={v} sc={sc} mat={m.goldAtom} />
        {OBJECTS.map((o) => <ObjectInGap key={o.n} o={o} t={t} v={v} sc={sc} m={m} />)}
        <Stamp sc={sc} t={t} v={v} />
        {t > v.payoff + 0.3 && t < v.payoff + 1.6 && <sprite position={[(-1 + smoother((t - v.payoff - 0.3) / 1.2)) * sc, 0.002 * sc, (BOX_D / 2) * sc]}
          scale={[0.35 * sc, 0.06 * sc, 1]}><spriteMaterial map={glowTex()} color="#FFF2D0" transparent depthWrite={false} blending={THREE.AdditiveBlending}
          toneMapped={false} opacity={0.9 * win(t, v.payoff + 0.3, v.payoff + 1.5, 0.2)} /></sprite>}
      </ThreeCanvas>
      {/* labels */}
      {obj && <Label text={obj.label} word={obj.word} o={objO} k={k} x={470} y={1440} />}
      <Label text="NOT EVEN AN ATOM FITS" word="ATOM" o={atomO} k={k} x={470} y={1440} />
      {endsO > 0.01 && [[p0, '0'], [p1, '1']].map(([q, s], i) => {
        const pt = q as {x: number; y: number};
        return <div key={i} style={{position: 'absolute', left: Math.min(Math.max(pt.x, 90 * k), 880 * k), top: pt.y - 70 * k, transform: 'translate(-50%,-50%)', opacity: Math.min(1, endsO),
          fontFamily: LAB, fontWeight: 700, fontSize: 92 * k, color: i ? GOLD_UI : INK,
          textShadow: `0 ${3 * k}px ${14 * k}px rgba(0,0,0,0.95), 0 0 ${30 * k}px rgba(0,0,0,0.7)`}}>{s as string}</div>;
      })}
      {/* frame-0 impact flash and the payoff bloom */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 74% 60%, rgba(255,236,200,0.5), transparent 55%)',
        opacity: pulse(t, 0, 0.14) * 0.55, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${pb.x}px ${pb.y}px, rgba(255,214,140,0.85), transparent 55%)`,
        opacity: 0.75 * burst, mixBlendMode: 'screen'}} />
      {/* vignette + calm bands for the Shorts UI (top 220 px, right 140 px, bottom 420 px) */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 45% 55%, transparent 55%, rgba(3,4,7,0.6) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 640 * k, background: 'linear-gradient(to bottom, rgba(6,8,12,0.9) 0%, rgba(6,8,12,0.6) 55%, rgba(6,8,12,0) 100%)'}} />
      <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: 240 * k, background: 'linear-gradient(to left, rgba(6,8,12,0.85) 0%, rgba(6,8,12,0.66) 45%, rgba(6,8,12,0) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1330 * k, bottom: 0, background: 'linear-gradient(to bottom, rgba(6,8,12,0) 0%, rgba(6,8,12,0.62) 32%, rgba(6,8,12,0.88) 60%, rgba(6,8,12,0.92) 100%)'}} />
    </AbsoluteFill>
  );
};
