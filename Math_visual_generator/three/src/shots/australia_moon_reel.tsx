/** australia_moon reel hero (vertical 1080x1920): "Is the Moon wider than Australia?" (REELS_PLANS #62, standalone: reels/australia_moon).
 * A sunlit true-scale globe (R 6,371 km; NASA Blue Marble NG, sharp regional crops at 500 m/px) seen from 300,000 km through a
 * long lens, so the true-scale Moon (R 1,737.4 km; LRO colour map, near side face-on) is drawn within ~1% of the ground's scale.
 * The globe turns beneath the lens from country to country; on each bet the Moon is lowered from above (its exact shadow,
 * a sphere ray test in the globe's shader, slides in and sharpens):
 *  0-2 s   Australia, the Moon hanging high; its own width measured (pale line)
 *  2-4.3   the UK (Natural Earth outline, 695 km W-E): the Moon swamps it
 *  5-7.3   India (2,963 km): the Moon is wider (both posts inside the disc)
 *  8-12    Australia (Steep Point to Cape Byron, 3,995 km): a slow lowering; it settles with room to spare on both sides
 *  12-17   the answer held (ochre gaps), 14.5 the Moon measured again at rest; 17-20 it lifts back to frame 0 (seamless picture).
 * Camera/Moon per frame: reels/australia_moon/make_spec.py; geography: bake.py. A globe, never a flat map (no Mercator). */
import React from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {HeroCtx} from '../kit/heroes';
import GEOraw from './data/australia_moon.json';
import TLraw from './data/australia_moon_tl.json';

type CKey = 'uk' | 'india' | 'australia';
type Country = {label: string; west: [number, number]; east: [number, number]; width_km: number; chord_km: number; site: [number, number];
  rings: [number, number][][]; crop: {file: string; box: [number, number, number, number]}};
const GEO = GEOraw as unknown as {R: number; moon_km: number; countries: Record<CKey, Country>};
const TL = TLraw as unknown as {ev: Record<string, number>; dur: number; fps: number; R: number; RM: number; D: number; S0: number;
  AIM_X: number; G_HIGH: number; SUN: [number, number, number]; sweep: Record<string, [number, number]>; posts: Record<string, [number, number]>; frames: number[][]};
const EV = TL.ev;
const DW = 1080, DH = 1920;
const R = TL.R, RM = TL.RM;                     // 6,371 km and 1,737.4 km: both bodies at true scale
const CREAM = '#FFF6E6', OCHRE = '#F2A65A', SILVER = '#CFE3FF';
const FONT = "'Palatino Linotype', 'Book Antiqua', serif";
const FULL_W = 2 * (DW - TL.AIM_X);             // a virtual frame centred on the lens axis (the site sits at AIM_X, aimY)

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const win = (t: number, a: number, b: number, f = 0.25) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const unit = (lat: number, lon: number) => {
  const la = lat * Math.PI / 180, lo = lon * Math.PI / 180;
  return v3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo));
};

/** camera site m, up, zoom and the Moon's height g at reel time t (make_spec.py's 60 fps table) */
const stateAt = (t: number) => {
  const F = TL.frames, f = clamp01(t / TL.dur) * (F.length - 1), i = Math.min(F.length - 2, Math.floor(f)), u = f - i;
  const a = F[i], b = F[i + 1], L = (j: number) => a[j] + (b[j] - a[j]) * u;
  return {m: v3(L(1), L(2), L(3)).normalize(), up: v3(L(4), L(5), L(6)).normalize(), zoom: L(7), g: Math.max(0, L(8)), aimY: L(9), side: L(10)};
};

