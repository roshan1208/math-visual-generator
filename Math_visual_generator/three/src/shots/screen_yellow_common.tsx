/** screen_yellow shared kit: the glass SLAB (blocks of averaged colour, sliced by a diagonal light beam), the
 * PHONE (a generic handset whose screen shader draws real RGB subpixels and blends them as they shrink), the HUD
 * counter, and a near-plane-safe camera rig for dives over 3+ orders of magnitude. Pure functions of the clock. */
import React, {useMemo} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Cam} from '../lib';
import MONA from './data/screen_yellow_mona.json';

export const FONT_NUM = "'Bodoni MT', 'Bodoni 72', Didot, Georgia, serif";
export const FONT_LBL = "'Franklin Gothic Medium', 'Franklin Gothic', 'Segoe UI', sans-serif";

export type Pal = {BG: string; INK: string; DIM: string; LIME: string; ICE: string; ROSE: string};
export const pal = (p: Record<string, string>): Pal => ({
  BG: p.BG ?? '#101418', INK: p.INK ?? '#E6EAED', DIM: p.DIM ?? '#7D8A94', LIME: p.LIME ?? '#C6F432',
  ICE: p.ICE ?? '#6FD3FF', ROSE: p.ROSE ?? '#FF6B5B'});

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const a = clamp01(x); return a * a * (3 - 2 * a); };
export const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const bump = (t: number, t0: number, s = 0.2) => Math.exp(-(((t - t0) / s) ** 2));
export const after = (t: number, t0: number, life: number) => (t < t0 ? 0 : Math.exp(-(t - t0) / life));
export const mixCam = (a: Cam, b: Cam, k: number): Cam => ({pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)});
export const camAt = (look: THREE.Vector3, dist: number, azDeg: number, elDeg: number, fov: number): Cam => {
  const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(look), look, fov};
};

/** Camera whose clipping planes scale with its distance, so a dive from metres to microns never clips. */
export const RigN: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  const d = Math.max(1e-6, cam.pos.distanceTo(cam.look));
  c.fov = cam.fov; c.near = d * 0.02; c.far = Math.max(200, d * 2000);
  c.position.copy(cam.pos); c.up.set(0, 1, 0); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
export const projectN = (v: THREE.Vector3, cam: Cam, width: number, height: number) => {
  const d = Math.max(1e-6, cam.pos.distanceTo(cam.look));
  const c = new THREE.PerspectiveCamera(cam.fov, width / height, d * 0.02, Math.max(200, d * 2000));
  c.position.copy(cam.pos); c.up.set(0, 1, 0); c.lookAt(cam.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  const p = v.clone().project(c);
  return {x: (p.x * 0.5 + 0.5) * width, y: (-p.y * 0.5 + 0.5) * height, vis: p.z < 1 && p.z > -1};
};

const useTexture = (file: string, mip = true) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = mip;
      t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
      setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file, mip]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};
export const useBg = () => useTexture('sy_bg.png', false);
export const useMonaTex = () => useTexture('sy_mona.jpg');
export const useSunTex = () => useTexture('sy_sunflowers.jpg');
export const useMonaFullTex = () => useTexture('sy_mona_full.jpg');
export const SceneBg: React.FC<{tex: THREE.Texture}> = ({tex}) => { const {scene} = useThree(); scene.background = tex; return null; };

let _soft: THREE.Texture | null = null;
/** A soft radial spot (centre white, edge clear). */
export const softTex = () => {
  if (_soft) return _soft;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _soft = new THREE.CanvasTexture(c); return _soft;
};
let _beam: THREE.Texture | null = null;
/** A beam profile: bright thin core across v, soft wings, faded ends along u. */
const beamTex = () => {
  if (_beam) return _beam;
  const c = document.createElement('canvas'); c.width = 256; c.height = 64;
  const g = c.getContext('2d')!; const img = g.createImageData(256, 64);
  for (let x = 0; x < 256; x++) for (let y = 0; y < 64; y++) {
    const u = x / 255, v = (y - 31.5) / 31.5;
    const ends = Math.min(1, Math.min(u, 1 - u) * 5);
    const a = (Math.exp(-(v * v) / 0.0015) + 0.35 * Math.exp(-(v * v) / 0.05)) * ends;
    const i = (y * 256 + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = Math.min(255, a * 255);
  }
  g.putImageData(img, 0, 0); _beam = new THREE.CanvasTexture(c); return _beam;
};
export const Soft: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity: number}> = ({pos, scale, color, opacity}) =>
  opacity <= 0.003 ? null : (
    <sprite position={pos} scale={[scale, scale, 1]}>
      <spriteMaterial map={softTex()} color={color} transparent opacity={opacity} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} />
    </sprite>);

