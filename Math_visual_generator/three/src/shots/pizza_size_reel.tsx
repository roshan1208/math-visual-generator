/** pizza_size reel hero v2 (vertical 1080x1920): "Two 12-inch or one 18-inch?" (REELS_PLANS #56; v2 2026-12-22 after
 * the user found v1 busy). The long video's late_order look and procedural pizzas (pizza_table.tsx) on the walnut table:
 * the two 12s side by side behind, the 18 in front. Hook: bold brackets show the 12s span 24 in (they overhang the 18's
 * dashed edges), the 18 only 18 in, with a rack focus. The camera rises to a high three-quarter view; a cutter grid cuts
 * the 12s into 1-inch pieces (their real top, rendered from above: pz_top_0/1.png) and the 18 dims (not yet filled).
 * A's pieces fly row by row onto it, then B's, each lighting its cells centre-out (reel/bake.py ->
 * data/pizza_size_reel.json) and vanishing into the light. The last one lands at the payoff: the unlit ring (9 pi sq in)
 * glows gold, then becomes a free quarter of a 12-inch where A stood. The open loop: the two 12s drop back in (ICE rims)
 * under "But sometimes two win…", close to frame 0, then a hard cut to frame 0.
 * World units are inches; table top y = 0; pizza-local (x, y) -> three (X = cx + x, Z = cz - y). Times from events. */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, project, rng} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Env, puffTex, useCheese, useCrustTex, useWalnut, useWindowTex} from './pizza_table';
import D from './data/pizza_size_reel.json';

type Poly = number[][] | null;
type Tile = {s: number; i: number; j: number; a: number; poly: Poly; bi: number; bj: number; t: number};
const TILES = D.tiles as Tile[];
const CELLS = D.cells as {i: number; j: number; poly: Poly; lit: number | null}[];
const LEFT = CELLS.filter((c) => c.lit === null);
const QUARTER = D.quarter as {i: number; j: number; poly: Poly; n: number}[];
const BIG = {d: 18, x: D.big[0], z: -D.big[1], seed: 37};
const SMALL = (D.small as number[][]).map(([x, y], n) => ({d: 12, x, z: -y, seed: [11, 23][n]}));
const AMBER = '#FFB13B', ICE = '#7FD8FF', INK = '#ECE8E1', BG3 = '#0A1120';
const SERIF = "Constantia, Georgia, serif";
const PZ_Y = 0.0, TILE_H = 0.3, LID = 0.78;           // LID: height of the 18's cell overlays (above the toppings)

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const pulse = (t: number, t0: number, tau: number) => (t >= t0 ? Math.exp(-(t - t0) / tau) : 0);
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// ---------- textures ----------
const FILES = ['pz_top_0.png', 'pz_top_1.png'];
let _tex: THREE.Texture[] | null = null;
const useTops = () => {
  const [tx, setTx] = React.useState(_tex);
  const [h] = React.useState(() => (_tex ? null : delayRender('pizza tops')));
  React.useEffect(() => {
    if (_tex) return;
    const L = new THREE.TextureLoader();
    Promise.all(FILES.map((f) => new Promise<THREE.Texture>((ok, bad) => L.load(staticFile(f), ok, undefined, bad))))
      .then((ts) => {
        ts.forEach((t) => {
          t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
          t.repeat.set(1 / 12.6, 1 / 12.6); t.offset.set(0.5, 0.5);   // the plate is a 1.05 d square centred on the pizza
        });
        _tex = ts; setTx(ts);
      })
      .catch((e) => cancelRender(e));
  }, []);
  // the 3D canvas draws the new pieces on its next frame: release the render two animation frames later
  React.useEffect(() => { if (tx && h !== null) requestAnimationFrame(() => requestAnimationFrame(() => continueRender(h))); }, [tx, h]);
  return tx;
};


