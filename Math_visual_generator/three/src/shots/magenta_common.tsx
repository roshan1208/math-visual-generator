/** magenta: shared kit for the dark-room shots (episode 2 of "How pictures really work").
 * One persistent world: a dark indigo room, one white beam from the right, a glass prism on a low plinth, and the
 * rainbow fanning out to a band on the back wall. The band can lift off the wall and bend into a ring (bend k), and
 * magenta can fill the ring's gap (fill k). HUD: Garamond for words that matter, Gill Sans for small labels.
 * Every function is a pure function of time (frame-safe). */
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {Cam, fresnelMat} from '../lib';
import {smooth, smoother, lerp, clamp01, mixCam, camAt, RigN, projectN, softTex} from './screen_yellow_common';

export {smooth, smoother, lerp, clamp01, mixCam, camAt, RigN, projectN, softTex};

export const SERIF = "Garamond, 'EB Garamond', 'Adobe Garamond Pro', Georgia, serif";
export const LABEL = "'Gill Sans MT', 'Gill Sans', Calibri, 'Segoe UI', sans-serif";
export const MAG = '#FF3FD2';
export type Pal = {BG: string; INK: string; DIM: string; MAG: string; WARM: string; ICE: string; LIME: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#0B0A1F', INK: p.INK ?? '#ECEBFF', DIM: p.DIM ?? '#8C89B8', MAG: p.AMBER ?? MAG,
  WARM: p.WARM ?? '#FFC857', ICE: p.ICE ?? '#7FE7FF', LIME: p.LIME ?? '#9BF6B0'});

// ------------------------------------------------------------------ spectrum (display colours, sRGB)
const STOPS: [number, number[]][] = [
  [380, [26, 0, 51]], [400, [75, 10, 140]], [420, [111, 28, 255]], [445, [58, 61, 255]], [470, [31, 123, 255]],
  [490, [0, 208, 255]], [505, [0, 255, 160]], [525, [44, 255, 58]], [555, [184, 255, 26]], [575, [255, 240, 0]],
  [595, [255, 174, 0]], [615, [255, 106, 0]], [640, [255, 42, 10]], [680, [216, 0, 0]], [720, [58, 0, 0]]];
/** wavelength (nm) -> sRGB 0..255 */
export const wlRGB = (nm: number): number[] => {
  if (nm <= STOPS[0][0]) return STOPS[0][1];
  for (let i = 1; i < STOPS.length; i++) {
    const [a, ca] = STOPS[i - 1], [b, cb] = STOPS[i];
    if (nm <= b) { const k = (nm - a) / (b - a); return ca.map((v, j) => v + (cb[j] - v) * k); }
  }
  return STOPS[STOPS.length - 1][1];
};
export const wlHex = (nm: number) => '#' + wlRGB(nm).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
export const wlColor = (nm: number) => new THREE.Color(wlHex(nm));
/** band coordinate f: 0 = red end (700 nm) -> 1 = violet end (400 nm) */
export const fNm = (f: number) => 700 - 300 * f;
const envF = (f: number) => smooth(f / 0.07) * smooth((1 - f) / 0.1);
/** colour around the ring: f in [0,1] is the rainbow, f in (1, 1+G) the gap (violet -> magenta -> red). */
export const ringRGB = (f: number, G: number): number[] => {
  if (f <= 1) return wlRGB(fNm(f)).map((v) => v * (0.35 + 0.65 * envF(f)));
  const g = (f - 1) / G;   // 0 at violet end, 1 back at red
  const vio = wlRGB(410), red = wlRGB(690), mag = [255, 63, 210];
  return g < 0.5 ? vio.map((v, j) => v + (mag[j] - v) * smooth(g * 2)) : mag.map((v, j) => v + (red[j] - v) * smooth(g * 2 - 1));
};

// ------------------------------------------------------------------ the room's layout (world units)
export const WALL_Z = -4.5;
export const P0 = new THREE.Vector3(2.7, -0.15, 0.4);        // prism centre
export const PRISM_R = 0.62, PRISM_H = 0.9;
export const TABLE_TOP = -0.6;
export const FLOOR_Y = -2.3;
export const SRC = new THREE.Vector3(12.5, 1.55, 3.9);      // where the beam comes from (a slit off to the right)
export const ENTRY = new THREE.Vector3(3.08, -0.03, 0.56);  // where it meets the glass
export const EXIT = new THREE.Vector3(2.36, 0.0, 0.18);     // where the colours leave it
export const BAND = {x0: -5.6, x1: -0.2, y: 0.62, h: 0.56}; // the rainbow on the wall: red at x0, violet at x1
export const bandPt = (f: number, y = 0) => new THREE.Vector3(lerp(BAND.x0, BAND.x1, f), BAND.y + y, WALL_Z + 0.012);
export const RING_C = new THREE.Vector3((BAND.x0 + BAND.x1) / 2, BAND.y + 0.2, WALL_Z + 0.9);

/** Points along the band at bend k: 0 = the straight stripe on the wall; 1 = a ring of radius R (arc of 2π·(1-G')).
 * The strip's length is conserved while it bends, so the ends visibly travel round to meet. */
export const ringFrame = (s: number, k: number, gapFrac = 0.2) => {
  const L = BAND.x1 - BAND.x0;
  const span = Math.max(1e-4, k * 2 * Math.PI * (1 - gapFrac));   // the angle the strip covers
  const R = L / span;
  const lift = smooth(k / 0.25);
  const centre = new THREE.Vector3((BAND.x0 + BAND.x1) / 2, BAND.y, WALL_Z + 0.012).lerp(RING_C, lift);
  const a = (s - 0.5) * span;                                       // 0 at the strip's middle
  // a circle through the middle point, curving downwards (centre below the middle): angle a from the top
  const pos = new THREE.Vector3(centre.x + R * Math.sin(a), centre.y + R * (Math.cos(a) - 1) + (k > 1e-3 ? 0 : 0), centre.z);
  if (k < 1e-3) pos.set(lerp(BAND.x0, BAND.x1, s), centre.y, centre.z);
  const tangent = new THREE.Vector3(Math.cos(a), -Math.sin(a), 0);
  const normal = new THREE.Vector3(-Math.sin(a), -Math.cos(a), 0);   // towards the centre of the ring
  return {pos, tangent, normal, R, centre};
};

// ------------------------------------------------------------------ textures
let _band: THREE.Texture | null = null;
/** The rainbow stripe: spectrum along u (red -> violet), a soft flat-topped profile across v. */
export const bandTex = () => {
  if (_band) return _band;
  const W = 1024, H = 64;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d')!; const img = g.createImageData(W, H);
  for (let x = 0; x < W; x++) {
    const f = x / (W - 1), col = wlRGB(fNm(f)), e = envF(f);
    for (let y = 0; y < H; y++) {
      const v = Math.abs((y - (H - 1) / 2) / ((H - 1) / 2));
      const a = e * (1 - smooth((v - 0.55) / 0.45));
      const i = (y * W + x) * 4;
      img.data[i] = col[0]; img.data[i + 1] = col[1]; img.data[i + 2] = col[2]; img.data[i + 3] = Math.round(255 * a);
    }
  }
  g.putImageData(img, 0, 0);
  _band = new THREE.CanvasTexture(c); _band.colorSpace = THREE.SRGBColorSpace; return _band;
};

