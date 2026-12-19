/** tv_4k: shared kit for the living-room shots. One world at real scale (metres): a 55-inch 4K TV on a low unit,
 * a 3-seat sofa with the viewer's eye 9 ft (2.7432 m) from the screen, wooden floor, rug, a warm floor lamp; night,
 * lit mostly by the TV (which plays the real Pexels frame, credits.json). Device: the eye's net (cone of rays from
 * the eye; holes drawn huge, NOT TO SCALE) and the floor heatmap of the 4K zone (share of 4K detail an average eye
 * can see = min(1, (D4K/d)^2), D4K = where one 1/94-degree hole = one pixel). Pure functions of time (frame-safe). */
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {LineSegments2} from 'three/examples/jsm/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/examples/jsm/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
import {Cam} from '../lib';
import {smooth, smoother, lerp, clamp01, mixCam, camAt, RigN, projectN, softTex} from './screen_yellow_common';
import {SceneBgColor, usePhotos} from './magenta_common';

export {smooth, smoother, lerp, clamp01, mixCam, camAt, RigN, projectN, softTex, SceneBgColor, usePhotos};

export const SERIF = "'Bodoni MT', 'Bodoni 72', Didot, Georgia, serif";
export const LABEL = "'Segoe UI Variable Display', 'Segoe UI', Arial, sans-serif";   // used with fontWeight 600
export type Pal = {BG: string; INK: string; DIM: string; AMBER: string; ICE: string; ROSE: string; LIME: string};
export const pal = (p: Record<string, string>): Pal => ({BG: p.BG ?? '#0B1220', INK: p.INK ?? '#E8ECF4', DIM: p.DIM ?? '#7F8BA3',
  AMBER: p.AMBER ?? '#4FD1FF', ICE: p.ICE ?? '#9FB7FF', ROSE: p.ROSE ?? '#FF6B8B', LIME: p.LIME ?? '#B5F06A'});

// ------------------------------------------------------------------ the room, real scale
const IN = 0.0254;
export const TV55 = {w: 55 * IN * 16 / Math.sqrt(337), h: 55 * IN * 9 / Math.sqrt(337)};   // 1.2176 x 0.6849 m
export const S_Z = 0.34;                       // screen plane
export const UNIT_TOP = 0.46;                  // TV unit top
export const SCREEN_BOTTOM = 0.66;
export const SEAT = 9 * 0.3048;                // 2.7432 m, eye to screen
export const EYE = new THREE.Vector3(0, 1.12, S_Z + SEAT);
export const d4k = (scale = 1) => TV55.w * scale / 3840 / Math.tan(Math.PI / 180 / 94);   // 1.707 m on the 55-inch
export const ROOM = {x0: -2.9, x1: 2.9, z1: 5.6};
export const tvSize = (scale = 1) => ({w: TV55.w * scale, h: TV55.h * scale, cy: SCREEN_BOTTOM + TV55.h * scale / 2});
export const screenPt = (u: number, v: number, scale = 1) => {   // u,v in 0..1 (u right, v down), like image coords
  const s = tvSize(scale);
  return new THREE.Vector3((u - 0.5) * s.w, s.cy - (v - 0.5) * s.h, S_Z + 0.002);
};
export const SOFA = {zf: 2.86, zb: 3.86, w: 2.24};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number], srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 16;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  return t;
};
const rnd = (seed: number) => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

let _wood: THREE.Texture[] | null = null;
/** Oak planks 0.19 m x 1.4 m (colour + bump), one tile = 2.66 m square. */
const woodTex = () => {
  if (_wood) return _wood;
  const R = rnd(11), N = 2048, pw = N / 14, pl = N / 1.9;
  const planks: [number, number, number, number, number][] = [];
  for (let i = 0; i < 14; i++) {
    let y = -R() * pl;
    while (y < N) { planks.push([i * pw, y, pw, pl, R()]); y += pl; }
  }
  const col = canvasTex(N, N, (g) => {
    for (const [x, y, w, h, r] of planks) {
      const base = [92 + 30 * r, 62 + 20 * r, 40 + 12 * r];
      g.fillStyle = `rgb(${base.map(Math.round).join(',')})`; g.fillRect(x, y, w, h);
      for (let k = 0; k < 46; k++) {           // grain
        const gx = x + R() * w, a = 0.05 + 0.1 * R();
        g.strokeStyle = `rgba(${R() < 0.5 ? '40,24,12' : '150,110,70'},${a})`; g.lineWidth = 0.6 + 2 * R();
        g.beginPath(); g.moveTo(gx, y); g.bezierCurveTo(gx + 6 * (R() - 0.5), y + h / 3, gx + 8 * (R() - 0.5), y + 2 * h / 3, gx + 4 * (R() - 0.5), y + h); g.stroke();
      }
      g.strokeStyle = 'rgba(20,12,6,0.9)'; g.lineWidth = 2.5; g.strokeRect(x, y, w, h);
    }
  }, [2.1, 2.1]);
  const bump = canvasTex(N, N, (g) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, N, N);
    for (const [x, y, w, h] of planks) { g.strokeStyle = '#202020'; g.lineWidth = 4; g.strokeRect(x, y, w, h); }
  }, [2.1, 2.1], false);
  _wood = [col, bump]; return _wood;
};

