/** square_drill: a 24 s vertical reel (v2), "Square holes. Fake or real?". A drill head bores square holes in a pale oak
 * plank that feeds left one spacing per bore, like a press. On the drop (12 s) everything turns to glass, the spin slows
 * right down and the camera cranes to top-down: inside the round housing, a Reuleaux triangle rolls in a square guide.
 * Its outline leaves a trail that fills the square, except four slightly round corners (the true swept area, 98.8%), and
 * at 18 s the square completes and flashes (the payoff). Glass turns back to wood, the bit lifts, the plank feeds the
 * fresh hole out from under the head, and the reel holds on a real square hole in oak: "Real." Hard cut to frame 0.
 * Timing, heights, feed, spin and camera: data/square_drill_reel_tl.json (videos/square_drill/reel/timeline.py).
 * Geometry: square_drill_geom.ts (exact constant-width centre path and swept outline), shared with the long video. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, DEG, Rig, ShotProps, orbitCam, project, rng, useT} from '../lib';
import {Env, FONT, Lights, SWEPT, useMats} from './square_drill_common';
import {V2, W, centre, fluted, reuleaux} from './square_drill_geom';
import TLJ from './data/square_drill_reel_tl.json';

// ------------------------------------------------------------------------------------------------ data
const TL = TLJ as typeof TLJ;
const DUR = TL.dur, FPS = 60, S = TL.S, D = TL.D;
const BG = '#120C0A', INK = '#F3E9E1', DIM = '#B9A496', AMBER = '#FF8A3D', ICE = '#FFD08A';
const TAU = Math.PI * 2;
const PW = 2.7, PT = 0.7;                   // plank width (z) and thickness
const X0 = -13, X1 = 9;                     // plank extent in its cycle-local frame
const NH = 7;                               // holes drawn: x = 0, -S, ... -(NH-1)S
const CUT = 0.62;                           // fluted cutting body below the housing
const FOLLOW = 0.62;                        // plain Reuleaux follower above it (through the guide)
const HOUSE_Y = CUT + 0.02;                 // housing bottom above the tip
const HOUSE_H = 0.6, HOUSE_R = 0.82;
const GUIDE_Y = HOUSE_Y + 0.42;             // guide plate (inside the housing): top face at the follower's top
const SURF = 0.008;                         // the x-ray drawings sit just above the wood's surface
const TW = 5 * S;                           // the grain tile (as in v1, so frame 0's wood is unchanged)

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
/** Visible from a to b (seconds, may wrap across the seam), fading in over fi and out over fo. */
const win = (t: number, a: number, b: number, fi = 0.12, fo = 0.3) => {
  const len = ((b - a) % DUR + DUR) % DUR, x = ((t - a) % DUR + DUR) % DUR;
  return x > len ? 0 : clamp01(x / fi) * clamp01((len - x) / fo);
};
const since = (t: number, a: number) => ((t - a) % DUR + DUR) % DUR;
const fr = (arr: number[], t: number) => {
  const x = ((((t % DUR) + DUR) % DUR) * FPS), i = Math.floor(x), k = x - i, n = arr.length;
  return lerp(arr[i % n], arr[(i + 1) % n], k);
};
const frExact = (arr: number[], t: number) => arr[Math.min(arr.length - 1, Math.max(0, Math.round(t * FPS)))];
/** The plank's feed at time x; before frame 0 it hadn't moved since the bore that ends just before it. */
const sAt = (x: number) => (x <= 0 ? 0 : fr(TL.s, Math.min(x, DUR - 1 / FPS)));

// ------------------------------------------------------------------------------------------------ geometry helpers
const shapeOf = (P: V2[]) => { const s = new THREE.Shape(); P.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath(); return s; };
const pathOf = (P: V2[]) => { const s = new THREE.Path(); P.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath(); return s; };
const upExtrude = (shape: THREE.Shape, depth: number, y0: number, bevel = 0) => {
  const g = new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelOffset: -bevel, bevelThickness: bevel, bevelSegments: 3, steps: 1, curveSegments: 4});
  g.rotateX(-Math.PI / 2); g.translate(0, y0, 0); g.computeVertexNormals(); return g;
};
const rect = (x0: number, x1: number, y0: number, y1: number): V2[] => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const shift = (P: V2[], dx: number): V2[] => P.map(([x, y]) => [x + dx, y] as V2);

