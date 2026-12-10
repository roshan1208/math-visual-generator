/** gravity_tunnel: shared 3D kit for the three shots (drop, chords, finale).
 *
 * World: Earth of radius R at the origin, north pole up (+y). The through-centre tunnel runs pole to pole on the y
 * axis. The cut-away removes the wedge x>0, z>0, so the cut faces are the half-discs on the planes z=0 (x>0, facing
 * +z) and x=0 (z>0, facing +x), meeting along the tunnel. The camera's home azimuth is 45° (looking into the wedge),
 * where E = (1,0,-1)/√2 is screen-right: the orbit-clock ring lies in the plane span{Y, E}, so its marker at angle θ
 * is RR·(sinθ·E + cosθ·Y) and its projection on the tunnel, RR·cosθ, is exactly the traveller (θ = π·m/TRIP).
 */
import React, {useMemo} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {Cam, MONO, SANS, project} from '../lib';

let _gt: THREE.Texture | null = null;
const glowTex = () => {
  if (_gt) return _gt;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,0.6)');
  gr.addColorStop(0.45, 'rgba(255,255,255,0.14)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _gt = new THREE.CanvasTexture(c); return _gt;
};
/** Additive soft light that ignores depth (never clipped by the rock faces it sits on). */
export const Glow: React.FC<{pos: THREE.Vector3; scale: number; color: string; opacity?: number; depth?: boolean}> = ({pos, scale, color, opacity = 1, depth = false}) =>
  opacity <= 0.001 ? null : (
  <sprite position={pos} scale={[scale, scale, 1]} renderOrder={40}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={opacity} depthWrite={false} depthTest={depth} blending={THREE.AdditiveBlending} />
  </sprite>
);

export const R = 1.6;           // Earth radius
export const RR = 1.66;         // orbit-clock ring / tunnel mouths / satellite orbit
export const TRIP = 42.2;       // one-way trip, minutes (42:12)
export const Y = new THREE.Vector3(0, 1, 0);
export const E = new THREE.Vector3(Math.SQRT1_2, 0, -Math.SQRT1_2);
export const LON_OFF = -135;    // geo longitude = world longitude + LON_OFF (puts Europe on the intact side)
export const LIGHT = new THREE.Vector3(0.28, 0.58, 0.78).normalize();
export const ROCK1 = '#1C242C', ROCK2 = '#4A5A68', WARM = '#6E5A47', OCEAN = '#1E3340', LAND = '#56634A';

export const theta = (m: number) => (Math.PI * m) / TRIP;
export const travY = (m: number) => RR * Math.cos(theta(m));
export const ringPt = (th: number, r = RR) => E.clone().multiplyScalar(Math.sin(th) * r).add(Y.clone().multiplyScalar(Math.cos(th) * r));
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
export const fmt = (m: number) => {
  const s = Math.max(0, Math.floor(m * 60 + 1e-6));
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
};

/** World direction of a city (lat/lon in degrees), on the Earth's surface at radius r. */
export const cityPt = (lat: number, lon: number, r = R) => {
  const la = (lat * Math.PI) / 180, lo = ((lon - LON_OFF) * Math.PI) / 180;
  return new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo)).multiplyScalar(r);
};
export const CITY: Record<string, [number, number]> = {
  London: [51.51, -0.13], Paris: [48.86, 2.35], NewYork: [40.71, -74.0], Tokyo: [35.68, 139.69],
  Cairo: [30.04, 31.24], CapeTown: [-33.92, 18.42], Sydney: [-33.87, 151.21], Santiago: [-33.45, -70.67],
  Mumbai: [19.08, 72.88], Rio: [-22.91, -43.17], Reykjavik: [64.15, -21.94], Singapore: [1.35, 103.82],
  LosAngeles: [34.05, -118.24], Nairobi: [-1.29, 36.82],
};

/** Monotone cubic (Fritsch–Carlson) through keys [t, v]: smooth, never overshoots, flat on holds. */
export const monotone = (keys: [number, number][]) => {
  const n = keys.length, xs = keys.map((k) => k[0]), ys = keys.map((k) => k[1]);
  const d = xs.slice(1).map((x, i) => (ys[i + 1] - ys[i]) / (x - xs[i]));
  const m = ys.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 :
    (3 * (d[i - 1] + d[i])) / ((2 * d[i] + d[i - 1]) / d[i - 1] + (d[i] + 2 * d[i - 1]) / d[i])));
  return (t: number) => {
    if (t <= xs[0]) return ys[0];
    if (t >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (t > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], s = (t - xs[i]) / h;
    const h00 = 2 * s ** 3 - 3 * s ** 2 + 1, h10 = s ** 3 - 2 * s ** 2 + s, h01 = -2 * s ** 3 + 3 * s ** 2, h11 = s ** 3 - s ** 2;
    return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1];
  };
};