// ------------------------------------------------------------------ materials
/** A light shaft: bright where the cylinder faces the camera (its centre line), fading to its silhouette. */
export const shaftMat = (color: string, strength = 1, power = 4) => new THREE.ShaderMaterial({
  uniforms: {uColor: {value: new THREE.Color(color)}, uS: {value: strength}, uP: {value: power}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying float vY;
    void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz);
    vY = uv.y; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 uColor; uniform float uS; uniform float uP; varying vec3 vN; varying vec3 vV; varying float vY;
    void main(){ float f = pow(abs(dot(normalize(vN), normalize(vV))), uP); gl_FragColor = vec4(uColor * f * uS, 1.0); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false,
});

/** A cylinder from a to b (for beams). */
export const Shaft: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; color: string; s: number; power?: number; order?: number}> =
  ({a, b, r, color, s, power = 4, order = 10}) => {
  const mat = useMemo(() => shaftMat(color, 1, power), [color, power]);
  mat.uniforms.uS.value = s;
  const d = b.clone().sub(a), len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  const mid = a.clone().add(b).multiplyScalar(0.5);
  if (len < 1e-4 || s <= 0.001) return null;
  return (
    <mesh position={mid} quaternion={q} renderOrder={order} material={mat}>
      <cylinderGeometry args={[r, r, len, 32, 1, true]} />
    </mesh>
  );
};

/** Soft additive sprite. */
export const Spot: React.FC<{pos: THREE.Vector3; scale: number; color: string; o: number; order?: number}> = ({pos, scale, color, o, order = 12}) =>
  o <= 0.002 ? null : (
    <sprite position={pos} scale={[scale, scale, 1]} renderOrder={order}>
      <spriteMaterial map={softTex()} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </sprite>
  );

// ------------------------------------------------------------------ the room
/** Back wall, floor and side walls; `lights` 0 = dark room, 1 = lights fully on (the brown demo).
 * v2: lifted black level, plaster walls (procedural grain + bump), a right wall with a curtained window where the beam
 * enters, a polished floor, the rainbow's light spilling onto the floor and plinth, and a caustic beside the prism. */
export const WIN_X = 6.5;
const beamAtX = (x: number) => { const s = (SRC.x - x) / (SRC.x - ENTRY.x); return SRC.clone().lerp(ENTRY, s); };
export const WIN = beamAtX(WIN_X);                          // where the beam comes through the curtain gap

let _plaster: THREE.Texture | null = null;
/** Plaster: soft blotches and fine trowel grain (seeded value noise), used as colour map and bump map. */
export const plasterTex = () => {
  if (_plaster) return _plaster;
  const W = 512, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d')!; const img = g.createImageData(W, H);
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const grid = (n: number) => Array.from({length: (n + 1) * (n + 1)}, rnd);
  const octs = [[3, 0.12], [9, 0.22], [30, 0.36], [96, 0.3]].map(([n, a]) => ({n, a, v: grid(n)}));
  const val = (o: {n: number; v: number[]}, x: number, y: number) => {
    const fx = x * o.n, fy = y * o.n, i = Math.floor(fx) % o.n, j = Math.floor(fy) % o.n, u = fx - Math.floor(fx), w = fy - Math.floor(fy);
    const at = (a: number, b: number) => o.v[(b % o.n) * (o.n + 1) + (a % o.n)];
    const su = u * u * (3 - 2 * u), sw = w * w * (3 - 2 * w);
    return lerp(lerp(at(i, j), at(i + 1, j), su), lerp(at(i, j + 1), at(i + 1, j + 1), su), sw);
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let v = 0; for (const o of octs) v += o.a * val(o, x / W, y / H);
    const k = Math.round(255 * Math.min(1, Math.max(0, 0.86 + (v - 0.5) * 0.42)));
    const i = (y * W + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = k; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  _plaster = new THREE.CanvasTexture(c); _plaster.wrapS = _plaster.wrapT = THREE.RepeatWrapping; _plaster.repeat.set(7, 3);
  _plaster.colorSpace = THREE.NoColorSpace; return _plaster;
};

const WallMat: React.FC<{color: THREE.Color}> = ({color}) =>
  <meshStandardMaterial color={color} map={plasterTex()} bumpMap={plasterTex()} bumpScale={0.6} roughness={0.93} metalness={0} />;

/** Curtain folds: a plane rippled along its width. */
const Curtain: React.FC<{z0: number; z1: number; lit: number}> = ({z0, z1, lit}) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(Math.abs(z1 - z0), 9.5, 80, 1);
    const pos = g.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i); pos.setZ(i, 0.09 * Math.sin(x * 9.5) + 0.04 * Math.sin(x * 23 + 1)); }
    g.computeVertexNormals(); return g;
  }, [z0, z1]);
  return (
    <mesh geometry={geo} position={[WIN_X - 0.18, 2.4, (z0 + z1) / 2]} rotation={[0, -Math.PI / 2, 0]}>
      <meshStandardMaterial color={new THREE.Color('#3a2850').multiplyScalar(0.8 + 0.6 * lit)} roughness={0.85} side={THREE.DoubleSide} />
    </mesh>
  );
};

/** The window on the right wall: bright daylight behind two curtains, a narrow gap where the beam comes in. */
export const Window: React.FC<{o?: number}> = ({o = 1}) => {
  const gap = 0.16, zc = WIN.z;
  return (
    <>
      {/* daylight outside the gap: a hot slit, and a softer glow through the curtain edges */}
      <mesh position={[WIN_X + 0.05, 2.0, zc]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[gap * 1.3, 6.2]} />
        <meshBasicMaterial color={new THREE.Color('#fff8ee').multiplyScalar(2.2 * o)} toneMapped={false} />
      </mesh>
      <mesh position={[WIN_X + 0.08, 2.0, zc]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[3.4, 6.6]} />
        <meshBasicMaterial color={new THREE.Color('#9fb4ff').multiplyScalar(0.55 * o)} toneMapped={false} />
      </mesh>
      <Curtain z0={zc - gap / 2 - 2.2} z1={zc - gap / 2} lit={0.6} />
      <Curtain z0={zc + gap / 2} z1={zc + gap / 2 + 2.2} lit={0.6} />
      <Spot pos={new THREE.Vector3(WIN_X - 0.25, WIN.y, zc)} scale={1.3} color="#fff4e2" o={0.55 * o} order={12} />
      <Spot pos={new THREE.Vector3(WIN_X - 0.3, 2.2, zc)} scale={5.5} color="#b9b4ff" o={0.12 * o} order={3} />
      <pointLight position={[WIN_X - 0.6, WIN.y, zc]} intensity={2.4 * o} distance={9} color="#fff1dc" />
    </>
  );
};

