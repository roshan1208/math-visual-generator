/** orange_stack reel hero (vertical 1080x1920): "Do 1.3 million Earths fit in the Sun?" (REELS_PLANS #30).
 * The Sun halved like a fruit (back hemisphere: SDO photosphere outside, boiling plasma inside, a white-hot cut rim).
 * Every Earth is at true scale (Earth radius = 1, Sun radius 109.2) and every position is computed
 * (reels/orange_stack/pack.py -> bake.py): the POUR plays the real drop-and-roll deposition in order (752,024);
 * STACK moves the front slab's poured Earths onto the face-centred-cubic sites (938,111); MELT fills the Sun to the
 * brim (1,302,097). Only Earths that can be seen are drawn: the front slab behind the cut and, while pouring, the
 * pile's top layers. Depth glow: anything deeper than ~1 Earth behind the cut face or under the pile's top dissolves
 * into the Sun's light, so the gaps between Earths glow (the one-picture why).
 * Times come from shots.json events (vars). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Cam, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Flash, Glow, sunMat, useSunTex} from './sunlight_age_common';
import OS from './data/orange_stack.json';

const C = {BG: '#05060B', INK: '#FFF4E6', DIM: '#A8998B', BLUE: '#7CD8FF', RED: '#FF7A66', WARM: '#FFD9A8'};
const FONT = "'Gill Sans MT', 'Gill Sans', Calibri, sans-serif";
const RS = OS.RS, RC = OS.RC;
const N_POUR = OS.pour_count, N_STACK = OS.stack_count, N_MELT = OS.melt_count, VOL = OS.volume_ratio;
const DH = 1920;
const O = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0);

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const backOut = (x: number) => { const t = clamp01(x), c = 1.7, y = t - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const table = (arr: number[], f: number) => { const x = clamp01(f) * (arr.length - 1), i = Math.floor(x), j = Math.min(arr.length - 1, i + 1);
  return lerp(arr[i], arr[j], x - i); };
const levelAt = (n: number) => table(OS.level, n / N_POUR);
/** The pile's surface height at distance rad from the axis after n Earths (baked from the pour). */
const surfAt = (n: number, rad: number) => {
  const S = OS.surf as number[][], x = clamp01(n / N_POUR) * (S.length - 1), i = Math.floor(x), j = Math.min(S.length - 1, i + 1);
  const rb = Math.min(S[0].length - 1, Math.floor(rad / OS.surf_rbin));
  return lerp(S[i][rb], S[j][rb], x - i);
};
const liquidAt = (count: number) => table(OS.liquid, count / VOL);

// ---------- camera ----------
/** Camera at az/el (deg; az from +x toward +z, the cut faces +z = az 90) with `target` drawn at design pixel (sx, sy)
 * at `ppu` design px per world unit. */
const frame = (target: THREE.Vector3, azDeg: number, elDeg: number, ppu: number, fov: number, sx: number, sy: number): Cam => {
  const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
  const d = (DH / 2) / (ppu * Math.tan(fov * Math.PI / 360));
  const back = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  const fwd = back.clone().negate();
  const right = fwd.clone().cross(UP).normalize(), up = right.clone().cross(fwd).normalize();
  const look = target.clone().add(right.multiplyScalar(-(sx - 540) / ppu)).add(up.multiplyScalar((sy - 960) / ppu));
  return {pos: look.clone().add(back.multiplyScalar(d)), look, fov};
};
/** Mix two cameras with the distance interpolated in log space (a zoom of 15x moves at an even pace). */
const mixLog = (a: Cam, b: Cam, k: number): Cam => {
  if (k <= 0) return a; if (k >= 1) return b;
  const look = a.look.clone().lerp(b.look, k);
  const da = a.pos.clone().sub(a.look), db = b.pos.clone().sub(b.look);
  const dist = Math.exp(lerp(Math.log(da.length()), Math.log(db.length()), k));
  const dir = da.normalize().lerp(db.normalize(), k).normalize();
  return {pos: look.clone().add(dir.multiplyScalar(dist)), look, fov: lerp(a.fov, b.fov, k)};
};
const push = (c: Cam, f: number): Cam => ({pos: c.look.clone().add(c.pos.clone().sub(c.look).multiplyScalar(f)), look: c.look.clone(), fov: c.fov});
const shake = (c: Cam, t: number, t0: number, amp: number): Cam => {
  const k = t - t0; if (k < 0 || k > 0.7) return c;
  const d = c.pos.distanceTo(c.look), a = amp * d * 0.004 * Math.exp(-k * 7) * Math.sin(k * 63);
  const v = new THREE.Vector3(a, a * 0.7, 0);
  return {pos: c.pos.clone().add(v), look: c.look.clone().add(v), fov: c.fov};
};
const Rig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  const d = cam.pos.length();
  c.fov = cam.fov; c.near = Math.max(0.3, d - 1.35 * RS); c.far = d + 4200;
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return null;
};
const Bg: React.FC = () => { const {scene} = useThree(); scene.background = new THREE.Color(C.BG); return null; };