let _fabric: THREE.Texture | null = null;
const fabricTex = () => _fabric ?? (_fabric = canvasTex(512, 512, (g) => {
  const R = rnd(5); g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 2) for (let x = 0; x < 512; x += 2) { const v = 110 + 40 * R(); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x + (y % 4 ? 1 : 0), y, 1.6, 1.6); }
}, [6, 6], false));

let _rug: THREE.Texture | null = null;
const rugTex = () => _rug ?? (_rug = canvasTex(1024, 720, (g) => {
  const R = rnd(3);
  g.fillStyle = '#8a8172'; g.fillRect(0, 0, 1024, 720);
  g.strokeStyle = '#4b5568'; g.lineWidth = 34; g.strokeRect(40, 40, 944, 640);
  g.strokeStyle = '#8c6f58'; g.lineWidth = 8; g.strokeRect(84, 84, 856, 552);
  for (let i = 0; i < 26000; i++) { const v = R(); g.fillStyle = `rgba(${v < 0.5 ? '60,55,50' : '235,228,214'},0.07)`; g.fillRect(R() * 1024, R() * 720, 2, 2); }
}));

let _env: THREE.Texture | null = null;
/** Reflections for a dark room lit by a TV: a near-black room, a bright screen-shaped panel where the TV is, a warm lamp. */
export const RoomEnv: React.FC<{tvCol: string}> = ({tvCol}) => {
  const {gl, scene} = useThree();
  if (!_env) {
    const es = new THREE.Scene();
    es.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({color: '#0c0f18', side: THREE.BackSide})));
    const tv = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 2.5), new THREE.MeshBasicMaterial({color: new THREE.Color(tvCol).multiplyScalar(2.2)}));
    tv.position.set(0, 1.5, -12); tv.lookAt(0, 0, 0); es.add(tv);
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(1.2, 16, 8), new THREE.MeshBasicMaterial({color: '#ffb066'}));
    lamp.position.set(8, 3, 6); es.add(lamp);
    _env = new THREE.PMREMGenerator(gl).fromScene(es, 0.04).texture;
  }
  scene.environment = _env;
  (scene as unknown as {environmentIntensity: number}).environmentIntensity = 0.55;
  return null;
};

const rbox = (w: number, h: number, d: number, r: number) => new RoundedBoxGeometry(w, h, d, 4, r);

/** The sofa: 3 seats, slate-blue woven fabric (sheen), dark oak legs. Front edge at SOFA.zf, facing the TV (-z). */
const Sofa: React.FC = () => {
  const m = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#34425e', roughness: 0.92, sheen: 0.5, sheenColor: new THREE.Color('#5a6a98'),
    sheenRoughness: 0.55, bumpMap: fabricTex(), bumpScale: 0.6}), []);
  const leg = useMemo(() => new THREE.MeshStandardMaterial({color: '#2a1c12', roughness: 0.5}), []);
  const {zf, zb, w} = SOFA, zc = (zf + zb) / 2, d = zb - zf, sw = (w - 0.4) / 3;
  return (
    <group>
      <mesh geometry={rbox(w, 0.24, d, 0.05)} material={m} position={[0, 0.22, zc]} castShadow receiveShadow />
      {[-1, 0, 1].map((i) => <mesh key={`s${i}`} geometry={rbox(sw - 0.02, 0.16, d - 0.24, 0.07)} material={m} position={[i * sw, 0.41, zf + (d - 0.24) / 2 + 0.02]} castShadow receiveShadow />)}
      {[-1, 0, 1].map((i) => <mesh key={`b${i}`} geometry={rbox(sw - 0.03, 0.5, 0.22, 0.09)} material={m} position={[i * sw, 0.72, zb - 0.2]} rotation={[-0.16, 0, 0]} castShadow receiveShadow />)}
      <mesh geometry={rbox(w, 0.62, 0.18, 0.06)} material={m} position={[0, 0.58, zb - 0.07]} castShadow receiveShadow />
      {[-1, 1].map((s) => <mesh key={`a${s}`} geometry={rbox(0.2, 0.62, d, 0.07)} material={m} position={[s * (w / 2 - 0.1), 0.42, zc]} castShadow receiveShadow />)}
      {[[-1, zf + 0.06], [1, zf + 0.06], [-1, zb - 0.06], [1, zb - 0.06]].map(([s, z], i) =>
        <mesh key={`l${i}`} material={leg} position={[s * (w / 2 - 0.07), 0.05, z]}><cylinderGeometry args={[0.022, 0.016, 0.1, 12]} /></mesh>)}
      {/* a throw cushion */}
      <mesh geometry={rbox(0.42, 0.4, 0.14, 0.07)} position={[-0.66, 0.66, zb - 0.38]} rotation={[-0.25, 0.35, 0.1]} castShadow>
        <meshPhysicalMaterial color="#8a5a3a" roughness={0.9} sheen={1} sheenColor="#d0a070" bumpMap={fabricTex()} bumpScale={0.5} />
      </mesh>
    </group>
  );
};