/** Room-wide dust: faint motes everywhere, a few metres around `c` (foreground parallax as the camera moves). */
export const RoomDust: React.FC<{t: number; c?: THREE.Vector3; o?: number; n?: number; size?: number}> =
  ({t, c = new THREE.Vector3(0, 0.4, 0), o = 1, n = 1400, size = 9}) => {
  const base = useMemo(() => {
    let sd = 1234; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
    return Array.from({length: n}, () => [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5, rnd(), rnd()]);
  }, [n]);
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
  base.forEach(([x, y, z, ph, br], i) => {
    const px = c.x + x * size * 1.6 + 0.15 * Math.sin(t * 0.13 + ph * 11);
    const py = c.y + ((y * size * 0.6 + t * 0.02 * (0.3 + ph) + 50) % (size * 0.6)) - size * 0.3;
    const pz = c.z + z * size + 0.12 * Math.cos(t * 0.11 + ph * 7);
    pos.set([px, py, pz], i * 3);
    const k = (0.25 + 0.75 * br * br) * (0.6 + 0.4 * Math.sin(t * 1.3 + ph * 30)) * 0.22 * o;
    col.set([k, k * 0.95, k * 1.05], i * 3);
  });
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return (
    <points geometry={geo} renderOrder={9}>
      <pointsMaterial size={0.035} map={softTex()} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </points>
  );
};

let _spill: THREE.Texture | null = null;
/** The rainbow's bounce light on the floor: spectrum along u, fading away from the wall along v. */
const spillTex = () => {
  if (_spill) return _spill;
  const W = 256, H = 128, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d')!; const img = g.createImageData(W, H);
  for (let x = 0; x < W; x++) {
    const f = x / (W - 1), col = wlRGB(fNm(f)), e = envF(f);
    for (let y = 0; y < H; y++) {
      const v = y / (H - 1), a = e * Math.pow(1 - v, 2.2) * smooth(v / 0.04 + 0.2);
      const i = (y * W + x) * 4; img.data[i] = col[0]; img.data[i + 1] = col[1]; img.data[i + 2] = col[2]; img.data[i + 3] = Math.round(255 * a);
    }
  }
  g.putImageData(img, 0, 0);
  _spill = new THREE.CanvasTexture(c); _spill.colorSpace = THREE.SRGBColorSpace; return _spill;
};

