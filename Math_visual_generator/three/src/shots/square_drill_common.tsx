/** square_drill: shared 3D kit for the three shots (hook, float, finale).
 *
 * World: y up. The guide plate's top is at y = PLATE_T, the workpiece block's top at y = 0, the bench below the block.
 * 2D bit geometry (square_drill_geom.ts) maps 2D (x, y) -> world (x, ·, -y). The bit is an extruded fluted Reuleaux
 * triangle of width W = 1 = the guide's opening; its centre follows centre(θ) exactly while it is in the guide.
 * The hole is the exact swept region (98.77% of the square) extruded into the block; a floor cap at -depth hides the
 * part not yet cut, so the hole deepens as the bit plunges.
 */
import React, {useMemo} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cam, MONO, project, rng} from '../lib';
import {V2, W, centre, fluted, reuleaux, sliver, swept} from './square_drill_geom';

export {W, centre};
export const PLATE_T = 0.12;      // guide plate thickness
export const PLATE_S = 2.5;       // guide plate size
export const BLOCK_S = 3.3;       // workpiece block size
export const BLOCK_H = 1.15;
export const L = 0.5;             // cutting body length
export const SHANK_R = 0.17, SHANK_L = 1.5;
export const DEPTH = 0.45;        // final hole depth
export const FONT = "Candara, 'Segoe UI', sans-serif";
export const TAU = Math.PI * 2;

export type Pal = {BG: string; INK: string; DIM: string; AMBER: string; ICE: string; ROSE: string; LIME: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#120C0A', INK: p.INK ?? '#F3E9E1', DIM: p.DIM ?? '#9C8578', AMBER: p.AMBER ?? '#FF8A3D',
  ICE: p.ICE ?? '#FFD08A', ROSE: p.ROSE ?? '#E2483D', LIME: p.LIME ?? '#C9D66B'});

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const a = clamp01(x); return a * a * (3 - 2 * a); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const w3 = (x: number, y: number, h: number) => new THREE.Vector3(x, h, -y);   // 2D -> world

/** Camera blend (position, target and fov), for glides between framed views. */
export const mixCam = (a: Cam, b: Cam, k: number): Cam => ({pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)});
/** Straight top-down view in which the width W spans `px` pixels at height h (screen-up = world -z = 2D +y). */
export const topCam = (x: number, y: number, h: number, px = 432, fov = 10, height = 1080): Cam => {
  const D = (W * height) / px / 2 / Math.tan((fov * Math.PI) / 360);
  return {pos: new THREE.Vector3(x, h + D, -y + D * 1e-4), look: w3(x, y, h), fov};
};

// ---------------- geometry (module-level, built once) ----------------
let _swept: V2[] | null = null;
export const SWEPT = () => (_swept ??= swept());
const shapeOf = (P: V2[]) => { const s = new THREE.Shape(); P.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath(); return s; };
const pathOf = (P: V2[]) => { const s = new THREE.Path(); P.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); s.closePath(); return s; };
/** Extrude a 2D shape upward: shape (x, y) -> world (x, z0..z0+depth, -y). */
const upExtrude = (shape: THREE.Shape, depth: number, y0: number, bevel = 0) => {
  const g = new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelOffset: -bevel, bevelThickness: bevel, bevelSegments: 3, steps: 1, curveSegments: 4});
  g.rotateX(-Math.PI / 2); g.translate(0, y0, 0); g.computeVertexNormals(); return g;
};
const square = (s: number): V2[] => [[-s / 2, -s / 2], [s / 2, -s / 2], [s / 2, s / 2], [-s / 2, s / 2]];

