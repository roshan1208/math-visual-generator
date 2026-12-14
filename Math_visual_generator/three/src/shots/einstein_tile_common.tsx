/** einstein_tile: shared kit for the glazed-tile floors.
 *
 * The tilings come from videos/einstein_tile/export3d.py (hat.py / spectre.py: the authors' exact substitutions,
 * checked in verify.py), never placed by eye. Data plane (x, y) maps to world (x, 0, -y); tiles are extruded,
 * bevelled ceramic with a clear glaze; the floor fades into the paper backdrop (a copy of the Manim background)
 * through fog of the same colour, so the cut to and from the Manim frames is seamless.
 */
import React from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Cam, rng} from '../lib';

export const THICK = 0.16;          // tile thickness (hat ~3 units across)
const BEVEL = 0.045;
const GROUT = 0.05;                 // half the joint width between tiles
export const FOG = '#F3ECE0';       // the paper backdrop's tone near the centre of the frame

// ---------- data -----------------------------------------------------------------------------------------
export type HatData = {outline: number[][]; s: number; n: number; h: number[]; hero: number; mirror: number;
  l0: number[]; l1: number[]; l2: number[]; l3: number[];
  c0: [string, number[]][]; c1: [string, number[]][]; c2: [string, number[]][]; c3: [string, number[]][]};
export type SpectreData = {outline: number[][]; n: number; t: number[]};