const WIDE = frame(O, 62, 17, 3.55, 30, 470, 830);
const GAP_AT = new THREE.Vector3(-34, -52, 0);
const GAPS = frame(GAP_AT, 84, 7, 52, 30, 470, 860);

// ---------- Blue Marble Next Generation (NASA Earth Observatory) ----------
const useEarthTex = () => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('blue marble'));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile('thumb_earth_day.jpg'), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; setTex(t); },
      undefined, (e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

// ---------- data ----------
type Data = {pour: Float32Array; stack: Float32Array};
let _data: Data | null = null;
const useData = () => {
  const [d, setD] = React.useState<Data | null>(_data);
  const [h] = React.useState(() => (_data ? null : delayRender('orange_stack data')));
  React.useEffect(() => {
    if (_data) return;
    Promise.all(['os_pour.bin', 'os_stack.bin'].map((f) => fetch(staticFile(f)).then((r) => r.arrayBuffer())))
      .then(([a, b]) => { _data = {pour: new Float32Array(a), stack: new Float32Array(b)}; setD(_data); })
      .catch((e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (d && h !== null) continueRender(h); }, [d, h]);
  return d;
};

// ---------- materials ----------
const NOISE = `
  float h31(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float vn3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f);
    return mix(mix(mix(h31(i+vec3(0,0,0)),h31(i+vec3(1,0,0)),f.x), mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
               mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x), mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y), f.z); }
  float fbm3(vec3 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a*vn3(p); p = p*2.02 + 3.1; a *= 0.5; } return s; }
`;
/** Inside of the halved Sun: boiling plasma, brightest deep in the bowl. */
const plasmaMat = () => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uE: {value: 1}},
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform float uT; uniform float uE; varying vec3 vW; ${NOISE}
    void main(){
      vec3 d = normalize(vW);
      float c = fbm3(d*9.0 + vec3(0.0, uT*0.16, uT*0.11));
      float g = fbm3(d*34.0 - vec3(uT*0.32, 0.0, uT*0.22));
      float deep = clamp(-d.z, 0.0, 1.0);
      vec3 lo = vec3(0.30, 0.03, 0.004), hi = vec3(1.0, 0.33, 0.035);
      float cell = smoothstep(0.25, 0.85, 0.1 + 0.9*c + 0.4*g);
      vec3 col = mix(lo, hi, cell) * (0.22 + 1.2*pow(deep, 2.0));
      col += vec3(1.0, 0.62, 0.22) * 0.55 * pow(deep, 6.0);          // white-gold heart of the bowl
      gl_FragColor = vec4(col*uE, 1.0);
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide,
});

/** Molten Earth: the liquid's front face (a disc on the cut plane) and its top surface, Earth-blue light. */
const liquidMat = (top: boolean) => new THREE.ShaderMaterial({
  uniforms: {uT: {value: 0}, uL: {value: -RS}, uGlow: {value: 0}, uO: {value: 0}},
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform float uT; uniform float uL; uniform float uGlow; uniform float uO; varying vec3 vW; ${NOISE}
    void main(){
      ${top ? '' : 'if (vW.y > uL) discard;'}
      vec3 p = vW / ${RS.toFixed(3)};
      // molten glass: domain-warped swirls, slowly turning over
      vec3 q = vec3(fbm3(p*2.6 + vec3(0.0, uT*0.12, 0.0)), fbm3(p*2.6 + vec3(5.2, -uT*0.1, 1.3)), 0.0);
      float c = fbm3(p*3.4 + 2.2*q + vec3(0.0, -uT*0.08, 0.0));
      vec3 deep = vec3(0.015, 0.09, 0.30), mid = vec3(0.08, 0.40, 0.95), hot = vec3(0.6, 1.4, 2.1);
      float depthK = clamp((uL - vW.y) / 60.0, 0.0, 1.0);
      vec3 col = mix(deep, mid, smoothstep(0.3, 0.75, c)) + hot*pow(smoothstep(0.45, 0.85, c), 3.0)*0.55;
      col *= 1.15 - 0.45*depthK;
      ${top ? 'col = mix(col, mid*1.3 + hot*0.3*pow(smoothstep(0.45, 0.85, c), 3.0), 0.6);' : 'col += hot * 1.4 * exp(-pow((uL - vW.y)/0.9, 2.0));'}
      col *= 1.0 + 1.6*uGlow;
      gl_FragColor = vec4(col, uO);
      #include <colorspace_fragment>
    }`,
  transparent: true, side: THREE.DoubleSide, depthWrite: false,
});

type EarthU = {uGlow: {value: THREE.Color}; uF0: {value: number}; uF1: {value: number}; uRim: {value: THREE.Color}};
/** Earth: Blue Marble, warm key, rim of sunlight; depth glow (see header). */
const earthMat = (map: THREE.Texture) => {
  // part self-lit by its own photo: Blue Marble's navy oceans would otherwise go black next to the Sun's glare
  const m = new THREE.MeshStandardMaterial({map, roughness: 0.75, metalness: 0, emissiveMap: map, emissive: new THREE.Color(0.28, 0.3, 0.36)});
  const u: EarthU = {uGlow: {value: new THREE.Color(1.5, 0.45, 0.07)}, uF0: {value: 0.5}, uF1: {value: 3.0},
    uRim: {value: new THREE.Color(0.55, 0.2, 0.05)}};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = 'varying vec3 vWp; varying float vFront;\n#ifdef USE_INSTANCING\nattribute float aFront;\n#endif\n' +
      s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      #ifdef USE_INSTANCING
        vWp = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz; vFront = aFront;
      #else
        vWp = (modelMatrix * vec4(transformed, 1.0)).xyz; vFront = 0.0;
      #endif`);
    s.fragmentShader = 'varying vec3 vWp; varying float vFront;\nuniform vec3 uGlow; uniform float uF0; uniform float uF1; uniform vec3 uRim;\n' +
      s.fragmentShader.replace('#include <opaque_fragment>', `
        float rimF = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), 3.0);
        outgoingLight += uRim * rimF;
        float dep = vFront > 0.5 ? -vWp.z : -1.0;   // front slab only: deeper layers dissolve into the Sun's light
        outgoingLight = mix(outgoingLight, uGlow, smoothstep(uF0, uF1, dep));
        #include <opaque_fragment>`);
  };
  return {m, u};
};

