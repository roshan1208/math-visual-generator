/** slice_einstein: a 29 s vertical trend reel. One glass block (screen_yellow's slab, lying flat on the starry stage)
 * is sliced by our own 3D knife on the 254 knife-cut onsets measured from the trend sound (timing only). Every cut
 * is one full line across the slab: 127 vertical + 127 horizontal, binary order (half-levels of 1,1,2,2,...,64,64).
 * Blocks = (vertical cuts + 1) x (horizontal cuts + 1); each block's colour is the exact linear-light mean of the
 * photo under it (from 128x128 cell means + a summed-area table). The counter shows the real block count.
 * Last cut (24.19 s): the photo turns sharp. Then the slab heals back to 16x16 (256), the on-screen lines, the end
 * card, and a heal to one block: the last frame is frame 0. Pure function of the clock. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {ShotProps, useT} from '../lib';
import {FONT_LBL, FONT_NUM, RigN, SceneBg, Soft, camAt, clamp01, lerp, pal, smooth, smoother, softTex} from './screen_yellow_common';
import {useSeTex} from './slice_einstein_tex';
import CELLS from './data/slice_einstein_cells.json';
import CUTS from './data/slice_einstein_cuts.json';

// ------------------------------------------------------------------------------------------------ timeline
const N = 128;                 // finest grid: every cut line sits on it
const S = 2.4;                 // slab side (world units)
const U = S / N;
const D = 0.13;                // slab thickness
const T: number[] = (CUTS as {cuts: number[]}).cuts;
const T_LAST = T[T.length - 1];
const TL = {
  name: [T_LAST + 0.3, 25.45], heal1: [25.3, 25.85], lineA: [25.4, 26.45], lineB: [26.35, 27.75],
  end: [27.7, 28.6], heal2: [28.22, 28.78], back: [28.15, 28.8], dur: 29.0,
};
const K_256 = 30;              // cuts 1..30 = levels 1-4 = 16 x 16

type Line = {dir: 'v' | 'h'; pos: number; t: number; hl: number};
const LINES: Line[] = (() => {
  const out: Line[] = [];
  let k = 0;
  for (let hl = 0; hl < 14; hl++) {
    const L = Math.floor(hl / 2) + 1, n = 1 << (L - 1), dir = hl % 2 === 0 ? 'v' : 'h';
    const ps = Array.from({length: n}, (_, j) => (2 * j + 1) * N / (1 << L));
    if (L % 2 === 0) ps.reverse();           // the knife sweeps back and forth
    ps.forEach((pos) => out.push({dir, pos, t: T[k++], hl}));
  }
  return out;
})();

// decode the linear-light cell means and build a summed-area table (row-major, (N+1)x(N+1)x3)
const SAT: Float64Array = (() => {
  const b64 = (CELLS as {lin: string}).lin;
  const bin = atob(b64); const q = new Uint16Array(bin.length / 2);
  for (let i = 0; i < q.length; i++) q[i] = bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8);
  const s = new Float64Array((N + 1) * (N + 1) * 3);
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) for (let ch = 0; ch < 3; ch++) {
    const i = ((r + 1) * (N + 1) + (c + 1)) * 3 + ch;
    s[i] = q[(r * N + c) * 3 + ch] / 65535 + s[(r * (N + 1) + (c + 1)) * 3 + ch] + s[((r + 1) * (N + 1) + c) * 3 + ch] - s[(r * (N + 1) + c) * 3 + ch];
  }
  return s;
})();
const meanLin = (r0: number, r1: number, c0: number, c1: number, ch: number) => {
  const g = (r: number, c: number) => SAT[(r * (N + 1) + c) * 3 + ch];
  return (g(r1, c1) - g(r0, c1) - g(r1, c0) + g(r0, c0)) / ((r1 - r0) * (c1 - c0));
};

/** How many cuts are on the slab at time t (the heals remove the latest cuts first). */
export const cutsAt = (t: number) => {
  let k = 0;
  while (k < LINES.length && LINES[k].t <= t) k++;
  if (t >= TL.heal1[0]) k = Math.round(lerp(LINES.length, K_256, smoother((t - TL.heal1[0]) / (TL.heal1[1] - TL.heal1[0]))));
  if (t >= TL.heal2[0]) k = Math.round(lerp(K_256, 0, smoother((t - TL.heal2[0]) / (TL.heal2[1] - TL.heal2[0]))));
  return k;
};