/** Camera from orbit parameters around a look point (degrees). Blend poses by blending these numbers. */
export type Pose = {look: THREE.Vector3; dist: number; az: number; el: number; fov?: number};
export const poseCam = (p: Pose): Cam => {
  const az = (p.az * Math.PI) / 180, el = (p.el * Math.PI) / 180;
  const pos = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(p.dist).add(p.look);
  return {pos, look: p.look.clone(), fov: p.fov ?? 38};
};
export const blendPose = (a: Pose, b: Pose, k: number): Pose => {
  // blend the visible height (dist·tan(fov/2)) and the lens separately, so a lens change is a clean dolly-zoom
  const fa = a.fov ?? 38, fb = b.fov ?? 38, fov = lerp(fa, fb, k), tn = (f: number) => Math.tan((f * Math.PI) / 360);
  const h = Math.exp(lerp(Math.log(a.dist * tn(fa)), Math.log(b.dist * tn(fb)), k));
  return {look: lerpV(a.look, b.look, k), dist: h / tn(fov), az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov};
};
/** Sequence of [time, pose] keys; between keys the camera glides with an eased blend; holds otherwise. */
export const poseAt = (t: number, keys: [number, number, Pose][]) => {
  // keys: [t_start, t_end, pose] = glide into `pose` during [t_start, t_end]
  let p = keys[0][2];
  for (const [a, b, q] of keys) {
    if (t <= a) break;
    const k = b <= a ? 1 : clamp01((t - a) / (b - a));
    const e = k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2;
    p = blendPose(p, q, e);
  }
  return p;
};
/** Slow handheld breathing, like the Manim camera_drift. */
export const breathe = (p: Pose, t: number, amt = 1): Pose => ({
  ...p, az: p.az + amt * (0.9 * Math.sin(0.23 * t) + 0.35 * Math.sin(0.71 * t + 1)), el: p.el + amt * 0.5 * Math.sin(0.19 * t + 2),
  dist: p.dist * (1 + amt * 0.008 * Math.sin(0.17 * t)),
});

/** Load a texture in the DOM tree (outside ThreeCanvas): mount the canvas only once it exists. */
export const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [handle] = React.useState(() => delayRender(`texture ${file}`));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.NoColorSpace;
      t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
      t.wrapS = THREE.RepeatWrapping;
      setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => {
    if (tex) continueRender(handle);
  }, [tex, handle]);
  return tex;
};

const col = (h: string) => new THREE.Color(h);
const NOISE = `
float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y), f.z); }`;
const VERT = `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`;

const surfaceMat = (land: THREE.Texture, ink: string, ice: string) => new THREE.ShaderMaterial({
  uniforms: {uLand: {value: land}, uLon: {value: (LON_OFF * Math.PI) / 180}, uCut: {value: 1}, uGlass: {value: 0}, uA: {value: 1},
    uL: {value: LIGHT}, uOcean: {value: col(OCEAN)}, uLandC: {value: col(LAND)}, uIce: {value: col(ice)}, uInk: {value: col(ink)}},
  vertexShader: VERT,
  fragmentShader: `uniform sampler2D uLand; uniform float uLon, uCut, uGlass, uA; uniform vec3 uL, uOcean, uLandC, uIce, uInk; varying vec3 vW;
  ${NOISE}
  void main(){
    vec3 n = normalize(vW);
    if (uCut > 0.5 && vW.x > 0.0 && vW.z > 0.0) discard;
    float lat = asin(clamp(n.y,-1.0,1.0)); float lon = atan(-n.z, n.x) + uLon;
    vec2 uv = vec2(fract(lon/6.2831853 + 0.5), 0.5 + lat/3.14159265);
    float land = texture2D(uLand, uv).r;
    float k = smoothstep(0.3, 0.7, land);
    vec3 V = normalize(cameraPosition - vW);
    float ndl = max(dot(n, uL), 0.0);
    float tex = 0.9 + 0.2*noise(vW*14.0);
    vec3 base = mix(uOcean, uLandC*tex, k);
    float coast = smoothstep(0.55, 1.0, 1.0 - abs(land-0.5)*2.0);
    vec3 c = base*(0.22 + 0.95*ndl) + uInk*coast*0.07*(0.3+ndl);
    vec3 H = normalize(uL + V);
    c += vec3(0.55,0.75,0.9) * pow(max(dot(n,H),0.0), 48.0) * (1.0-k) * 0.35;
    float fr = pow(1.0 - max(dot(n,V),0.0), 3.0);
    c += uIce * fr * 0.22;
    float a = mix(1.0, clamp(0.12 + 0.38*k + 0.85*fr, 0.0, 1.0), uGlass);
    gl_FragColor = vec4(c, a*uA);
    #include <colorspace_fragment>
  }`,
  transparent: true,
});