// ---------- one pizza (pizza_table's, with an opacity for the 18's ghost) ----------
const Pizza: React.FC<{d: number; pos: THREE.Vector3; seed: number; o?: number}> = ({d, pos, seed, o = 1}) => {
  const r = d / 2;
  const cheese = useCheese(seed);
  const crust = useCrustTex();
  const mats = React.useMemo(() => ({
    dough: new THREE.MeshStandardMaterial({color: '#C98E4C', roughness: 0.85}),
    sauce: new THREE.MeshStandardMaterial({color: '#8E2414', roughness: 0.4}),
    cheese: new THREE.MeshPhysicalMaterial({map: cheese.map, bumpMap: cheese.bump, bumpScale: 0.6, roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.32}),
    crust: new THREE.MeshStandardMaterial({map: crust, bumpMap: crust, bumpScale: 0.5, roughness: 0.78}),
    pep: new THREE.MeshPhysicalMaterial({color: '#9C2A1A', roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25}),
    pepEdge: new THREE.MeshStandardMaterial({color: '#5E140C', roughness: 0.6}),
    basil: new THREE.MeshPhysicalMaterial({color: '#2E6A27', roughness: 0.45, clearcoat: 0.4, side: THREE.DoubleSide}),
  }), [cheese, crust]);
  Object.values(mats).forEach((m) => { m.transparent = o < 0.999; m.opacity = o; m.depthWrite = o > 0.5; });
  const geo = React.useMemo(() => {
    const tor = new THREE.TorusGeometry(r - 0.55, 0.55, 28, 200); tor.rotateX(Math.PI / 2); tor.scale(1, 0.72, 1);
    const pts: [number, number, number][] = [];
    const R = rng(seed);
    const nP = Math.round(d * d / 10.5);
    for (let tries = 0; tries < 4000 && pts.length < nP; tries++) {
      const a = R() * Math.PI * 2, q = Math.sqrt(R()) * (r - 1.9);
      const p: [number, number, number] = [Math.cos(a) * q, Math.sin(a) * q, R() * Math.PI];
      if (pts.every((oo) => Math.hypot(oo[0] - p[0], oo[1] - p[1]) > 1.55)) pts.push(p);
    }
    const leaf = new THREE.Shape(); leaf.moveTo(0, -0.7); leaf.quadraticCurveTo(0.42, -0.1, 0, 0.7); leaf.quadraticCurveTo(-0.42, -0.1, 0, -0.7);
    const leafG = new THREE.ShapeGeometry(leaf, 8); leafG.rotateX(-Math.PI / 2);
    const leaves = Array.from({length: Math.max(3, Math.round(d / 3))}, () => {
      const a = R() * Math.PI * 2, q = Math.sqrt(R()) * (r - 2.2);
      return [Math.cos(a) * q, Math.sin(a) * q, R() * Math.PI * 2, 0.8 + R() * 0.5] as const;
    });
    return {tor, pts, leafG, leaves};
  }, [d, r, seed]);
  if (o < 0.005) return null;
  return (
    <group position={pos}>
      <mesh position={[0, 0.14, 0]} castShadow={o > 0.5} receiveShadow material={mats.dough}><cylinderGeometry args={[r - 0.15, r - 0.05, 0.28, 128]} /></mesh>
      <mesh position={[0, 0.3, 0]} rotation-x={-Math.PI / 2} receiveShadow material={mats.sauce}><circleGeometry args={[r - 0.7, 128]} /></mesh>
      <mesh position={[0, 0.34, 0]} rotation-x={-Math.PI / 2} receiveShadow material={mats.cheese}><circleGeometry args={[r - 0.92, 128]} /></mesh>
      <mesh position={[0, 0.36, 0]} castShadow={o > 0.5} receiveShadow geometry={geo.tor} material={mats.crust} />
      {geo.pts.map(([x, z, a], i) => (
        <group key={i} position={[x, 0.39, z]} rotation-y={a}>
          <mesh castShadow={o > 0.5} receiveShadow material={mats.pep}><cylinderGeometry args={[0.66, 0.6, 0.07, 40]} /></mesh>
          <mesh position={[0, 0.03, 0]} rotation-x={Math.PI / 2} material={mats.pepEdge}><torusGeometry args={[0.63, 0.04, 8, 40]} /></mesh>
        </group>
      ))}
      {geo.leaves.map(([x, z, a, s], i) => (
        <mesh key={i} geometry={geo.leafG} material={mats.basil} position={[x, 0.45, z]} rotation-y={a} scale={s} castShadow={o > 0.5} />
      ))}
    </group>
  );
};