type Blk = {x: number; z: number; w: number; d: number; col: [number, number, number]; cut: [number, number, number, number]};  // cut glow: left, right, far, near face
const blocksAt = (t: number, k: number, photo: number, glow = true): {blocks: Blk[]; nv: number; nh: number} => {
  const v: [number, number][] = [[0, -99], [N, -99]], h: [number, number][] = [[0, -99], [N, -99]];
  for (let i = 0; i < k; i++) (LINES[i].dir === 'v' ? v : h).push([LINES[i].pos, LINES[i].t]);
  v.sort((a, b) => a[0] - b[0]); h.sort((a, b) => a[0] - b[0]);
  const healing = t >= TL.heal1[0];
  const fl = (te: number) => (!glow || healing || t < te ? 0 : Math.exp(-(t - te) / 0.28));
  const out: Blk[] = [];
  for (let r = 0; r + 1 < h.length; r++) for (let c = 0; c + 1 < v.length; c++) {
    const c0 = v[c][0], c1 = v[c + 1][0], r0 = h[r][0], r1 = h[r + 1][0];
    const w = (c1 - c0) * U, d = (r1 - r0) * U;
    const gap = Math.max(0.0012, Math.min(w, d) * 0.065) * (1 - photo);
    out.push({x: -S / 2 + (c0 + c1) / 2 * U, z: -S / 2 + (r0 + r1) / 2 * U, w: Math.max(0.0005, w - gap), d: Math.max(0.0005, d - gap),
      col: [meanLin(r0, r1, c0, c1, 0), meanLin(r0, r1, c0, c1, 1), meanLin(r0, r1, c0, c1, 2)],
      cut: [fl(v[c][1]), fl(v[c + 1][1]), fl(h[r][1]), fl(h[r + 1][1])]});
  }
  return {blocks: out, nv: v.length - 2, nh: h.length - 2};
};