const faceMat = (normal: THREE.Vector3, ice: string) => new THREE.ShaderMaterial({
  uniforms: {uN: {value: normal}, uL: {value: LIGHT}, uC1: {value: col(ROCK1)}, uC2: {value: col(ROCK2)}, uWarm: {value: col(WARM)},
    uIce: {value: col(ice)}, uSweep: {value: -1}, uSweepA: {value: 0}, uA: {value: 1}, uR: {value: R}},
  vertexShader: VERT,
  fragmentShader: `uniform vec3 uN, uL, uC1, uC2, uWarm, uIce; uniform float uSweep, uSweepA, uA, uR; varying vec3 vW;
  ${NOISE}
  void main(){
    float r = length(vW)/uR;
    float n1 = noise(vW*5.0), n2 = noise(vW*19.0), n3 = noise(vW*60.0);
    float strata = 0.5 + 0.5*sin(r*30.0 + n1*4.0);
    vec3 c = mix(uC1, uC2, clamp(0.22 + 0.3*n1 + 0.16*n2 + 0.1*n3 + 0.2*strata*strata, 0.0, 1.0));
    c = mix(c, uWarm, pow(1.0 - r, 2.0)*0.6);
    float ndl = max(dot(uN, uL), 0.0);
    c *= 0.42 + 0.95*ndl;
    c *= 0.78 + 0.22*smoothstep(1.0, 0.82, r);
    float band = exp(-pow((vW.y/uR - uSweep)/0.05, 2.0)) * uSweepA;
    c += uIce * band * 0.55;
    gl_FragColor = vec4(c, uA);
    #include <colorspace_fragment>
  }`,
  side: THREE.DoubleSide, transparent: true,
});

/** Atmosphere rim + optional inner glow, additive. */
const rimMat = (color: string, power: number, strength: number) => new THREE.ShaderMaterial({
  uniforms: {uC: {value: col(color)}, uP: {value: power}, uS: {value: strength}, uA: {value: 1}},
  vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform float uP, uS, uA; varying vec3 vN; varying vec3 vV;
    void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uP); gl_FragColor = vec4(uC*f*uS*uA, 1.0);
    #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
});