const cache: Record<string, unknown> = {};
export function useJson<T>(file: string): T | null {
  const [data, setData] = React.useState<T | null>((cache[file] as T) ?? null);
  const [handle] = React.useState(() => (cache[file] ? null : delayRender(`json ${file}`)));
  React.useEffect(() => {
    if (cache[file]) return;
    fetch(staticFile(file)).then((r) => r.json()).then((j) => { cache[file] = j; setData(j as T); })
      .catch((e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (data && handle !== null) continueRender(handle); }, [data, handle]);
  return data;
}
export const useHats = () => useJson<HatData>('et_hats.json');
export const useSpectres = () => useJson<SpectreData>('et_spectres.json');

export const useBg = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('et_bg'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('et_bg.png'), (t) => { t.colorSpace = THREE.SRGBColorSpace; setTex(t); }, undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
export const SceneBg: React.FC<{tex: THREE.Texture; fogNear: number; fogFar: number}> = ({tex, fogNear, fogFar}) => {
  const {scene} = useThree();
  scene.background = tex;
  // exponential-squared haze: spreads the fade over many screen rows at grazing angles (linear fog left a hard
  // band at the horizon). ~92% fogged at fogFar; fogNear is kept in the signature for callers but unused.
  void fogNear;
  if (!(scene.fog instanceof THREE.FogExp2)) scene.fog = new THREE.FogExp2(FOG, 1.6 / fogFar);
  (scene.fog as THREE.FogExp2).density = 1.6 / fogFar;
  return null;
};

/** Studio reflections for the clear glaze (a neutral room, prefiltered once). */
export const Env: React.FC<{intensity?: number}> = ({intensity = 0.55}) => {
  const {gl, scene} = useThree();
  const env = React.useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const t = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return t;
  }, [gl]);
  scene.environment = env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = intensity;
  return null;
};

// ---------- geometry ----------------------------------------------------------------------------------------
/** Extruded, bevelled tile lying on the floor (top at y = THICK), inset by GROUT so neighbours show a joint.
 * mirror: the reflected shape (y -> -y), built as its own geometry so instance matrices stay pure rotations. */
export function tileGeometry(outline: number[][], scale: number, mirror = false, inset = GROUT, bevel = BEVEL): THREE.BufferGeometry {
  let pts = outline.map(([x, y]) => new THREE.Vector2(x * scale, (mirror ? -y : y) * scale));
  if (mirror) pts = pts.reverse();
  if (THREE.ShapeUtils.isClockWise(pts)) pts = pts.reverse();
  const shape = new THREE.Shape(pts);
  const g = new THREE.ExtrudeGeometry(shape, {depth: THICK - 2 * bevel, bevelEnabled: true, bevelThickness: bevel,
    bevelSize: bevel, bevelOffset: -bevel - inset, bevelSegments: 1, curveSegments: 1, steps: 1});
  g.translate(0, 0, bevel);
  g.rotateX(-Math.PI / 2);   // shape (x, y) -> world (x, -z); extrusion -> up
  // smooth across the facets of curved edges (< 30 degrees); the 45-degree bevel keeps tops flat and rims crisp
  return toCreasedNormals(g, 30 * Math.PI / 180);
}

/** World position and yaw of data-plane tile (x, y, angle). */
export const tileMatrix = (x: number, y: number, ang: number, lift = 0, m = new THREE.Matrix4()) =>
  m.makeRotationY(ang).setPosition(x, lift, -y);

export const toWorld = (x: number, y: number, h = 0) => new THREE.Vector3(x, h, -y);

/** Hat centre (in data coords) of hat i: the transformed centroid of the outline. */
export function hatCentre(d: HatData, i: number): [number, number] {
  const [x, y, a, r] = d.h.slice(4 * i, 4 * i + 4);
  let cx = 0, cy = 0;
  for (const [px, py] of d.outline) { cx += px; cy += py; }
  cx = (cx / d.outline.length) * d.s; cy = (cy / d.outline.length) * d.s * (r ? -1 : 1);
  return [x + Math.cos(a) * cx - Math.sin(a) * cy, y + Math.sin(a) * cx + Math.cos(a) * cy];
}

// ---------- materials --------------------------------------------------------------------------------------
export const IVORY = '#EFE5D1';
export const TEAL = '#0F6B64';
export const BISQUE = '#D9B48C';
export const GROUT_C = '#B9AE99';

/** The colour an instanced floor actually shows: material colour x instance colour (both `base`), i.e. base^2 in
 * linear light. Single (non-instanced) tiles use sq(base) so they match the floor exactly. */
export const sq = (base: string) => { const c = new THREE.Color(base); c.setRGB(c.r * c.r, c.g * c.g, c.b * c.b); return c; };

export const glaze = (color: string | THREE.Color, rough = 0.32, coatRough = 0.06) => new THREE.MeshPhysicalMaterial({
  color, roughness: rough, metalness: 0, clearcoat: 1, clearcoatRoughness: coatRough, sheen: 0, ior: 1.5});
export const bisque = () => new THREE.MeshStandardMaterial({color: BISQUE, roughness: 0.92, metalness: 0});

/** Instanced floor of tiles (one InstancedMesh per glaze), with a subtle per-tile glaze variation. */
export function buildInstanced(geo: THREE.BufferGeometry, mat: THREE.Material, items: number[][], base: string,
                               jitter = 0.05, seed = 3): THREE.InstancedMesh {
  const mesh = new THREE.InstancedMesh(geo, mat, Math.max(1, items.length));
  const m = new THREE.Matrix4(), c = new THREE.Color(), b = new THREE.Color(base), r = rng(seed);
  items.forEach(([x, y, a], i) => {
    mesh.setMatrixAt(i, tileMatrix(x, y, a, 0, m));
    const k = 1 + (r() - 0.5) * 2 * jitter, w = (r() - 0.5) * jitter;
    c.setRGB(b.r * k + w * 0.3, b.g * k, b.b * k - w * 0.3);
    mesh.setColorAt(i, c);
  });
  mesh.count = items.length;
  mesh.castShadow = true; mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

/** Hats split into ordinary / mirror floors, optionally leaving some out (heroes animated separately). */
export function useHatFloor(d: HatData | null, skip: number[] = [], radius = 1e9, centre: [number, number] = [0, 0]) {
  return React.useMemo(() => {
    if (!d) return null;
    const ord: number[][] = [], mir: number[][] = [], idxO: number[] = [], idxM: number[] = [];
    const skipS = new Set(skip);
    for (let i = 0; i < d.n; i++) {
      if (skipS.has(i)) continue;
      const x = d.h[4 * i], y = d.h[4 * i + 1];
      if (Math.hypot(x - centre[0], y - centre[1]) > radius) continue;
      if (d.h[4 * i + 3]) { mir.push([x, y, d.h[4 * i + 2]]); idxM.push(i); } else { ord.push([x, y, d.h[4 * i + 2]]); idxO.push(i); }
    }
    const gO = tileGeometry(d.outline, d.s, false), gM = tileGeometry(d.outline, d.s, true);
    return {
      ord: buildInstanced(gO, glaze(IVORY, 0.3), ord, IVORY, 0.05, 11),
      mir: buildInstanced(gM, glaze(TEAL, 0.24), mir, TEAL, 0.08, 17),
      geoO: gO, geoM: gM, count: ord.length + mir.length, itemsO: ord, itemsM: mir, idxO, idxM,
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [d, radius, centre[0], centre[1], skip.join(',')]);
}

/** The joint beneath the tiles: a matte warm plane just under the tiles' bottoms. */
export const Grout: React.FC<{size?: number}> = ({size = 4000}) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, 0]} receiveShadow>
    <planeGeometry args={[size, size]} />
    <meshStandardMaterial color={GROUT_C} roughness={0.95} metalness={0} />
  </mesh>
);

/** Warm, low raking key light (casts the tile-edge shadows into the joints) + soft fill. The shadow box follows
 * `focus` and scales with `span` so close-ups get crisp shadows and wide views still have them. */
export const Lights: React.FC<{focus: THREE.Vector3; span: number; az?: number; el?: number; power?: number; fill?: number}> =
  ({focus, span, az = -38, el = 22, power = 3.2, fill = 0.9}) => {
  const light = React.useMemo(() => {
    const l = new THREE.DirectionalLight("#FFE7C4", power);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02;
    return l;
  }, []);
  const dir = new THREE.Vector3(Math.cos(el * Math.PI / 180) * Math.cos(az * Math.PI / 180), Math.sin(el * Math.PI / 180),
                                Math.cos(el * Math.PI / 180) * Math.sin(az * Math.PI / 180));
  light.position.copy(focus.clone().add(dir.clone().multiplyScalar(span * 2)));
  light.target.position.copy(focus); light.target.updateMatrixWorld();
  const c = light.shadow.camera as THREE.OrthographicCamera;
  c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.near = 0.1; c.far = span * 5; c.updateProjectionMatrix();
  light.intensity = power;
  return (
    <>
      <primitive object={light} />
      <primitive object={light.target} />
      <hemisphereLight args={['#FFF6E6', '#B8A68A', 0.9]} intensity={fill} />
      <ambientLight intensity={0.15} />
    </>
  );
};

// ---------- camera helpers ----------------------------------------------------------------------------------
export const camAt = (pos: THREE.Vector3, look: THREE.Vector3, fov = 38): Cam => ({pos, look, fov});
export const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
export const ez = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / Math.max(1e-6, b - a)));
  return x * x * x * (x * (x * 6 - 15) + 10);   // smootherstep
};
/** Piecewise keyframes [t, value] with smootherstep between them. */
export const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) return keys[i - 1][1] + (keys[i][1] - keys[i - 1][1]) * ez(t, keys[i - 1][0], keys[i][0]);
  }
  return keys[keys.length - 1][1];
};
/** Gentle handheld breathing (camera: breathing), pure function of time. */
export const breathe = (t: number, amp = 1) => new THREE.Vector3(
  Math.sin(t * 0.37 + 1.1) * 0.06 * amp, Math.sin(t * 0.29 + 0.3) * 0.04 * amp, Math.cos(t * 0.31 + 2.0) * 0.06 * amp);

/** Small note in a top corner (honest labels); outside the caption band. */
export const CornerNote: React.FC<{width: number; text: string; color: string; o?: number}> = ({width, text, color, o = 1}) => (
  <div style={{position: 'absolute', right: width * 0.03, top: width * 0.025, fontFamily: 'Tahoma, sans-serif',
               fontSize: width / 90, letterSpacing: 2, color, opacity: 0.75 * o}}>{text}</div>
);