// ------------------------------------------------------------------------------------------------ oak
/** Pale quarter-sawn oak, drawn once: long wavy grain along x, pores, silvery ray flecks. Wraps in x (it tiles). */
let _oak: {map: THREE.Texture; rough: THREE.Texture} | null = null;
const oak = () => {
  if (_oak) return _oak;
  const w = 4096, h = 1024, r = rng(31);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d')!;
  const rc = document.createElement('canvas'); rc.width = w; rc.height = h; const gr = rc.getContext('2d')!;
  g.fillStyle = '#D8B98E'; g.fillRect(0, 0, w, h);
  gr.fillStyle = 'rgb(140,140,140)'; gr.fillRect(0, 0, w, h);
  const wave = (x: number, ph: number, a: number) => a * Math.sin((TAU * x) / w + ph) + 0.4 * a * Math.sin((TAU * 3 * x) / w + 2 * ph);
  // broad colour bands
  for (let i = 0; i < 70; i++) {
    const y = r() * h, th = 8 + r() * 40, ph = r() * TAU, a = 6 + r() * 26, dark = r() < 0.5;
    g.strokeStyle = dark ? `rgba(150,105,60,${0.05 + r() * 0.09})` : `rgba(245,225,190,${0.05 + r() * 0.08})`;
    g.lineWidth = th; g.beginPath();
    for (let x = 0; x <= w; x += 32) { const yy = y + wave(x, ph, a); x ? g.lineTo(x, yy) : g.moveTo(x, yy); }
    g.stroke();
  }
  // fine grain lines
  for (let i = 0; i < 520; i++) {
    const y = r() * h, ph = r() * TAU, a = 4 + r() * 18, v = r();
    g.strokeStyle = `rgba(${120 + v * 40},${80 + v * 30},${45 + v * 20},${0.10 + r() * 0.22})`;
    gr.strokeStyle = `rgba(200,200,200,${0.15 + r() * 0.2})`;
    const lw = 0.6 + r() * 1.8; g.lineWidth = lw; gr.lineWidth = lw;
    g.beginPath(); gr.beginPath();
    for (let x = 0; x <= w; x += 24) { const yy = y + wave(x, ph, a); if (x) { g.lineTo(x, yy); gr.lineTo(x, yy); } else { g.moveTo(x, yy); gr.moveTo(x, yy); } }
    g.stroke(); gr.stroke();
  }
  // pores (short dark dashes) and ray flecks (short pale silvery flakes), drawn wrapped
  const both = (f: (dx: number) => void) => { f(-w); f(0); f(w); };
  for (let i = 0; i < 9000; i++) {
    const x = r() * w, y = r() * h, len = 2 + r() * 9;
    both((dx) => { g.fillStyle = `rgba(95,62,35,${0.18 + r() * 0.25})`; g.fillRect(x + dx, y, len, 1 + r()); });
  }
  for (let i = 0; i < 700; i++) {
    const x = r() * w, y = r() * h, len = 10 + r() * 46, th = 2 + r() * 4, a = (r() - 0.5) * 0.25;
    both((dx) => {
      g.save(); g.translate(x + dx, y); g.rotate(a); g.fillStyle = `rgba(250,236,210,${0.18 + r() * 0.25})`;
      g.beginPath(); g.ellipse(0, 0, len / 2, th / 2, 0, 0, TAU); g.fill(); g.restore();
      gr.save(); gr.translate(x + dx, y); gr.rotate(a); gr.fillStyle = 'rgba(70,70,70,0.6)';
      gr.beginPath(); gr.ellipse(0, 0, len / 2, th / 2, 0, 0, TAU); gr.fill(); gr.restore();
    });
  }
  const mk = (cv: HTMLCanvasElement, srgb: boolean) => {
    const t = new THREE.CanvasTexture(cv); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 16;
    t.repeat.set(1 / TW, 1 / PW); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
  };
  _oak = {map: mk(c, true), rough: mk(rc, false)};
  return _oak;
};

const useOakMats = () => useMemo(() => {
  const {map, rough} = oak();
  const top = new THREE.MeshPhysicalMaterial({map, roughnessMap: rough, roughness: 0.62, clearcoat: 0.15, clearcoatRoughness: 0.45,
    sheen: 0.3, sheenColor: new THREE.Color('#FFE7C4'), sheenRoughness: 0.6, transparent: true});
  // cut faces (hole walls, the plank's edge): the same wood, a touch darker and rougher, no finish
  const side = new THREE.MeshPhysicalMaterial({map, roughnessMap: rough, roughness: 0.8, color: '#D9BE9C', transparent: true});
  const floor = new THREE.MeshPhysicalMaterial({map, roughnessMap: rough, roughness: 0.75, color: '#E8D2B4', transparent: true});
  return {top, side, floor};
}, []);