/** The TV (55-inch default; `scale` grows it on the same wall, bottom edge fixed), its unit, a soundbar, a lamp. */
export const Room: React.FC<{P: Pal; frame?: THREE.Texture; scale?: number; tvBright?: number; lamp?: number; screenOverride?: React.ReactNode; ceil?: number}> =
  ({frame, scale = 1, tvBright = 1, lamp = 1, screenOverride, ceil = 1}) => {
  const [wood, woodBump] = woodTex();
  const s = tvSize(scale);
  const wall = '#4a5368';
  const tvLight = useMemo(() => {
    const l = new THREE.SpotLight('#d8cbe6', 1, 0, 1.25, 1, 2);
    l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -0.0004; l.shadow.radius = 6; l.shadow.camera.near = 0.2;
    return l;
  }, []);
  tvLight.intensity = 26 * tvBright * scale;
  tvLight.position.set(0, s.cy, S_Z + 0.08); tvLight.target.position.set(0, 0.55, 3.2); tvLight.target.updateMatrixWorld();
  return (
    <>
      <ambientLight intensity={0.16} color="#8090c0" />
      <hemisphereLight args={['#6a7ab0', '#2a2018', 0.55]} />
      <pointLight position={[0, 2.45, 2.4]} intensity={2.2 * ceil} distance={0} decay={2} color="#c8c0d8" />
      <primitive object={tvLight} /><primitive object={tvLight.target} />
      <pointLight position={[1.62, 1.42, 3.72]} intensity={7 * lamp} distance={0} decay={2} color="#ffb46e" />
      {/* floor, walls, skirting */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, ROOM.z1 / 2]} receiveShadow>
        <planeGeometry args={[ROOM.x1 - ROOM.x0, ROOM.z1]} />
        <meshPhysicalMaterial map={wood} bumpMap={woodBump} bumpScale={0.4} roughness={0.42} clearcoat={0.35} clearcoatRoughness={0.28} />
      </mesh>
      <mesh position={[0, 1.4, 0]} receiveShadow><planeGeometry args={[ROOM.x1 - ROOM.x0, 2.8]} /><meshStandardMaterial color={wall} roughness={0.92} /></mesh>
      <mesh position={[ROOM.x0, 1.4, ROOM.z1 / 2]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[ROOM.z1, 2.8]} /><meshStandardMaterial color={wall} roughness={0.92} /></mesh>
      <mesh position={[ROOM.x1, 1.4, ROOM.z1 / 2]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><planeGeometry args={[ROOM.z1, 2.8]} /><meshStandardMaterial color={wall} roughness={0.92} /></mesh>
      <mesh position={[0, 1.4, ROOM.z1]} rotation={[0, Math.PI, 0]} receiveShadow><planeGeometry args={[ROOM.x1 - ROOM.x0, 2.8]} /><meshStandardMaterial color={wall} roughness={0.92} /></mesh>
      {[[0, 0.005, ROOM.x1 - ROOM.x0, 0], [ROOM.x0 + 0.005, ROOM.z1 / 2, ROOM.z1, Math.PI / 2], [ROOM.x1 - 0.005, ROOM.z1 / 2, ROOM.z1, -Math.PI / 2]].map(([x, z, w, r], i) =>
        <mesh key={i} position={[x, 0.05, z]} rotation={[0, r, 0]}><boxGeometry args={[w, 0.1, 0.012]} /><meshStandardMaterial color="#d8d4cc" roughness={0.6} /></mesh>)}
      {/* rug */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 1.95]} receiveShadow>
        <planeGeometry args={[2.6, 1.8]} /><meshStandardMaterial map={rugTex()} roughness={1} />
      </mesh>
      {/* TV unit: walnut, two drawer fronts */}
      <mesh geometry={rbox(1.9, UNIT_TOP - 0.06, 0.42, 0.012)} position={[0, 0.06 + (UNIT_TOP - 0.06) / 2, 0.23]} castShadow receiveShadow>
        <meshPhysicalMaterial color="#5a3a24" roughness={0.38} clearcoat={0.5} clearcoatRoughness={0.3} />
      </mesh>
      {[-0.475, 0.475].map((x) => <mesh key={x} position={[x, 0.26, 0.443]}><boxGeometry args={[0.92, 0.003, 0.002]} /><meshBasicMaterial color="#1a100a" /></mesh>)}
      <mesh position={[0, 0.48, 0.3]} castShadow><boxGeometry args={[0.9, 0.06, 0.09]} /><meshStandardMaterial color="#121316" roughness={0.6} /></mesh>
      {/* the TV: stand, slim body, bezel, screen */}
      <mesh position={[0, (UNIT_TOP + SCREEN_BOTTOM) / 2, S_Z - 0.03]} castShadow><boxGeometry args={[0.06, SCREEN_BOTTOM - UNIT_TOP, 0.03]} /><meshStandardMaterial color="#1b1c20" metalness={0.6} roughness={0.35} /></mesh>
      <mesh position={[0, UNIT_TOP + 0.006, S_Z - 0.03]} castShadow><boxGeometry args={[0.34, 0.012, 0.22]} /><meshStandardMaterial color="#1b1c20" metalness={0.6} roughness={0.35} /></mesh>
      <mesh geometry={rbox(s.w + 0.016, s.h + 0.016, 0.03, 0.004)} position={[0, s.cy, S_Z - 0.016]} castShadow>
        <meshPhysicalMaterial color="#0d0e11" metalness={0.3} roughness={0.25} clearcoat={1} />
      </mesh>
      {screenOverride ?? (frame && <mesh position={[0, s.cy, S_Z + 0.0005]}>
        <planeGeometry args={[s.w, s.h]} />
        <meshBasicMaterial map={frame} color={new THREE.Color(0.94 * tvBright, 0.94 * tvBright, 0.94 * tvBright)} toneMapped={false} />
      </mesh>)}
      <Sofa />
      {/* floor lamp behind the right arm: base, pole, linen drum shade glowing */}
      <group position={[1.62, 0, 3.72]}>
        <mesh position={[0, 0.012, 0]} castShadow><cylinderGeometry args={[0.16, 0.17, 0.024, 32]} /><meshStandardMaterial color="#c8a46a" metalness={1} roughness={0.32} /></mesh>
        <mesh position={[0, 0.72, 0]} castShadow><cylinderGeometry args={[0.011, 0.011, 1.42, 12]} /><meshStandardMaterial color="#c8a46a" metalness={1} roughness={0.3} /></mesh>
        <mesh position={[0, 1.44, 0]}><cylinderGeometry args={[0.2, 0.23, 0.3, 40, 1, true]} />
          <meshStandardMaterial color="#f3e3c8" emissive="#ffb46e" emissiveIntensity={1.0 * lamp} side={THREE.DoubleSide} roughness={1} /></mesh>
        <mesh position={[0, 1.588, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.2, 40]} />
          <meshStandardMaterial color="#d9c9ad" emissive="#ffb46e" emissiveIntensity={0.25 * lamp} roughness={1} /></mesh>
      </group>
    </>
  );
};