// ---------- instanced Earths ----------
const CAP = 80000;
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color();
/** Random orientation per Earth (Shoemake), so the mosaic isn't one repeated face. */
const quatOf = (r: number, out: THREE.Quaternion) => {
  const u1 = hash(r * 3.1 + 1), u2 = hash(r * 7.7 + 2) * Math.PI * 2, u3 = hash(r * 1.3 + 3) * Math.PI * 2;
  const a = Math.sqrt(1 - u1), b = Math.sqrt(u1);
  return out.set(a * Math.sin(u2), a * Math.cos(u2), b * Math.sin(u3), b * Math.cos(u3));
};
type Inst = {mesh: THREE.InstancedMesh; n: number};
const add = (I: Inst, x: number, y: number, z: number, s: number, r: number, tint = 0, fr = 1) => {
  if (I.n >= CAP || s <= 0.003) return;
  (I.mesh.userData.front as Float32Array)[I.n] = fr;
  _p.set(x, y, z); _s.set(s, s, s); quatOf(r, _q); _m.compose(_p, _q, _s);
  I.mesh.setMatrixAt(I.n, _m);
  _c.setRGB(1 + 2.2 * tint, 1 + 0.6 * tint, 1 - 0.4 * tint); I.mesh.setColorAt(I.n, _c);
  I.n++;
};