/** Light spill from the band onto the floor below it and a caustic rainbow on the plinth top. o: the band's strength. */
export const Spill: React.FC<{o: number; caustic?: number}> = ({o, caustic = 1}) => o <= 0.002 ? null : (
  <>
    <mesh position={[(BAND.x0 + BAND.x1) / 2, FLOOR_Y + 0.004, WALL_Z + 1.6]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={3}>
      <planeGeometry args={[(BAND.x1 - BAND.x0) * 1.25, 3.2]} />
      <meshBasicMaterial map={spillTex()} transparent opacity={0.3 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
    <mesh position={[(BAND.x0 + BAND.x1) / 2, BAND.y - 0.2, WALL_Z + 0.006]} renderOrder={3}>
      <planeGeometry args={[(BAND.x1 - BAND.x0) * 1.3, 3.4]} />
      <meshBasicMaterial map={spillTex()} transparent opacity={0.14 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
    {caustic > 0.01 && <mesh position={[P0.x - 0.62, TABLE_TOP + 0.014, P0.z - 0.12]} rotation={[-Math.PI / 2, 0, 0.5]} renderOrder={8}>
      <planeGeometry args={[0.5, 0.11]} />
      <meshBasicMaterial map={bandTex()} transparent opacity={0.85 * o * caustic} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>}
  </>
);

export const Room: React.FC<{P: Pal; lights?: number; window?: number}> = ({P, lights = 0, window = 1}) => {
  const wall = new THREE.Color('#4a3f8e').lerp(new THREE.Color('#f1ede6'), lights);
  const floor = new THREE.Color('#1d1838').lerp(new THREE.Color('#a39a8c'), lights);
  return (
    <>
      <ambientLight intensity={0.75 + 1.2 * lights} color={lights > 0 ? '#fff4e6' : '#958ee0'} />
      <hemisphereLight args={['#c9c2ff', '#120f2a', 0.35 + 0.7 * lights]} />
      <directionalLight position={[-2, 8, 6]} intensity={0.3 + 1.8 * lights} color="#fff1dc" />
      <mesh position={[0, 2, WALL_Z]}>
        <planeGeometry args={[40, 16]} />
        <WallMat color={wall} />
      </mesh>
      <mesh position={[WIN_X, 2, 4]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[30, 16]} />
        <WallMat color={wall.clone().multiplyScalar(0.85)} />
      </mesh>
      <mesh position={[0, FLOOR_Y, 4]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[40, 20]} />
        <meshStandardMaterial color={floor} roughness={0.32} metalness={0.3} bumpMap={plasterTex()} bumpScale={0.15} />
      </mesh>
      {window > 0.01 && <Window o={window * (1 - lights)} />}
      <WallPool at={new THREE.Vector3(-1.5, 0.9, 0)} w={17} h={8} color="#5a4cb0" o={0.5 * (1 - lights)} />
      <WallPool at={new THREE.Vector3(6.5, 1.2, 0)} w={8} h={7} color="#8a76d0" o={0.32 * (1 - lights)} />
      <WallPool at={new THREE.Vector3(-6.5, 2.6, 0)} w={9} h={6} color="#5a3f8a" o={0.22 * (1 - lights)} />
      {/* the plinth */}
      <mesh position={[P0.x, (TABLE_TOP + FLOOR_Y) / 2, P0.z]}>
        <boxGeometry args={[1.7, TABLE_TOP - FLOOR_Y, 1.4]} />
        <meshStandardMaterial color={new THREE.Color('#2a2552').lerp(new THREE.Color('#bdb5a6'), lights)} roughness={0.55} metalness={0.1}
          bumpMap={plasterTex()} bumpScale={0.25} />
      </mesh>
      <mesh position={[P0.x, TABLE_TOP + 0.005, P0.z]}>
        <boxGeometry args={[1.74, 0.012, 1.44]} />
        <meshStandardMaterial color="#3a3470" roughness={0.18} metalness={0.5} />
      </mesh>
    </>
  );
};

// ------------------------------------------------------------------ real photos (prints in the room)
/** Load three/public/<files> (call in the shot's outer component, outside the canvas; delayRender until ready). */
export const usePhotos = (files: string[]) => {
  const key = files.join('|');
  const [tex, setTex] = React.useState<Record<string, THREE.Texture> | null>(null);
  const [handle] = React.useState(() => delayRender(`photos ${key}`));
  React.useEffect(() => {
    Promise.all(files.map((f) => new Promise<[string, THREE.Texture]>((ok, bad) => new THREE.TextureLoader().load(staticFile(f), (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; ok([f, t]); }, undefined, bad))))
      .then((r) => setTex(Object.fromEntries(r))).catch((e) => cancelRender(e));
  }, [key]);
  React.useEffect(() => { if (tex) continueRender(handle); }, [tex, handle]);
  return tex;
};

/** A photo print pinned to the wall (or anywhere): white border, soft shadow, lit by a small picture light.
 * o fades it; drop 0..1 is a little arrival drop + settle; aspect = image w/h. */
export const Print: React.FC<{tex: THREE.Texture | undefined; at: THREE.Vector3; h: number; aspect: number; o: number; rotZ?: number; rotY?: number;
  light?: number; drop?: number; order?: number}> = ({tex, at, h, aspect, o, rotZ = 0, rotY = 0, light = 1, drop = 1, order = 15}) => {
  if (o <= 0.003 || !tex) return null;
  const w = h * aspect, b = h * 0.045;
  const y = at.y + 0.25 * (1 - smoother(drop));
  return (
    <group position={[at.x, y, at.z]} rotation={[0, rotY, rotZ * smoother(drop)]}>
      <mesh position={[0.06, -0.08, -0.006]} renderOrder={order - 1}>
        <planeGeometry args={[(w + 2 * b) * 1.18, (h + 2 * b) * 1.22]} />
        <meshBasicMaterial map={softTex()} color="#000000" transparent opacity={0.55 * o} depthWrite={false} />
      </mesh>
      <mesh position={[0, 0, -0.002]} renderOrder={order}>
        <planeGeometry args={[w + 2 * b, h + 2 * b]} />
        <meshBasicMaterial color={new THREE.Color('#f2eee6').multiplyScalar(0.75 + 0.25 * light)} transparent opacity={o} />
      </mesh>
      <mesh renderOrder={order + 1}>
        <planeGeometry args={[w, h]} />
        <meshBasicMaterial map={tex} color={new THREE.Color(1, 1, 1).multiplyScalar(0.82 + 0.18 * light)} transparent opacity={o} toneMapped={false} />
      </mesh>
      <Spot pos={new THREE.Vector3(0, h * 0.62, 0.05)} scale={w * 1.6} color="#fff1dc" o={0.1 * o * light} order={order + 2} />
    </group>
  );
};

/** The glass prism: real transmission, plus bright edges and a rim so it reads in the dark. */
export const Prism: React.FC<{P: Pal; glow?: number; rotY?: number}> = ({glow = 1, rotY = 0.35}) => {
  const geo = useMemo(() => new THREE.CylinderGeometry(PRISM_R, PRISM_R, PRISM_H, 3, 1), []);
  const edges = useMemo(() => new THREE.EdgesGeometry(geo), [geo]);
  const rim = useMemo(() => fresnelMat('#9fb4ff', 2.2, 0.55), []);
  return (
    <group position={P0} rotation={[0, rotY, 0]}>
      <mesh geometry={geo} renderOrder={4}>
        <meshPhysicalMaterial color="#eef3ff" transmission={1} thickness={0.9} roughness={0.03} ior={1.52} metalness={0}
          clearcoat={1} clearcoatRoughness={0.02} specularIntensity={1} envMapIntensity={1.6} attenuationColor="#d9e4ff" attenuationDistance={2.5}
          transparent opacity={1} />
      </mesh>
      <mesh geometry={geo} scale={1.002} renderOrder={5} material={rim} />
      <lineSegments geometry={edges} renderOrder={6}>
        <lineBasicMaterial color="#dfe6ff" transparent opacity={0.55 * glow} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
      </lineSegments>
    </group>
  );
};

/** Dust motes drifting through a beam (seeded; lit by how close they are to its axis). */
export const Dust: React.FC<{a: THREE.Vector3; b: THREE.Vector3; t: number; o: number; n?: number; r?: number; color?: string}> =
  ({a, b, t, o, n = 900, r = 0.32, color = '#ffffff'}) => {
  const base = useMemo(() => {
    let s = 91; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    return Array.from({length: n}, () => [rnd(), rnd() * 2 - 1, rnd() * 2 - 1, rnd(), rnd()]);
  }, [n]);
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const d = b.clone().sub(a); const len = d.length(); d.normalize();
  const u = new THREE.Vector3(0, 1, 0).cross(d).normalize(), v = d.clone().cross(u).normalize();
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
  base.forEach(([f, x, y, ph, br], i) => {
    const ff = (f + t * 0.004 * (0.5 + ph)) % 1;
    const xx = x * r + 0.04 * Math.sin(t * 0.3 + ph * 9), yy = y * r + 0.05 * Math.sin(t * 0.21 + ph * 7) - 0.01 * t * ph;
    const p = a.clone().addScaledVector(d, ff * len).addScaledVector(u, xx).addScaledVector(v, yy);
    pos.set([p.x, p.y, p.z], i * 3);
    const k = Math.exp(-(xx * xx + yy * yy) / (0.02 * r * r * 4)) * (0.3 + 0.7 * br) * (0.6 + 0.4 * Math.sin(t * 2 + ph * 20)) * o;
    col.set([k, k, k], i * 3);
  });
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return (
    <points geometry={geo} renderOrder={9}>
      <pointsMaterial size={0.028} map={softTex()} color={color} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </points>
  );
};

/** The white beam from the slit to the glass, plus the faint white path inside the glass. */
export const Beam: React.FC<{t: number; o?: number; src?: THREE.Vector3}> = ({t, o = 1, src = SRC}) => (
  <>
    <Shaft a={src} b={ENTRY} r={0.028} color="#ffffff" s={1.4 * o} power={2} />
    <Shaft a={src} b={ENTRY} r={0.11} color="#e9eaff" s={0.35 * o} power={3} />
    <Shaft a={src} b={ENTRY} r={0.34} color="#c9c8ff" s={0.07 * o} power={2} />
    <Shaft a={ENTRY} b={EXIT} r={0.05} color="#ffffff" s={0.55 * o} power={3} />
    <Spot pos={ENTRY} scale={0.22} color="#ffffff" o={0.9 * o} />
    <Spot pos={ENTRY} scale={0.9} color="#d8d6ff" o={0.16 * o} />
    <Dust a={src} b={ENTRY} t={t} o={o} />
  </>
);

/** The rainbow fan from the glass to the wall. grow 0..1: the light front travelling out; o: overall. */
export const Fan: React.FC<{grow: number; o: number; wall?: number}> = ({grow, o, wall = 1}) => {
  const N = 96;
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((N + 1) * 2 * 3), 3));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array((N + 1) * 2 * 3), 3));
    const idx: number[] = [];
    for (let i = 0; i < N; i++) { const a = i * 2, b = a + 1, c = a + 2, d = a + 3; idx.push(a, c, b, b, c, d); }
    g.setIndex(idx); return g;
  }, []);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute, col = geo.getAttribute('color') as THREE.BufferAttribute;
  const g = smoother(grow);
  for (let i = 0; i <= N; i++) {
    const f = i / N, end = bandPt(f), c = wlColor(fNm(f)), e = envF(f);
    const tip = EXIT.clone().lerp(end, g);
    pos.setXYZ(i * 2, EXIT.x, EXIT.y, EXIT.z); pos.setXYZ(i * 2 + 1, tip.x, tip.y, tip.z);
    col.setXYZ(i * 2, 0.9, 0.9, 0.9); col.setXYZ(i * 2 + 1, c.r * e, c.g * e, c.b * e);
  }
  pos.needsUpdate = true; col.needsUpdate = true;
  if (o <= 0.002) return null;
  const front = g < 0.999 ? g : 1;
  return (
    <>
      <mesh geometry={geo} renderOrder={8}>
        <meshBasicMaterial vertexColors transparent opacity={0.16 * o} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </mesh>
      {front < 1 && <Spot pos={EXIT.clone().lerp(bandPt(0.5), front)} scale={0.9} color="#ffffff" o={0.5 * o} />}
      <Spot pos={EXIT} scale={0.7} color="#ffffff" o={0.5 * o} />
      <WallBand o={o * smooth((g - 0.92) / 0.08) * wall} />
    </>
  );
};