/** Soft TV glow on the wall around the screen and on the floor in front of it (cheap bounce). */
export const TvGlow: React.FC<{col: string; scale?: number; o?: number}> = ({col, scale = 1, o = 1}) => {
  const s = tvSize(scale);
  return <>
    <mesh position={[0, s.cy, 0.004]} renderOrder={2}><planeGeometry args={[s.w * 3.2, s.h * 3.6]} />
      <meshBasicMaterial map={softTex()} color={col} transparent opacity={0.22 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, S_Z + 0.9 * scale]} renderOrder={2}><planeGeometry args={[s.w * 2.4, 2.0 * scale]} />
      <meshBasicMaterial map={softTex()} color={col} transparent opacity={0.1 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
  </>;
};

// ------------------------------------------------------------------ the 4K zone on the floor
const zoneMat = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  uniforms: {uD: {value: 1.7}, uFill: {value: 0}, uEdge: {value: 0}, uFall: {value: 0}, uReach: {value: 10}, uCol: {value: new THREE.Color('#4FD1FF')}, uSZ: {value: S_Z}},
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform float uD, uFill, uEdge, uFall, uReach, uSZ; uniform vec3 uCol; varying vec3 vW;
    void main(){
      vec2 q = vec2(vW.x, vW.z - uSZ); if (q.y < 0.0) discard;
      float d = length(q);
      float v = min(1.0, (uD * uD) / max(d * d, 1e-4));            // share of 4K detail visible from here
      float inside = 1.0 - smoothstep(uD - 0.01, uD + 0.01, d);
      float reach = 1.0 - smoothstep(uReach - 0.25, uReach, d);
      float fill = uFill * inside * (0.16 + 0.1 * v);
      float fall = uFall * (1.0 - inside) * 0.16 * pow(v, 2.0);
      float edge = uEdge * exp(-pow((d - uD) / 0.014, 2.0));
      float a = (fill + fall) * reach + edge * reach;
      gl_FragColor = vec4(uCol * a * 1.25, a);
    }`,
});
/** fill: the zone glows; edge: the 4K line (its outer edge, an arc 1.71 m from the screen); fall: the share-visible
 * gradient outside it; reach: draws outward from the screen (m). */
export const Zone: React.FC<{scale?: number; fill: number; edge: number; fall?: number; reach?: number; col: string}> =
  ({scale = 1, fill, edge, fall = 0, reach = 10, col}) => {
  const m = useMemo(zoneMat, []);
  if (fill + edge + fall < 0.003) return null;
  m.uniforms.uD.value = d4k(scale); m.uniforms.uFill.value = fill; m.uniforms.uEdge.value = edge; m.uniforms.uFall.value = fall;
  m.uniforms.uReach.value = reach; (m.uniforms.uCol.value as THREE.Color).set(col);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.009, ROOM.z1 / 2]} material={m} renderOrder={4}>
    <planeGeometry args={[ROOM.x1 - ROOM.x0, ROOM.z1]} />
  </mesh>;
};

// ------------------------------------------------------------------ the eye's net
const segs = (pairs: THREE.Vector3[]) => {
  const g = new LineSegmentsGeometry();
  g.setPositions(pairs.flatMap((v) => [v.x, v.y, v.z]));
  return g;
};
export const Lines: React.FC<{pairs: THREE.Vector3[]; color: string; width: number; o: number; W: number; H: number; order?: number}> =
  ({pairs, color, width, o, W, H, order = 9}) => {
  const obj = useMemo(() => {
    const m = new LineMaterial({color: new THREE.Color(color).getHex(), linewidth: width, transparent: true, opacity: o,
      depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false} as never);
    const l = new LineSegments2(segs(pairs), m); l.renderOrder = order; l.frustumCulled = false;
    return l;
  }, [pairs, color, width, order]);
  const mat = obj.material as LineMaterial;
  mat.opacity = o; mat.linewidth = width; mat.resolution.set(W, H);
  return o < 0.003 || pairs.length === 0 ? null : <primitive object={obj} />;
};

/** Grid offsets across [-half, half]: the edges plus every multiple of `step` from the centre. */
const offs = (half: number, step: number) => {
  const o = [-half, half];
  for (let k = 0; k * step < half - 1e-4; k++) { o.push(k * step); if (k) o.push(-k * step); }
  return [...new Set(o.map((v) => Math.round(v * 1e5) / 1e5))].sort((x, y) => x - y);
};
/** Square grid on the screen (cell = `cell` metres, centred): the drawn pixels (ICE) or a landing net. */
export const gridPairs = (cell: number, scale = 1, z = S_Z + 0.003) => {
  const s = tvSize(scale), xs = offs(s.w / 2, cell), ys = offs(s.h / 2, cell), out: THREE.Vector3[] = [];
  for (const x of xs) out.push(new THREE.Vector3(x, s.cy - s.h / 2, z), new THREE.Vector3(x, s.cy + s.h / 2, z));
  for (const y of ys) out.push(new THREE.Vector3(-s.w / 2, s.cy + y, z), new THREE.Vector3(s.w / 2, s.cy + y, z));
  return out;
};
export const ScreenGrid: React.FC<{cell: number; o: number; col: string; W: number; H: number; width?: number; scale?: number}> = ({cell, o, col, W, H, width = 1.6, scale = 1}) => {
  const pairs = useMemo(() => gridPairs(cell, scale), [cell, scale]);
  return <Lines pairs={pairs} color={col} width={width * W / 1920} o={o} W={W} H={H} order={10} />;
};

/** The net, cast from `eye` toward the screen: rays to the hole corners, grid slices at fractions of the trip (holes
 * grow as they travel), the landing grid on the screen. `hole` = hole width where it lands on the screen (m; drawn
 * huge: NOT TO SCALE). reach 0..1 = how far it has been cast. */
export const Net: React.FC<{eye: THREE.Vector3; hole: number; reach: number; o: number; col: string; W: number; H: number;
  scale?: number; slices?: number[]; rays?: number; land?: number}> = ({eye, hole, reach, o, col, W, H, scale = 1, slices = [0.3, 0.55, 0.8], rays = 1, land = 1}) => {
  const k = smooth(reach);
  const geo = useMemo(() => {
    const s = tvSize(scale), xs = offs(s.w / 2, hole), ys = offs(s.h / 2, hole);
    const node = (x: number, y: number) => new THREE.Vector3(x, s.cy + y, S_Z + 0.003);
    const at = (p: THREE.Vector3, f: number) => eye.clone().lerp(p, f);
    const ray: THREE.Vector3[] = [], sl: THREE.Vector3[] = [];
    xs.forEach((x, i) => ys.forEach((y, j) => {
      const edge = i === 0 || j === 0 || i === xs.length - 1 || j === ys.length - 1;
      if (edge || (i % 2 === 0 && j % 2 === 0)) ray.push(eye.clone(), at(node(x, y), k));
    }));
    for (const f of slices.filter((f) => f <= k)) {
      for (const x of xs) sl.push(at(node(x, ys[0]), f), at(node(x, ys[ys.length - 1]), f));
      for (const y of ys) sl.push(at(node(xs[0], y), f), at(node(xs[xs.length - 1], y), f));
    }
    return {ray, sl, land: gridPairs(hole, scale, S_Z + 0.004)};
  }, [eye.x, eye.y, eye.z, hole, k, scale, slices.join(',')]);
  return <>
    <Lines pairs={geo.ray} color={col} width={1.3 * W / 1920} o={0.26 * o * rays} W={W} H={H} />
    <Lines pairs={geo.sl} color={col} width={1.5 * W / 1920} o={0.45 * o} W={W} H={H} />
    <Lines pairs={geo.land} color={col} width={2.6 * W / 1920} o={0.95 * o * land * smooth((k - 0.97) / 0.03)} W={W} H={H} order={11} />
  </>;
};

/** One hole's outline landing on the screen at (u,v): a square `size` metres wide (NOT TO SCALE when large). */
export const HoleOnScreen: React.FC<{u: number; v: number; size: number; o: number; col: string; W: number; H: number}> = ({u, v, size, o, col, W, H}) => {
  const c = screenPt(u, v), h = size / 2, z = S_Z + 0.004;
  const p = [new THREE.Vector3(c.x - h, c.y - h, z), new THREE.Vector3(c.x + h, c.y - h, z), new THREE.Vector3(c.x + h, c.y + h, z), new THREE.Vector3(c.x - h, c.y + h, z)];
  const pairs = useMemo(() => [p[0], p[1], p[1], p[2], p[2], p[3], p[3], p[0]], [c.x, c.y, h]);
  return <Lines pairs={pairs} color={col} width={3 * W / 1920} o={o} W={W} H={H} order={11} />;
};

// ------------------------------------------------------------------ the real pixels (magnifier lens, HTML/SVG)
export type Px = {w: number; h: number; centre: [number, number]; rgb: number[][]; frame_avg: number[]};
export const usePx = (): Px | null => {
  const [d, setD] = React.useState<Px | null>(null);
  const [h] = React.useState(() => delayRender('tv4k_px.json'));
  React.useEffect(() => { fetch(staticFile('tv4k_px.json')).then((r) => r.json()).then(setD).catch((e) => cancelRender(e)); }, []);
  React.useEffect(() => { if (d) continueRender(h); }, [d, h]);
  return d;
};
/** World position of the patch centre on the 55-inch screen. */
export const pxWorld = (px: Px) => screenPt(px.centre[0] / 3840, px.centre[1] / 2160);

/** A round magnifier over the real 4K pixels (true colours, one square per pixel). n = pixels across the lens;
 * hole = hole width in pixels (1.61 from the sofa, 1.0 at the 4K line), holes = grid opacity, merge 0..1 = each hole
 * blends the pixels it covers into one colour (what the eye keeps), blur = soft edge of that blending.
 * Anchored at (x,y) px with a leader line to (ax,ay). */
export const Lens: React.FC<{px: Px | null; x: number; y: number; r: number; o: number; n: number; hole: number; holes: number; merge: number;
  P: Pal; W: number; ax?: number; ay?: number; label?: string; sub?: string}> = ({px, x, y, r, o, n, hole, holes, merge, P, W, ax, ay, label, sub}) => {
  if (!px || o < 0.01) return null;
  const u = W / 1920, s = (2 * r) / n, cx = Math.floor(px.w / 2), cy = Math.floor(px.h / 2);
  const i0 = Math.floor(cx - n / 2 - 1), i1 = Math.ceil(cx + n / 2 + 1), j0 = Math.floor(cy - n / 2 - 1), j1 = Math.ceil(cy + n / 2 + 1);
  const rgb = (i: number, j: number) => px.rgb[Math.max(0, Math.min(px.h - 1, j)) * px.w + Math.max(0, Math.min(px.w - 1, i))];
  const toX = (i: number) => x + (i - cx) * s, toY = (j: number) => y + (j - cy) * s;
  // hole grid, centred on the patch centre
  const hx0 = cx - Math.ceil(n / 2 / hole + 1) * hole, hy0 = cy - Math.ceil(n / 2 / hole + 1) * hole;
  const nh = Math.ceil(n / hole) + 3;
  const holeAvg = (a: number, b: number) => {   // area-weighted mean of the pixels inside [a,a+hole) x [b,b+hole)
    const acc = [0, 0, 0]; let wsum = 0;
    for (let j = Math.floor(b); j < b + hole; j++) for (let i = Math.floor(a); i < a + hole; i++) {
      const wx = Math.min(i + 1, a + hole) - Math.max(i, a), wy = Math.min(j + 1, b + hole) - Math.max(j, b);
      if (wx <= 0 || wy <= 0) continue;
      const c = rgb(i, j); acc[0] += c[0] * wx * wy; acc[1] += c[1] * wx * wy; acc[2] += c[2] * wx * wy; wsum += wx * wy;
    }
    return acc.map((v) => Math.round(v / wsum));
  };
  const id = `lens${Math.round(x)}_${Math.round(y)}`;
  const pixels: React.ReactNode[] = [], merged: React.ReactNode[] = [], grid: React.ReactNode[] = [];
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) {
    const c = rgb(i, j);
    pixels.push(<rect key={`p${i}_${j}`} x={toX(i) + 0.06 * s} y={toY(j) + 0.06 * s} width={s * 0.88} height={s * 0.88} fill={`rgb(${c.join(',')})`} />);
  }
  if (merge > 0.01) for (let b = 0; b < nh; b++) for (let a = 0; a < nh; a++) {
    const hx = hx0 + a * hole, hy = hy0 + b * hole;
    merged.push(<rect key={`m${a}_${b}`} x={toX(hx)} y={toY(hy)} width={hole * s + 0.6} height={hole * s + 0.6} fill={`rgb(${holeAvg(hx, hy).join(',')})`} />);
  }
  if (holes > 0.01) {
    for (let a = 0; a <= nh; a++) grid.push(<line key={`gx${a}`} x1={toX(hx0 + a * hole)} y1={y - r} x2={toX(hx0 + a * hole)} y2={y + r} />);
    for (let b = 0; b <= nh; b++) grid.push(<line key={`gy${b}`} x1={x - r} y1={toY(hy0 + b * hole)} x2={x + r} y2={toY(hy0 + b * hole)} />);
  }
  const blur = merge * hole * s * 0.22;
  return (
    <svg style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', opacity: o, pointerEvents: 'none'}}>
      <defs>
        <clipPath id={id}><circle cx={x} cy={y} r={r} /></clipPath>
        <filter id={`${id}b`} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={blur} /></filter>
      </defs>
      {ax !== undefined && ay !== undefined && <>
        <line x1={ax} y1={ay} x2={x + (ax - x) * r / Math.hypot(ax - x, ay - y)} y2={y + (ay - y) * r / Math.hypot(ax - x, ay - y)} stroke={P.INK} strokeWidth={2 * u} opacity={0.8} />
        <circle cx={ax} cy={ay} r={5 * u} fill="none" stroke={P.INK} strokeWidth={2 * u} />
      </>}
      <circle cx={x} cy={y} r={r + 10 * u} fill="rgba(5,8,16,0.55)" />
      <g clipPath={`url(#${id})`}>
        <rect x={x - r} y={y - r} width={2 * r} height={2 * r} fill="#050608" />
        <g opacity={1 - merge}>{pixels}</g>
        {merge > 0.01 && <g opacity={merge} filter={blur > 0.3 ? `url(#${id}b)` : undefined}>{merged}</g>}
        <g stroke={P.AMBER} strokeWidth={2.2 * u} opacity={holes} style={{filter: `drop-shadow(0 0 ${4 * u}px ${P.AMBER})`}}>{grid}</g>
      </g>
      <circle cx={x} cy={y} r={r} fill="none" stroke="#dfe6f2" strokeWidth={5 * u} />
      <circle cx={x} cy={y} r={r + 7 * u} fill="none" stroke="#0a0d14" strokeWidth={4 * u} />
      {label && <text x={x} y={y + r + 46 * u} textAnchor="middle" fontFamily={LABEL} fontWeight={600} fontSize={28 * u} letterSpacing={3 * u} fill={P.INK}
        style={{textTransform: 'uppercase', filter: 'drop-shadow(0 0 6px #000)'}}>{label}</text>}
      {sub && <text x={x} y={y + r + 82 * u} textAnchor="middle" fontFamily={LABEL} fontWeight={600} fontSize={22 * u} letterSpacing={2 * u} fill={P.DIM}>{sub}</text>}
    </svg>
  );
};