/** The Earth: surface (cut-away or glass), the two rock faces, their rims, and the atmosphere. */
export const Earth: React.FC<{land: THREE.Texture; pal: Record<string, string>; cut: number; glass: number; sweep?: number; sweepA?: number; alpha?: number}> =
  ({land, pal, cut, glass, sweep = -1, sweepA = 0, alpha = 1}) => {
  const ice = pal.ICE ?? '#6FD3FF', ink = pal.INK ?? '#E6EAED';
  const surf = useMemo(() => surfaceMat(land, ink, ice), [land, ink, ice]);
  const fA = useMemo(() => faceMat(new THREE.Vector3(0, 0, 1), ice), [ice]);
  const fB = useMemo(() => faceMat(new THREE.Vector3(1, 0, 0), ice), [ice]);
  const atm = useMemo(() => rimMat(ice, 3.6, 0.38), [ice]);
  const faceGeo = useMemo(() => new THREE.CircleGeometry(R, 160, -Math.PI / 2, Math.PI), []);
  const rimGeo = useMemo(() => new THREE.TorusGeometry(R, 0.0045, 6, 200, Math.PI), []);
  if (surf) {
    surf.uniforms.uCut.value = cut > 0.5 ? 1 : 0; surf.uniforms.uGlass.value = glass; surf.uniforms.uA.value = alpha;
    surf.depthWrite = glass < 0.5;
  }
  for (const f of [fA, fB]) { f.uniforms.uSweep.value = sweep; f.uniforms.uSweepA.value = sweepA; f.uniforms.uA.value = alpha; }
  atm.uniforms.uA.value = alpha;
  const faces = cut > 0.5;
  return (
    <group>
      {surf && <mesh renderOrder={glass > 0.5 ? 5 : 0}><sphereGeometry args={[R, 192, 128]} /><primitive object={surf} attach="material" /></mesh>}
      {faces && <>
        <mesh geometry={faceGeo}><primitive object={fA} attach="material" /></mesh>
        <mesh geometry={faceGeo} rotation={[0, -Math.PI / 2, 0]}><primitive object={fB} attach="material" /></mesh>
        <mesh geometry={rimGeo} rotation={[0, 0, -Math.PI / 2]}><meshBasicMaterial color={ink} transparent opacity={0.55 * alpha} /></mesh>
        <mesh geometry={rimGeo} rotation={[0, -Math.PI / 2, -Math.PI / 2]}><meshBasicMaterial color={ink} transparent opacity={0.4 * alpha} /></mesh>
      </>}
      {glass > 0.5 && <mesh><sphereGeometry args={[R * 0.985, 96, 64]} /><meshBasicMaterial color={'#0B1218'} transparent opacity={0.55 * alpha} depthWrite={false} side={THREE.BackSide} /></mesh>}
      <mesh scale={1.06}><sphereGeometry args={[R, 96, 64]} /><primitive object={atm} attach="material" /></mesh>
    </group>
  );
};

/** A straight bore between a and b (drawn from a toward b up to `draw`), with a soft glow when `glow` > 0. */
export const Bore: React.FC<{a: THREE.Vector3; b: THREE.Vector3; draw?: number; glow?: number; color: string; core?: string; o?: number; r?: number; xray?: boolean}> =
  ({a, b, draw = 1, glow = 0, color, core = '#E6EAED', o = 1, r = 0.0075, xray = false}) => {
  if (draw <= 0.001 || o <= 0.001) return null;
  const end = lerpV(a, b, draw), mid = lerpV(a, end, 0.5), len = end.distanceTo(a);
  const q = new THREE.Quaternion().setFromUnitVectors(Y, end.clone().sub(a).normalize());
  return (
    <group position={mid} quaternion={q}>
      <mesh renderOrder={xray ? 20 : 1}><cylinderGeometry args={[r, r, len, 10, 1, true]} />
        <meshBasicMaterial color={core} transparent opacity={0.9 * o} depthTest={!xray} /></mesh>
      {glow > 0 && <mesh renderOrder={21}><cylinderGeometry args={[r * 3.2, r * 3.2, len, 12, 1, true]} />
        <meshBasicMaterial color={color} transparent opacity={0.28 * glow * o} depthWrite={false} depthTest={!xray} blending={THREE.AdditiveBlending} /></mesh>}
      {glow > 0 && <mesh renderOrder={21}><cylinderGeometry args={[r * 8, r * 8, len, 12, 1, true]} />
        <meshBasicMaterial color={color} transparent opacity={0.09 * glow * o} depthWrite={false} depthTest={!xray} blending={THREE.AdditiveBlending} /></mesh>}
    </group>
  );
};

/** A smooth glowing tube through points (drawn up to `draw`), optionally x-ray (on top of the surface). */
export const Curve: React.FC<{pts: THREE.Vector3[]; draw?: number; color: string; o?: number; r?: number; xray?: boolean}> =
  ({pts, draw = 1, color, o = 1, r = 0.0016, xray = false}) => {
  const n = Math.max(2, Math.round(draw * (pts.length - 1)) + 1);
  const key = pts.map((q) => q.toArray().map((x) => x.toFixed(4)).join(',')).join(';') + n;
  const geos = useMemo(() => {
    const cv = new THREE.CatmullRomCurve3(pts.slice(0, n));
    return [new THREE.TubeGeometry(cv, 64, r, 8), new THREE.TubeGeometry(cv, 64, r * 3.5, 10), new THREE.TubeGeometry(cv, 64, r * 9, 10)];
  }, [key, r]); // eslint-disable-line react-hooks/exhaustive-deps
  if (o <= 0.001 || draw <= 0.001) return null;
  return (
    <group>
      <mesh geometry={geos[0]} renderOrder={22}><meshBasicMaterial color={color} transparent opacity={o} depthTest={!xray} /></mesh>
      <mesh geometry={geos[1]} renderOrder={21}><meshBasicMaterial color={color} transparent opacity={0.3 * o} depthTest={!xray} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
      <mesh geometry={geos[2]} renderOrder={21}><meshBasicMaterial color={color} transparent opacity={0.08 * o} depthTest={!xray} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
    </group>
  );
};