// ------------------------------------------------------------------------------------------------ sawdust
type Flake = {b: number; x: number; z: number; vx: number; vy: number; vz: number; s: number; rx: number; ry: number; land: number};
const G = 7.5;
/** Flakes thrown out of the hole during each bore; they land on the plank and ride it off frame. Pure in t. */
const useDust = () => useMemo(() => {
  const r = rng(77), flakes: Flake[] = [];
  TL.contacts.forEach((k, ci) => {
    const e = TL.bore_ends[ci], n = e - k > 3 ? 140 : 70;
    for (let i = 0; i < n; i++) {
      const side = Math.floor(r() * 4), u = (r() - 0.5) * 0.9;
      const [nx, nz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][side];
      const sp = 0.5 + r() * 1.4, vy = 1.0 + r() * 1.8;
      const b = k + 0.03 + (Math.min(e, k + 1.4) - k) * Math.pow(r(), 0.9);
      const f: Flake = {b, x: nx ? nx * 0.5 : u, z: nz ? nz * 0.5 : u, vx: nx * sp + (r() - 0.5) * 0.6, vy, vz: nz * sp + (r() - 0.5) * 0.6,
        s: 0.6 + r() * 1.0, rx: (r() - 0.5) * 40, ry: (r() - 0.5) * 40, land: 0};
      f.land = (vy + Math.sqrt(vy * vy + 2 * G * 0.02)) / G;
      flakes.push(f);
    }
  });
  const geo = new THREE.PlaneGeometry(0.034, 0.02);
  const mat = new THREE.MeshStandardMaterial({color: '#E9CFA6', roughness: 0.8, side: THREE.DoubleSide, transparent: true});
  const mesh = new THREE.InstancedMesh(geo, mat, flakes.length); mesh.castShadow = true; mesh.frustumCulled = false;
  return {flakes, mesh, mat};
}, []);
const setDust = (Dt: ReturnType<typeof useDust>, t: number, o: number) => {
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3();
  const sNow = fr(TL.s, t);
  Dt.mat.opacity = o;
  Dt.flakes.forEach((f, i) => {
    const age = t - f.b;
    if (age < 0 || age > 13 || o < 0.01) { sc.setScalar(0); m.compose(p.set(0, -50, 0), q, sc); Dt.mesh.setMatrixAt(i, m); return; }
    const a = Math.min(age, f.land);
    // the plank's feed since the flake landed carries it along
    const feed = age > f.land ? Math.max(0, sNow - sAt(f.b + f.land)) : 0;
    p.set(f.x + f.vx * a - feed, Math.max(0.006, 0.02 + f.vy * a - 0.5 * G * a * a), f.z + f.vz * a);
    e.set(f.rx * a + (age > f.land ? Math.PI / 2 : 0), f.ry * a, 0.3 * f.rx * a); q.setFromEuler(e); sc.setScalar(f.s);
    m.compose(p, q, sc); Dt.mesh.setMatrixAt(i, m);
  });
  Dt.mesh.instanceMatrix.needsUpdate = true;
};

let _soft: THREE.Texture | null = null;
const softTex = () => (_soft ??= (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})());
const Soft: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity: number; additive?: boolean}> = ({pos, scale, color, opacity, additive = true}) =>
  opacity <= 0.003 ? null : (
    <sprite position={pos} scale={[scale, scale, 1]} renderOrder={40}>
      <spriteMaterial map={softTex()} color={color} transparent opacity={opacity} depthWrite={false}
        blending={additive ? THREE.AdditiveBlending : THREE.NormalBlending} />
    </sprite>);

/** Fine dust motes drifting in the key light; periodic (whole cycles per loop), so they run through the seam. */
const Motes: React.FC<{t: number; o: number}> = ({t, o}) => {
  const M = useMemo(() => { const r = rng(5); return Array.from({length: 90}, () => ({
    x: (r() - 0.5) * 5, y: 0.1 + r() * 2.6, z: (r() - 0.5) * 3, ax: 0.08 + r() * 0.25, ay: 0.05 + r() * 0.15,
    kx: 1 + Math.floor(r() * 3), ky: 1 + Math.floor(r() * 3), ph: r() * TAU, s: 0.012 + r() * 0.03, a: 0.25 + r() * 0.5})); }, []);
  return <>{M.map((m, i) => {
    const w = (TAU * t) / DUR;
    const p = new THREE.Vector3(m.x + m.ax * Math.sin(m.kx * w + m.ph), m.y + m.ay * Math.sin(m.ky * w + 2 * m.ph), m.z + 0.1 * Math.cos(m.kx * w));
    return <Soft key={i} pos={p} scale={m.s} color={'#FFE2B8'} opacity={m.a * o} />;
  })}</>;
};