// ------------------------------------------------------------------ HUD
export const Tag: React.FC<{at: THREE.Vector3; cam: Cam; W: number; H: number; text: string; o: number; color?: string;
  side?: 'l' | 'r' | 'u' | 'd'; size?: number; P: Pal; serif?: boolean}> = ({at, cam, W, H, text, o, color, side = 'r', size = 30, P, serif}) => {
  if (o <= 0.01) return null;
  const p = projectN(at, cam, W, H);
  if (!p.vis) return null;
  const u = W / 1920, d = 38 * u;
  const off = {r: [d, 0], l: [-d, 0], u: [0, -d], d: [0, d]}[side];
  const tr = {r: 'translate(0,-50%)', l: 'translate(-100%,-50%)', u: 'translate(-50%,-100%)', d: 'translate(-50%,0)'}[side];
  return <>
    <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity: o, pointerEvents: 'none'}}>
      <line x1={p.x} y1={p.y} x2={p.x + off[0] * 0.8} y2={p.y + off[1] * 0.8} stroke={color ?? P.INK} strokeWidth={2 * u} />
      <circle cx={p.x} cy={p.y} r={5 * u} fill={color ?? P.INK} />
    </svg>
    <div style={{position: 'absolute', left: p.x + off[0], top: p.y + off[1], transform: tr, opacity: o, fontFamily: serif ? SERIF : LABEL, fontWeight: serif ? 400 : 600,
      fontSize: size * u, letterSpacing: serif ? 0 : 3 * u, color: color ?? P.INK, whiteSpace: 'nowrap', textTransform: serif ? 'none' : 'uppercase',
      textShadow: '0 0 14px rgba(0,0,0,0.95), 0 0 4px rgba(0,0,0,0.9)'}}>{text}</div>
  </>;
};