// ------------------------------------------------------------------------------------------------ the slab
export const SLAB = 2.4;          // side of the picture square (world units)
export const SLAB_D = 0.2;        // thickness of a block
export const ZF = SLAB_D / 2;     // front face z
const COLS: Record<string, number[][]> = MONA as unknown as Record<string, number[][]>;
export const blockColor = (side: number, r: number, c: number) => COLS[String(side)][r * side + c];

/** The camera that reproduces the Manim layout exactly: the slab's front face is 5.0 Manim units (675 px) wide,
 * centred 0.35 units (47.25 px) above the frame centre, seen straight on. */
export const MATCH_FOV = 20;
export const matchCam = (): Cam => {
  const d = SLAB * 1080 / (675 * 2 * Math.tan(MATCH_FOV / 2 * Math.PI / 180));
  const dy = 47.25 / 1080 * 2 * d * Math.tan(MATCH_FOV / 2 * Math.PI / 180);
  return {pos: new THREE.Vector3(0, -dy, ZF + d), look: new THREE.Vector3(0, -dy, ZF), fov: MATCH_FOV};
};

/** sweeps[k] = start time of the cut from side 2^k to 2^(k+1). The beam crosses the slab diagonally. */
export type SlabPlan = {sweeps: number[]; sweepDur: number; spread?: number; pop?: number};
export const beamPos = (t: number, s0: number, dur: number) => -1.18 + 2.36 * smoother((t - s0) / dur);

type Inst = {x: number; y: number; s: number; col: [number, number, number]; cut: number; z: number};
export const slabInstances = (t: number, plan: SlabPlan): Inst[] => {
  const out: Inst[] = [];
  const spread = plan.spread ?? 0;
  const rec = (lvl: number, r: number, c: number, tSplit: number, parent: number[] | null) => {
    const side = 1 << lvl, cell = SLAB / side;
    const x = -SLAB / 2 + (c + 0.5) * cell, y = SLAB / 2 - (r + 0.5) * cell;
    const s0 = plan.sweeps[lvl];
    if (s0 !== undefined && lvl < 6) {
      const q = (x - y) / SLAB;                     // -1 (top-left) .. 1 (bottom-right)
      const b = beamPos(t, s0, plan.sweepDur);
      if (t >= s0 && b >= q) {
        const tc = s0 + plan.sweepDur * invSmoother((q + 1.18) / 2.36);   // when the beam crossed this block
        const own = blockColor(side, r, c);
        for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) rec(lvl + 1, r * 2 + i, c * 2 + j, tc, own);
        return;
      }
    }
    const own = blockColor(side, r, c);
    const tau = t - tSplit;
    const k = parent ? smooth(tau / 0.32) : 1;
    const col: [number, number, number] = parent ? [lerp(parent[0], own[0], k), lerp(parent[1], own[1], k), lerp(parent[2], own[2], k)] : [own[0], own[1], own[2]];
    const gap = Math.max(0.006, cell * 0.07) * (parent ? smooth(tau / 0.35) : 1) * (1 + spread * 1.4);
    const pop = parent ? 0.06 * cell * Math.exp(-tau / 0.25) * smooth(tau / 0.08) : 0;
    const jz = spread * 0.35 * (hash(lvl * 7919 + r * 131 + c) - 0.5);
    out.push({x, y, s: Math.max(0.001, cell - gap), col, cut: parent ? Math.exp(-tau / 0.45) : 0, z: pop + jz});
  };
  rec(0, 0, 0, -99, null);
  return out;
};
const hash = (n: number) => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };
const invSmoother = (y: number) => { let lo = 0, hi = 1; const yy = clamp01(y); for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (smoother(m) < yy) lo = m; else hi = m; } return (lo + hi) / 2; };