// ---------------- textures ----------------
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat = 1) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); t.anisotropy = 8; return t;
};
let _brushed: THREE.Texture | null = null;
/** Fine directional streaks (brushed / ground steel), used as a roughness map. */
const brushed = () => (_brushed ??= canvasTex(1024, 1024, (g) => {
  const r = rng(11); g.fillStyle = 'rgb(120,120,120)'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2600; i++) {
    const y = r() * 1024, v = 80 + r() * 110; g.strokeStyle = `rgba(${v},${v},${v},${0.25 + r() * 0.35})`;
    g.lineWidth = 0.6 + r() * 1.6; g.beginPath(); const x = r() * 1024; g.moveTo(x - 300, y); g.lineTo(x + 300, y + (r() - 0.5) * 2); g.stroke();
  }
}));
let _swirl: THREE.Texture | null = null;
/** Machining marks on the hole's floor: fine concentric arcs left by the turning bit. */
const swirl = () => (_swirl ??= canvasTex(1024, 1024, (g) => {
  const r = rng(5); g.fillStyle = 'rgb(130,130,130)'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 420; i++) {
    const rad = 20 + r() * 560, v = 70 + r() * 120; g.strokeStyle = `rgba(${v},${v},${v},0.5)`; g.lineWidth = 0.8 + r() * 1.5;
    g.beginPath(); g.arc(512 + (r() - 0.5) * 80, 512 + (r() - 0.5) * 80, rad, r() * TAU, r() * TAU + 1 + r() * 3); g.stroke();
  }
}));

// ---------------- materials ----------------
export const useMats = (P: Pal) => useMemo(() => {
  const steel = (color: string, rough: number, an = 0.6) => new THREE.MeshPhysicalMaterial({
    color, metalness: 1, roughness: rough, roughnessMap: brushed(), anisotropy: an, clearcoat: 0.15, clearcoatRoughness: 0.4, transparent: true});
  return {
    block: steel('#B5ADA6', 0.42, 0.5),
    plate: steel('#8E8780', 0.34, 0.8),
    bit: new THREE.MeshPhysicalMaterial({color: '#C4BCB4', metalness: 1, roughness: 0.34, envMapIntensity: 1.2, roughnessMap: brushed(), anisotropy: 0.9,
      clearcoat: 0.3, clearcoatRoughness: 0.2, transparent: true}),
    shank: Object.assign(steel('#C9C2BA', 0.24, 0.4), {envMapIntensity: 1.8}),
    chuck: steel('#5E5852', 0.36, 0.3),
    chuckRing: steel('#A9A29B', 0.25, 0.6),
    floor: new THREE.MeshPhysicalMaterial({color: '#C2BAB2', metalness: 1, roughness: 0.3, roughnessMap: swirl(), emissive: new THREE.Color(P.AMBER),
      emissiveIntensity: 0, transparent: true}),
    bolt: new THREE.MeshStandardMaterial({color: '#3E3A36', metalness: 0.9, roughness: 0.35}),
    bench: new THREE.MeshStandardMaterial({color: '#2A1D16', metalness: 0.2, roughness: 0.85}),
    chip: new THREE.MeshStandardMaterial({color: '#C9A070', metalness: 0.95, roughness: 0.3}),
  };
}, [P.AMBER]);
export type Mats = ReturnType<typeof useMats>;

// ---------------- the workshop: bench, block with its hole, guide plate ----------------
export const Workshop: React.FC<{M: Mats; P: Pal; depth: number; hot?: number; o?: number; plateO?: number}> = ({M, P, depth, hot = 0, o = 1, plateO = 1}) => {
  const g = useMemo(() => {
    const S = SWEPT();
    const blockShape = shapeOf(square(BLOCK_S)); blockShape.holes.push(pathOf(S));
    const plateShape = shapeOf(square(PLATE_S)); plateShape.holes.push(pathOf(square(W)));
    const floor = new THREE.ShapeGeometry(shapeOf(S)); floor.rotateX(-Math.PI / 2);
    // planar UVs on the floor so the swirl marks are centred
    const uv = floor.attributes.uv as THREE.BufferAttribute, pos = floor.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) * 0.9 + 0.5, -pos.getZ(i) * 0.9 + 0.5);
    return {
      block: upExtrude(blockShape, BLOCK_H, -BLOCK_H, 0.012),
      plate: upExtrude(plateShape, PLATE_T, 0, 0.008),
      floor,
    };
  }, []);
  M.floor.emissiveIntensity = 0.55 * hot;
  for (const m of [M.block, M.plate, M.floor, M.bolt, M.bench]) { m.opacity = o; m.transparent = o < 0.999; }
  M.plate.opacity = o * plateO; M.plate.transparent = o * plateO < 0.999;
  const bolts = [-1, 1].flatMap((sx) => [-1, 1].map((sz) => [sx * (PLATE_S / 2 - 0.22), sz * (PLATE_S / 2 - 0.22)]));
  return (
    <group>
      <mesh geometry={g.block} material={M.block} castShadow receiveShadow />
      <mesh geometry={g.floor} material={depth < 0.004 ? M.block : M.floor} position={[0, -Math.max(depth, 0.0005), 0]} receiveShadow />
      {plateO > 0.01 && <mesh geometry={g.plate} material={M.plate} position={[0, 0.0005, 0]} castShadow receiveShadow />}
      {plateO > 0.01 && bolts.map(([x, z], i) => (
        <group key={i} position={[x, PLATE_T + 0.025, z]}>
          <mesh material={M.bolt} castShadow><cylinderGeometry args={[0.085, 0.085, 0.05, 6]} /></mesh>
          <mesh material={M.bolt} position={[0, 0.026, 0]}><cylinderGeometry args={[0.05, 0.05, 0.004, 24]} /></mesh>
        </group>))}
      <mesh material={M.bench} rotation={[-Math.PI / 2, 0, 0]} position={[0, -BLOCK_H - 0.001, 0]} receiveShadow>
        <planeGeometry args={[60, 60]} />
      </mesh>
      {hot > 0.01 && <pointLight position={[0, -depth + 0.15, 0]} color={P.AMBER} intensity={1.6 * hot} distance={2.5} decay={2} />}
    </group>
  );
};