/** The band on the wall (straight), with its light spill. */
export const WallBand: React.FC<{o: number; dy?: number}> = ({o, dy = 0}) => {
  if (o <= 0.002) return null;
  const c = bandPt(0.5, dy);
  return (
    <>
      <mesh position={c} renderOrder={7}>
        <planeGeometry args={[BAND.x1 - BAND.x0, BAND.h]} />
        <meshBasicMaterial map={bandTex()} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </mesh>
      <mesh position={[c.x, c.y, c.z + 0.002]} renderOrder={7}>
        <planeGeometry args={[(BAND.x1 - BAND.x0) * 1.18, BAND.h * 2.6]} />
        <meshBasicMaterial map={bandTex()} transparent opacity={0.12 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </mesh>
      {[0.12, 0.38, 0.62, 0.88].map((f) => <Spot key={f} pos={bandPt(f, dy)} scale={2.4} color={wlHex(fNm(f))} o={0.07 * o} order={6} />)}
    </>
  );
};

/** The band as a free ribbon that can bend into a ring. k = bend (0 straight on the wall .. 1 closed ring minus gap),
 * fill = how much of the gap magenta has filled (0..1), o = opacity, w = ribbon width. */
export const RingBand: React.FC<{k: number; fill: number; o: number; gap?: number; glowMag?: number; w?: number; flat?: number}> =
  ({k, fill, o, gap = 0.2, glowMag = 0, w = BAND.h, flat = 0}) => {
  const N = 240, M = 60;  // ribbon segments; gap segments
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const n = N + M + 2;
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3 * 3), 3));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3 * 3), 3));
    g.setAttribute('alpha', new THREE.BufferAttribute(new Float32Array(n * 3), 1));
    const idx: number[] = [];
    for (let i = 0; i < n - 1; i++) for (let r = 0; r < 2; r++) {
      const a = i * 3 + r, b = a + 1, c = a + 3, d = a + 4; idx.push(a, c, b, b, c, d);
    }
    g.setIndex(idx); return g;
  }, []);
  const mat = useMemo(() => new THREE.ShaderMaterial({
    vertexShader: `attribute float alpha; attribute vec3 color; varying vec3 vC; varying float vA;
      void main(){ vC = color; vA = alpha; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform float uO; varying vec3 vC; varying float vA; void main(){ gl_FragColor = vec4(vC * vA * uO, 1.0); }`,
    uniforms: {uO: {value: 1}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    toneMapped: false,
  }), []);
  mat.uniforms.uO.value = o;
  const pos = geo.getAttribute('position') as THREE.BufferAttribute, col = geo.getAttribute('color') as THREE.BufferAttribute;
  const al = geo.getAttribute('alpha') as THREE.BufferAttribute;
  const lin = (v: number) => Math.pow(v / 255, 2.2);
  let i = 0;
  const put = (p: THREE.Vector3, nrm: THREE.Vector3, rgb: number[], a: number) => {
    const across = [-1, 0, 1];
    across.forEach((s, r) => {
      const q = p.clone().addScaledVector(nrm, s * w / 2);
      pos.setXYZ(i * 3 + r, q.x, q.y, q.z);
      col.setXYZ(i * 3 + r, lin(rgb[0]), lin(rgb[1]), lin(rgb[2]));
      al.setX(i * 3 + r, r === 1 ? a : 0.0);
    });
    i++;
  };
  // the rainbow part, s 0..1
  for (let j = 0; j <= N; j++) {
    const s = j / N; const fr = ringFrame(s, k, gap);
    put(fr.pos, fr.normal.clone().multiplyScalar(k > 1e-3 ? 1 : 0).add(new THREE.Vector3(0, k > 1e-3 ? 0 : 1, 0)), flat > 0 ? wlRGB(fNm(s)).map((v) => v * lerp(0.35 + 0.65 * envF(s), 1, flat)) : ringRGB(s, gap), 1);
  }
  // the gap: from the violet end round to the red end, filled from both ends towards the middle by `fill`
  const span = Math.max(1e-4, k * 2 * Math.PI * (1 - gap));
  const fr0 = ringFrame(0, k, gap);
  for (let j = 0; j <= M; j++) {
    const g = j / M;
    const a = 0.5 * span + g * (2 * Math.PI - span);     // continue past the violet end
    const pnt = new THREE.Vector3(fr0.centre.x + fr0.R * Math.sin(a), fr0.centre.y + fr0.R * (Math.cos(a) - 1), fr0.centre.z);
    const nrm = new THREE.Vector3(-Math.sin(a), -Math.cos(a), 0);
    const vis = smooth((fill * 1.12 - Math.min(g, 1 - g) * 2) / 0.1);
    const mag = 1 + 0.6 * glowMag * Math.exp(-(((g - 0.5) / 0.25) ** 2));
    put(pnt, nrm, ringRGB(1 + g * gap, gap).map((v) => Math.min(255, v * mag)), k > 0.98 ? vis : 0);
  }
  for (; i < N + M + 2; i++) put(fr0.pos, new THREE.Vector3(0, 1, 0), [0, 0, 0], 0);
  pos.needsUpdate = true; col.needsUpdate = true; al.needsUpdate = true;
  return <mesh geometry={geo} material={mat} renderOrder={9} />;
};

export const SceneBgColor: React.FC<{color: string}> = ({color}) => {
  const {scene} = useThree(); scene.background = new THREE.Color(color); return null;
};

let _env: THREE.Texture | null = null;
/** A dark studio environment for reflections: indigo dusk, one hot slit where the beam comes from, a soft top strip. */
export const Env: React.FC<{lights?: number}> = ({lights = 0}) => {
  const {gl, scene} = useThree();
  if (!_env) {
    const es = new THREE.Scene();
    es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({color: '#141230', side: THREE.BackSide})));
    const slit = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 9), new THREE.MeshBasicMaterial({color: '#ffffff'}));
    slit.position.copy(SRC.clone().normalize().multiplyScalar(40)); slit.lookAt(0, 0, 0); es.add(slit);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(30, 4), new THREE.MeshBasicMaterial({color: '#4a4590'}));
    top.position.set(0, 40, 0); top.lookAt(0, 0, 0); es.add(top);
    const band = new THREE.Mesh(new THREE.PlaneGeometry(26, 3), new THREE.MeshBasicMaterial({color: '#7a3a8a'}));
    band.position.set(-10, 4, -40); band.lookAt(0, 0, 0); es.add(band);
    const pm = new THREE.PMREMGenerator(gl);
    _env = pm.fromScene(es, 0.04).texture;
  }
  scene.environment = _env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 0.9 + 1.5 * lights;
  return null;
};

let _pool: THREE.Texture | null = null;
const poolTex = () => {
  if (_pool) return _pool;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); _pool = new THREE.CanvasTexture(c); return _pool;
};
/** A soft pool of light on the wall (so the room reads as a room, not a void). */
export const WallPool: React.FC<{at: THREE.Vector3; w: number; h: number; color: string; o: number}> = ({at, w, h, color, o}) =>
  o <= 0.002 ? null : (
    <mesh position={[at.x, at.y, WALL_Z + 0.004]} renderOrder={2}>
      <planeGeometry args={[w, h]} />
      <meshBasicMaterial map={poolTex()} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
  );