/** A puff of fine dust out of the hole when the bit lifts out (every bore end), still hanging at frame 0. */
const Puffs: React.FC<{t: number; o: number; sNow: number}> = ({t, o, sNow}) => (
  <>{TL.bore_ends.map((e, i) => {
    const age = t - (e + 0.05);
    if (age < 0 || age > 2.2) return null;
    const feed = Math.max(0, sNow - sAt(e + 0.05));
    const k = age / 2.2;
    return [0, 1, 2, 3, 4].map((j) => {
      const a = (j / 5) * TAU + i;
      return <Soft key={`${i}_${j}`} pos={new THREE.Vector3(0.35 * Math.cos(a) * (0.4 + k) - feed, 0.08 + 0.45 * Math.sqrt(k) + 0.05 * j, 0.35 * Math.sin(a) * (0.4 + k))}
        scale={0.35 + 0.9 * k} color={'#F1DDBE'} opacity={0.16 * (1 - k) ** 1.5 * o} additive={false} />;
    });
  })}</>
);

// ------------------------------------------------------------------------------------------------ 3D pieces
const Plank: React.FC<{local: number; done: number; cur: number; g: number; mats: ReturnType<typeof useOakMats>}> = ({local, done, cur, g, mats}) => {
  const geo = useMemo(() => {
    const S0 = SWEPT();
    const sh = shapeOf(rect(X0, X1, -PW / 2, PW / 2));
    for (let j = 0; j < NH; j++) sh.holes.push(pathOf(shift(S0, -j * S)));
    const body = upExtrude(sh, PT, -PT, 0.02);
    const floors = Array.from({length: NH}, (_, j) => { const f = new THREE.ShapeGeometry(shapeOf(shift(S0, -j * S))); f.rotateX(-Math.PI / 2); return f; });
    const edges = new THREE.EdgesGeometry(new THREE.BoxGeometry(X1 - X0, PT, PW), 1);
    edges.translate((X0 + X1) / 2, -PT / 2, 0);
    const rims = Array.from({length: NH}, (_, j) => new THREE.BufferGeometry().setFromPoints([...shift(S0, -j * S), shift(S0, -j * S)[0]].map(([x, y]) => new THREE.Vector3(x, 0.003, -y))));
    return {body, floors, edges, rims};
  }, []);
  const {top, side, floor} = mats;
  const off = (done * S) / TW;
  for (const m of [top, side, floor]) { m.map!.offset.set(off, 0.5); m.roughnessMap!.offset.set(off, 0.5); }
  const o = 1 - 0.86 * g;
  for (const m of [top, side, floor]) { m.opacity = o; m.depthWrite = o > 0.6; }
  return (
    <group position={[-local, 0, 0]}>
      <mesh geometry={geo.body} material={[top, side]} castShadow receiveShadow />
      {geo.floors.map((f, j) => {
        const d = j === 0 ? cur : D;
        return <mesh key={j} geometry={f} material={j === 0 && d < 0.004 ? top : floor} position={[0, -Math.max(d, 0.0005), 0]} receiveShadow />;
      })}
      {g > 0.01 && <lineSegments geometry={geo.edges}><lineBasicMaterial color={ICE} transparent opacity={0.25 * g} depthWrite={false} /></lineSegments>}
      {g > 0.01 && geo.rims.map((r, j) => <primitive key={j} object={new THREE.Line(r, new THREE.LineBasicMaterial({color: ICE, transparent: true, opacity: 0.6 * g, depthWrite: false}))} />)}
    </group>
  );
};