// ---------- 2D ----------
const pt = (v: THREE.Vector3, cam: Cam, W: number, H: number) => project(v, cam, W, H);
const Digits: React.FC<{v: number; size: number; color: string; k: number}> = ({v, size, color, k}) => {
  const s = Math.round(v).toLocaleString('en-US');
  return (<span style={{display: 'inline-flex'}}>{s.split('').map((ch, i) => (
    <span key={i} style={{display: 'inline-block', width: (ch === ',' ? 0.28 : 0.56) * size * k, textAlign: 'center', color}}>{ch}</span>))}</span>);
};

export const OrangeStackReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height, u = k;
  const data = useData();
  const sunTex = useSunTex(), earthTex = useEarthTex();
  const dur = v.dur;

  const shell = React.useMemo(() => ({
    outer: sunTex ? sunMat(sunTex) : null, inner: plasmaMat(),
    geo: new THREE.SphereGeometry(RS, 256, 128, Math.PI, Math.PI),       // z <= 0: the back half
    rim: new THREE.TorusGeometry(RS, 0.55, 12, 720),
    face: new THREE.CircleGeometry(RS - 0.05, 256), top: new THREE.CircleGeometry(1, 256, 0, Math.PI),   // y >= 0, turned to z <= 0
    lf: liquidMat(false), lt: liquidMat(true),
  }), [sunTex]);
  const earth = React.useMemo(() => earthTex ? earthMat(earthTex) : null, [earthTex]);
  const inst = React.useMemo(() => {
    if (!earth) return null;
    const mk = (ws: number, hs: number) => {
      const mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, ws, hs), earth.m, CAP);
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.frustumCulled = false;
      mesh.setColorAt(0, new THREE.Color(1, 1, 1));
      const fr = new THREE.InstancedBufferAttribute(new Float32Array(CAP), 1); fr.setUsage(THREE.DynamicDrawUsage);
      mesh.geometry.setAttribute('aFront', fr); mesh.userData.front = fr.array;
      return mesh;
    };
    return {lo: mk(14, 10), hi: mk(40, 28), rain: mk(12, 8)};
  }, [earth]);
  const stars = React.useMemo(() => {
    let s = 5; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    const n = 2200, pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const z = r() * 2 - 1, ph = r() * Math.PI * 2, q = Math.sqrt(1 - z * z), d = 3800;
      pos.set([q * Math.cos(ph) * d, z * d, q * Math.sin(ph) * d], i * 3);
      const w = 0.2 + Math.pow(r(), 3) * 0.8; col.set([w, w * 0.97, w * 0.9], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  // poured rows that no stacked site took: they shrink away as the stacking wave passes
  const taken = React.useMemo(() => {
    if (!data) return null;
    const used = new Uint8Array(data.pour.length / 5);
    for (let j = 0; j < data.stack.length; j += 4) if (data.stack[j + 3] >= 0) used[data.stack[j + 3]] = 1;
    return used;
  }, [data]);

  // ---- timeline ----
  const pourU = clamp01((t - v.pour) / (v.full - v.pour));
  const nPour = t < v.pour ? 0 : 1 + (N_POUR - 1) * (pourU < 1 ? Math.pow(smooth(pourU), 0.9) : 1);
  const WAVE = 1.4;                                                   // bottom-to-top stacking wave
  const waveT = t - v.stack;
  const stackU = clamp01(waveT / (WAVE + 0.15));
  const meltK = smooth((t - v.melt) / (v.refill - v.melt));
  const refillU = clamp01((t - v.refill) / (v.brim - v.refill));
  const count = t < v.land ? 0 : t < v.pour ? 1 : t < v.stack ? nPour : t < v.refill ? lerp(N_POUR, N_STACK, smooth(stackU))
    : lerp(N_STACK, N_MELT, 1 - Math.pow(1 - refillU, 1.6));
  const liquidCount = t < v.melt ? 0 : t < v.refill ? N_STACK * meltK : count;
  const L = t < v.melt ? -RS : liquidAt(liquidCount);
  const lvl = t < v.stack ? (nPour > 0 ? levelAt(nPour) : -RS) : RS;
  const brimK = t >= v.brim ? Math.exp(-(t - v.brim) * 1.4) : 0;

  // ---- camera ----
  // opening: an eased orbit + push, moving hardest at frame 0 (the feed needs motion in the first 0.5 s)
  const k0 = 1 - Math.pow(1 - clamp01(t / 2.4), 3);
  let cam = push(frame(O, 62 + 18 * (1 - k0), 17 - 5 * (1 - k0), 3.55, 30, 470, 830), 1.15 - 0.15 * k0 - 0.004 * t);
  cam = mixLog(cam, GAPS, smoother((t - v.gaps) / 1.1));
  cam = mixLog(cam, push(WIDE, 0.98), smoother((t - v.stack - 0.7) / 1.1));
  cam = mixLog(cam, push(WIDE, 0.93), smooth((t - v.short) / (v.melt - v.short)));
  cam = mixLog(cam, push(WIDE, 1.0), smoother((t - v.melt) / 1.2));
  cam = mixLog(cam, push(WIDE, 0.9), smooth((t - v.brim) / (dur - v.brim)));
  cam = shake(cam, t, v.land, 0.5);
  cam = shake(cam, t, v.full, 1.2);
  cam = shake(cam, t, v.stack + 0.3, 0.8);
  cam = shake(cam, t, v.brim, 2.0);
  const camD = cam.pos.distanceTo(cam.look);
  const ppu = (DH / 2) / (camD * Math.tan(cam.fov * Math.PI / 360));
  const macro = ppu > 14;

  // ---- the first Earth (frame 0): falls from the opening's top to the bottom ----
  const F = new THREE.Vector3(...(OS.first.pos as [number, number, number]));
  const fallK = clamp01(t / v.land);
  const firstPos = new THREE.Vector3(F.x + 6 * (1 - fallK), lerp(RS * 0.62, F.y, 0.35 * fallK + 0.65 * fallK * fallK), F.z);
  const firstVis = t < v.pour + 0.05;

  // ---- fill the instances ----
  if (data && inst && taken && earth) {
    const I: Inst = {mesh: macro ? inst.hi : inst.lo, n: 0};
    (macro ? inst.lo : inst.hi).count = 0;
    const P = data.pour, S = data.stack;
    const camF = new THREE.Vector3().subVectors(cam.look, cam.pos).normalize();
    const visible = (x: number, y: number, z: number) => {
      if (!macro) return true;
      _p.set(x, y, z); const q = _p.sub(cam.pos); const along = q.dot(camF);
      if (along <= 0) return false;
      const half = along * Math.tan(cam.fov * Math.PI / 360) * 1.12;
      const side = Math.sqrt(Math.max(0, q.lengthSq() - along * along));
      return side < half + 2.5;
    };
    if (t < v.stack) {
      for (let r = 0, j = 0; j < P.length; r++, j += 5) {
        const i = P[j + 3]; if (i >= nPour) continue;
        const x = P[j], y = P[j + 1], z = P[j + 2];
        const front = z > -OS.slab - 1.5;
        if (!front && P[j + 4] < nPour) continue;            // buried: another Earth has landed on it
        if (r === OS.first.row && firstVis) continue;
        if (!visible(x, y, z)) continue;
        // the newest Earths drop the last few units into place
        const age = nPour - i, drop = age < 4000 && t < v.full ? 3.5 * Math.pow(1 - age / 4000, 3) : 0;
        add(I, x, y + drop, z, 1, r, 0, front ? 1 : 0);
      }
    } else if (t < v.refill + 0.2) {
      for (let r = 0, j = 0; j < S.length; r++, j += 4) {
        const x = S[j], y = S[j + 1], z = S[j + 2], src = S[j + 3];
        const tj = (y + RS) / (2 * RS) * WAVE * 0.85 + 0.12 * hash(r);
        const kk = clamp01((waveT - tj) / 0.28);
        const melt = clamp01((meltK - 0.25 * hash(r + 9)) / 0.75);
        const sc = (1 - smooth(melt)) * (src >= 0 ? 1 : backOut(kk));
        if (!visible(x, y, z)) continue;
        if (src >= 0) {
          const e = backOut(kk), b = src * 5;
          add(I, lerp(P[b], x, e), lerp(P[b + 1], y, e), lerp(P[b + 2], z, e), sc, src, melt);
        } else add(I, x, y, z, sc, 100000 + r, melt);
      }
      for (let r = 0, j = 0; j < P.length; r++, j += 5) {
        const zz = P[j + 2], edge = Math.hypot(P[j], P[j + 1]) > OS.rim_r - 2;
        if (taken[r] || (zz < -OS.slab - 1.5 && !(edge && zz > OS.rim_z - 1.5))) continue;
        const y = P[j + 1], tj = (y + RS) / (2 * RS) * WAVE * 0.85;
        const sc = 1 - smooth((waveT - tj) / 0.2);
        if (sc > 0.01 && visible(P[j], y, P[j + 2])) add(I, P[j], y, P[j + 2], sc, r);
      }
    }
    I.mesh.count = I.n; I.mesh.instanceMatrix.needsUpdate = true; if (I.mesh.instanceColor) I.mesh.instanceColor.needsUpdate = true;
    I.mesh.geometry.getAttribute('aFront').needsUpdate = true;
    // rain: Earths falling in through the open half while pouring
    const R: Inst = {mesh: inst.rain, n: 0};
    const rainO = t > v.pour && t < v.full + 0.25 ? 1 : 0;
    if (rainO) for (let r = 0; r < 300; r++) {
      const ph = hash(r * 1.7), x = (hash(r * 2.3) * 2 - 1) * RC * 0.9, z = -hash(r * 5.1) * RC * 0.55;
      const top = Math.sqrt(Math.max(0, RC * RC - x * x - z * z)) * 0.96;
      const per = 0.55 + 0.25 * hash(r * 9.3), f = ((t - v.pour) / per + ph) % 1;
      const yb = surfAt(nPour, Math.hypot(x, z));
      if (top < yb + 2) continue;
      const y = lerp(top, yb, f * f);
      _p.set(x, y, z); _s.set(1, 2.0, 1); _m.compose(_p, _q.identity(), _s);
      R.mesh.setMatrixAt(R.n, _m); R.mesh.setColorAt(R.n, _c.setRGB(1, 1, 1)); R.n++;
    }
    R.mesh.count = R.n; R.mesh.instanceMatrix.needsUpdate = true; if (R.mesh.instanceColor) R.mesh.instanceColor.needsUpdate = true;
    // depth glow: the deeper layers dissolve into the Sun's light (gaps glow); while pouring the pile's top counts too
    earth.u.uF0.value = 0.3; earth.u.uF1.value = macro ? 2.4 : 2.1;
    earth.u.uGlow.value.setRGB(1.5, 0.45, 0.07);
  }

  // ---- liquid ----
  const liqO = smooth((t - v.melt) / 0.3);
  for (const m of [shell.lf, shell.lt]) {
    m.uniforms.uT.value = t; m.uniforms.uL.value = L; m.uniforms.uGlow.value = 0.6 * brimK + 0.35 * smooth((t - v.brim) / 0.4); m.uniforms.uO.value = liqO;
  }
  shell.inner.uniforms.uT.value = 1.8 * t; shell.inner.uniforms.uE.value = 1 + 0.5 * brimK;
  const topR = Math.sqrt(Math.max(0, RS * RS - L * L));

  // ---- 2D anchors ----
  const sunP = pt(O, cam, W, H);
  const firstP = pt(firstPos, cam, W, H);
  const domeP = pt(new THREE.Vector3(-RS * 0.62, RS * 0.8, -RS * 0.2), cam, W, H);
  // loupe (frame 0 - landing): the first Earth up close
  const loupeO = 1 - smooth((t - v.land - 0.3) / 0.35);
  const LX = 800 * k, LY = 640 * k, LR = 118 * k;
  const sunPinO = 1 - smooth((t - v.reveal - 0.6) / 0.4);
  // counter
  const cntO = smooth((t - v.land) / 0.25);
  const frac = count / 1300000;
  const barCol = t >= v.melt ? C.BLUE : t >= v.full && t < v.stack ? C.RED : C.INK;
  const numCol = t >= v.brim ? C.BLUE : t >= v.full && t < v.gaps + 0.5 ? C.RED : C.INK;
  const slam = t >= v.brim ? 1 + 0.32 * Math.exp(-(t - v.brim) * 8) : t >= v.full ? 1 + 0.12 * Math.exp(-(t - v.full) * 9) : 1;
  const labO = cntO * (1 - smooth((t - v.coda + 0.1) / 0.3));

  if (!sunTex || !earthTex || !data || !inst || !earth || !shell.outer) return null;
  shell.outer.uniforms.uSpin.value = 0.03 * t; shell.outer.uniforms.uE.value = 1.5;
  return (
    <AbsoluteFill style={{background: C.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0}}>
        <Bg />
        <Rig cam={cam} />
        <points geometry={stars}>
          <pointsMaterial size={1.7} sizeAttenuation={false} vertexColors transparent opacity={0.7} depthWrite={false} toneMapped={false} />
        </points>
        <ambientLight intensity={0.8} color="#ffd6a8" />
        <directionalLight position={[-0.35 * 500, 0.6 * 500, 0.75 * 500]} intensity={5.5} color={C.WARM} />
        <directionalLight position={[0.6 * 500, -0.2 * 500, 0.3 * 500]} intensity={0.5} color="#ff9a5a" />
        {/* halo behind the Sun (bloom on the Sun only) */}
        <Glow pos={cam.pos.clone().normalize().multiplyScalar(-RS * 1.7)} scale={RS * 5.2} color="#ff8a32" o={0.32 + 0.25 * brimK} order={0} depth />
        <Glow pos={cam.pos.clone().normalize().multiplyScalar(-RS * 1.7)} scale={RS * 9.0} color="#ff6a22" o={0.12} order={0} depth />
        {/* the halved Sun */}
        <mesh geometry={shell.geo} material={shell.outer} />
        <mesh geometry={shell.geo} material={shell.inner} />
        <mesh geometry={shell.rim}>
          <meshBasicMaterial color={new THREE.Color(3.2, 2.2, 1.3)} toneMapped />
        </mesh>
        {/* Earths */}
        <primitive object={inst.lo} />
        <primitive object={inst.hi} />
        <primitive object={inst.rain} />
        {firstVis && <mesh position={firstPos} material={earth.m}><sphereGeometry args={[1, 48, 32]} /></mesh>}
        {firstVis && t < v.land + 0.6 && <Glow pos={firstPos} scale={5 * Math.max(1, camD / 400)} color="#bfe6ff" o={0.55 * loupeO} order={30} />}
        {/* molten Earth */}
        {liqO > 0.003 && <>
          <mesh geometry={shell.face} material={shell.lf} position={[0, 0, 0.6]} renderOrder={5} />
          <mesh geometry={shell.top} material={shell.lt} position={[0, L, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[topR, topR, 1]} renderOrder={4} />
        </>}
        {/* molten rain while refilling */}
        {t > v.refill && t < v.brim + 0.1 && Array.from({length: 26}, (_, r) => {
          const ph = hash(r * 4.1), per = 0.42 + 0.2 * hash(r * 2.9), f = ((t - v.refill) / per + ph) % 1;
          const x = (hash(r * 6.7) * 2 - 1) * RS * 0.7, top = Math.sqrt(Math.max(0, RS * RS - x * x)) * 0.97;
          const y = lerp(top, L, f * f); if (y < L) return null;
          return <Glow key={r} pos={new THREE.Vector3(x, y, 1.2)} scale={7} color="#8fdcff" o={0.9 * Math.sin(Math.PI * f)} order={20} />;
        })}
      </ThreeCanvas>

      {/* loupe: the first Earth, up close */}
      {loupeO > 0.01 && <>
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: loupeO}}>
          <line x1={firstP.x} y1={firstP.y} x2={LX - LR * 0.72} y2={LY + LR * 0.7} stroke={C.BLUE} strokeWidth={3 * k} />
          <circle cx={firstP.x} cy={firstP.y} r={9 * k} fill="none" stroke={C.BLUE} strokeWidth={3 * k} />
        </svg>
        <div style={{position: 'absolute', left: LX - LR, top: LY - LR, width: 2 * LR, height: 2 * LR, borderRadius: '50%', overflow: 'hidden', opacity: loupeO,
          border: `${4 * k}px solid ${C.BLUE}`, boxShadow: `0 0 ${30 * k}px rgba(124,216,255,0.55)`,
          background: 'radial-gradient(circle at 50% 50%, #ffd27a 0%, #ff8a2a 55%, #c2410c 100%)'}}>
          <ThreeCanvas width={2 * LR} height={2 * LR} gl={{antialias: true, toneMapping: THREE.NeutralToneMapping, alpha: true}}>
            <LoupeCam />
            <ambientLight intensity={0.35} color="#ffcf9a" />
            <directionalLight position={[-1.5, 1.2, 4]} intensity={3.2} color={C.WARM} />
            <mesh rotation={[0.25, 2.2 + t * 0.9, 0.1]}><sphereGeometry args={[1, 96, 64]} />
              <meshStandardMaterial map={earthTex} roughness={0.75} emissiveMap={earthTex} emissive={new THREE.Color(0.18, 0.2, 0.24)} /></mesh>
          </ThreeCanvas>
        </div>
        <div style={{position: 'absolute', left: LX, top: LY + LR + 34 * k, transform: 'translate(-50%,-50%)', opacity: loupeO, fontFamily: FONT, fontWeight: 700,
          fontSize: 46 * k, letterSpacing: 2 * k, color: C.BLUE, textShadow: '0 0 16px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>1 EARTH</div>
      </>}
      {sunPinO > 0.01 && (
        <div style={{position: 'absolute', left: domeP.x, top: domeP.y, transform: 'translate(-100%,-50%)', opacity: sunPinO, fontFamily: FONT, fontWeight: 700,
          fontSize: 46 * k, letterSpacing: 3 * k, color: C.WARM, textShadow: '0 0 18px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>THE SUN</div>
      )}

      {/* edge falloff in the close-ups: keeps the Shorts UI zones (top 220, bottom 420, right 140) calm */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 560 * k, opacity: 0.35 + 0.65 * clamp01((ppu - 3.9) / 4),
        background: 'linear-gradient(to bottom, rgba(5,6,11,0.92) 0%, rgba(5,6,11,0.8) 36%, rgba(5,6,11,0.4) 62%, rgba(5,6,11,0) 100%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1380 * k, bottom: 0, opacity: clamp01((ppu - 3.9) / 4),
        background: 'linear-gradient(to bottom, rgba(5,6,11,0) 0%, rgba(5,6,11,0.75) 25%, rgba(5,6,11,0.9) 60%)'}} />
      <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: 230 * k, opacity: clamp01((ppu - 3.9) / 4),
        background: 'linear-gradient(to left, rgba(5,6,11,0.85) 0%, rgba(5,6,11,0.6) 55%, rgba(5,6,11,0) 100%)'}} />
      {cntO > 0.01 && <div style={{position: 'absolute', left: 20 * k, top: 1215 * k, width: 900 * k, height: 290 * k, opacity: cntO * (0.35 + 0.6 * clamp01((ppu - 5) / 15)),
        background: 'radial-gradient(ellipse at 50% 50%, rgba(5,6,11,0.8) 0%, rgba(5,6,11,0.55) 50%, rgba(5,6,11,0) 75%)'}} />}
      {/* counter: Earths inside, against the claim */}
      {cntO > 0.01 && (
        <div style={{position: 'absolute', left: 90 * k, top: 1262 * k, width: 760 * k, opacity: cntO, fontFamily: FONT, textShadow: '0 3px 18px rgba(0,0,0,0.9)'}}>
          <div style={{textAlign: 'center', fontWeight: 700, fontSize: 104 * k, lineHeight: 1, transform: `scale(${slam})`}}>
            <Digits v={count} size={104} color={numCol} k={k} />
          </div>
          <div style={{position: 'relative', height: 16 * k, marginTop: 22 * k, borderRadius: 8 * k, background: 'rgba(255,244,230,0.14)', overflow: 'visible'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${Math.min(1, frac) * 100}%`, borderRadius: 8 * k, background: barCol,
              boxShadow: `0 0 ${14 * k}px ${barCol}`}} />
            <div style={{position: 'absolute', right: -2 * k, top: -12 * k, width: 4 * k, height: 40 * k, background: t >= v.brim ? C.BLUE : C.INK}} />
          </div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 14 * k, fontSize: 42 * k, opacity: labO / Math.max(cntO, 1e-3), letterSpacing: 1.5 * k}}>
            <span style={{color: C.DIM}}>EARTHS INSIDE</span>
            <span style={{color: t >= v.brim ? C.BLUE : C.INK, fontWeight: 700}}>CLAIM: 1.3 MILLION</span>
          </div>
        </div>
      )}
      <Flash t={t} t0={v.full} x={sunP.x} y={sunP.y - 380 * k} W={W} H={H} power={0.5} />
      <Flash t={t} t0={v.brim} x={sunP.x} y={sunP.y - 360 * k} W={W} H={H} color="#d8f4ff" power={1.4} />
    </AbsoluteFill>
  );
};

const LoupeCam: React.FC = () => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = 30; c.near = 0.1; c.far = 50; c.position.set(0, 0, 4.6); c.lookAt(0, 0, 0); c.updateProjectionMatrix();
  return null;
};