/** The traveller: a lime capsule with a white-hot core glow and a trail of fading glows along `trail`. */
export const Traveller: React.FC<{pos: THREE.Vector3; dir?: THREE.Vector3; trail?: THREE.Vector3[]; color: string; o?: number; s?: number}> =
  ({pos, dir = Y, trail = [], color, o = 1, s = 1}) => {
  if (o <= 0.001) return null;
  const q = new THREE.Quaternion().setFromUnitVectors(Y, dir.clone().normalize());
  return (
    <group>
      {trail.map((p, i) => (
        <Glow key={i} pos={p} scale={0.12 * s * (1 - i / trail.length)} color={color} opacity={0.35 * o * (1 - i / trail.length) ** 1.5} />
      ))}
      <mesh position={pos} quaternion={q} scale={s} renderOrder={30}>
        <capsuleGeometry args={[0.019, 0.04, 6, 14]} />
        <meshBasicMaterial color={color} transparent opacity={o} depthTest={false} />
      </mesh>
      <Glow pos={pos} scale={0.34 * s} color={color} opacity={0.55 * o} />
      <Glow pos={pos} scale={0.09 * s} color={'#ffffff'} opacity={0.8 * o} />
    </group>
  );
};

const ringBasis = () => new THREE.Matrix4().makeBasis(Y, E, Y.clone().cross(E));

/** The orbit-clock: a thin ICE ring with 12 ticks; the elapsed trip as a lime arc; a marker at the arc tip. */
export const OrbitClock: React.FC<{pal: Record<string, string>; th: number; o?: number; arcO?: number; marker?: number; markerColor?: string; ticks?: number; arcColor?: string; ringO?: number}> =
  ({pal, th, o = 1, arcO = 1, marker = 1, markerColor, ticks = 1, arcColor, ringO = 0.45}) => {
  const ice = pal.ICE ?? '#6FD3FF', lime = arcColor ?? pal.LIME ?? '#C6F432';
  const rot = useMemo(() => new THREE.Quaternion().setFromRotationMatrix(ringBasis()), []);
  const ringGeo = useMemo(() => new THREE.TorusGeometry(RR, 0.004, 6, 320), []);
  const thc = Math.min(th, Math.PI * 2 - 1e-4);
  const arcKey = Math.round(thc * 2000) / 2000;
  const arcGeo = useMemo(() => (arcKey > 0.002 ? new THREE.TorusGeometry(RR, 0.0085, 8, Math.max(8, Math.round(arcKey * 60)), arcKey) : null), [arcKey]);
  const tickPts = useMemo(() => Array.from({length: 12}, (_, i) => (i * Math.PI) / 6), []);
  if (o <= 0.001) return null;
  return (
    <group>
      <mesh geometry={ringGeo} quaternion={rot}><meshBasicMaterial color={ice} transparent opacity={ringO * o} depthWrite={false} /></mesh>
      {ticks > 0 && tickPts.map((a, i) => {
        const p = ringPt(a, RR), d = p.clone().normalize(), len = i % 3 === 0 ? 0.075 : 0.04;
        return (
          <mesh key={i} position={p.clone().add(d.clone().multiplyScalar(len / 2))} quaternion={new THREE.Quaternion().setFromUnitVectors(Y, d)}>
            <cylinderGeometry args={[0.0035, 0.0035, len, 6]} />
            <meshBasicMaterial color={ice} transparent opacity={(i % 3 === 0 ? 0.8 : 0.45) * o * ticks} depthWrite={false} />
          </mesh>
        );
      })}
      {arcGeo && arcO > 0 && <>
        <mesh geometry={arcGeo} quaternion={rot}><meshBasicMaterial color={lime} transparent opacity={0.95 * o * arcO} depthWrite={false} /></mesh>
        <mesh geometry={arcGeo} quaternion={rot} scale={[1, 1, 3.5]}><meshBasicMaterial color={lime} transparent opacity={0.12 * o * arcO} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
      </>}
      {marker > 0 && <>
        <mesh position={ringPt(th)}><sphereGeometry args={[0.018, 16, 12]} /><meshBasicMaterial color={markerColor ?? ice} transparent opacity={o * marker} /></mesh>
        <Glow pos={ringPt(th)} scale={0.22} color={markerColor ?? ice} opacity={0.6 * o * marker} depth />
      </>}
    </group>
  );
};