const useHead = () => useMemo(() => {
  const lathe = (pts: [number, number][], seg = 96) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);
  // the housing: a machined drum with a chamfered skirt and a groove
  const R = HOUSE_R, Hh = HOUSE_H;
  const housing = lathe([[0.55, 0], [R - 0.04, 0], [R, 0.04], [R, 0.2], [R - 0.025, 0.215], [R - 0.025, 0.245], [R, 0.26], [R, Hh - 0.05],
    [R - 0.06, Hh], [0.5, Hh], [0.5, Hh + 0.02]]);
  const collar = lathe([[0.001, 0], [0.5, 0], [0.5, 0.18], [0.46, 0.22], [0.3, 0.24], [0.3, 0.9], [0.27, 0.93], [0.001, 0.93]]);
  const spindle = new THREE.CylinderGeometry(0.17, 0.17, 3.4, 48);
  const sq: V2[] = [[-W / 2, -W / 2], [W / 2, -W / 2], [W / 2, W / 2], [-W / 2, W / 2]];
  const plateShape = shapeOf(rect(-0.55, 0.55, -0.55, 0.55)); plateShape.holes.push(pathOf(sq));
  const guide = upExtrude(plateShape, 0.07, -0.07, 0.006);
  const guideLine = new THREE.BufferGeometry().setFromPoints([...sq, sq[0]].map(([x, y]) => new THREE.Vector3(x, 0.004, -y)));
  const cutter = upExtrude(shapeOf(fluted()), CUT, 0, 0.006);
  const follower = upExtrude(shapeOf(reuleaux(0, 96)), FOLLOW, CUT, 0.006);
  const topRing = (() => { const o = reuleaux(0, 96), i = o.map(([x, y]) => [x * 0.95, y * 0.95] as V2); const s = shapeOf(o); s.holes.push(pathOf(i.slice().reverse()));
    const gg = new THREE.ShapeGeometry(s); gg.rotateX(-Math.PI / 2); return gg; })();
  const topFill = (() => { const gg = new THREE.ShapeGeometry(shapeOf(reuleaux(0, 96))); gg.rotateX(-Math.PI / 2); return gg; })();
  const sweptFill = (() => { const gg = new THREE.ShapeGeometry(shapeOf(SWEPT())); gg.rotateX(-Math.PI / 2); return gg; })();
  const sweptLine = new THREE.BufferGeometry().setFromPoints([...SWEPT(), SWEPT()[0]].map(([x, y]) => new THREE.Vector3(x, 0, -y)));
  const spindleMat = new THREE.MeshPhysicalMaterial({color: '#8A827B', metalness: 1, roughness: 0.32, clearcoat: 0.4, clearcoatRoughness: 0.2, transparent: true});
  return {topFill, spindleMat, housing, collar, spindle, guide, guideLine, cutter, follower, topRing, sweptLine, sweptFill};
}, []);

/** Line loop of the bit's outline at angle th (2D centre path included), at height y. */
const outline = (th: number, y: number) => {
  const [cx, cy] = centre(th);
  const P = reuleaux(th, 40);
  return new THREE.BufferGeometry().setFromPoints([...P, P[0]].map(([x, z]) => new THREE.Vector3(x + cx, y, -(z + cy))));
};

// ------------------------------------------------------------------------------------------------ 2D
const shadow = '0 3px 22px rgba(0,0,0,0.9), 0 0 6px rgba(0,0,0,0.7)';
/** Type-on: one word per 16th, each with a quick fade-up. `start` = when the first word lands. */
const TypeLine: React.FC<{words: string[]; t: number; start: number; o: number; x: number; y: number; size: number; u: number;
  color?: string; accent?: RegExp; weight?: number}> = ({words, t, start, o, x, y, size, u, color = INK, accent, weight = 700}) => {
  if (o <= 0.003) return null;
  const el = since(t, start);
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', opacity: o, whiteSpace: 'nowrap',
                 fontFamily: FONT, fontWeight: weight, fontSize: size, color, textShadow: shadow, letterSpacing: 0.5 * u}}>
      {words.map((w, i) => {
        const k = clamp01((el - i * TL.word_gap) / 0.07);
        return <span key={i} style={{display: 'inline-block', opacity: k, transform: `translateY(${(1 - k) * 10 * u}px)`,
          marginRight: i < words.length - 1 ? 0.26 * size : 0, color: accent && accent.test(w) ? AMBER : color}}>{w}</span>;
      })}
    </div>
  );
};
/** A label above or below a point, with a vertical leader (for the top-down x-ray, where the sides are too narrow). */
const VPin: React.FC<{p: {x: number; y: number}; text: string; o: number; u: number; dir: 'u' | 'd'; len: number; color?: string; size?: number}> =
  ({p, text, o, u, dir, len, color = INK, size = 34}) => {
  if (o <= 0.01) return null;
  const up = dir === 'u', L = len * u * clamp01(o * 1.5);
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y, opacity: o}}>
      <div style={{position: 'absolute', left: -1.5 * u, top: up ? -L : 0, width: 3 * u, height: L, background: color, boxShadow: '0 0 8px rgba(0,0,0,0.8)'}} />
      <div style={{position: 'absolute', left: -6 * u, top: -6 * u, width: 12 * u, height: 12 * u, borderRadius: '50%', background: color, boxShadow: '0 0 10px rgba(0,0,0,0.8)'}} />
      <div style={{position: 'absolute', left: 0, top: up ? -len * u - 10 * u : len * u + 10 * u, transform: `translate(-50%,${up ? '-100%' : '0'})`,
                   fontFamily: FONT, fontWeight: 700, fontSize: size * u, letterSpacing: 1.5 * u, color, whiteSpace: 'nowrap', textShadow: shadow}}>{text}</div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ the shot