// ------------------------------------------------------------------ HUD (HTML over the canvas)
/** A small label pinned to a 3D point (Gill Sans, letter-spaced caps, a leader line). */
export const Tag: React.FC<{at: THREE.Vector3; cam: Cam; W: number; H: number; text: string; o: number; color?: string;
  side?: 'l' | 'r' | 'u' | 'd'; size?: number; P: Pal}> = ({at, cam, W, H, text, o, color, side = 'r', size = 26, P}) => {
  if (o <= 0.01) return null;
  const p = projectN(at, cam, W, H);
  if (!p.vis) return null;
  const u = W / 1920, d = 34 * u;
  const off = {r: [d, 0], l: [-d, 0], u: [0, -d], d: [0, d]}[side];
  const tr = {r: 'translate(0,-50%)', l: 'translate(-100%,-50%)', u: 'translate(-50%,-100%)', d: 'translate(-50%,0)'}[side];
  return (
    <>
      <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity: o, pointerEvents: 'none'}}>
        <line x1={p.x} y1={p.y} x2={p.x + off[0] * 0.8} y2={p.y + off[1] * 0.8} stroke={color ?? P.INK} strokeWidth={2 * u} />
        <circle cx={p.x} cy={p.y} r={4 * u} fill={color ?? P.INK} />
      </svg>
      <div style={{position: 'absolute', left: p.x + off[0], top: p.y + off[1], transform: tr, opacity: o, fontFamily: LABEL,
        fontSize: size * u, letterSpacing: 3 * u, color: color ?? P.INK, whiteSpace: 'nowrap', textTransform: 'uppercase',
        textShadow: '0 0 12px rgba(0,0,0,0.95), 0 0 3px rgba(0,0,0,0.9)'}}>{text}</div>
    </>
  );
};

/** Small honest corner note (top right). */
export const Note: React.FC<{text: string; o: number; P: Pal; W: number}> = ({text, o, P, W}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', right: 46 * W / 1920, top: 40 * W / 1920, opacity: 0.85 * o, fontFamily: LABEL,
    fontSize: 19 * W / 1920, letterSpacing: 3 * W / 1920, color: P.DIM}}>{text}</div>
);

/** The bet's target card (top left): a magenta swatch, and beside it the colour under the search light. */
export const Target: React.FC<{o: number; here: number[] | null; P: Pal; W: number; label?: string; verdict?: number}> =
  ({o, here, P, W, label = 'FIND THIS', verdict = 0}) => {
  if (o <= 0.01) return null;
  const u = W / 1920;
  const sw = (c: string, glowc: string) => ({width: 108 * u, height: 108 * u, borderRadius: 14 * u, background: c,
    boxShadow: `0 0 ${28 * u}px ${glowc}, inset 0 0 0 ${2 * u}px rgba(255,255,255,0.18)`});
  const hc = here ? `rgb(${here.map((v) => Math.round(v)).join(',')})` : '#06060f';
  return (
    <div style={{position: 'absolute', left: 70 * u, top: 64 * u, opacity: o, transform: `translateY(${(1 - o) * -14 * u}px)`,
      padding: `${20 * u}px ${24 * u}px`, borderRadius: 20 * u, background: 'rgba(12,10,30,0.72)',
      boxShadow: '0 10px 40px rgba(0,0,0,0.55)', display: 'flex', gap: 22 * u, alignItems: 'center'}}>
      <div style={{textAlign: 'center'}}>
        <div style={sw(MAG, 'rgba(255,63,210,0.55)')} />
        <div style={{fontFamily: LABEL, fontSize: 18 * u, letterSpacing: 3 * u, color: P.INK, marginTop: 10 * u}}>{label}</div>
      </div>
      {here !== undefined && <div style={{textAlign: 'center'}}>
        <div style={sw(hc, here ? `rgba(${here.map((v) => Math.round(v)).join(',')},0.45)` : 'transparent')} />
        <div style={{fontFamily: LABEL, fontSize: 18 * u, letterSpacing: 3 * u, color: P.DIM, marginTop: 10 * u}}>
          {verdict > 0.5 ? 'NO MATCH' : 'HERE'}</div>
      </div>}
    </div>
  );
};

/** The identity's wipe, drawn exactly like base.py's (a slanted BG panel with glowing accent edges), so a cut
 * between a 3D shot and the Manim scene can hide inside it. a = (t - t0)/dur in [0, 1]. */
export const Wipe: React.FC<{a: number; W: number; H: number; P: Pal}> = ({a, W, H, P}) => {
  if (a < 0 || a > 1) return null;
  const cover = a < 0.42 ? Math.pow(a / 0.42, 3) : a <= 0.58 ? 1 : 1 - (1 - Math.pow(1 - (a - 0.58) / 0.42, 3));
  const closing = a < 0.5;
  const FW = 8 * W / H, FH = 8, L = FW, M = FH;
  const w = L * 1.15 + 2.0, slant = 1.6 * L / FW;
  const x = (-L / 2 - w / 2 - slant) + (L + w + 2 * slant) * (closing ? cover / 2 : 1 - cover / 2);
  const P_ = (xx: number, yy: number) => `${(xx / FW + 0.5) * W},${(0.5 - yy / FH) * H}`;
  const pts = [[x - w / 2 - slant, -M / 2 - 1], [x + w / 2 - slant, -M / 2 - 1], [x + w / 2 + slant, M / 2 + 1], [x - w / 2 + slant, M / 2 + 1]];
  const sw = 3 * H / 1080 * 1.4;
  return (
    <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H}}>
      <defs><filter id="wg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={10 * H / 1080} /></filter></defs>
      <polygon points={pts.map(([a1, b1]) => P_(a1, b1)).join(' ')} fill={P.BG} />
      {[[0, 3], [1, 2]].map(([i, j]) => (
        <g key={i}>
          <line x1={P_(pts[i][0], pts[i][1]).split(',')[0]} y1={P_(pts[i][0], pts[i][1]).split(',')[1]}
                x2={P_(pts[j][0], pts[j][1]).split(',')[0]} y2={P_(pts[j][0], pts[j][1]).split(',')[1]}
                stroke={P.MAG} strokeWidth={sw * 5} opacity={0.5} filter="url(#wg)" />
          <line x1={P_(pts[i][0], pts[i][1]).split(',')[0]} y1={P_(pts[i][0], pts[i][1]).split(',')[1]}
                x2={P_(pts[j][0], pts[j][1]).split(',')[0]} y2={P_(pts[j][0], pts[j][1]).split(',')[1]}
                stroke={P.MAG} strokeWidth={sw} />
        </g>
      ))}
    </svg>
  );
};

/** A flash hit (identity: "flash"): a bloom of light at a screen point, no geometry. Returns an overlay. */
export const Flash: React.FC<{t: number; t0: number; x: number; y: number; color: string; W: number; H: number; power?: number}> =
  ({t, t0, x, y, color, W, H, power = 1}) => {
  const age = t - t0;
  if (age < 0 || age > 0.9) return null;
  const k = age / 0.9, r = (0.25 + 0.9 * (1 - Math.pow(1 - k, 3))) * H * 0.55 * power, o = Math.pow(1 - k, 2) * 0.75;
  return <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: o,
    background: `radial-gradient(circle, ${color} 0%, ${color}88 22%, transparent 68%)`, mixBlendMode: 'screen', pointerEvents: 'none'}} />;
};
/** The camera's shake for a flash hit (small, decaying). */
export const shake = (t: number, t0: number, amp = 0.02) => {
  const age = t - t0; if (age < 0 || age > 0.6) return new THREE.Vector3();
  const e = Math.exp(-age * 7) * amp;
  return new THREE.Vector3(Math.sin(age * 71) * e, Math.cos(age * 53) * e, 0);
};
export const shakeCam = (cam: Cam, v: THREE.Vector3): Cam => ({pos: cam.pos.clone().add(v), look: cam.look.clone().add(v), fov: cam.fov});