/** A small satellite (body + two panels), aligned to travel along the ring. */
export const Satellite: React.FC<{pos: THREE.Vector3; tangent: THREE.Vector3; color: string; o?: number; s?: number}> = ({pos, tangent, color, o = 1, s = 1}) => {
  if (o <= 0.001) return null;
  const up = pos.clone().normalize();
  const m = new THREE.Matrix4().makeBasis(tangent.clone().normalize(), up, tangent.clone().normalize().cross(up));
  const q = new THREE.Quaternion().setFromRotationMatrix(m);
  return (
    <group>
      <group position={pos} quaternion={q} scale={s}>
        <mesh><boxGeometry args={[0.028, 0.022, 0.022]} /><meshBasicMaterial color={'#E6EAED'} transparent opacity={o} /></mesh>
        <mesh position={[0, 0, 0.05]}><boxGeometry args={[0.022, 0.003, 0.06]} /><meshBasicMaterial color={color} transparent opacity={o} /></mesh>
        <mesh position={[0, 0, -0.05]}><boxGeometry args={[0.022, 0.003, 0.06]} /><meshBasicMaterial color={color} transparent opacity={o} /></mesh>
      </group>
      <Glow pos={pos} scale={0.3 * s} color={color} opacity={0.55 * o} depth />
    </group>
  );
};

/** An arrow from `from` along `dir` (length len). */
export const Arrow: React.FC<{from: THREE.Vector3; dir: THREE.Vector3; len: number; color: string; o?: number; w?: number}> = ({from, dir, len, color, o = 1, w = 1}) => {
  if (o <= 0.001 || len <= 0.001) return null;
  const d = dir.clone().normalize(), q = new THREE.Quaternion().setFromUnitVectors(Y, d);
  const head = Math.min(0.07 * w, len * 0.45), shaft = len - head;
  return (
    <group>
      <mesh position={from.clone().add(d.clone().multiplyScalar(shaft / 2))} quaternion={q} renderOrder={25}>
        <cylinderGeometry args={[0.006 * w, 0.006 * w, shaft, 8]} /><meshBasicMaterial color={color} transparent opacity={o} depthTest={false} /></mesh>
      <mesh position={from.clone().add(d.clone().multiplyScalar(shaft + head / 2))} quaternion={q} renderOrder={25}>
        <coneGeometry args={[0.022 * w, head, 14]} /><meshBasicMaterial color={color} transparent opacity={o} depthTest={false} /></mesh>
    </group>
  );
};

// ---------------- 2D overlays (crisp HTML) ----------------
export const Backdrop: React.FC = () => <Img src={staticFile('gt_bg.png')} style={{position: 'absolute', width: '100%', height: '100%'}} />;
/** Cover everything with the Manim backdrop (fade to/from "BG" at the cuts). */
export const Cover: React.FC<{o: number}> = ({o}) =>
  o <= 0.001 ? null : <Img src={staticFile('gt_bg.png')} style={{position: 'absolute', width: '100%', height: '100%', opacity: Math.min(1, o)}} />;