/** The uncut slivers (block material left in the four corners), as a glowing overlay; `which` picks corners. */
export const Slivers: React.FC<{color: string; o: number; depth: number; which?: [number, number][]}> = ({color, o, depth, which}) => {
  const geos = useMemo(() => ([[1, 1], [-1, 1], [-1, -1], [1, -1]] as [number, number][]).map(([sx, sy]) => {
    const P = sliver(SWEPT(), sx, sy); const g = upExtrude(shapeOf(P), 1, 0); return {sx, sy, g};
  }), []);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4}), [color]);
  mat.opacity = o;
  if (o <= 0.005) return null;
  return <>{geos.filter((x) => !which || which.some(([a, b]) => a === x.sx && b === x.sy)).map((x, i) =>
    <mesh key={i} geometry={x.g} material={mat} position={[0, -depth, 0]} scale={[1, depth + 0.004, 1]} renderOrder={30} />)}</>;
};

// ---------------- the bit ----------------
/** The fluted Reuleaux bit + its round shank. `pos` = centre of the bit's bottom face (world). */
export const Bit: React.FC<{M: Mats; P: Pal; pos: THREE.Vector3; theta: number; o?: number; shankO?: number; edges?: number; outline?: number}> =
  ({M, P, pos, theta, o = 1, shankO = 1, edges = 0, outline = 0}) => {
  const g = useMemo(() => {
    const body = upExtrude(shapeOf(fluted()), L, 0, 0.006);
    // outline ring on the top face: the true Reuleaux boundary, a thin band
    const outer = reuleaux(0, 96), inner = outer.map(([x, y]) => [x * 0.985, y * 0.985] as V2);
    const ring = shapeOf(outer); ring.holes.push(pathOf(inner.slice().reverse()));
    const rg = new THREE.ShapeGeometry(ring); rg.rotateX(-Math.PI / 2);
    return {body, rg};
  }, []);
  const edgeMat = useMemo(() => new THREE.MeshBasicMaterial({color: P.AMBER, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}), [P.AMBER]);
  const ringMat = useMemo(() => new THREE.MeshBasicMaterial({color: P.AMBER, transparent: true, depthWrite: false, side: THREE.DoubleSide}), [P.AMBER]);
  edgeMat.opacity = edges; ringMat.opacity = outline;
  M.bit.opacity = o; M.bit.transparent = o < 0.999; M.bit.depthWrite = o > 0.5;
  M.shank.opacity = o * shankO; M.shank.transparent = o * shankO < 0.999; M.shank.depthWrite = o * shankO > 0.5;
  const verts = [0, 1, 2].map((k) => { const a = Math.PI / 2 + (k * TAU) / 3; return [Math.cos(a) / Math.sqrt(3), Math.sin(a) / Math.sqrt(3)]; });
  return (
    <group position={pos} rotation={[0, theta, 0]}>
      <mesh geometry={g.body} material={M.bit} castShadow receiveShadow />
      {o * shankO > 0.01 && <mesh material={M.shank} position={[0, L + SHANK_L / 2, 0]} castShadow>
        <cylinderGeometry args={[SHANK_R, SHANK_R, SHANK_L, 48]} />
      </mesh>}
      {edges > 0.01 && verts.map(([x, y], i) => (
        <mesh key={i} material={edgeMat} position={[x * 0.995, L / 2, -y * 0.995]} renderOrder={35}>
          <cylinderGeometry args={[0.012, 0.012, L * 0.98, 8]} />
        </mesh>))}
      {outline > 0.01 && <mesh geometry={g.rg} material={ringMat} position={[0, L + 0.004, 0]} renderOrder={36} />}
    </group>
  );
};