const Steam: React.FC<{t: number; k: number}> = ({t, k}) => {
  const P = React.useMemo(() => {
    const R = rng(99);
    return [...SMALL, BIG].flatMap((pz) => Array.from({length: pz.d === 18 ? 9 : 6}, () => ({
      x: pz.x + (R() - 0.5) * pz.d * 0.6, z: pz.z + (R() - 0.5) * pz.d * 0.6, ph: R() * 7, sp: 0.8 + R() * 0.6, sw: R() * 6})));
  }, []);
  if (k <= 0.01) return null;
  return <>{P.map((q, i) => {
    const a = ((t * q.sp * 0.16 + q.ph / 7) % 1);
    const y = 0.8 + a * 9, o = Math.sin(Math.PI * a) * 0.16 * k, s = 2.5 + a * 6;
    return (
      <sprite key={i} position={[q.x + Math.sin(t * 0.7 + q.sw) * a * 1.5, y, q.z]} scale={[s, s, 1]}>
        <spriteMaterial map={puffTex()} color="#FFF4E6" transparent opacity={o} depthWrite={false} />
      </sprite>
    );
  })}</>;
};

const Lights: React.FC = () => {
  const spot = React.useMemo(() => {
    const l = new THREE.SpotLight('#FFD9A0', 3.4, 0, 0.62, 0.85, 0);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0002; l.shadow.normalBias = 0.02; l.shadow.radius = 6;
    l.shadow.intensity = 0.55;                              // softer cast shadows: flying pieces read as shadows, not burnt bits
    l.position.set(-24, 72, 22); l.target.position.set(1, 0, -6);
    return l;
  }, []);
  spot.target.updateMatrixWorld();
  return (
    <>
      <primitive object={spot} />
      <primitive object={spot.target} />
      <directionalLight color={ICE} intensity={0.16} position={[-30, 10, -60]} />
      <hemisphereLight args={['#2B3A58', '#1A0F08', 0.5]} />
    </>
  );
};


// ---------- the pieces: 1-inch squares of the 12s (their real top, rendered from above: pz_top_0/1.png) ----------
const SIDE = new THREE.MeshStandardMaterial({color: '#C98E4C', roughness: 0.85});
const pieceShape = (poly: Poly, cx: number, cy: number, inset = 0.95) => {
  const pts = poly ?? [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
  return new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(cx + x * inset, cy + y * inset)));
};
/** A piece with its real top (absolute pizza coords -> the plate texture) and dough sides; origin at its cell centre. */
const pieceGeo = (poly: Poly, i: number, j: number) => {
  const cx = i + 0.5, cy = j + 0.5;
  const g = new THREE.ExtrudeGeometry(pieceShape(poly, cx, cy), {depth: TILE_H, bevelEnabled: false, curveSegments: 1});
  g.translate(-cx, -cy, 0);                              // uv stays absolute (texture repeat/offset maps it to the plate)
  g.rotateX(-Math.PI / 2);
  return g;
};
const flatGeo = (poly: Poly, inset = 0.9) => {
  const g = new THREE.ShapeGeometry(pieceShape(poly, 0, 0, inset)); g.rotateX(-Math.PI / 2); return g;
};
const topMat = (tx: THREE.Texture) => new THREE.MeshBasicMaterial({map: tx, toneMapped: false, color: new THREE.Color('#F2F2F2')});

/** Each piece waits on its 12 (from the cut), flies in an arc to its 18-inch cell and vanishes into the light there. */
const Pieces: React.FC<{t: number; tops: THREE.Texture[]; v: Record<string, number>; o: number}> = ({t, tops, v, o}) => {
  const geos = React.useMemo(() => TILES.map((q) => pieceGeo(q.poly, q.i, q.j)), []);
  const mats = React.useMemo(() => tops.map((tx) => [topMat(tx), SIDE]), [tops]);
  if (t < v.cut + 0.4 || o <= 0.01) return null;
  return <>{TILES.map((q, n) => {
    const s = SMALL[q.s], t1 = q.t, t0 = t1 - D.flight;
    if (t > t1 + 0.1) return null;
    const e = smoother((t - t0) / D.flight);
    const from = v3(s.x + q.i + 0.5, PZ_Y, s.z - (q.j + 0.5)), to = v3(BIG.x + q.bi + 0.5, LID - TILE_H, BIG.z - (q.bj + 0.5));
    const pos = from.lerp(to, e); pos.y += (4 + 2 * hash(n)) * 4 * e * (1 - e);
    const wob = Math.sin(Math.PI * e);
    const sc = t < t1 ? 1 : 1 - smooth((t - t1) / 0.1);
    return <mesh key={n} geometry={geos[n]} material={mats[q.s]} position={pos}
      rotation={[0.4 * wob * (hash(n + 7) - 0.5), 0.6 * wob * (hash(n) - 0.5), 0.4 * wob * (hash(n + 13) - 0.5)]}
      scale={[sc, sc, sc]} castShadow={e > 0.02 && e < 0.98} />;
  })}</>;
};

