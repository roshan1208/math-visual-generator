/** Shared kit for 3D shots (distilled from Longform's HelioSim prototype).
 *
 * A shot is a React component that receives ShotProps from core/shot3d.py and draws one continuous 3D camera move.
 * Everything is a pure function of the frame (no state, no randomness without a seed), so any frame renders alone.
 * Times inside a shot are seconds from the shot's own start; cue() finds narration words in that clock.
 */
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadMono} from '@remotion/google-fonts/JetBrainsMono';

export const SANS = loadInter('normal', {weights: ['300', '500', '700'], subsets: ['latin']}).fontFamily;
export const MONO = loadMono('normal', {weights: ['400', '600'], subsets: ['latin']}).fontFamily;
export const DEG = Math.PI / 180;

export type Word = {w: string; t: number; end: number; section: string};
export type ShotProps = {
  dur: number; fps: number; width: number; height: number;
  palette: Record<string, string>;       // the video's style.palette (BG, INK, AMBER, ...)
  words: Word[];                         // narration words inside the shot, t relative to the shot start
  sections: Record<string, number>;      // section start times, relative to the shot start (may be negative)
  [k: string]: unknown;                  // the shot's own props from script.json
};

export const useT = (p: ShotProps) => useCurrentFrame() / p.fps;

/** Time of the k-th spoken `word` (case/punctuation ignored), optionally inside one section. */
export const cue = (p: ShotProps, word: string, k = 1, section?: string): number => {
  const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  const hits = p.words.filter((w) => norm(w.w) === norm(word) && (!section || w.section === section));
  if (!hits[k - 1]) throw new Error(`cue: "${word}" #${k} not spoken inside this shot`);
  return hits[k - 1].t;
};