const makeCamera = (s: ReturnType<typeof stateAt>) => {
  const FULL_H = 2 * s.aimY;
  const fov = 2 * Math.atan((FULL_H / 2) / (TL.S0 * s.zoom) / TL.D) * 180 / Math.PI;
  const cam = new THREE.PerspectiveCamera(fov, FULL_W / FULL_H, TL.D - 30000, TL.D + R + 2000);
  cam.setViewOffset(FULL_W, FULL_H, FULL_W - DW, 0, DW, DH);
  cam.position.copy(s.m.clone().multiplyScalar(R + TL.D));
  cam.up.copy(s.up);
  cam.lookAt(0, 0, 0);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const Rig: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => {
  const {camera} = useThree();
  const k = camera as THREE.PerspectiveCamera;
  k.fov = c.fov; k.aspect = c.aspect; k.near = c.near; k.far = c.far; k.position.copy(c.position); k.quaternion.copy(c.quaternion);
  k.updateProjectionMatrix(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrixInverse.copy(c.projectionMatrixInverse); k.updateMatrixWorld();
  return null;
};
const proj = (p: THREE.Vector3, c: THREE.PerspectiveCamera) => {
  const s = p.clone().project(c);
  return {x: (s.x + 1) / 2 * DW, y: (1 - s.y) / 2 * DH};
};

const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

const EARTH_VS = /* glsl */ `
varying vec3 vN; varying vec3 vW;
void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vN = normalize(w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`;
const EARTH_FS = /* glsl */ `
uniform sampler2D base, cUK, cIN, cAU; uniform vec4 bUK, bIN, bAU;
uniform vec3 sunDir, camPos, moonC; uniform float moonR, soft, sunI, shStr, lonCam;
varying vec3 vN; varying vec3 vW;
vec3 crop(vec3 col, sampler2D tx, vec4 b, float lon, float lat) {
  vec2 uv = vec2((lon - b.x) / (b.y - b.x), (lat - b.z) / (b.w - b.z));
  float w = smoothstep(0.0, 0.04, min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)));
  vec3 c = texture2D(tx, clamp(uv, 0.0, 1.0)).rgb;
  return mix(col, c, w);
}
void main() {
  vec3 n = normalize(vN);
  float lat = degrees(asin(clamp(n.y, -1.0, 1.0))), lon = degrees(atan(-n.z, n.x));
  // longitude measured from the camera's, so the texture's wrap lies on the far side of the globe (repeat wrapping)
  float dl = mod(lon - lonCam + 180.0, 360.0) - 180.0;
  vec3 col = texture2D(base, vec2((lonCam + dl + 180.0) / 360.0, (lat + 90.0) / 180.0)).rgb;
  lon = lonCam + dl;
  col = crop(col, cUK, bUK, lon, lat); col = crop(col, cIN, bIN, lon, lat); col = crop(col, cAU, bAU, lon, lat);
  float ndl = max(dot(n, sunDir), 0.0);
  vec3 V = normalize(camPos - vW);
  // the Moon's shadow: does the ray toward the sun hit the Moon's sphere? (exact; a soft edge for the sun's disc)
  vec3 v = moonC - vW; float s = dot(v, sunDir); float d = length(v - s * sunDir);
  float sh = s > 0.0 ? smoothstep(moonR - soft, moonR + soft, d) : 1.0;
  float ocean = smoothstep(0.015, 0.07, col.b - col.r) * (1.0 - smoothstep(0.2, 0.4, col.g));
  float spec = pow(max(dot(n, normalize(sunDir + V)), 0.0), 160.0) * ocean * 0.16;
  vec3 lit = col * (sunI * ndl * mix(1.0 - shStr, 1.0, sh) + 0.025) + spec * sunI * sh * vec3(1.0, 0.96, 0.88);
  float mu = max(dot(n, V), 0.0);
  float fres = pow(1.0 - mu, 2.5);
  lit = mix(lit, vec3(0.32, 0.56, 1.0) * sunI * 0.42 * (0.3 + 0.7 * ndl), fres * 0.75);
  lit = mix(lit, vec3(0.30, 0.50, 0.85) * 0.30 * sunI, 0.06);
  gl_FragColor = vec4(lit, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const ringsPath = (rings: [number, number][][], cam: THREE.PerspectiveCamera, k: number) => rings.map((r) => {
  let d = '';
  r.forEach(([la, lo], i) => { const q = proj(unit(la, lo).multiplyScalar(R), cam); d += `${i ? 'L' : 'M'}${(q.x * k).toFixed(1)} ${(q.y * k).toFixed(1)}`; });
  return d + 'Z';
}).join(' ');

/** which country is in view, and how strongly its outline shows */
const countryAt = (t: number): [CKey, number] => {
  if (t < 1.5) return ['australia', 0.55 * (1 - smooth((t - 1.25) / 0.2))];
  if (t < 4.6) return ['uk', win(t, 1.85, 4.35, 0.2)];
  if (t < 7.6) return ['india', win(t, 4.85, 7.35, 0.2)];
  return ['australia', t < EV.retract ? smooth((t - 7.85) / 0.2) : 1 - 0.45 * smooth((t - EV.retract) / 0.8)];
};

export const AustraliaMoonReel: React.FC<HeroCtx> = ({p: props, t, k}) => {
  const W = props.width, H = props.height;
  const base = useTex('australia_moon/am_base.jpg');
  const cUK = useTex(GEO.countries.uk.crop.file), cIN = useTex(GEO.countries.india.crop.file), cAU = useTex(GEO.countries.australia.crop.file);
  const moonTex = useTex('pf_moon.jpg');
  const ready = !!(base && cUK && cIN && cAU && moonTex);

  const s = stateAt(t);
  const cam = makeCamera(s);
  const right = s.up.clone().cross(s.m).normalize();                       // screen right (east, rolled level with the W-E line)
  const sunDir = right.clone().multiplyScalar(TL.SUN[0]).addScaledVector(s.up, TL.SUN[1]).addScaledVector(s.m, TL.SUN[2]).normalize();
  // resting on the site, or hung back g km up the sunbeam: its shadow stays on the site and sharpens as it comes down
  const moonC = s.m.clone().multiplyScalar(R + RM).addScaledVector(sunDir, s.g).addScaledVector(right, s.side);   // side: India's sideways entry
  const dist = cam.position.distanceTo(moonC);
  const focal = s.aimY / Math.tan(cam.fov * Math.PI / 360);
  const mc = proj(moonC, cam), mr = Math.tan(Math.asin(RM / dist)) * focal;  // the Moon's silhouette on screen (design px)

  const earthMat = React.useMemo(() => new THREE.ShaderMaterial({
    vertexShader: EARTH_VS, fragmentShader: EARTH_FS,
    uniforms: {base: {value: null}, cUK: {value: null}, cIN: {value: null}, cAU: {value: null},
      bUK: {value: new THREE.Vector4()}, bIN: {value: new THREE.Vector4()}, bAU: {value: new THREE.Vector4()},
      sunDir: {value: new THREE.Vector3()}, camPos: {value: new THREE.Vector3()}, moonC: {value: new THREE.Vector3()},
      moonR: {value: RM}, soft: {value: 30}, sunI: {value: 2.3}, shStr: {value: 0.93}, lonCam: {value: 0}},
  }), []);
  const U = earthMat.uniforms;
  if (base && base.wrapS !== THREE.RepeatWrapping) { base.wrapS = THREE.RepeatWrapping; base.needsUpdate = true; }
  U.base.value = base;
  U.lonCam.value = Math.atan2(-s.m.z, s.m.x) * 180 / Math.PI; U.cUK.value = cUK; U.cIN.value = cIN; U.cAU.value = cAU;
  const box = (c: CKey) => { const b = GEO.countries[c].crop.box; return new THREE.Vector4(b[0], b[1], b[2], b[3]); };
  U.bUK.value = box('uk'); U.bIN.value = box('india'); U.bAU.value = box('australia');
  U.sunDir.value.copy(sunDir); U.camPos.value.copy(cam.position); U.moonC.value.copy(moonC);
  U.soft.value = 30 + 0.07 * s.g;
  U.shStr.value = 0.93 - 0.55 * smooth(s.g / TL.G_HIGH);

  const moonMat = React.useMemo(() => new THREE.MeshStandardMaterial({roughness: 1, metalness: 0}), []);
  if (moonTex && moonMat.map !== moonTex) { moonMat.map = moonTex; moonMat.needsUpdate = true; }
  // the near side faces the lens, lunar north up: sphere u = 0.5 (longitude 0) lies on local +x
  const toCam = cam.position.clone().sub(moonC).normalize(), mUp = s.up.clone().addScaledVector(toCam, -s.up.dot(toCam)).normalize();
  const moonQ = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(toCam, mUp, toCam.clone().cross(mUp)));
  // libration: the real Moon rocks about +-7.9 deg in longitude and +-6.7 deg in latitude; a gentle rock keeps the still frame alive
  moonQ.multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), 0.11 * Math.sin(2 * Math.PI * t / 5)))
    .multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 0, 1), 0.08 * Math.cos(2 * Math.PI * t / 4)));

  // ---- overlays (design px): outline, measuring lines, posts, gaps, labels ----
  const [ck, cO] = countryAt(t);
  const C = GEO.countries[ck];
  const pW = proj(unit(...C.west).multiplyScalar(R), cam), pE = proj(unit(...C.east).multiplyScalar(R), cam);
  const near = 1 - smooth((s.g - 500) / 2500);                             // the Moon close to the ground: show what lies under it
  const sweepU = (n: string) => { const [a, b] = TL.sweep[n]; return Math.pow(clamp01((t - a) / (b - a)), 0.85); };
  const postsO = (n: string) => { const [a, b] = TL.posts[n]; return win(t, a, b, 0.18); };
  const cn = ck;
  const pO = postsO(cn) * (ck === 'australia' && t < 2 ? 0 : 1);
  const pu = sweepU(cn);
  const ly = (pW.y + pE.y) / 2;
  const POST = 100 * s.zoom / 0.8;
  const mO = Math.max(postsO('moon1'), postsO('moon2'));
  const mu = t < 5 ? sweepU('moon1') : sweepU('moon2');
  const pay = t - EV.payoff, gapO = t >= EV.payoff ? smooth(pay / 0.35) * (1 - smooth((t - EV.retract) / 0.4)) : 0;
  const pulse = pay > 0 && pay < 1.4 ? pay / 1.4 : -1;
  const mask = `amask${Math.round(t * 60)}`;

  const ov = (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
      <defs>
        <filter id="amglow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={5 * k} /></filter>
        <mask id={mask}><rect width={W} height={H} fill="white" /><circle cx={mc.x * k} cy={mc.y * k} r={(mr + 1) * k} fill="black" /></mask>
        <clipPath id={`${mask}c`}><circle cx={mc.x * k} cy={mc.y * k} r={mr * k} /></clipPath>
      </defs>
      {cO > 0.01 && <g opacity={cO}>
        <g mask={`url(#${mask})`}>
          <path d={ringsPath(C.rings, cam, k)} fill={OCHRE} fillOpacity={0.14} stroke="none" fillRule="evenodd" />
          <path d={ringsPath(C.rings, cam, k)} fill="none" stroke={OCHRE} strokeOpacity={0.55} strokeWidth={7 * k} filter="url(#amglow)" />
          <path d={ringsPath(C.rings, cam, k)} fill="none" stroke={CREAM} strokeWidth={3.2 * k} strokeLinejoin="round" />
        </g>
        {near > 0.01 && <g clipPath={`url(#${mask}c)`} opacity={0.9 * near}>
          <path d={ringsPath(C.rings, cam, k)} fill={OCHRE} fillOpacity={0.18} stroke={CREAM} strokeWidth={3 * k} strokeDasharray={`${9 * k} ${6 * k}`} strokeLinejoin="round" />
        </g>}
      </g>}
      {/* the Moon's own width (pale), at its own depth: limb to limb */}
      {mO > 0.01 && <g opacity={mO}>
        <line x1={(mc.x - mr) * k} y1={mc.y * k} x2={(mc.x - mr + 2 * mr * mu) * k} y2={mc.y * k} stroke={SILVER} strokeWidth={6 * k} strokeLinecap="round" />
        {[-1, 1].map((sg) => (sg < 0 || mu > 0.98) && <line key={sg} x1={(mc.x + sg * mr) * k} y1={(mc.y - POST * 0.55) * k} x2={(mc.x + sg * mr) * k}
          y2={(mc.y + POST * 0.55) * k} stroke={SILVER} strokeWidth={5 * k} strokeLinecap="round" />)}
      </g>}
      {/* the country's width: an ochre line sweeping west to east between two cream posts */}
      {pO > 0.01 && <g opacity={pO}>
        <g filter="url(#amglow)" opacity={0.65}><line x1={pW.x * k} y1={pW.y * k} x2={(pW.x + (pE.x - pW.x) * pu) * k} y2={(pW.y + (pE.y - pW.y) * pu) * k} stroke={OCHRE} strokeWidth={12 * k} /></g>
        <line x1={pW.x * k} y1={pW.y * k} x2={(pW.x + (pE.x - pW.x) * pu) * k} y2={(pW.y + (pE.y - pW.y) * pu) * k} stroke={OCHRE} strokeWidth={6.5 * k} strokeLinecap="round" />
        {[pW, pE].map((q, i) => (i === 0 || pu > 0.98) && <g key={i}>
          <line x1={q.x * k} y1={(q.y - POST) * k} x2={q.x * k} y2={(q.y + POST) * k} stroke="rgba(0,0,0,0.55)" strokeWidth={10 * k} strokeLinecap="round" />
          <line x1={q.x * k} y1={(q.y - POST) * k} x2={q.x * k} y2={(q.y + POST) * k} stroke={CREAM} strokeWidth={5.5 * k} strokeLinecap="round" />
          <circle cx={q.x * k} cy={q.y * k} r={9 * k} fill={CREAM} />
        </g>)}
      </g>}
      {/* the payoff: the room to spare, west and east of the Moon, lights up */}
      {gapO > 0.01 && ck === 'australia' && <g opacity={gapO}>
        {[[pW.x, mc.x - mr], [mc.x + mr, pE.x]].map(([a, b], i) => <g key={i}>
          <rect x={a * k} y={(mc.y - 0.8 * mr) * k} width={Math.max(0, b - a) * k} height={1.6 * mr * k} fill={OCHRE} opacity={0.5 + 0.35 * Math.exp(-Math.max(0, pay) * 2)} filter="url(#amglow)" />
          <rect x={a * k} y={(mc.y - 0.8 * mr) * k} width={Math.max(0, b - a) * k} height={1.6 * mr * k} fill="#FFC98A" opacity={0.42} />
          <line x1={a * k} y1={(mc.y - 0.8 * mr) * k} x2={a * k} y2={(mc.y + 0.8 * mr) * k} stroke="#FFF1DC" strokeWidth={4 * k} />
          <line x1={b * k} y1={(mc.y - 0.8 * mr) * k} x2={b * k} y2={(mc.y + 0.8 * mr) * k} stroke="#FFF1DC" strokeWidth={4 * k} />
          <line x1={a * k} y1={ly * k} x2={b * k} y2={ly * k} stroke={OCHRE} strokeWidth={30 * k} filter="url(#amglow)" opacity={0.9} />
          <line x1={a * k} y1={ly * k} x2={b * k} y2={ly * k} stroke="#FFD9A8" strokeWidth={14 * k} strokeLinecap="butt" />
        </g>)}
      </g>}
      {pulse >= 0 && <circle cx={mc.x * k} cy={mc.y * k} r={(mr + 30 + 360 * (1 - Math.pow(1 - pulse, 3))) * k} fill="none" stroke={OCHRE}
        strokeWidth={(12 * (1 - pulse) + 2) * k} opacity={0.85 * (1 - pulse)} />}
    </svg>
  );

  const labels: React.ReactNode[] = [];
  const label = (key: string, txt: React.ReactNode, o: number, top = 1372, size = 64) => o > 0.01 && labels.push(
    <div key={key} style={{position: 'absolute', left: 50 * k, top: top * k, width: 870 * k, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 12 * k}px)`,
      fontFamily: FONT, fontWeight: 700, fontSize: size * k, lineHeight: 1.1, color: CREAM, letterSpacing: 1 * k, whiteSpace: 'nowrap',
      textShadow: `0 ${3 * k}px ${12 * k}px rgba(0,0,0,0.95), 0 0 ${30 * k}px rgba(0,10,25,0.8)`}}>{txt}</div>);
  label('uk', 'THE UK', win(t, EV.uk - 0.3, EV.uk_drop + 0.3, 0.2));
  label('ukv', <><span style={{color: SILVER}}>MOON</span> IS WIDER</>, win(t, EV.uk_land + 0.05, 4.1, 0.2), mc.y - mr - 92);   // just above the resting Moon
  label('in', 'INDIA', win(t, EV.india - 0.3, EV.india_drop + 0.3, 0.2));
  label('inv', <><span style={{color: SILVER}}>MOON</span> IS WIDER</>, win(t, EV.india_land + 0.05, 7.1, 0.2), mc.y - mr - 92);
  label('au', <span style={{color: OCHRE}}>AUSTRALIA</span>, win(t, EV.aus - 0.3, 10.6, 0.2));
  labels.push(<div key="note" style={{position: 'absolute', left: 52 * k, top: 1452 * k, fontFamily: FONT, fontWeight: 700, fontSize: 32 * k, color: '#E4ECF4',
    opacity: 0.8, letterSpacing: 2 * k, whiteSpace: 'nowrap', textShadow: '0 2px 8px rgba(0,0,0,0.95)', background: 'rgba(4,14,28,0.45)',
    padding: `${3 * k}px ${12 * k}px`, borderRadius: 9 * k}}>TRUE SCALE · NASA MAPS</div>);

  const flash = pay > -0.03 ? Math.exp(-Math.max(0, pay) * 2.4) * smooth((pay + 0.03) / 0.03) : 0;
  return (
    <AbsoluteFill style={{background: '#0A1A2C'}}>
      {ready && <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
        <Rig c={cam} />
        <color attach="background" args={['#0A1A2C']} />
        <directionalLight position={sunDir.clone().multiplyScalar(1e6)} intensity={3.4} color="#FFF8EE" />
        <ambientLight intensity={0.04} />
        <mesh material={earthMat} rotation={[0, Math.atan2(-s.m.z, s.m.x), 0]}><sphereGeometry args={[R, 720, 360]} /></mesh>
        <mesh position={moonC} quaternion={moonQ} material={moonMat}><sphereGeometry args={[RM, 256, 128]} /></mesh>
      </ThreeCanvas>}
      {ov}
      <div style={{position: 'absolute', inset: 0}}>{labels}</div>
      {flash > 0.01 && <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${mc.x / DW * 100}% ${mc.y / DH * 100}%, rgba(255,196,130,0.5), transparent 36%)`,
        opacity: flash * 0.55, mixBlendMode: 'screen'}} />}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(0,6,16,0.42) 100%)'}} />
    </AbsoluteFill>
  );
};