/** The 18-inch's cells: dimmed (not yet filled) from the cut; each lights with a warm flash when its piece lands. */
const Cells: React.FC<{t: number; v: Record<string, number>}> = ({t, v}) => {
  const geos = React.useMemo(() => CELLS.map((c) => flatGeo(c.poly, 0.93)), []);
  const dark = React.useMemo(() => CELLS.map(() => new THREE.MeshBasicMaterial({color: '#05070B', toneMapped: false, transparent: true,
    depthWrite: false})), []);
  const flash = React.useMemo(() => CELLS.map(() => new THREE.MeshBasicMaterial({color: '#FFE3A8', toneMapped: false, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending})), []);
  const dim = smooth((t - v.cut) / 0.45);
  if (dim <= 0.005) return null;
  return <>{CELLS.map((c, n) => {
    if (c.lit === null) {
      if (t >= v.payoff) return null;                    // Leftover takes over at the payoff (gold)
      dark[n].opacity = 0.66 * dim;
    } else {
      const k = smooth((t - c.lit) / 0.12);
      dark[n].opacity = 0.66 * dim * (1 - k);
      flash[n].opacity = 0.55 * (t >= c.lit ? Math.exp(-(t - c.lit) / 0.18) : 0);
    }
    const pos: [number, number, number] = [BIG.x + c.i + 0.5, LID, BIG.z - (c.j + 0.5)];
    return <group key={n}>
      {dark[n].opacity > 0.005 && <mesh geometry={geos[n]} material={dark[n]} position={pos} renderOrder={8} />}
      {c.lit !== null && flash[n].opacity > 0.01 && <mesh geometry={geos[n]} material={flash[n]} position={[pos[0], LID + 0.01, pos[2]]} renderOrder={9} />}
    </group>;
  })}</>;
};

/** The cutter grid: glowing lines sweep across the two 12s (horizontal and vertical together), clipped to the disc. */
const Cutter: React.FC<{t: number; v: Record<string, number>}> = ({t, v}) => {
  const lines = React.useMemo(() => SMALL.flatMap((pz) => {
    const r = pz.d / 2 - 0.05, out: {x: number; z: number; len: number; horiz: boolean; u: number}[] = [];
    for (let k = -Math.floor(pz.d / 2) + 1; k < pz.d / 2; k++) {
      const len = 2 * Math.sqrt(Math.max(0, r * r - k * k));
      out.push({x: pz.x, z: pz.z - k, len, horiz: true, u: (pz.d / 2 - k) / pz.d});
      out.push({x: pz.x + k, z: pz.z, len, horiz: false, u: (k + pz.d / 2) / pz.d});
    }
    return out;
  }), []);
  const fade = 1 - smooth((t - v.cut - 0.45) / 0.35);
  if (t < v.cut || fade <= 0.01) return null;
  return <>{lines.map((l, i) => {
    const t0 = v.cut + 0.3 * l.u;
    const o = smooth((t - t0) / 0.05) * (0.5 + 0.5 * pulse(t, t0, 0.2)) * fade;
    if (o < 0.01) return null;
    return <mesh key={i} position={[l.x, 0.8, l.z]} rotation-y={l.horiz ? 0 : Math.PI / 2} renderOrder={10}>
      <boxGeometry args={[l.len, 0.03, 0.08]} />
      <meshBasicMaterial color="#FFE6B8" toneMapped={false} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} />
    </mesh>;
  })}</>;
};