// ---------------- the floating chuck ----------------
/** The chuck: the housing stays on the spindle axis (x = z = 0); its inner plate slides with the bit (`off`, world). */
export const Chuck: React.FC<{M: Mats; y: number; off: THREE.Vector3; o?: number}> = ({M, y, off, o = 1}) => {
  for (const m of [M.chuck, M.chuckRing]) { m.opacity = o; m.transparent = o < 0.999; m.depthWrite = o > 0.5; }
  if (o <= 0.01) return null;
  return (
    <group position={[0, y, 0]}>
      <mesh material={M.chuck} position={[0, 0.5, 0]} castShadow><cylinderGeometry args={[0.6, 0.6, 0.7, 64]} /></mesh>
      <mesh material={M.chuckRing} position={[0, 0.12, 0]} castShadow><cylinderGeometry args={[0.64, 0.64, 0.1, 64]} /></mesh>
      <mesh material={M.chuckRing} position={[0, 0.88, 0]}><cylinderGeometry args={[0.64, 0.64, 0.08, 64]} /></mesh>
      <mesh material={M.shank} position={[0, 1.4, 0]} castShadow><cylinderGeometry args={[0.22, 0.22, 0.9, 32]} /></mesh>
      {/* inner floating plate: slides with the bit's axis */}
      <group position={[off.x, 0, off.z]}>
        <mesh material={M.chuckRing} position={[0, 0.02, 0]} castShadow><cylinderGeometry args={[0.36, 0.36, 0.1, 48]} /></mesh>
        <mesh material={M.chuck} position={[0, -0.05, 0]}><cylinderGeometry args={[0.24, 0.26, 0.1, 32]} /></mesh>
      </group>
    </group>
  );
};

// ---------------- chips and sparks ----------------
type Chip = {b: number; x: number; z: number; vx: number; vy: number; vz: number; s: number; rx: number; ry: number; col: THREE.Color};
const G = 6.5;
/** Curled steel chips thrown out of the opening while the bit cuts, landing and staying on the plate. Pure in t. */
export const useChips = (n: number, t0: number, t1: number, seed: number) => useMemo(() => {
  const r = rng(seed); const chips: Chip[] = [];
  const cols = ['#C9A070', '#B48B5E', '#7E8DB0', '#D8C7A8', '#A58A6A'].map((c) => new THREE.Color(c));
  for (let i = 0; i < n; i++) {
    const side = Math.floor(r() * 4), u = (r() - 0.5) * 0.9;
    const [nx, nz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][side];
    const x = nx ? nx * 0.5 : u, z = nz ? nz * 0.5 : u;
    const sp = 0.5 + r() * 1.3;
    chips.push({b: t0 + (t1 - t0) * Math.pow(r(), 0.8), x, z, vx: nx * sp + (r() - 0.5) * 0.5, vy: 1.2 + r() * 1.6, vz: nz * sp + (r() - 0.5) * 0.5,
      s: 0.6 + r() * 0.9, rx: (r() - 0.5) * 30, ry: (r() - 0.5) * 30, col: cols[Math.floor(r() * cols.length)]});
  }
  const geo = new THREE.TorusGeometry(0.022, 0.006, 5, 12, 4.2);
  const mat = new THREE.MeshStandardMaterial({metalness: 0.95, roughness: 0.3, vertexColors: false});
  const mesh = new THREE.InstancedMesh(geo, mat, n); mesh.castShadow = true; mesh.frustumCulled = false;
  chips.forEach((c, i) => mesh.setColorAt(i, c.col));
  return {chips, mesh};
}, [n, t0, t1, seed]);
export const setChips = (C: ReturnType<typeof useChips>, t: number, o = 1) => {
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
  C.chips.forEach((c, i) => {
    let a = t - c.b; const y0 = PLATE_T + 0.02;
    if (a < 0) { s.setScalar(0); m.compose(p.set(0, -50, 0), q, s); C.mesh.setMatrixAt(i, m); return; }
    // landing height: plate, else block top, else bench
    const land = (h: number) => (c.vy + Math.sqrt(c.vy * c.vy + 2 * G * (y0 - h))) / G;
    let ta = land(PLATE_T + 0.006); let x = c.x + c.vx * ta, z = c.z + c.vz * ta; let floorH = PLATE_T + 0.006;
    if (Math.max(Math.abs(x), Math.abs(z)) > PLATE_S / 2) { ta = land(0.006); x = c.x + c.vx * ta; z = c.z + c.vz * ta; floorH = 0.006;
      if (Math.max(Math.abs(x), Math.abs(z)) > BLOCK_S / 2) { ta = land(-BLOCK_H + 0.006); floorH = -BLOCK_H + 0.006; } }
    a = Math.min(a, ta);
    p.set(c.x + c.vx * a, Math.max(floorH, y0 + c.vy * a - 0.5 * G * a * a), c.z + c.vz * a);
    e.set(c.rx * a, c.ry * a, 0.3 * c.rx * a); q.setFromEuler(e); s.setScalar(c.s * o);
    m.compose(p, q, s); C.mesh.setMatrixAt(i, m);
  });
  C.mesh.instanceMatrix.needsUpdate = true;
};