/** Big number/word pinned to a 3D point (Bodoni), counted in by the caller. */
export const Big: React.FC<{at: THREE.Vector3; cam: Cam; W: number; H: number; text: string; o: number; color: string; size?: number; sub?: string; P: Pal}> =
  ({at, cam, W, H, text, o, color, size = 92, sub, P}) => {
  if (o <= 0.01) return null;
  const p = projectN(at, cam, W, H), u = W / 1920;
  if (!p.vis) return null;
  return <div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * o})`, opacity: o, textAlign: 'center',
    textShadow: `0 0 28px ${color}88, 0 0 6px rgba(0,0,0,0.9)`}}>
    <div style={{fontFamily: SERIF, fontSize: size * u, color, lineHeight: 1, whiteSpace: 'nowrap'}}>{text}</div>
    {sub && <div style={{fontFamily: LABEL, fontWeight: 600, fontSize: 26 * u, letterSpacing: 4 * u, color: P.INK, marginTop: 8 * u, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{sub}</div>}
  </div>;
};

/** Small honest corner note (top right). */
export const Note: React.FC<{text: string; o: number; P: Pal; W: number}> = ({text, o, P, W}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', right: 48 * W / 1920, top: 40 * W / 1920, opacity: 0.85 * o, fontFamily: LABEL, fontWeight: 600,
    fontSize: 20 * W / 1920, letterSpacing: 3 * W / 1920, color: P.DIM, textTransform: 'uppercase'}}>{text}</div>
);

/** The box sticker (ICE) and the ROSE stamp over it. */
export const Sticker: React.FC<{o: number; stamp: number; W: number; P: Pal; x: number; y: number}> = ({o, stamp, W, P, x, y}) => {
  if (o < 0.01) return null;
  const u = W / 1920, k = smoother(stamp);
  return <div style={{position: 'absolute', left: x * u, top: y * u, transform: `translate(-50%,-50%) translateX(${(1 - smooth(o)) * 120 * u}px) rotate(-4deg)`, opacity: o}}>
    <div style={{padding: `${18 * u}px ${34 * u}px`, borderRadius: 14 * u, background: 'linear-gradient(160deg,#16213a,#0d1426)', border: `${4 * u}px solid ${P.ICE}`,
      boxShadow: `0 ${12 * u}px ${40 * u}px rgba(0,0,0,0.6)`, textAlign: 'center'}}>
      <div style={{fontFamily: LABEL, fontWeight: 600, fontSize: 26 * u, letterSpacing: 6 * u, color: P.ICE}}>ULTRA HD 4K</div>
      <div style={{fontFamily: SERIF, fontSize: 64 * u, color: P.INK, lineHeight: 1.05}}>4&times; the detail</div>
    </div>
    {k > 0.01 && <div style={{position: 'absolute', left: '50%', top: '58%', transform: `translate(-50%,-50%) rotate(-12deg) scale(${1.8 - 0.8 * k})`, opacity: k,
      padding: `${8 * u}px ${22 * u}px`, border: `${6 * u}px solid ${P.ROSE}`, borderRadius: 10 * u, fontFamily: LABEL, fontWeight: 600, fontSize: 46 * u, letterSpacing: 4 * u,
      color: P.ROSE, whiteSpace: 'nowrap', background: 'rgba(11,18,32,0.55)', textShadow: `0 0 18px ${P.ROSE}aa`}}>NOT FROM THE COUCH</div>}
  </div>;
};

/** Soft flash + ring for the identity's "light" hits (no sparks). */
export const LightHit: React.FC<{t: number; t0: number; x: number; y: number; color: string; W: number; H: number}> = ({t, t0, x, y, color, W, H}) => {
  const age = t - t0;
  if (age < 0 || age > 1.0) return null;
  const k = age / 1.0, r = (0.2 + 0.8 * (1 - Math.pow(1 - k, 3))) * H * 0.5, o = Math.pow(1 - k, 2);
  const rr = (0.05 + 0.6 * (1 - Math.pow(1 - k, 2))) * H, u = W / 1920;
  return <>
    <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: 0.6 * o,
      background: `radial-gradient(circle, ${color} 0%, ${color}66 25%, transparent 68%)`, mixBlendMode: 'screen'}} />
    <div style={{position: 'absolute', left: x - rr, top: y - rr, width: 2 * rr, height: 2 * rr, borderRadius: '50%', opacity: 0.8 * o,
      border: `${3 * u}px solid ${color}`, boxShadow: `0 0 ${16 * u}px ${color}`}} />
  </>;
};
export const shake = (t: number, t0: number, amp = 0.02) => {
  const age = t - t0; if (age < 0 || age > 0.6) return new THREE.Vector3();
  const e = Math.exp(-age * 7) * amp;
  return new THREE.Vector3(Math.sin(age * 71) * e, Math.cos(age * 53) * e, 0);
};
export const shakeCam = (cam: Cam, v: THREE.Vector3): Cam => ({pos: cam.pos.clone().add(v), look: cam.look.clone().add(v), fov: cam.fov});

/** Iris transition drawn inside a shot: closes on (x,y) over 0..0.5 of a, opens from the same point over 0.5..1. */
export const Iris: React.FC<{a: number; x: number; y: number; W: number; H: number; P: Pal}> = ({a, x, y, W, H, P}) => {
  if (a <= 0 || a >= 1) return null;
  const R = Math.hypot(W, H), k = a < 0.5 ? 1 - smoother(a / 0.42) : smoother((a - 0.58) / 0.42), r = Math.max(0, k * R);
  return <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H}}>
    <defs><mask id="iris"><rect width={W} height={H} fill="white" /><circle cx={x} cy={y} r={r} fill="black" /></mask></defs>
    <rect width={W} height={H} fill={P.BG} mask="url(#iris)" />
    <circle cx={x} cy={y} r={r} fill="none" stroke={P.AMBER} strokeWidth={4 * W / 1920} opacity={0.8} />
  </svg>;
};