/** The ring the two 12s could not fill: gold at the payoff (a pop), then it streams into the free quarter. */
const Leftover: React.FC<{t: number; v: Record<string, number>}> = ({t, v}) => {
  const geos = React.useMemo(() => LEFT.map((c) => flatGeo(c.poly, 0.93)), []);
  const mat = React.useMemo(() => new THREE.MeshBasicMaterial({color: '#FFB238', toneMapped: false, transparent: true, depthWrite: false, side: THREE.DoubleSide}), []);
  const halo = React.useMemo(() => new THREE.MeshBasicMaterial({color: '#FFD27A', toneMapped: false, transparent: true, depthWrite: false,
    blending: THREE.AdditiveBlending, side: THREE.DoubleSide}), []);
  const on = smooth((t - v.payoff) / 0.1);
  if (on <= 0.005) return null;
  const pop = pulse(t, v.payoff, 0.25) * on;
  mat.opacity = 0.95 * on;
  mat.color.set('#FFB238').lerp(new THREE.Color('#FFF1C9'), 0.7 * pop + 0.12 * (1 + Math.sin((t - v.payoff) * 5)) / 2);
  halo.opacity = 0.6 * on * (0.7 + 0.9 * pop);
  const qc = v3(SMALL[0].x + 3, 1.0, SMALL[0].z - 3);
  return <>{LEFT.map((c, n) => {
    const e = smoother((t - v.quarter - 0.012 * n) / 0.8);
    if (e >= 0.999) return null;
    const p = v3(BIG.x + c.i + 0.5, LID + 0.02, BIG.z - (c.j + 0.5)).lerp(qc, e);
    p.y += 6 * 4 * e * (1 - e) + 0.8 * pop;
    const s = (1 - 0.7 * e) * (1 + 0.3 * pop);
    return <group key={n} position={p} scale={[s, 1, s]}>
      <mesh geometry={geos[n]} material={mat} renderOrder={12} />
      <mesh geometry={geos[n]} material={halo} scale={[2.1, 1, 2.1]} position={[0, -0.01, 0]} renderOrder={11} />
    </group>;
  })}</>;
};

/** The free quarter: a 12-inch's i, j >= 0 cells rebuilt where pizza A stood, gold first, then real pizza; leaves at the twist. */
const Quarter: React.FC<{t: number; tops: THREE.Texture[]; v: Record<string, number>}> = ({t, tops, v}) => {
  const geos = React.useMemo(() => QUARTER.map((c) => pieceGeo(c.poly, c.i, c.j)), []);
  const glow = React.useMemo(() => QUARTER.map((c) => flatGeo(c.poly, 0.95)), []);
  const top = React.useMemo(() => topMat(tops[0]), [tops]);
  const gms = React.useMemo(() => QUARTER.map(() => new THREE.MeshBasicMaterial({color: AMBER, toneMapped: false, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending})), []);
  const dash = React.useMemo(() => new THREE.MeshBasicMaterial({color: '#FFE2AA', toneMapped: false, transparent: true, depthWrite: false}), []);
  const A = SMALL[0];
  const t0 = v.quarter + 0.45;
  const out = 1 - smooth((t - v.twist) / 0.3);
  if (t < t0 - 0.05 || out <= 0.005) return null;
  dash.opacity = 0.8 * smooth((t - v.quarter - 0.2) / 0.4) * out;
  return <group scale={[1, 1, 1]}>
    {Array.from({length: 40}, (_, n) => {
      const a = (n + 0.5) / 40 * Math.PI * 2;
      if (Math.cos(a) > 0.02 && Math.sin(a) > 0.02) return null;          // the quarter itself has a real crust
      return <mesh key={`d${n}`} material={dash} position={[A.x + 5.95 * Math.cos(a), 0.05, A.z - 5.95 * Math.sin(a)]}
        rotation-y={a} renderOrder={9}><boxGeometry args={[0.14, 0.02, 0.6]} /></mesh>;
    })}
    {QUARTER.map((c, n) => {
      const k = smooth((t - t0 - 0.025 * c.n) / 0.3) * out;
      if (k <= 0.005) return null;
      const g = 1 - smooth((t - t0 - 0.6 - 0.025 * c.n) / 0.5);
      gms[n].opacity = 0.9 * g * out;
      return <group key={n} position={[A.x + c.i + 0.5, PZ_Y + (1 - k) * 1.5, A.z - (c.j + 0.5)]}>
        <mesh geometry={geos[n]} material={[top, SIDE]} scale={[k, 1, k]} castShadow receiveShadow />
        {g > 0.01 && <mesh geometry={glow[n]} position={[0, TILE_H + 0.02, 0]} renderOrder={13} material={gms[n]} />}
      </group>;
    })}
  </group>;
};