let _spark: THREE.Texture | null = null;
const sparkTex = () => (_spark ??= (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})());
/** Soft additive glow that ignores depth. */
export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number}> = ({pos, scale, color, opacity = 1}) =>
  opacity <= 0.003 ? null : (
    <sprite position={pos} scale={[scale, scale, 1]} renderOrder={40}>
      <spriteMaterial map={sparkTex()} color={color} transparent opacity={opacity} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} />
    </sprite>);
/** A few short-lived ember sparks at the cutting corners, seeded. */
export const Sparks: React.FC<{t: number; t0: number; t1: number; color: string; seed?: number; n?: number}> = ({t, t0, t1, color, seed = 9, n = 36}) => {
  const S = useMemo(() => { const r = rng(seed); return Array.from({length: n}, () => {
    const side = Math.floor(r() * 4); const [nx, nz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][side];
    return {b: t0 + (t1 - t0) * r(), x: nx ? nx * 0.5 : (r() - 0.5) * 0.9, z: nz ? nz * 0.5 : (r() - 0.5) * 0.9, vx: nx * (1 + r() * 2), vz: nz * (1 + r() * 2), vy: 1 + r() * 2, life: 0.18 + r() * 0.25};
  }); }, [t0, t1, seed, n]);
  return <>{S.map((s, i) => { const a = t - s.b; if (a < 0 || a > s.life) return null; const k = 1 - a / s.life;
    return <Glow key={i} pos={new THREE.Vector3(s.x + s.vx * a, PLATE_T + 0.03 + s.vy * a - 3 * a * a, s.z + s.vz * a)} scale={0.06 + 0.05 * k} color={color} opacity={0.9 * k} />; })}</>;
};

// ---------------- lights, environment, background ----------------
export const Lights: React.FC<{P: Pal; key_?: number; rim?: number}> = ({P, key_ = 1, rim = 1}) => {
  const dl = useMemo(() => {
    const l = new THREE.DirectionalLight('#FFE1C2', 2.0); l.position.set(2.4, 5.6, -4.2); l.castShadow = true;
    l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02;
    const c = l.shadow.camera as THREE.OrthographicCamera; c.left = -3.5; c.right = 3.5; c.top = 3.5; c.bottom = -3.5; c.near = 0.5; c.far = 20;
    return l;
  }, []);
  dl.intensity = 2.0 * key_;
  return (
    <>
      <primitive object={dl} />
      <primitive object={dl.target} />
      <directionalLight position={[-3.8, 2.0, 3.9]} intensity={3.6 * rim} color={P.AMBER} />
      <directionalLight position={[4.5, 1.0, 1.5]} intensity={0.9 * rim} color={'#FFC59A'} />
      <directionalLight position={[-4.5, 1.4, -2.5]} intensity={0.5 * rim} color={'#C9B8A8'} />
      <hemisphereLight args={['#5A4030', '#0A0605', 0.35]} />
    </>
  );
};