/** A travelling light wave drawn as a thin glowing ribbon from a to b: wavelength lw (world units), amplitude amp,
 * swinging in the direction `side` (rotated by `roll` about the path). */
export const Wave: React.FC<{a: THREE.Vector3; b: THREE.Vector3; lw: number; amp: number; t: number; color: string; o: number;
  roll?: number; width?: number; speed?: number; grow?: number}> = ({a, b, lw, amp, t, color, o, roll = 0, width = 0.012, speed = 0.9, grow = 1}) => {
  const N = 260;
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((N + 1) * 2 * 3), 3));
    const idx: number[] = [];
    for (let i = 0; i < N; i++) { const p = i * 2; idx.push(p, p + 2, p + 1, p + 1, p + 2, p + 3); }
    g.setIndex(idx); return g;
  }, []);
  if (o <= 0.002) return null;
  const d = b.clone().sub(a); const len = d.length() * clamp01(grow); d.normalize();
  const u0 = new THREE.Vector3(0, 1, 0).cross(d).normalize(), v0 = d.clone().cross(u0).normalize();
  const sw = u0.clone().multiplyScalar(Math.cos(roll)).addScaledVector(v0, Math.sin(roll));
  const across = d.clone().cross(sw).normalize();
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i <= N; i++) {
    const s = (i / N) * len;
    const taper = smooth(s / 0.25) * smooth((len - s) / 0.25);
    const y = amp * taper * Math.sin(2 * Math.PI * (s / lw - t * speed));
    const p = a.clone().addScaledVector(d, s).addScaledVector(sw, y);
    const q1 = p.clone().addScaledVector(across, width / 2), q2 = p.clone().addScaledVector(across, -width / 2);
    pos.setXYZ(i * 2, q1.x, q1.y, q1.z); pos.setXYZ(i * 2 + 1, q2.x, q2.y, q2.z);
  }
  pos.needsUpdate = true;
  return (
    <mesh geometry={geo} renderOrder={11}>
      <meshBasicMaterial color={color} transparent opacity={o} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
  );
};

// ------------------------------------------------------------------ the cone triangle (shared with the Manim scene)
import SS2 from './data/magenta_ss2.json';
export const CONE = {L: '#FF6A45', M: '#6EF09A', S: '#7B7CFF'};
/** Stockman & Sharpe (2000) 2-degree cone fundamentals, linear, each peak = 1 (5 nm steps, 390-700). */
export const lms = (nm: number): [number, number, number] => {
  const rows = SS2 as number[][];
  const x = Math.min(700, Math.max(390, nm)), i = Math.min(rows.length - 2, Math.floor((x - 390) / 5)), k = (x - rows[i][0]) / 5;
  return [1, 2, 3].map((j) => rows[i][j] + (rows[i + 1][j] - rows[i][j]) * k) as [number, number, number];
};
/** Readings -> a point in the triangle (L bottom-left, M top, S bottom-right), in a unit box (x right, y down). */
export const triPt = (l: number, m: number, s: number) => {
  const n = Math.max(1e-6, l + m + s);
  const A = [0, 0.866], B = [0.5, 0], C = [1, 0.866];
  return [(l * A[0] + m * B[0] + s * C[0]) / n, (l * A[1] + m * B[1] + s * C[1]) / n];
};
/** The arch the rainbow traces (red -> violet), as unit-box points. */
export const archPts = (n0 = 700, n1 = 405) => {
  const pts: [number, number, number][] = [];
  for (let nm = n0; nm >= n1; nm -= 2.5) { const [l, m, s] = lms(nm); const [x, y] = triPt(l, m, s); pts.push([x, y, nm]); }
  return pts;
};

/** HUD: the cone triangle, top-left card. lit = how awake each cone is (0..1); dot = readings for the glowing dot
 * (or null); arch 0..1 draws the rainbow's path; label under the dot. */
export const ConeTri: React.FC<{o: number; lit: [number, number, number]; dot: [number, number, number] | null; dotColor?: string;
  arch?: number; label?: string; labelO?: number; floor?: number; W: number; P: Pal; x?: number; y?: number; size?: number}> =
  ({o, lit, dot, dotColor = MAG, arch = 0, label, labelO = 1, floor = 0, W, P, x = 70, y = 60, size = 300}) => {
  if (o <= 0.01) return null;
  const u = W / 1920, S = size * u, pad = 46 * u;
  const X = (a: number) => pad + a * S, Y = (b: number) => pad + 10 * u + b * S;
  const pts = archPts();
  const nA = Math.max(2, Math.round(pts.length * arch));
  const corner = (k: 0 | 1 | 2) => [[0, 0.866], [0.5, 0], [1, 0.866]][k];
  const names = ['LONG', 'MIDDLE', 'SHORT'], cols = [CONE.L, CONE.M, CONE.S];
  const dp = dot ? triPt(...dot) : null;
  return (
    <div style={{position: 'absolute', left: x * u, top: y * u, opacity: o, transform: `translateY(${(1 - o) * -12 * u}px)`,
      width: S + 2 * pad, height: S * 0.866 + 2 * pad + 40 * u, borderRadius: 20 * u, background: 'rgba(12,10,30,0.74)',
      boxShadow: '0 10px 40px rgba(0,0,0,0.55)'}}>
      <svg width={S + 2 * pad} height={S * 0.866 + 2 * pad + 40 * u} style={{position: 'absolute', left: 0, top: 0}}>
        <defs><filter id="ctg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={6 * u} /></filter></defs>
        <polygon points={[0, 1, 2].map((k) => `${X(corner(k as 0)[0])},${Y(corner(k as 0)[1])}`).join(' ')} fill="none" stroke={P.DIM} strokeWidth={1.5 * u} opacity={0.55} />
        {floor > 0.01 && <line x1={X(0)} y1={Y(0.866)} x2={X(1)} y2={Y(0.866)} stroke={MAG} strokeWidth={5 * u} opacity={floor} filter="url(#ctg)" />}
        {floor > 0.01 && <line x1={X(0)} y1={Y(0.866)} x2={X(1)} y2={Y(0.866)} stroke={MAG} strokeWidth={2 * u} opacity={floor} />}
        {arch > 0.01 && pts.slice(0, nA - 1).map((q, i) => (
          <line key={i} x1={X(q[0])} y1={Y(q[1])} x2={X(pts[i + 1][0])} y2={Y(pts[i + 1][1])} stroke={wlHex(q[2])} strokeWidth={4 * u} strokeLinecap="round" />
        ))}
        {[0, 1, 2].map((k) => {
          const [cx, cy] = corner(k as 0);
          return <g key={k}>
            <circle cx={X(cx)} cy={Y(cy)} r={16 * u * (0.6 + 0.6 * lit[k])} fill={cols[k]} opacity={0.18 + 0.6 * lit[k]} filter="url(#ctg)" />
            <circle cx={X(cx)} cy={Y(cy)} r={8 * u} fill={cols[k]} opacity={0.35 + 0.65 * lit[k]} />
          </g>;
        })}
        {dp && <>
          <circle cx={X(dp[0])} cy={Y(dp[1])} r={18 * u} fill={dotColor} opacity={0.6} filter="url(#ctg)" />
          <circle cx={X(dp[0])} cy={Y(dp[1])} r={8 * u} fill="#ffffff" />
        </>}
      </svg>
      {[0, 1, 2].map((k) => {
        const [cx, cy] = corner(k as 0);
        return <div key={k} style={{position: 'absolute', left: X(cx), top: Y(cy) + (k === 1 ? -36 * u : 16 * u), transform: 'translateX(-50%)',
          fontFamily: LABEL, fontSize: 17 * u, letterSpacing: 3 * u, color: cols[k], opacity: 0.55 + 0.45 * lit[k]}}>{names[k]}</div>;
      })}
      {label && dp && <div style={{position: 'absolute', left: X(dp[0]), top: Y(dp[1]) + 26 * u, transform: 'translateX(-50%)', opacity: labelO,
        fontFamily: SERIF, fontStyle: 'italic', fontSize: 30 * u, color: '#ffd9f3', textShadow: `0 0 14px ${MAG}`}}>{label}</div>}
    </div>
  );
};