const RimGlow: React.FC<{x: number; z: number; d: number; color: string; k: number}> = ({x, z, d, color, k}) => k <= 0.01 ? null : (
  <mesh position={[x, 0.62, z]} rotation-x={Math.PI / 2}>
    <torusGeometry args={[d / 2 - 0.2, 0.24, 12, 160]} />
    <meshBasicMaterial color={color} transparent opacity={k} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
  </mesh>
);

// ---------- camera ----------
type CP = {look: THREE.Vector3; dist: number; az: number; el: number; fov: number};
const camOf = (k: CP): Cam => {
  const az = k.az * Math.PI / 180, el = k.el * Math.PI / 180;
  return {pos: v3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(k.dist).add(k.look), look: k.look.clone(), fov: k.fov};
};
const mixCP = (a: CP, b: CP, k: number): CP => k <= 0 ? a : k >= 1 ? b : ({
  look: a.look.clone().lerp(b.look, k), dist: Math.exp(lerp(Math.log(a.dist), Math.log(b.dist), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
const K_OPEN0: CP = {look: v3(2.1, 0, -8.6), dist: 238, az: 90, el: 34, fov: 14};   // long lens: true widths side by side
const K_OPEN1: CP = {look: v3(2.1, 0, -8.8), dist: 230, az: 90, el: 36, fov: 14};
const K_HIGH: CP = {look: v3(2.0, 0, -7.7), dist: 111, az: 90, el: 60, fov: 30};
const K_FILL: CP = {look: v3(2.0, 0, -7.7), dist: 108, az: 90, el: 61, fov: 30};
const K_END: CP = {look: v3(2.1, 0, -7.2), dist: 240, az: 90, el: 40, fov: 14};

/** A dimension bracket: a bold line with end ticks between two 3D points, growing from its middle, and a big label. */
const Bracket: React.FC<{a: THREE.Vector3; b: THREE.Vector3; k: number; o: number; color: string; label: string; above: boolean;
  cam: Cam; W: number; H: number; u: number}> = ({a, b, k, o, color, label, above, cam, W, H, u}) => {
  if (o <= 0.01 || k <= 0) return null;
  const m = a.clone().lerp(b, 0.5);
  const pa = project(m.clone().lerp(a, k), cam, W, H), pb = project(m.clone().lerp(b, k), cam, W, H), pm = project(m, cam, W, H);
  const tick = 26 * u;
  return (
    <>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
        <line x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y} stroke="rgba(0,0,0,0.6)" strokeWidth={17 * u} strokeLinecap="round" />
        <line x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y} stroke={color} strokeWidth={9 * u} strokeLinecap="round" />
        {[pa, pb].map((q, i) => <line key={i} x1={q.x} y1={q.y - tick} x2={q.x} y2={q.y + tick} stroke={color} strokeWidth={8 * u} strokeLinecap="round" />)}
      </svg>
      <div style={{position: 'absolute', left: pm.x, top: pm.y + (above ? -62 : 62) * u, transform: `translate(-50%,-50%) scale(${0.85 + 0.15 * smooth(k)})`,
        opacity: o * smooth((k - 0.3) / 0.4), fontFamily: "'Segoe UI Black', 'Segoe UI', Arial, sans-serif", fontWeight: 900, fontSize: 70 * u,
        color, whiteSpace: 'nowrap', textShadow: `0 ${3 * u}px ${14 * u}px rgba(0,0,0,0.95), 0 0 ${30 * u}px rgba(0,0,0,0.7)`}}>{label}</div>
    </>
  );
};

export const PizzaSizeReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const wood = useWalnut(), win3 = useWindowTex();
  const tops = useTops();

  // ---- camera: low 3/4 (frame 0 already pushing), a rise to a high 3/4 for the fill, back toward the opening for the twist
  let cp = mixCP(K_OPEN0, K_OPEN1, smooth(t / v.rise));
  cp = mixCP(cp, K_HIGH, smoother((t - v.rise) / (v.pourA - v.rise)));
  cp = mixCP(cp, K_FILL, smooth((t - v.pourA) / (v.payoff - v.pourA)));
  cp = mixCP(cp, K_END, smoother((t - v.twist + 0.3) / 1.4));
  const open = 1 - smoother(t / 0.9);
  cp = {...cp, dist: cp.dist * (1 + 0.09 * open - 0.035 * pulse(t, v.payoff, 0.22) * smooth((t - v.payoff + 0.04) / 0.04)), az: cp.az - 7 * open};
  const cam = camOf(cp);

  // ---- the 12s: live 3D until the cut, then their pieces; they drop back in at the twist (ICE rim)
  const live12 = t < v.cut + 0.42;
  const back = smoother((t - v.twist) / 0.45);
  const dropY = (1 - back) * 9 - 0.6 * Math.sin(Math.PI * clamp01((t - v.twist - 0.45) / 0.25)) * (t > v.twist + 0.45 ? 1 : 0);
  const iceRim = t >= v.twist ? 0.75 * smooth((t - v.twist - 0.3) / 0.3) : 0;
  const amberRim = 0.6 * win(t, v.tape2, v.rise, 0.3) + (t >= v.twist ? 0.45 * smooth((t - v.twist - 0.3) / 0.3) : 0);
  const iceRimOpen = 0.6 * win(t, v.tape1, v.rise, 0.3);

  // ---- brackets (hook) and rack focus
  const brO = smooth((t - v.tape1 + 0.05) / 0.12) * (1 - smooth((t - v.rise + 0.1) / 0.3));
  const A = SMALL[0], B = SMALL[1];
  const ice = [v3(A.x - 6, 1.1, A.z), v3(B.x + 6, 1.1, B.z)], amb = [v3(BIG.x - 9, 1.1, BIG.z), v3(BIG.x + 9, 1.1, BIG.z)];   // across the diameters
  const guideO = 0.8 * smooth((t - v.tape2 - 0.25) / 0.25) * brO;
  const focusFar = smooth((t - v.tape1 + 0.1) / 0.25) * (1 - smooth((t - v.tape2 + 0.1) / 0.25));
  const blurAmt = 1 - smooth((t - v.rise) / 0.5);
  const yMid = (project(v3(1, 0, A.z), cam, W, H).y + project(v3(1, 0, BIG.z), cam, W, H).y) / 2;
  const blurTop = 5 * k * blurAmt * (1 - focusFar), blurBot = 6 * k * blurAmt * focusFar;
  const g1 = project(v3(BIG.x - 9, 1.1, BIG.z), cam, W, H), g2 = project(v3(BIG.x - 9, 1.1, A.z - 2), cam, W, H);
  const g3 = project(v3(BIG.x + 9, 1.1, BIG.z), cam, W, H), g4 = project(v3(BIG.x + 9, 1.1, B.z - 2), cam, W, H);

  // ---- the free-quarter label (where B stood) and the payoff bloom
  const pLab = project(v3(B.x, 1, B.z), cam, W, H);
  const labO = smooth((t - v.quarter - 0.75) / 0.35) * (1 - smooth((t - v.twist) / 0.3));
  const burst = pulse(t, v.payoff, 0.35) * smooth((t - v.payoff + 0.03) / 0.06);
  const pb = project(v3(BIG.x, 0, BIG.z), cam, W, H);

  return (
    <AbsoluteFill style={{background: BG3}}>
      <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <color attach="background" args={[BG3]} />
        <Env intensity={0.22} />
        <Rig cam={cam} />
        <Lights />
        <mesh rotation-x={-Math.PI / 2} receiveShadow><planeGeometry args={[220, 160]} />
          <meshStandardMaterial map={wood} roughness={0.5} metalness={0} /></mesh>
        <mesh position={[0, 40, -90]}><planeGeometry args={[260, 130]} /><meshBasicMaterial map={win3} toneMapped={false} /></mesh>
        {live12 && SMALL.map((pz) => <Pizza key={pz.seed} d={12} pos={v3(pz.x, PZ_Y, pz.z)} seed={pz.seed} />)}
        {back > 0.001 && SMALL.map((pz) => <Pizza key={`b${pz.seed}`} d={12} pos={v3(pz.x, PZ_Y + dropY, pz.z)} seed={pz.seed} />)}
        <Pizza d={18} pos={v3(BIG.x, PZ_Y, BIG.z)} seed={BIG.seed} />
        {SMALL.map((pz) => <RimGlow key={`i${pz.seed}`} x={pz.x} z={pz.z} d={12} color={ICE} k={Math.max(iceRimOpen * (live12 ? 1 : 0), iceRim)} />)}
        <RimGlow x={BIG.x} z={BIG.z} d={18} color={AMBER} k={amberRim} />
        <Cells t={t} v={v} />
        {tops && <Pieces t={t} tops={tops} v={v} o={1} />}
        <Cutter t={t} v={v} />
        <Leftover t={t} v={v} />
        {tops && <Quarter t={t} tops={tops} v={v} />}
        <Steam t={t} k={(1 - smooth((t - v.cut) / 1.0)) + smooth((t - v.twist - 0.5) / 1.0)} />
      </ThreeCanvas>
      {/* rack focus: blur the out-of-focus half (the 12s behind, or the 18 in front) */}
      {blurTop > 0.05 && <div style={{position: 'absolute', inset: 0, backdropFilter: `blur(${blurTop}px)`,
        maskImage: `linear-gradient(to bottom, black 0px, black ${yMid - 120 * k}px, transparent ${yMid + 60 * k}px)`,
        WebkitMaskImage: `linear-gradient(to bottom, black 0px, black ${yMid - 120 * k}px, transparent ${yMid + 60 * k}px)`}} />}
      {blurBot > 0.05 && <div style={{position: 'absolute', inset: 0, backdropFilter: `blur(${blurBot}px)`,
        maskImage: `linear-gradient(to bottom, transparent 0px, transparent ${yMid - 40 * k}px, black ${yMid + 140 * k}px)`,
        WebkitMaskImage: `linear-gradient(to bottom, transparent 0px, transparent ${yMid - 40 * k}px, black ${yMid + 140 * k}px)`}} />}
      {guideO > 0.01 && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: guideO}}>
        {[[g1, g2], [g3, g4]].map(([q1, q2], i) => <line key={i} x1={q1.x} y1={q1.y} x2={q2.x} y2={q2.y} stroke={AMBER}
          strokeWidth={4 * k} strokeDasharray={`${14 * k} ${12 * k}`} />)}
      </svg>}
      <Bracket a={ice[0]} b={ice[1]} k={smoother((t - v.tape1) / 0.3)} o={brO} color={ICE} label="24 in" above cam={cam} W={W} H={H} u={k} />
      <Bracket a={amb[0]} b={amb[1]} k={smoother((t - v.tape2) / 0.3)} o={brO} color={AMBER} label="18 in" above={false} cam={cam} W={W} H={H} u={k} />
      {labO > 0.01 && <div style={{position: 'absolute', left: pLab.x, top: pLab.y, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * labO})`,
        opacity: labO, textAlign: 'center', fontFamily: SERIF, fontWeight: 700, fontSize: 76 * k, lineHeight: 1.05, color: INK,
        textShadow: `0 ${3 * k}px ${14 * k}px rgba(0,0,0,0.9), 0 0 ${30 * k}px rgba(0,0,0,0.7)`}}>
        + a <span style={{color: AMBER}}>free</span><br />quarter!</div>}
      {/* frame-0 hit flash and the payoff bloom */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(255,240,215,0.4), transparent 62%)',
        opacity: pulse(t, 0, 0.12) * 0.5, mixBlendMode: 'screen'}} />
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${pb.x}px ${pb.y}px, ${AMBER}99, transparent 50%)`,
        opacity: 0.6 * burst, mixBlendMode: 'screen'}} />
      {/* vignette + soft fades: the top 220 px, the right 140 px and the bottom 420 px stay calm for the Shorts UI */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 46% 50%, transparent 55%, rgba(4,6,12,0.55) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 520 * k, background: 'linear-gradient(to bottom, rgba(10,17,32,0.92) 0%, rgba(10,17,32,0.65) 50%, rgba(10,17,32,0) 100%)'}} />
      <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: 190 * k, background: 'linear-gradient(to left, rgba(10,17,32,0.85) 0%, rgba(10,17,32,0.5) 45%, rgba(10,17,32,0) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1380 * k, bottom: 0,
        background: 'linear-gradient(to bottom, rgba(10,17,32,0) 0%, rgba(10,17,32,0.55) 45%, rgba(10,17,32,0.8) 100%)'}} />
    </AbsoluteFill>
  );
};