// ------------------------------------------------------------------------------------------------ the slab
const BLOCK_VS = `
attribute vec4 aCut;
varying vec3 vN; varying vec3 vW; varying vec3 vC; varying vec3 vL; varying vec3 vLN; varying float vCut;
void main(){
  mat4 m = modelMatrix * instanceMatrix;
  vec4 wp = m * vec4(position, 1.0);
  vW = wp.xyz; vN = normalize(mat3(m) * normal); vL = position; vLN = normal; vC = instanceColor;
  vCut = normal.x < -0.5 ? aCut.x : normal.x > 0.5 ? aCut.y : normal.z < -0.5 ? aCut.z : normal.z > 0.5 ? aCut.w : 0.0;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
// screen_yellow's glass block shader, turned to lie flat (the picture is the top face) and able to show the photo
const BLOCK_FS = `
uniform vec3 uLime; uniform vec3 uKey; uniform float uPhoto; uniform sampler2D uTex; uniform float uSide; uniform float uSweep;
varying vec3 vN; varying vec3 vW; varying vec3 vC; varying vec3 vL; varying vec3 vLN; varying float vCut;
void main(){
  vec3 N = normalize(vN); vec3 V = normalize(cameraPosition - vW);
  float top = step(0.5, vLN.y);
  vec2 uv = vec2(vW.x / uSide + 0.5, 0.5 - vW.z / uSide);
  vec3 photo = texture2D(uTex, uv).rgb;
  vec3 base = mix(vC, photo, uPhoto * top);
  vec3 col = base * mix(0.26, 1.0, top) * (1.0 - 0.06 * top * vL.z);
  float ex2 = max(abs(vL.x), abs(vL.z));
  col += vec3(0.07) * top * smoothstep(0.44, 0.5, ex2) * (1.0 - uPhoto);       // bevel glint
  float fr = pow(1.0 - abs(dot(N, V)), 3.0);
  col += vec3(0.08, 0.10, 0.11) * fr * (1.0 - 0.7 * uPhoto);                     // glass rim
  vec3 R = reflect(-normalize(uKey), N);
  col += vec3(0.22) * pow(max(dot(R, V), 0.0), 40.0);                            // key-light glint
  col += uLime * vCut * (1.0 - top) * 1.6;                                        // freshly cut faces catch the light
  float sw = exp(-pow((uv.x - uv.y * 0.6 - uSweep) * 9.0, 2.0)) * top;           // reveal glint sweep
  col += vec3(0.55, 0.62, 0.40) * sw * step(-1.5, uSweep);
  gl_FragColor = vec4(col, 1.0);
  #include <colorspace_fragment>
}`;

const MAXI = N * N + 16;
const SlabFlat: React.FC<{blocks: Blk[]; P: ReturnType<typeof pal>; photo: number; sweep: number; tex: THREE.Texture}> = ({blocks, P, photo, sweep, tex}) => {
  const mesh = useMemo(() => {
    const geo = new THREE.BoxGeometry(1, 1, 1);
    geo.setAttribute('aCut', new THREE.InstancedBufferAttribute(new Float32Array(MAXI * 4), 4));
    const mat = new THREE.ShaderMaterial({vertexShader: BLOCK_VS, fragmentShader: BLOCK_FS,
      uniforms: {uLime: {value: new THREE.Color(P.LIME)}, uKey: {value: new THREE.Vector3(-0.6, 1.0, 0.5)}, uPhoto: {value: 0},
                 uTex: {value: tex}, uSide: {value: S}, uSweep: {value: -9}}});
    mat.toneMapped = false;
    const m = new THREE.InstancedMesh(geo, mat, MAXI);
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.setColorAt(0, new THREE.Color(1, 1, 1));
    m.frustumCulled = false;
    return m;
  }, [P.LIME, tex]);
  const M = new THREE.Matrix4(), C = new THREE.Color();
  const cut = mesh.geometry.getAttribute('aCut') as THREE.InstancedBufferAttribute;
  blocks.forEach((b, i) => {
    M.makeScale(b.w, D, b.d); M.setPosition(b.x, -D / 2, b.z);
    mesh.setMatrixAt(i, M);
    mesh.setColorAt(i, C.setRGB(b.col[0], b.col[1], b.col[2], THREE.LinearSRGBColorSpace));
    cut.setXYZW(i, b.cut[0], b.cut[1], b.cut[2], b.cut[3]);
  });
  mesh.count = blocks.length;
  mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; cut.needsUpdate = true;
  const mat = mesh.material as THREE.ShaderMaterial;
  mat.uniforms.uPhoto.value = photo; mat.uniforms.uSweep.value = sweep;
  return <primitive object={mesh} />;
};

let _line: THREE.Texture | null = null;
/** A cut-line glow: bright thin core across v, soft wings, faded ends along u. */
const lineTex = () => {
  if (_line) return _line;
  const c = document.createElement('canvas'); c.width = 256; c.height = 64;
  const g = c.getContext('2d')!; const img = g.createImageData(256, 64);
  for (let x = 0; x < 256; x++) for (let y = 0; y < 64; y++) {
    const u = x / 255, v = (y - 31.5) / 31.5;
    const ends = Math.min(1, Math.min(u, 1 - u) * 14);
    const a = (Math.exp(-(v * v) / 0.004) + 0.3 * Math.exp(-(v * v) / 0.08)) * ends;
    const i = (y * 256 + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = Math.min(255, a * 255);
  }
  g.putImageData(img, 0, 0); _line = new THREE.CanvasTexture(c); return _line;
};

const CutGlows: React.FC<{t: number; k: number; color: string}> = ({t, k, color}) => {
  const live: Line[] = [];
  for (let i = Math.max(0, k - 24); i < k; i++) if (t - LINES[i].t < 0.7 && t < TL.heal1[0]) live.push(LINES[i]);
  return (
    <>
      {live.map((l, i) => {
        const o = Math.exp(-(t - l.t) / 0.16);
        const p = -S / 2 + l.pos * U;
        return (
          <mesh key={i} position={l.dir === 'v' ? [p, 0.002, 0] : [0, 0.002, p]} rotation={[-Math.PI / 2, 0, l.dir === 'v' ? Math.PI / 2 : 0]} renderOrder={20}>
            <planeGeometry args={[S * 1.04, 0.05]} />
            <meshBasicMaterial map={lineTex()} color={color} transparent opacity={0.95 * o} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </mesh>);
      })}
    </>);
};

// ------------------------------------------------------------------------------------------------ the knife
// Local frame: edge along +x at y = 0 (straight from the heel to x = 1.05, then rising to the tip), blade up +y,
// thickness along z. Polished steel blade with a ground edge bevel and a fine lime etch; lime-anodised bolster;
// charcoal handle with three steel pins.
const BL0 = -1.55, BL1 = 1.32;
const bladeShape = () => {
  const s = new THREE.Shape();
  s.moveTo(BL0, 0); s.lineTo(1.0, 0);
  s.quadraticCurveTo(1.24, 0.0, BL1, 0.15);
  s.quadraticCurveTo(0.95, 0.31, 0.3, 0.36);
  s.lineTo(BL0 + 0.04, 0.38); s.quadraticCurveTo(BL0, 0.38, BL0, 0.33);
  s.lineTo(BL0, 0);
  return s;
};
const edgeShape = () => {
  const s = new THREE.Shape(); const e = 0.055;
  s.moveTo(BL0, 0); s.lineTo(1.0, 0); s.quadraticCurveTo(1.24, 0.0, BL1, 0.15);
  s.quadraticCurveTo(1.22, 0.10 + e * 0.4, 0.98, e); s.lineTo(BL0, e); s.lineTo(BL0, 0);
  return s;
};
const handleShape = () => {
  const s = new THREE.Shape(); const x0 = BL0 - 0.12, x1 = BL0 - 1.25;
  s.moveTo(x0, 0.05); s.lineTo(x0, 0.30);
  s.bezierCurveTo(x0 - 0.4, 0.31, x1 + 0.3, 0.33, x1 + 0.06, 0.32);
  s.quadraticCurveTo(x1 - 0.02, 0.30, x1, 0.20);
  s.lineTo(x1, 0.07); s.quadraticCurveTo(x1, 0.02, x1 + 0.08, 0.02);
  s.bezierCurveTo(x1 + 0.4, 0.03, x0 - 0.4, 0.06, x0, 0.05);
  return s;
};

const useEnv = () => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
    scene.environmentIntensity = 0.9;
  }, [gl, scene]);
};

const Knife: React.FC<{P: ReturnType<typeof pal>; glow: number}> = ({P, glow}) => {
  useEnv();
  const g = useMemo(() => {
    const blade = new THREE.ExtrudeGeometry(bladeShape(), {depth: 0.012, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.004, bevelSegments: 3, curveSegments: 32});
    blade.translate(0, 0, -0.006);
    const edge = new THREE.ExtrudeGeometry(edgeShape(), {depth: 0.004, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.002, bevelSegments: 2, curveSegments: 32});
    edge.translate(0, 0, -0.002);
    const handle = new THREE.ExtrudeGeometry(handleShape(), {depth: 0.07, bevelEnabled: true, bevelThickness: 0.025, bevelSize: 0.025, bevelSegments: 6, curveSegments: 24});
    handle.translate(0, 0, -0.035);
    return {blade, edge, handle};
  }, []);
  const m = useMemo(() => ({
    steel: new THREE.MeshStandardMaterial({color: '#C9D1D8', metalness: 1, roughness: 0.2}),
    edge: new THREE.MeshStandardMaterial({color: '#EEF3F6', metalness: 1, roughness: 0.07, emissive: new THREE.Color(P.LIME), emissiveIntensity: 0}),
    etch: new THREE.MeshBasicMaterial({color: P.LIME, transparent: true, opacity: 0.55, toneMapped: false}),
    bolster: new THREE.MeshStandardMaterial({color: P.LIME, metalness: 0.75, roughness: 0.28}),
    handle: new THREE.MeshPhysicalMaterial({color: '#191C20', metalness: 0.1, roughness: 0.42, clearcoat: 0.6, clearcoatRoughness: 0.25}),
    pin: new THREE.MeshStandardMaterial({color: '#D6DCE0', metalness: 1, roughness: 0.15}),
  }), [P.LIME]);
  m.edge.emissiveIntensity = 0.9 * glow;
  return (
    <group>
      <mesh geometry={g.blade} material={m.steel} />
      <mesh geometry={g.edge} material={m.edge} position={[0, 0, 0]} scale={[1, 1, 1.6]} />
      {[1, -1].map((sd) => (
        <mesh key={sd} position={[-0.55, 0.285, sd * 0.0125]} material={m.etch}><planeGeometry args={[1.7, 0.006]} /></mesh>))}
      <mesh material={m.bolster} position={[BL0 - 0.06, 0.18, 0]}><boxGeometry args={[0.12, 0.3, 0.1]} /></mesh>
      <mesh geometry={g.handle} material={m.handle} />
      {[BL0 - 0.35, BL0 - 0.7, BL0 - 1.02].map((x) => (
        <mesh key={x} position={[x, 0.18, 0]} rotation={[Math.PI / 2, 0, 0]} material={m.pin}><cylinderGeometry args={[0.024, 0.024, 0.125, 20]} /></mesh>))}
    </group>
  );
};

// knife pose: which line, how high, how turned
const POSE = {v: {yaw: -Math.PI / 2, lean: 0.56}, h: {yaw: -Math.PI, lean: 0.30}};
const lineCentre = (l: Line) => (l.dir === 'v' ? new THREE.Vector3(-S / 2 + l.pos * U, 0, 0) : new THREE.Vector3(0, 0, -S / 2 + l.pos * U));
const OFF = 0.22;   // the line's centre sits at knife-local x = -OFF, so the straight edge spans the whole slab
const HP = 0.45;    // poised height (frame 0 and the loop's last frame)
const knifePose = (t: number) => {
  const first = LINES[0];
  const poised = {c: lineCentre(first), yaw: POSE.v.yaw, lean: POSE.v.lean, y: HP, glow: 0, vis: 1};
  const tPrep = first.t - 0.3;
  if (t < tPrep) return poised;
  if (t >= T_LAST) {
    const last = LINES[LINES.length - 1], lp = POSE[last.dir];
    const away = smooth((t - T_LAST) / 0.55);
    const back = smoother((t - TL.back[0]) / (TL.back[1] - TL.back[0]));
    if (back > 0) return {...poised, y: lerp(4.2, HP, back), vis: back > 0.001 ? 1 : 0};
    return {c: lineCentre(last), yaw: lp.yaw + 0.25 * away, lean: lp.lean, y: lerp(-D, 4.2, away), glow: Math.exp(-(t - T_LAST) / 0.12), vis: away < 0.999 ? 1 : 0};
  }
  let k = 0;
  while (k < LINES.length && LINES[k].t <= t) k++;
  const cur = LINES[k], prev = k > 0 ? LINES[k - 1] : null;
  const tp = prev ? prev.t : tPrep, dt = cur.t - tp, s = (t - tp) / dt;
  const Hk = prev ? Math.min(0.6, Math.max(0.07, dt * 1.05)) : HP;
  const a = prev ? 0.38 : 0;
  // rise from the cut (edge at the slab's underside) to Hk, then an accelerating drop to the next impact
  const y = s < a ? lerp(-D, Hk, 1 - (1 - s / a) ** 2) : lerp(-D, Hk, 1 - ((s - a) / (1 - a)) ** 2.2);
  const pA = prev ? POSE[prev.dir] : POSE[cur.dir], pB = POSE[cur.dir];
  const mv = prev ? smooth((s - 0.08) / 0.62) : 1;
  const c = (prev ? lineCentre(prev) : lineCentre(cur)).clone().lerp(lineCentre(cur), mv);
  const glow = prev ? Math.exp(-(t - prev.t) / 0.1) : 0;
  return {c, yaw: lerp(pA.yaw, pB.yaw, mv), lean: lerp(pA.lean, pB.lean, mv), y, glow, vis: 1};
};

const KnifeShadow: React.FC<{c: THREE.Vector3; yaw: number; y: number; o: number}> = ({c, yaw, y, o}) => {
  const k = clamp01(1 - y / 1.2) * o;
  if (k <= 0.01) return null;
  const sp = 1 + 1.2 * Math.max(0, y);
  return (
    <mesh position={[c.x - 0.12 * y, 0.003, c.z - 0.06 * y]} rotation={[-Math.PI / 2, 0, yaw]} renderOrder={10}>
      <planeGeometry args={[S * 1.15, 0.22 * sp]} />
      <meshBasicMaterial map={softTex()} color="#000000" transparent opacity={0.42 * k} depthWrite={false} />
    </mesh>);
};

// ------------------------------------------------------------------------------------------------ the shot
export const SliceEinsteinReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1080;
  const {bg, photo: photoTex} = useSeTex();   // p.hud === false: picture only (for the cover)

  const ts = typeof p.slabT === 'number' ? p.slabT : t;   // cover only: the slab's state from another time than the knife
  const k = cutsAt(ts);
  const revealK = smooth((ts - T_LAST) / 0.32) * (1 - smooth((ts - TL.heal1[0] + 0.05) / 0.25));
  const cover = typeof p.slabT === 'number';
  const {blocks, nv, nh} = blocksAt(ts, k, revealK, !cover);
  const sweep = t >= T_LAST && t < T_LAST + 1.2 ? lerp(-0.6, 1.6, (t - T_LAST) / 0.9) : -9;
  const kn = knifePose(t);

  // camera: periodic drift (seamless at the loop), a push-in for the reveal, a small kick on the slow early cuts
  const w = 2 * Math.PI * t / TL.dur;
  const push = smooth((t - T_LAST + 0.1) / 0.8) * (1 - smooth((t - 25.6) / 1.4));
  let kick = 0;
  for (let i = 0; i < Math.min(LINES.length, 30); i++) {
    const dt = i > 0 ? LINES[i].t - LINES[i - 1].t : 0.6;
    if (t >= LINES[i].t && t < LINES[i].t + 0.4) kick += 0.022 * clamp01((dt - 0.12) / 0.4) * Math.exp(-(t - LINES[i].t) / 0.07) * Math.sin((t - LINES[i].t) * 60);
  }
  const cam = camAt(new THREE.Vector3(0, -0.05 + kick, 0.30), lerp(11.3, 10.9, push), 90 + 3.0 * Math.sin(w), 56 + 1.2 * Math.sin(2 * w), 30);
  const ring = t >= T_LAST && t < T_LAST + 1.2 ? (t - T_LAST) / 1.2 : -1;

  // HUD
  const counterO = 1 - smooth((t - T_LAST - 0.04) / 0.16) + smooth((t - 28.6) / 0.3);
  const nameO = smooth((t - TL.name[0]) / 0.3) * (1 - smooth((t - TL.name[1] + 0.25) / 0.25));
  const aO = smooth((t - TL.lineA[0]) / 0.3) * (1 - smooth((t - TL.lineA[1] + 0.2) / 0.2));
  const bO = smooth((t - TL.lineB[0]) / 0.3) * (1 - smooth((t - TL.lineB[1] + 0.2) / 0.2));
  const eO = smooth((t - TL.end[0]) / 0.3) * (1 - smooth((t - TL.end[1] + 0.2) / 0.2));
  const blocksN = blocks.length;

  return (
    <AbsoluteFill>
      {bg && photoTex && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.NoToneMapping}}>
        <SceneBg tex={bg} />
        <RigN cam={cam} />
        <ambientLight intensity={0.25} />
        <directionalLight position={[-3, 5, 4]} intensity={1.7} color="#ffffff" />
        <directionalLight position={[3, 2, -4]} intensity={1.6} color={P.ICE} />
        <directionalLight position={[2, 3, 2]} intensity={0.5} color={P.LIME} />
        <Soft pos={new THREE.Vector3(0, -0.9, -0.4)} scale={6.5} color={P.ICE} opacity={0.08} />
        <Soft pos={new THREE.Vector3(0, -0.5, 0)} scale={4.0} color="#C9A64F" opacity={0.10 + 0.12 * revealK} />
        <SlabFlat blocks={blocks} P={P} photo={revealK} sweep={sweep} tex={photoTex} />
        {!cover && <CutGlows t={ts} k={k} color={P.LIME} />}
        {ring >= 0 && (
          <mesh position={[0, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={30}>
            <ringGeometry args={[lerp(1.0, 2.6, 1 - (1 - ring) ** 3), lerp(1.0, 2.6, 1 - (1 - ring) ** 3) + 0.025, 160]} />
            <meshBasicMaterial color={P.LIME} transparent opacity={0.8 * (1 - ring) ** 2} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </mesh>)}
        <KnifeShadow c={kn.c} yaw={kn.yaw} y={kn.y} o={kn.vis} />
        {kn.vis > 0 && (
          <group position={[kn.c.x, kn.y, kn.c.z]} rotation={new THREE.Euler(kn.lean, kn.yaw, 0, 'YXZ')}>
            <group position={[OFF, 0, 0]}><Knife P={P} glow={kn.glow} /></group>
          </group>)}
      </ThreeCanvas>}
      {p.hud !== false && <>

      {/* the question, all the way, on a header band the knife's handle slides under */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 430 * u, background: `linear-gradient(180deg, #080A0Cf2 0%, #080A0Ce6 62%, #080A0C00 100%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 150 * u, textAlign: 'center', color: P.INK, fontFamily: FONT_LBL, fontSize: 74 * u, letterSpacing: 7 * u}}>
        CAN YOU GUESS <span style={{color: P.LIME, textShadow: `0 0 28px ${P.LIME}55`}}>WHO?</span>
        <div style={{width: 64 * u, height: 4 * u, background: P.LIME, margin: `${22 * u}px auto 0`}} />
      </div>

      {/* the counter: real blocks = (vertical cuts + 1) x (horizontal cuts + 1) */}
      {counterO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1265 * u, textAlign: 'center', opacity: Math.min(1, counterO)}}>
          <div style={{fontFamily: FONT_NUM, fontSize: 170 * u, lineHeight: 1, color: P.LIME, textShadow: `0 0 34px ${P.LIME}55`}}>{blocksN.toLocaleString('en-US')}</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 30 * u, letterSpacing: 6 * u, color: P.DIM, marginTop: 14 * u}}>
            {blocksN === 1 ? 'BLOCK' : 'BLOCKS'} <span style={{color: P.INK, fontFamily: FONT_NUM, fontSize: 36 * u, letterSpacing: 2 * u, marginLeft: 18 * u}}>{nv + 1} × {nh + 1}</span>
          </div>
        </div>)}

      {/* the answer */}
      {nameO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1275 * u, textAlign: 'center', opacity: nameO, transform: `translateY(${(1 - nameO) * 16 * u}px)`}}>
          <div style={{fontFamily: FONT_NUM, fontSize: 104 * u, color: P.INK, lineHeight: 1.05, letterSpacing: 2 * u}}>Albert Einstein</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 28 * u, letterSpacing: 4 * u, color: P.DIM, marginTop: 16 * u}}>FERDINAND SCHMUTZER · 1921</div>
        </div>)}

      {/* "You knew at about 256 blocks": the number is the live block count while the slab heals to 16 x 16 */}
      {aO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1250 * u, textAlign: 'center', opacity: aO}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 50 * u, letterSpacing: 2 * u, color: P.INK}}>You knew at about</div>
          <div style={{fontFamily: FONT_NUM, fontSize: 170 * u, lineHeight: 1.0, color: P.LIME, textShadow: `0 0 34px ${P.LIME}55`, marginTop: 4 * u}}>{blocksN.toLocaleString('en-US')}</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 50 * u, letterSpacing: 2 * u, color: P.INK, marginTop: 2 * u}}>blocks</div>
        </div>)}

      {bO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1250 * u, textAlign: 'center', opacity: bO}}>
          <div style={{fontFamily: FONT_LBL, fontSize: 50 * u, letterSpacing: 2 * u, color: P.INK}}>Your brain needs only about</div>
          <div style={{fontFamily: FONT_NUM, fontSize: 140 * u, lineHeight: 1.08, color: P.LIME, textShadow: `0 0 34px ${P.LIME}55`}}>16×16</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 50 * u, letterSpacing: 2 * u, color: P.INK}}>for a famous face</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 24 * u, letterSpacing: 3 * u, color: P.DIM, marginTop: 16 * u}}>SINHA ET AL., 2006</div>
        </div>)}

      {eO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1275 * u, textAlign: 'center', opacity: eO, transform: `translateY(${(1 - eO) * 14 * u}px)`}}>
          <div style={{fontFamily: FONT_NUM, fontSize: 64 * u, color: P.INK, lineHeight: 1.12}}>Why your screen<br />never shows yellow</div>
          <div style={{fontFamily: FONT_LBL, fontSize: 44 * u, letterSpacing: 5 * u, color: P.LIME, marginTop: 22 * u}}>→ FULL VIDEO</div>
        </div>)}
      </>}
    </AbsoluteFill>
  );
};