export const SquareDrillReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const Wd = p.width, Ht = p.height, u = Wd / 1080;
  const M = useMats({BG, INK, DIM, AMBER, ICE, ROSE: '#E2483D', LIME: '#C9D66B'});
  const oakM = useOakMats();
  const head = useHead();
  const dust = useDust();

  // ---- state at t ----
  const y = fr(TL.y, t), local = frExact(TL.local, t), cur = frExact(TL.cur, t), th = fr(TL.th, t), g = fr(TL.glass, t);
  const sNow = frExact(TL.s, t), done = Math.round((sNow - local) / S);
  const [gx, gy] = centre(th);
  const axis = new THREE.Vector3(gx, 0, -gy);
  const tip = new THREE.Vector3(gx, y, -gy);
  setDust(dust, t, 1 - g);

  // ---- camera ----
  const el = fr(TL.el, t), az = fr(TL.az, t), dist = fr(TL.dist, t), ly = fr(TL.ly, t), lx = fr(TL.lx, t);
  const cam: Cam = orbitCam(new THREE.Vector3(lx, ly, 0), dist, az * DEG, el * DEG, TL.fov);
  const P2 = (v: THREE.Vector3) => project(v, cam, Wd, Ht);

  // ---- x-ray materials ----
  const steelO = 1 - 0.93 * g;
  // transparent stays on (toggling it would need a shader recompile, which a sequential render never gets)
  for (const m of [M.chuck, M.chuckRing, M.shank, M.plate, head.spindleMat]) { m.opacity = steelO; m.transparent = true; m.depthWrite = steelO > 0.6; }
  head.spindleMat.opacity = steelO * (1 - g) * clamp01((72 - el) / 14);   // stays hidden while the camera looks down its axis
  M.bit.opacity = 1; M.bit.depthWrite = true;
  M.bit.envMapIntensity = 2.2 * (1 - 0.8 * g); M.bit.roughness = 0.26 + 0.3 * g; M.bit.emissive = new THREE.Color(AMBER); M.bit.emissiveIntensity = 0.3 * g; M.bit.color = new THREE.Color('#D8D0C8').lerp(new THREE.Color('#6E625A'), g);
  M.plate.color = new THREE.Color('#A39B94'); M.plate.envMapIntensity = 1.6; M.plate.side = THREE.DoubleSide;

  // ---- the trail: the bit's outline stamped every 2 degrees from PAINT[0], over one 120-degree step ----
  const thP0 = fr(TL.th, TL.paint[0]);
  const rawK = t >= TL.paint[0] ? (thP0 - th) / (TAU / 3) : 0;     // how far the bit has turned since PAINT[0], in 120-degree steps
  const paintK = clamp01(rawK);
  const trailO = g * (t >= TL.paint[0] ? 1 : 0);
  const followTop = y + CUT + FOLLOW;
  const ringO = g * (1 - smoother((t - TL.payoff - 0.1) / 0.4));          // the triangle's slice fades once the square is cut
  const holeX = -local - (done - TL.done_payoff) * S;                     // the hole being cut, as the plank feeds it on
  const FT0 = -D + CUT + FOLLOW;                                          // the bit's top at full depth (from 17 s to 18.75 s)
  const hDraw = t < TL.payoff ? followTop + 0.01 : lerp(FT0 + 0.01, SURF, smoother((t - TL.payoff - 0.4) / 0.6));
  const trail = useMemo(() => Array.from({length: 61}, (_, i) => i), []);
  const sinceP = t - TL.payoff;
  const flash = sinceP >= 0 ? Math.exp(-sinceP / 0.3) : 0;                 // the square completes: a bright snap
  const fillO = sinceP >= 0 ? (0.8 * flash + 0.3) * g : 0;                 // then a held glow, gone with the glass
  const shade = smoother((t - 18.6) / 0.8);                                // dark bands behind the landing's text
  const scanY = (t >= TL.xray[0] && t < TL.xray[0] + 0.45) ? (t - TL.xray[0]) / 0.4 : (t >= TL.xray[1] && t < TL.xray[1] + 0.65) ? 1 - (t - TL.xray[1]) / 0.6 : -1;

  // ---- text (v2: few words, all big) ----
  const T = TL.text;
  const open = t < T.open[1] ? clamp01((T.open[1] - t) / 0.3) : 0;       // full from frame 0 (the feed thumbnail)
  const triO = win(t, T.tri[0], T.tri[1], 0.25, 0.3);
  const cap = t >= T.caption[0] ? 1 : 0, realO = t >= T.real[0] ? 1 : 0;
  const fullO = t >= T.full[0] ? clamp01((t - T.full[0]) / 0.5) : 0;
  const realPop = 1 + 0.22 * Math.exp(-Math.max(0, t - T.real[0]) / 0.09);
  const TX = 470 * u, TY = 300 * u;
  const triP = P2(tip.clone().add(new THREE.Vector3(0, CUT + FOLLOW, -0.3)));

  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, #2A1A12 0%, #170F0B 45%, ${BG} 80%)`}}>
      <ThreeCanvas width={Wd} height={Ht} shadows gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
        <Env intensity={0.55} />
        <Rig cam={cam} />
        <Lights P={{BG, INK, DIM, AMBER, ICE, ROSE: '#E2483D', LIME: '#C9D66B'}} key_={1 - 0.75 * g} rim={1 - 0.5 * g} />
        {/* the bench */}
        <mesh material={M.bench} rotation={[-Math.PI / 2, 0, 0]} position={[0, -PT - 0.001, 0]} receiveShadow><planeGeometry args={[60, 60]} /></mesh>
        <Plank local={local} done={done} cur={cur} g={g} mats={oakM} />
        {/* the bit: fluted cutter + Reuleaux follower, its axis on the exact constant-width centre path */}
        <group position={tip} rotation={[0, th, 0]}>
          <mesh geometry={head.cutter} material={M.bit} castShadow receiveShadow />
          <mesh geometry={head.follower} material={M.bit} castShadow />
          {ringO > 0.01 && <mesh geometry={head.topRing} position={[0, CUT + FOLLOW + 0.014, 0]} renderOrder={36}>
            <meshBasicMaterial color={AMBER} transparent opacity={ringO} depthWrite={false} side={THREE.DoubleSide} /></mesh>}
          {g > 0.01 && <mesh geometry={head.topFill} position={[0, CUT + FOLLOW + 0.012, 0]} renderOrder={35}>
            <meshBasicMaterial color={'#3A2418'} transparent opacity={0.92 * g} depthWrite={false} side={THREE.DoubleSide} /></mesh>}
        </group>
        {/* the head: housing (the guide plate inside), collar, spindle; it rides up and down with the bit */}
        <group position={[0, y + HOUSE_Y, 0]}>
          <mesh geometry={head.housing} material={M.plate} castShadow receiveShadow />
          <mesh geometry={head.guide} material={M.chuck} position={[0, GUIDE_Y - HOUSE_Y, 0]} />
          <mesh geometry={head.collar} material={M.chuckRing} position={[0, HOUSE_H, 0]} castShadow />
          <mesh geometry={head.spindle} material={head.spindleMat} position={[0, HOUSE_H + 0.9 + 1.7, 0]} castShadow />
          {g > 0.01 && <primitive object={new THREE.Line(head.guideLine, new THREE.LineBasicMaterial({color: ICE, transparent: true, opacity: g, depthWrite: false}))}
            position={[0, GUIDE_Y - HOUSE_Y + 0.003, 0]} />}
          {g > 0.01 && <mesh position={[0, HOUSE_H / 2, 0]} renderOrder={20}>
            <cylinderGeometry args={[HOUSE_R + 0.005, HOUSE_R + 0.005, HOUSE_H, 96, 1, true]} />
            <meshBasicMaterial color={ICE} transparent opacity={0.06 * g} depthWrite={false} side={THREE.DoubleSide} blending={THREE.AdditiveBlending} /></mesh>}
        </group>
        {/* the trail, the cut square's glow and its outline (x-ray): drawn at the bit's top while it cuts (over everything),
            then the cut square settles into the wood's surface and rides with the plank */}
        <group position={[holeX, 0, 0]}>
          {trailO > 0.01 && trail.map((i) => {
            const k = i / 60;
            if (k > paintK) return null;
            return <primitive key={i} object={new THREE.Line(outline(thP0 - (TAU / 3) * k, hDraw),
              new THREE.LineBasicMaterial({color: AMBER, transparent: true, opacity: 0.32 * trailO, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending}))} renderOrder={38} />;
          })}
          {fillO > 0.005 && <mesh geometry={head.sweptFill} position={[0, hDraw - 0.002, 0]} renderOrder={37}>
            <meshBasicMaterial color={AMBER} transparent opacity={fillO} depthWrite={false} depthTest={false} side={THREE.DoubleSide} blending={THREE.AdditiveBlending} /></mesh>}
          {trailO > 0.01 && sinceP >= 0 && <primitive object={new THREE.Line(head.sweptLine, new THREE.LineBasicMaterial({color: ICE, transparent: true,
            opacity: trailO, depthWrite: false, depthTest: false}))} position={[0, hDraw - 0.001, 0]} renderOrder={39} />}
          <Soft pos={new THREE.Vector3(0, 0.05, 0)} scale={3.0} color={ICE} opacity={0.55 * flash * g} />
        </group>
        <primitive object={dust.mesh} />
        <Puffs t={t} o={1 - g} sNow={sNow} />
        <Motes t={t} o={1 - 0.6 * g} />
        {/* the cut's heat: a soft warm glow at the rim while boring */}
        <Soft pos={new THREE.Vector3(0, 0.03, 0)} scale={1.6} color={AMBER} opacity={0.12 * (cur > 0.01 && cur < D - 0.001 ? 1 : 0) * (1 - g)} />
        <Soft pos={axis.clone().setY(followTop + 0.02)} scale={1.3} color={AMBER} opacity={0.05 * g} />
      </ThreeCanvas>

      {/* the x-ray scan line */}
      {scanY >= 0 && scanY <= 1 && <div style={{position: 'absolute', left: 0, right: 0, top: scanY * Ht - 40 * u, height: 80 * u,
        background: `linear-gradient(180deg, rgba(255,208,138,0) 0%, rgba(255,208,138,0.55) 50%, rgba(255,208,138,0) 100%)`, mixBlendMode: 'screen'}} />}

      {/* the payoff's flash, and the dark bands that carry the landing's text over pale oak */}
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, opacity: 0.45 * flash, mixBlendMode: 'screen',
        background: 'radial-gradient(circle at 50% 50%, rgba(255,190,120,0.9) 0%, rgba(255,138,61,0.35) 35%, rgba(255,138,61,0) 70%)'}} />}
      {shade > 0.005 && <div style={{position: 'absolute', inset: 0, opacity: shade,
        background: `linear-gradient(180deg, rgba(18,12,10,0.88) 0%, rgba(18,12,10,0.72) 28%, rgba(18,12,10,0) 40%, rgba(18,12,10,0) 66%, rgba(18,12,10,0.7) 80%, rgba(18,12,10,0.85) 100%)`}} />}

      {/* the one label */}
      <VPin p={triP} text="a triangle" o={triO} u={u} dir="u" len={150} size={52} color={AMBER} />

      {/* frame 0: the bet */}
      <TypeLine words={TL.words.open1} t={t} start={-1} o={open} x={TX} y={TY + 20 * u} size={96 * u} u={u} accent={/square/i} />
      <TypeLine words={TL.words.open2} t={t} start={-1} o={open} x={TX} y={TY + 135 * u} size={96 * u} u={u} />
      {/* the payoff and the landing */}
      <TypeLine words={TL.words.caption} t={t} start={T.caption[0]} o={cap} x={TX} y={TY} size={76 * u} u={u} accent={/triangle|square/i} />
      {realO > 0 && <div style={{position: 'absolute', left: TX, top: TY + 165 * u, transform: `translate(-50%,-50%) scale(${realPop})`,
        fontFamily: FONT, fontWeight: 700, fontSize: 150 * u, color: AMBER, textShadow: shadow, letterSpacing: 2 * u}}>Real.</div>}
      {fullO > 0.01 && <div style={{position: 'absolute', left: TX, top: 1440 * u, transform: 'translate(-50%,-50%)', opacity: fullO,
        fontFamily: FONT, fontWeight: 400, fontSize: 46 * u, color: DIM, textShadow: shadow, letterSpacing: 1.5 * u, whiteSpace: 'nowrap'}}>Full story → full video</div>}
    </AbsoluteFill>
  );
};