// ------------------------------------------------------------------ the bet, kept open (v2)
/** The running FIND card, top left, drawn the same way by the Manim scene (videos/magenta/scene.py chip()).
 * big 0..1: 1 = the highlighter photo large in the upper middle (the hook), 0 = the small card.
 * here: the colour under the search light (an extra swatch), state: find / found / you; stamp 0..1 slams the
 * "FOUND · MADE BY YOU" stamp on (ending). Layout in 1080p px: panel at (70, 64), photo 170 x 50 inside. */
export const CHIP = {x: 70, y: 64, pad: 14, iw: 170, ih: 50};
export const Chip: React.FC<{o: number; W: number; P: Pal; big?: number; here?: number[] | null; verdict?: number;
  state?: 'find' | 'found' | 'you'; stamp?: number; found?: number}> =
  ({o, W, P, big = 0, here, verdict = 0, state = 'find', stamp = 0, found = 0}) => {
  if (o <= 0.01) return null;
  const u = W / 1920, b = smoother(big);
  const iw = lerp(CHIP.iw, 640, b), ih = iw * CHIP.ih / CHIP.iw;
  const ix = lerp(CHIP.x + CHIP.pad, 960 - 320, b), iy = lerp(CHIP.y + CHIP.pad, 330 - 94, b);
  const hasHere = here !== undefined && b < 0.05;
  const pw = CHIP.iw + 2 * CHIP.pad + (hasHere ? 66 : 0), ph = CHIP.ih + 2 * CHIP.pad + 30;
  const hc = here ? `rgb(${here.map((v) => Math.round(v)).join(',')})` : '#06060f';
  const lab = state === 'find' ? 'FIND THIS' : 'FOUND';
  const fk = state === 'find' ? 0 : Math.max(found, 0);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: W * 9 / 16, opacity: o, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: CHIP.x * u, top: CHIP.y * u, width: pw * u, height: ph * u, borderRadius: 16 * u,
        background: 'rgba(12,10,30,0.72)', boxShadow: `0 ${8 * u}px ${30 * u}px rgba(0,0,0,0.5), inset 0 0 0 ${1.5 * u}px rgba(255,63,210,${0.15 + 0.6 * fk})`,
        opacity: 1 - b}} />
      <img src={staticFile('mg_highlighter.jpg')} style={{position: 'absolute', left: ix * u, top: iy * u, width: iw * u, height: ih * u,
        borderRadius: lerp(6, 14, b) * u, objectFit: 'cover', boxShadow: `0 ${lerp(3, 18, b) * u}px ${lerp(10, 60, b) * u}px rgba(0,0,0,${lerp(0.35, 0.6, b)}), 0 0 ${lerp(14, 60, b) * u}px rgba(255,63,210,${lerp(0.25, 0.45, b)})`}} />
      {b < 0.6 && <div style={{position: 'absolute', left: (CHIP.x + CHIP.pad) * u, top: (CHIP.y + CHIP.pad + CHIP.ih + 9) * u, opacity: 1 - b / 0.6,
        fontFamily: LABEL, fontSize: 17 * u, letterSpacing: 3 * u, color: fk > 0.5 ? '#ffb8ec' : P.INK, whiteSpace: 'nowrap'}}>
        {lab}{fk > 0.5 ? '  ✓' : ''}</div>}
      {hasHere && <>
        <div style={{position: 'absolute', left: (CHIP.x + CHIP.pad + CHIP.iw + 16) * u, top: (CHIP.y + CHIP.pad) * u, width: 50 * u, height: 50 * u,
          borderRadius: 8 * u, background: hc, boxShadow: here ? `0 0 ${16 * u}px ${hc}` : 'none', outline: `${1.5 * u}px solid rgba(255,255,255,0.2)`}} />
        <div style={{position: 'absolute', left: (CHIP.x + CHIP.pad + CHIP.iw + 41) * u, top: (CHIP.y + CHIP.pad + CHIP.ih + 9) * u, transform: 'translateX(-50%)',
          fontFamily: LABEL, fontSize: 15 * u, letterSpacing: 2 * u, color: verdict > 0.5 ? '#ff8fb0' : P.DIM, whiteSpace: 'nowrap'}}>
          {verdict > 0.5 ? 'NO' : 'HERE'}</div>
      </>}
      {stamp > 0.01 && <div style={{position: 'absolute', left: (CHIP.x + pw / 2) * u, top: (CHIP.y + ph / 2 + 4) * u,
        transform: `translate(-50%,-50%) rotate(-8deg) scale(${lerp(1.9, 1, smoother(Math.min(1, stamp * 1.4)))})`, opacity: Math.min(1, stamp * 2),
        padding: `${7 * u}px ${14 * u}px`, border: `${3 * u}px solid ${MAG}`, borderRadius: 8 * u, background: 'rgba(30,6,30,0.82)',
        boxShadow: `0 0 ${26 * u}px rgba(255,63,210,0.7)`, fontFamily: LABEL, fontSize: 21 * u, letterSpacing: 3 * u, color: '#ffe3f7', whiteSpace: 'nowrap'}}>
        FOUND · MADE BY YOU</div>}
    </div>
  );
};

/** A small credibility number (Gill Sans, hedged with ≈ / about), on a soft pill; x, y in 1080p px (anchor centre). */
export const Fact: React.FC<{text: string; x: number; y: number; o: number; W: number; P: Pal; color?: string; size?: number; anchor?: 'c' | 'l' | 'r'}> =
  ({text, x, y, o, W, P, color, size = 24, anchor = 'c'}) => {
  if (o <= 0.01) return null;
  const u = W / 1920;
  const tx = anchor === 'c' ? '-50%' : anchor === 'r' ? '-100%' : '0';
  return <div style={{position: 'absolute', left: x * u, top: y * u, transform: `translate(${tx},${(1 - o) * 10 - 50}%)`, opacity: o,
    padding: `${7 * u}px ${16 * u}px`, borderRadius: 999, background: 'rgba(12,10,30,0.66)', boxShadow: `0 ${4 * u}px ${18 * u}px rgba(0,0,0,0.4)`,
    fontFamily: LABEL, fontSize: size * u, letterSpacing: 2.5 * u, color: color ?? P.INK, whiteSpace: 'nowrap'}}>{text}</div>;
};