export const Label: React.FC<{x: number; y: number; text: string; sub?: string; color: string; size: number; o: number;
  align?: 'left' | 'right' | 'center'; weight?: number; font?: string; spacing?: number; subColor?: string; scale?: number}> =
  ({x, y, text, sub, color, size, o, align = 'left', weight = 600, font = MONO, spacing = 2, subColor, scale = 1}) => {
  if (o <= 0.001) return null;
  const tx = align === 'left' ? '0%' : align === 'right' ? '-100%' : '-50%';
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(${tx},-50%) scale(${scale})`, transformOrigin: align === 'right' ? 'right center' : align === 'left' ? 'left center' : 'center',
                 opacity: o, textAlign: align, whiteSpace: 'nowrap', pointerEvents: 'none'}}>
      <div style={{fontFamily: font, fontSize: size, fontWeight: weight, letterSpacing: spacing, color, textShadow: '0 0 18px rgba(0,0,0,0.85)', lineHeight: 1.05}}>{text}</div>
      {sub && <div style={{fontFamily: MONO, fontSize: size * (size > 55 ? 0.42 : 0.62), fontWeight: 500, letterSpacing: 3, color: subColor ?? color, opacity: 0.75, marginTop: size * 0.12}}>{sub}</div>}
    </div>
  );
};

/** Big trip timer (mono MM:SS) with a small caption above; flash = 0..1 adds a glow. */
export const Timer: React.FC<{x: number; y: number; m: number; pal: Record<string, string>; size: number; o: number; flash?: number; caption?: string; align?: 'left' | 'right' | 'center'}> =
  ({x, y, m, pal, size, o, flash = 0, caption = 'TRIP TIME', align = 'center'}) => {
  if (o <= 0.001) return null;
  const lime = pal.LIME ?? '#C6F432';
  const tx = align === 'left' ? '0%' : align === 'right' ? '-100%' : '-50%';
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(${tx},-50%) scale(${1 + 0.06 * flash})`, opacity: o, textAlign: align, pointerEvents: 'none'}}>
      <div style={{fontFamily: MONO, fontSize: size * 0.2, fontWeight: 600, letterSpacing: 6, color: pal.DIM ?? '#7D8A94', marginBottom: size * 0.04}}>{caption}</div>
      <div style={{fontFamily: MONO, fontSize: size, fontWeight: 600, color: lime, letterSpacing: 2, lineHeight: 1,
                   textShadow: `0 0 ${18 + 50 * flash}px ${lime}${flash > 0.02 ? 'cc' : '55'}, 0 0 4px rgba(0,0,0,0.6)`}}>{fmt(m)}</div>
    </div>
  );
};

/** Expanding shockwave ring at a projected point (age 0..1). */
export const Shock: React.FC<{x: number; y: number; age: number; color: string; reach?: number}> = ({x, y, age, color, reach = 260}) => {
  if (age <= 0 || age >= 1) return null;
  const e = 1 - (1 - age) ** 3, r = 12 + reach * e;
  return (
    <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%',
                 border: `${Math.max(1, 9 * (1 - age))}px solid ${color}`, opacity: (1 - age) ** 1.3, boxShadow: `0 0 ${30 * (1 - age)}px ${color}`}} />
  );
};

/** Small honest note, top-right. */
export const Note: React.FC<{text: string; pal: Record<string, string>; o: number; width: number}> = ({text, pal, o, width}) =>
  o <= 0.001 ? null : (
    <div style={{position: 'absolute', right: width * 0.025, top: width * 0.02, fontFamily: MONO, fontSize: width / 88, letterSpacing: 3,
                 color: pal.DIM ?? '#7D8A94', opacity: 0.85 * o}}>{text}</div>
  );

/** A tag pinned to a 3D point, with a leader tick; side = which side of the point the text sits. */
export const Pin: React.FC<{at: THREE.Vector3; cam: Cam; w: number; h: number; text: string; sub?: string; color: string; o: number; side?: 'left' | 'right'; size?: number; dy?: number}> =
  ({at, cam, w, h, text, sub, color, o, side = 'right', size, dy = 0}) => {
  if (o <= 0.001) return null;
  const p = project(at, cam, w, h);
  if (!p.vis) return null;
  const fs = size ?? w / 60;
  return (
    <div style={{position: 'absolute', left: p.x, top: p.y + dy, opacity: o, pointerEvents: 'none', textAlign: side === 'left' ? 'right' : 'left',
                 transform: side === 'left' ? 'translate(calc(-100% - 22px),-50%)' : 'translate(22px,-50%)'}}>
      <div style={{position: 'absolute', [side === 'left' ? 'right' : 'left']: -22, top: '50%', width: 15, height: 2, background: color}} />
      <div style={{fontFamily: MONO, fontSize: fs, fontWeight: 600, letterSpacing: 2, color, whiteSpace: 'nowrap', textShadow: '0 0 14px rgba(0,0,0,0.95)'}}>{text}</div>
      {sub && <div style={{fontFamily: MONO, fontSize: fs * 0.72, color: '#E6EAED', opacity: 0.7, whiteSpace: 'nowrap', marginTop: 2, letterSpacing: 2}}>{sub}</div>}
    </div>
  );
};

export const Shell: React.FC<{children: React.ReactNode}> = ({children}) => <AbsoluteFill style={{background: '#101418'}}>{children}</AbsoluteFill>;
export {SANS, MONO};