export const ease = Easing.bezier(0.45, 0, 0.2, 1);
/** 0 -> 1 between times a and b, eased; clamped outside. */
export const ramp = (t: number, a: number, b: number) =>
  interpolate(t, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
/** Visible between a and b with fades of length f. */
export const win = (t: number, a: number, b: number, f = 0.5) =>
  interpolate(t, [a, a + f, b - f, b], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

/** Seeded random numbers: the same every frame and every render. */
export const rng = (seed: number) => () => {
  seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

export type Cam = {pos: THREE.Vector3; look: THREE.Vector3; fov: number};
/** Camera on a sphere around `look`: azimuth/elevation in radians. */
export const orbitCam = (look: THREE.Vector3, dist: number, az: number, el: number, fov = 40): Cam => ({
  pos: new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(dist).add(look),
  look, fov,
});

export const Rig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = cam.fov; c.near = 0.05; c.far = 50000;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};

/** World point -> screen pixels with the same camera, for crisp 2D labels that never tilt or blur. */
export const project = (v: THREE.Vector3, cam: Cam, width: number, height: number) => {
  const c = new THREE.PerspectiveCamera(cam.fov, width / height, 0.05, 50000);
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  const p = v.clone().project(c);
  return {x: (p.x * 0.5 + 0.5) * width, y: (-p.y * 0.5 + 0.5) * height, vis: p.z < 1};
};

let _glow: THREE.Texture | null = null;
const glowTex = () => {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.55)');
  gr.addColorStop(0.5, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _glow = new THREE.CanvasTexture(c); return _glow;
};

/** Soft additive light (GPU-cheap, unlike Cairo's stacked outlines). */
export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number}> = ({pos, scale, color, opacity = 1}) => (
  <sprite position={pos} scale={[scale, scale, 1]}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={opacity} depthWrite={false} blending={THREE.AdditiveBlending} />
  </sprite>
);

/** Rim light: bright where the surface turns away from the camera (atmospheres, glass shells, force fields). */
export const fresnelMat = (color: string, power = 2.6, strength = 1) => new THREE.ShaderMaterial({
  uniforms: {uColor: {value: new THREE.Color(color)}, uP: {value: power}, uS: {value: strength}, uA: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vV;
    void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 uColor; uniform float uP; uniform float uS; uniform float uA; varying vec3 vN; varying vec3 vV;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uP); gl_FragColor = vec4(uColor * f * uS * uA, 1.0); }`,
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
});

/** A far star field (seeded). Use only where the world is space or night; it is not a default background. */
export const useStars = (n = 4000, radius = 8000, seed = 7) => React.useMemo(() => {
  const r = rng(seed); const pos = new Float32Array(n * 3); const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, ph = r() * Math.PI * 2, s = Math.sqrt(1 - u * u), d = radius * (0.75 + r() * 0.4);
    pos.set([s * Math.cos(ph) * d, u * d, s * Math.sin(ph) * d], i * 3);
    const w = 0.35 + r() * 0.65, warm = r();
    col.set([w, w * (0.85 + warm * 0.15), w * (0.75 + (1 - warm) * 0.25)], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}, [n, radius, seed]);

export const Stars: React.FC<{geo: THREE.BufferGeometry; opacity?: number}> = ({geo, opacity = 0.9}) => (
  <points geometry={geo}>
    <pointsMaterial size={2.2} sizeAttenuation={false} vertexColors transparent opacity={opacity} depthWrite={false} />
  </points>
);

/** A polyline as a THREE.Line (use <primitive object={...} />). */
export const line = (pts: THREE.Vector3[], color: string, opacity = 1, additive = false) =>
  new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({
    color, transparent: true, opacity, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending}));

/** True if a solid sphere (center, radius) hides point v from the camera. */
export const hidden = (v: THREE.Vector3, cam: Cam, center: THREE.Vector3, radius: number) => {
  const d = v.clone().sub(cam.pos); const len = d.length(); d.normalize();
  const oc = cam.pos.clone().sub(center); const b = oc.dot(d); const c = oc.lengthSq() - radius * radius;
  const disc = b * b - c; if (disc <= 0) return false;
  const tHit = -b - Math.sqrt(disc); return tHit > 1e-3 && tHit < len - 1e-3;
};

export type Tag = {at: THREE.Vector3; text: string; sub?: string; color?: string; o: number};
export type Occluder = {center: THREE.Vector3; radius: number};
/** HUD-style labels pinned to 3D points: mono caps, a short leader tick, flipped to the left near the right edge.
 * Keep them out of the caption band (bottom ~22%) and fully inside the frame. */
export const Tags: React.FC<{tags: Tag[]; cam: Cam; width: number; height: number; ink?: string; size?: number; occluders?: Occluder[]}> =
  ({tags, cam, width, height, ink = '#efe2c8', size = 30, occluders = []}) => (
  <>
    {tags.map((l, i) => {
      const p = project(l.at, cam, width, height);
      if (!p.vis || l.o <= 0.01 || occluders.some((o) => hidden(l.at, cam, o.center, o.radius * 0.98))) return null;
      const right = p.x > width * 0.6;
      return (
        <div key={i} style={{position: 'absolute', left: p.x, top: p.y, opacity: l.o, pointerEvents: 'none', textAlign: right ? 'right' : 'left',
                             transform: right ? 'translate(calc(-100% - 18px),-50%)' : 'translate(18px,-50%)'}}>
          <div style={{position: 'absolute', [right ? 'right' : 'left']: -18, top: '50%', width: 12, height: 2, background: l.color ?? ink}} />
          <div style={{fontFamily: MONO, fontSize: size, fontWeight: 600, letterSpacing: 2, color: l.color ?? ink, whiteSpace: 'nowrap',
                       textShadow: '0 0 14px rgba(0,0,0,0.9)'}}>{l.text}</div>
          {l.sub && <div style={{fontFamily: MONO, fontSize: size * 0.78, color: ink, opacity: 0.7, whiteSpace: 'nowrap', marginTop: 2}}>{l.sub}</div>}
        </div>
      );
    })}
  </>
);