export const Env: React.FC<{intensity?: number}> = ({intensity = 0.55}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = intensity;
    scene.fog = new THREE.Fog('#1A100B', 7, 22);
  }, [gl, scene, intensity]);
  return null;
};

/** The Manim backdrop (sd_bg.png) as the scene's own background, so cuts are seamless. */
export const useBg = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('sd_bg'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('sd_bg.png'), (t) => { t.colorSpace = THREE.SRGBColorSpace; setTex(t); }, undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
export const SceneBg: React.FC<{tex: THREE.Texture}> = ({tex}) => { const {scene} = useThree(); scene.background = tex; return null; };

/** A dimming veil drawn in 3D right in front of the camera (fades the scene toward the backdrop colour). */
export const Veil: React.FC<{cam: Cam; o: number; color: string}> = ({cam, o, color}) => {
  if (o <= 0.003) return null;
  const d = cam.look.clone().sub(cam.pos).normalize();
  return (
    <mesh position={cam.pos.clone().add(d.multiplyScalar(0.3))} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), d.clone().negate())} renderOrder={20}>
      <planeGeometry args={[4, 4]} />
      <meshBasicMaterial color={color} transparent opacity={o} depthTest={false} depthWrite={false} />
    </mesh>
  );
};

// ---------------- 2D overlays ----------------
/** The opening question, typed word by word on the spoken words (times = when each word appears). */
export const Question: React.FC<{words: string[]; times: number[]; t: number; o: number; P: Pal; u: number; top?: number}> = ({words, times, t, o, P, u, top = 70}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: top * u, textAlign: 'center', opacity: o, fontFamily: FONT, fontSize: 78 * u, color: P.INK,
               letterSpacing: 0.5, textShadow: '0 4px 30px rgba(0,0,0,0.85)'}}>
    {words.map((w, i) => { const k = smooth((t - times[i]) / 0.22);
      return <span key={i} style={{display: 'inline-block', opacity: k, transform: `translateY(${(1 - k) * 14 * u}px)`, marginRight: 18 * u,
                                   color: /square/i.test(w) ? P.AMBER : P.INK}}>{w}</span>; })}
  </div>
);
/** A small honest note, top-right. */
export const Note: React.FC<{text: string; o: number; P: Pal; u: number}> = ({text, o, P, u}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', right: 44 * u, top: 36 * u, opacity: o, fontFamily: MONO, fontSize: 20 * u, letterSpacing: 3, color: P.DIM}}>{text}</div>
);
/** A label pinned to a 3D point (Candara caps, a leader tick). */
export const Pin: React.FC<{at: THREE.Vector3; cam: Cam; width: number; height: number; text: string; color: string; o: number; u: number; side?: 'l' | 'r'; size?: number}> =
  ({at, cam, width, height, text, color, o, u, side = 'r', size = 38}) => {
  if (o <= 0.01) return null;
  const p = project(at, cam, width, height); if (!p.vis) return null;
  const right = side === 'l';
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y, opacity: o, transform: right ? `translate(calc(-100% - ${26 * u}px),-50%)` : `translate(${26 * u}px,-50%)`}}>
      <div style={{position: 'absolute', [right ? 'right' : 'left']: -26 * u, top: '50%', width: 18 * u, height: 3 * u, background: color}} />
      <div style={{fontFamily: FONT, fontWeight: 700, fontSize: size * u, letterSpacing: 3 * u, color, whiteSpace: 'nowrap', textShadow: '0 0 18px rgba(0,0,0,0.95)'}}>{text}</div>
    </div>
  );
};

// ---------------- time helpers ----------------
/** ∫₀ᵗ f — spin angles from a speed profile, a pure function of t. */
export const integrate = (f: (t: number) => number, t: number, dt = 1 / 240) => {
  let a = 0; for (let s = 0; s < t; s += dt) { const h = Math.min(dt, t - s); a += f(s + h / 2) * h; } return a;
};
/** Phase to add so that an angle that reaches `raw` at the end shows a vertex straight up (θ ≡ 0 mod 120°). */
export const snapPhase = (raw: number) => { const P3 = TAU / 3; return -(((raw % P3) + P3) % P3); };
/** Smooth bump: 0 -> 1 -> 0 around t0 (gaussian, width s). */
export const bump = (t: number, t0: number, s = 0.2) => Math.exp(-(((t - t0) / s) ** 2));