const BLOCK_VS = `
attribute float aCut;
varying vec3 vN; varying vec3 vW; varying vec3 vC; varying vec3 vL; varying float vCut;
void main(){
  mat4 m = modelMatrix * instanceMatrix;
  vec4 wp = m * vec4(position, 1.0);
  vW = wp.xyz; vN = normalize(mat3(m) * normal); vL = position; vCut = aCut;
  vC = instanceColor;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
const BLOCK_FS = `
uniform vec3 uLime; uniform vec3 uKey; uniform float uSub; uniform float uSubRes; uniform float uDim;
varying vec3 vN; varying vec3 vW; varying vec3 vC; varying vec3 vL; varying float vCut;
void main(){
  vec3 N = normalize(vN); vec3 V = normalize(cameraPosition - vW);
  float front = step(0.5, N.z);
  vec3 col = vC * mix(0.30, 1.0, front) * (1.0 + 0.05 * front * vL.y);
  // the screen inside every block: RGB stripes, blended away by uSub (0 = averaged, 1 = three lights)
  if (front > 0.5 && uSub > 0.001) {
    vec2 g = (vL.xy + 0.5) * uSubRes; vec2 f = fract(g);
    float sx = f.x * 3.0; float si = floor(sx); float lx = fract(sx);
    float ex = smoothstep(0.08, 0.16, lx) * (1.0 - smoothstep(0.84, 0.92, lx));
    float ey = smoothstep(0.04, 0.10, f.y) * (1.0 - smoothstep(0.90, 0.96, f.y));
    vec3 ch = si < 0.5 ? vec3(1.0, 0.0, 0.0) : (si < 1.5 ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 1.0));
    float lv = dot(vC, ch);
    float glow = exp(-8.0 * max(abs(lx - 0.5) - 0.34, 0.0)) * 0.25;
    vec3 sub = ch * lv * (ex * ey * 2.2 + glow);
    col = mix(col, sub, uSub);
  }
  float ex2 = max(abs(vL.x), abs(vL.y));
  col += vec3(0.16) * front * smoothstep(0.455, 0.5, ex2);                       // bevel glint
  float fr = pow(1.0 - abs(dot(N, V)), 3.0);
  col += vec3(0.10, 0.12, 0.13) * fr;                                            // glass rim
  vec3 R = reflect(-normalize(uKey), N);
  col += vec3(0.30) * pow(max(dot(R, V), 0.0), 48.0);                            // key-light glint
  col += uLime * vCut * (1.0 - front) * 1.4 + uLime * vCut * front * 0.10;       // freshly cut faces catch the beam
  gl_FragColor = vec4(col * uDim, 1.0);
  #include <colorspace_fragment>
}`;

const MAXI = 4096 + 64;
export const Slab: React.FC<{t: number; plan: SlabPlan; P: Pal; sub?: number; subRes?: number; dim?: number}> = ({t, plan, P, sub = 0, subRes = 6, dim = 1}) => {
  const mesh = useMemo(() => {
    const geo = new THREE.BoxGeometry(1, 1, 1);
    geo.setAttribute('aCut', new THREE.InstancedBufferAttribute(new Float32Array(MAXI), 1));
    const mat = new THREE.ShaderMaterial({vertexShader: BLOCK_VS, fragmentShader: BLOCK_FS,
      uniforms: {uLime: {value: new THREE.Color(P.LIME)}, uKey: {value: new THREE.Vector3(-0.5, 0.8, 0.6)}, uSub: {value: 0},
                 uSubRes: {value: 6}, uDim: {value: 1}}});
    mat.toneMapped = false;
    const m = new THREE.InstancedMesh(geo, mat, MAXI);
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.setColorAt(0, new THREE.Color(1, 1, 1));
    m.frustumCulled = false;
    return m;
  }, [P.LIME]);
  const ins = slabInstances(t, plan);
  const M = new THREE.Matrix4(), C = new THREE.Color();
  const cut = mesh.geometry.getAttribute('aCut') as THREE.InstancedBufferAttribute;
  ins.forEach((b, i) => {
    M.makeScale(b.s, b.s, SLAB_D); M.setPosition(b.x, b.y, b.z);
    mesh.setMatrixAt(i, M);
    mesh.setColorAt(i, C.setRGB(b.col[0] / 255, b.col[1] / 255, b.col[2] / 255, THREE.SRGBColorSpace));
    cut.setX(i, b.cut);
  });
  mesh.count = ins.length;
  mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; cut.needsUpdate = true;
  const mat = mesh.material as THREE.ShaderMaterial;
  mat.uniforms.uSub.value = sub; mat.uniforms.uSubRes.value = subRes; mat.uniforms.uDim.value = dim;
  return <primitive object={mesh} />;
};

/** The light beam: a thin bright line across the slab's face plus a light sheet standing off it. */
export const Beam: React.FC<{t: number; plan: SlabPlan; P: Pal}> = ({t, plan, P}) => {
  const k = plan.sweeps.findIndex((s) => t >= s - 0.05 && t <= s + plan.sweepDur + 0.15);
  if (k < 0) return null;
  const s0 = plan.sweeps[k];
  const b = beamPos(t, s0, plan.sweepDur);
  const o = smooth((t - s0 + 0.05) / 0.15) * (1 - smooth((t - s0 - plan.sweepDur) / 0.15));
  const off = b * SLAB / 2;   // the line x - y = b·SLAB, through (off, -off)
  return (
    <group position={[off, -off, 0]} rotation={[0, 0, Math.PI / 4]}>
      <mesh position={[0, 0, ZF + 0.004]} renderOrder={20}>
        <planeGeometry args={[SLAB * 1.75, 0.09]} />
        <meshBasicMaterial map={beamTex()} color={P.LIME} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </mesh>
      <mesh position={[0, 0, ZF + 0.55]} rotation={[Math.PI / 2, 0, 0]} renderOrder={21}>
        <planeGeometry args={[SLAB * 1.75, 1.1]} />
        <meshBasicMaterial map={beamTex()} color={P.LIME} transparent opacity={0.22 * o} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} toneMapped={false} />
      </mesh>
    </group>
  );
};

/** Soft light pool under the slab and a faint halo behind it, for depth. */
export const SlabStage: React.FC<{P: Pal; o?: number; tint?: string}> = ({P, o = 1, tint = '#C9A64F'}) => (
  <>
    <Soft pos={new THREE.Vector3(0, 0, -0.9)} scale={7.5} color={P.ICE} opacity={0.07 * o} />
    <Soft pos={new THREE.Vector3(0, 0.1, -0.5)} scale={4.2} color={tint} opacity={0.10 * o} />
    <mesh position={[0, -SLAB / 2 - 0.42, 0.1]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[4.6, 2.2]} />
      <meshBasicMaterial map={softTex()} color={tint} transparent opacity={0.16 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
  </>
);

/** A shockwave ring in the slab's plane (the identity's hit style: rings, no sparks). */
export const Ring: React.FC<{t: number; t0: number; P: Pal; at?: [number, number, number]; r0?: number; r1?: number; color?: string}> =
  ({t, t0, P, at = [0, 0, ZF + 0.01], r0 = 0.6, r1 = 2.6, color}) => {
  if (t < t0 || t > t0 + 1.4) return null;
  const k = (t - t0) / 1.4, r = lerp(r0, r1, 1 - Math.pow(1 - k, 3)), o = (1 - k) * (1 - k);
  return (
    <mesh position={at} renderOrder={30}>
      <ringGeometry args={[r, r + 0.025 * r1 / 2.6, 160]} />
      <meshBasicMaterial color={color ?? P.LIME} transparent opacity={0.9 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
    </mesh>
  );
};

/** The block counter (scale ladder): a big serif number and a rail of the levels, the current one lit. */
export const Counter: React.FC<{value: number; level: number; o: number; P: Pal; u: number; label?: string}> = ({value, level, o, P, u, label = 'BLOCKS'}) => {
  if (o <= 0.01) return null;
  const steps = [1, 4, 16, 64, 256];
  return (
    <div style={{position: 'absolute', left: 120 * u, top: 250 * u, opacity: o, color: P.INK}}>
      <div style={{fontFamily: FONT_NUM, fontSize: 150 * u, lineHeight: 1, color: P.LIME, textShadow: `0 0 34px ${P.LIME}55`}}>{Math.round(value).toLocaleString('en-US')}</div>
      <div style={{fontFamily: FONT_LBL, fontSize: 30 * u, letterSpacing: 6 * u, color: P.DIM, marginTop: 6 * u}}>{label}</div>
      <div style={{marginTop: 34 * u, display: 'flex', flexDirection: 'column', gap: 10 * u}}>
        {steps.map((s, i) => {
          const on = clamp01(level - i + 1);
          return (
            <div key={s} style={{display: 'flex', alignItems: 'center', gap: 14 * u, opacity: 0.35 + 0.65 * on}}>
              <div style={{width: (18 + 10 * i) * u, height: 4 * u, background: on > 0.5 ? P.LIME : P.DIM, borderRadius: 2 * u}} />
              <div style={{fontFamily: FONT_LBL, fontSize: 26 * u, color: on > 0.5 ? P.INK : P.DIM}}>{s}</div>
            </div>);
        })}
      </div>
    </div>
  );
};

export const Credit: React.FC<{title: string; sub: string; o: number; P: Pal; u: number; x?: number; y?: number}> = ({title, sub, o, P, u, x = 1460, y = 230}) =>
  o <= 0.01 ? null : (
    <div style={{position: 'absolute', left: x * u, top: y * u, opacity: o, transform: `translateY(${(1 - o) * 14 * u}px)`}}>
      <div style={{width: 46 * u, height: 3 * u, background: P.LIME, marginBottom: 14 * u}} />
      <div style={{fontFamily: FONT_NUM, fontSize: 54 * u, color: P.INK, lineHeight: 1.05}}>{title}</div>
      <div style={{fontFamily: FONT_LBL, fontSize: 21 * u, letterSpacing: 2.5 * u, color: P.DIM, marginTop: 10 * u, whiteSpace: 'pre'}}>{sub}</div>
    </div>);

export const Note: React.FC<{text: string; o: number; P: Pal; u: number}> = ({text, o, P, u}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', right: 56 * u, top: 44 * u, opacity: o, fontFamily: FONT_LBL, fontSize: 22 * u, letterSpacing: 3 * u, color: P.DIM}}>{text}</div>);

// ------------------------------------------------------------------------------------------------ the phone
export const PH_W = 0.76, PH_H = 1.58, PH_D = 0.075, SC_W = 0.70, SC_H = 1.52;
export const RES = [1080, 2346] as const;            // the virtual panel: about 400 ppi at this phone's real size
export const ZS = PH_D / 2 + 0.0004;                  // screen plane z
export const CROP_W = 0.4605 / (1280 / 1615), CROP_X = 0.55;
export const TARGET = {cx: 357, cy: 501, rgb: [185, 164, 6]};   // the yellow petal pixel (column, row from the top)
/** Centre of subpixel k (0 R, 1 G, 2 B) of the target pixel, in world units. */
export const subPos = (k: number) => new THREE.Vector3(-SC_W / 2 + (TARGET.cx + (k + 0.5) / 3) / RES[0] * SC_W, SC_H / 2 - (TARGET.cy + 0.5) / RES[1] * SC_H, ZS);
export const PITCH = SC_W / RES[0];

const SCREEN_VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const SCREEN_FS = `
uniform sampler2D uTex; uniform vec2 uRes; uniform float uCropW; uniform float uCropX; uniform float uBlend; uniform float uO;
uniform vec2 uTarget; uniform vec3 uTargetCol; uniform vec2 uSize; uniform float uHalo;
varying vec2 vUv;
vec2 imgUV(vec2 uv){ return vec2(uCropX + (uv.x - 0.5) * uCropW, uv.y); }
void main(){
  vec2 p = (vUv - 0.5) * uSize; vec2 q = abs(p) - (uSize * 0.5 - vec2(0.055)); float sd = length(max(q, 0.0)) - 0.055;
  if (sd > 0.0) discard;
  vec2 g = vec2(vUv.x, 1.0 - vUv.y) * uRes;          // pixel coords, row 0 at the top
  vec2 cell = floor(g); vec2 f = fract(g);
  vec2 cuv = (cell + 0.5) / uRes;
  vec3 pix = textureLod(uTex, imgUV(vec2(cuv.x, 1.0 - cuv.y)), 0.0).rgb;
  if (all(equal(cell, uTarget))) pix = uTargetCol;
  vec3 far = texture2D(uTex, imgUV(vUv)).rgb;
  float sx = f.x * 3.0; float si = floor(sx); float lx = fract(sx);
  float ex = smoothstep(0.10, 0.17, lx) * (1.0 - smoothstep(0.83, 0.90, lx));
  float ey = smoothstep(0.05, 0.10, f.y) * (1.0 - smoothstep(0.90, 0.95, f.y));
  vec3 ch = si < 0.5 ? vec3(1.0, 0.0, 0.0) : (si < 1.5 ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 1.0));
  float lv = dot(pix, ch);
  float dx = max(abs(lx - 0.5) - 0.33, 0.0) * 0.333, dy = max(abs(f.y - 0.5) - 0.42, 0.0);
  float glow = exp(-60.0 * length(vec2(dx, dy))) * uHalo;
  vec3 near = ch * lv * (ex * ey * 1.15 + glow * 0.5) + vec3(0.004);
  float spp = fwidth(g.x) * 3.0;                      // subpixels per screen pixel
  float kRes = smoothstep(0.30, 0.95, spp);
  vec3 col = mix(near, pix, max(kRes, uBlend));
  col = mix(col, far, smoothstep(0.45, 1.0, fwidth(g.x)));
  gl_FragColor = vec4(col * uO, 1.0);
  #include <colorspace_fragment>
}`;

export const Phone: React.FC<{tex: THREE.Texture; blend: number; P: Pal; rotY?: number; rotX?: number; pos?: [number, number, number]; o?: number; halo?: number}> =
  ({tex, blend, rotY = 0, rotX = 0, pos = [0, 0, 0], o = 1, halo = 1}) => {
  const body = useMemo(() => {
    const s = new THREE.Shape(); const w = PH_W / 2, h = PH_H / 2, r = 0.1;
    s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h);
    s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r); s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h);
    const g = new THREE.ExtrudeGeometry(s, {depth: PH_D - 0.02, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 6, curveSegments: 24});
    g.translate(0, 0, -(PH_D - 0.02) / 2);
    return g;
  }, []);
  const mats = useMemo(() => ({
    body: new THREE.MeshStandardMaterial({color: '#1A1F24', metalness: 0.75, roughness: 0.32}),
    screen: new THREE.ShaderMaterial({vertexShader: SCREEN_VS, fragmentShader: SCREEN_FS, toneMapped: false, extensions: {} as any,
      uniforms: {uTex: {value: tex}, uRes: {value: new THREE.Vector2(RES[0], RES[1])}, uCropW: {value: CROP_W}, uCropX: {value: CROP_X},
                 uBlend: {value: 0}, uO: {value: 1}, uTarget: {value: new THREE.Vector2(TARGET.cx, TARGET.cy)},
                 uTargetCol: {value: new THREE.Color().setRGB(TARGET.rgb[0] / 255, TARGET.rgb[1] / 255, TARGET.rgb[2] / 255, THREE.SRGBColorSpace)},
                 uSize: {value: new THREE.Vector2(SC_W, SC_H)}, uHalo: {value: 1}}}),
  }), [tex]);
  mats.screen.uniforms.uBlend.value = blend; mats.screen.uniforms.uO.value = o; mats.screen.uniforms.uHalo.value = halo;
  return (
    <group position={pos} rotation={[rotX, rotY, 0]}>
      <mesh geometry={body} material={mats.body} />
      <mesh position={[0, 0, ZS]} material={mats.screen}><planeGeometry args={[SC_W, SC_H]} /></mesh>
    </group>
  );
};

export const PhoneLights: React.FC<{P: Pal}> = ({P}) => (
  <>
    <ambientLight intensity={0.25} />
    <directionalLight position={[-2, 3, 4]} intensity={1.6} color="#ffffff" />
    <directionalLight position={[3, -1, -2]} intensity={2.2} color={P.ICE} />
    <directionalLight position={[2, 2, 1]} intensity={0.6} color={P.LIME} />
  </>
);
