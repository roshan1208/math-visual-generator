/** gravity_tunnel: a 20 s vertical reel (v2, satisfaction first), "Which ball wins?". The Earth is cut in half along
 * the great circle through London and Paris; three straight tunnels lie in the cut face: (1) London -> Paris, 344 km,
 * at the upper-left rim, magnified 8x by a loupe; (2) through the centre, 12,742 km; (3) an 8,000 km off-centre chord.
 * Three coloured balls are dropped together (uniform-density Earth, no air, no friction): each moves in simple harmonic
 * motion with the same period, so all three arrive together at 42:12.
 * Four escalating states: wide (the bet) -> pushed in, ball 2 flies past the core (top speed) -> high and wide with speed
 * streaks ("Longer tunnel = faster ball.") -> three photo-finish strips, one per exit, each scaled to its own tunnel so
 * the balls move in lockstep; at 16 s all three touch the finish line in the same frame. Held to 20 s, then a hard cut
 * back to frame 0's bet.
 * Timing and geometry: data/gravity_tunnel_reel_tl.json (videos/gravity_tunnel/reel/timeline.py): `m` is the true race
 * time (minutes) at every frame; positions, streaks and the clock all come from it. */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {SANS, ShotProps, Stars, useStars, useT} from '../lib';
import {Glow} from './gravity_tunnel_common';
import TLJ from './data/gravity_tunnel_reel_tl.json';

// ------------------------------------------------------------------------------------------------ data
const TL = TLJ as typeof TLJ;
const DUR = TL.dur, FPS = 60, TRIP = TL.trip_m;
type Lane = {n: number; name: string; a: number[]; b: number[]; km: number; vmax_kmh: number};
const LANES = TL.lanes as Lane[];
const BG = '#05080D', INK = '#F2F6FA', DIM = '#A9B4BF', ICE = '#9ADCFF', LIME = '#C6F432';
const COL = ['#FF6A55', '#3FD3FF', '#FFC53D'];                     // ball / lane colours: coral, cyan, gold
const KEY = new THREE.Vector3(-0.55, 0.5, 0.67).normalize();      // key light: upper-left, in front of the face
const ZOOM = 8;                                                   // the loupe's magnification
const STREAK_M = 6;                                               // a streak spans the last 6 race minutes: length = true speed

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const smoother = (x: number) => { const a = clamp01(x); return a * a * a * (a * (a * 6 - 15) + 10); };
const S = (t: number, a: number, b: number) => smoother((t - a) / (b - a));
const fade = (t: number, a: number, b: number, f = 0.35) => clamp01((t - a) / f) * clamp01((b - t) / f);
const bump = (t: number, a: number, b: number) => (t <= a || t >= b ? 0 : Math.sin((Math.PI * (t - a)) / (b - a)) ** 2);
const decay = (t: number, a: number, rate: number) => (t >= a ? Math.exp(-(t - a) * rate) : 0);

/** Race minutes at video time t (the race, then the frozen photo finish). */
const raceM = (t: number) => {
  const n = TL.m.length, x = Math.min(Math.max(t, 0), DUR) * FPS, i = Math.min(Math.floor(x), n - 1), k = x - i;
  return lerp(TL.m[i], TL.m[Math.min(i + 1, n - 1)], k);
};
const lanePos = (ln: Lane, m: number) => {
  const c = Math.cos((Math.PI * m) / TRIP);
  const mx = (ln.a[0] + ln.b[0]) / 2, my = (ln.a[1] + ln.b[1]) / 2;
  return new THREE.Vector3(mx + (ln.a[0] - mx) * c, my + (ln.a[1] - my) * c, 0);
};
const clock = (m: number) => {
  const s = Math.round(Math.max(0, m) * 60);
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
};
const V = (p: number[], z = 0) => new THREE.Vector3(p[0], p[1], z);
const half = (ln: Lane) => Math.hypot(ln.b[0] - ln.a[0], ln.b[1] - ln.a[1]) / 2;

// ------------------------------------------------------------------------------------------------ camera
type Cam = {pos: THREE.Vector3; look: THREE.Vector3; fov: number; shiftX: number; shiftY: number};
/** Three camera states: wide (the bet), pushed in and swung toward the face (top speed past the core), high and wide (the
 * speed streaks). A slow drift under the photo-finish strips. */
const camAt = (t: number): Cam => {
  const s1 = S(t, 3.5, 7.6), s2 = S(t, 9.6, 12.8), s3 = S(t, 13.5, DUR);
  const az = -45 + 23 * s1 - 20 * s2 + 5 * s3 + 1.2 * Math.sin(t * 0.31);
  const el = 12 - 6 * s1 + 20 * s2 + 0.6 * Math.sin(t * 0.43 + 1);
  const ld = Math.log(9.4) + (Math.log(7.0) - Math.log(9.4)) * s1 + (Math.log(9.0) - Math.log(7.0)) * s2 - 0.05 * s3;
  const ly = -0.12 * s1 + 0.12 * s2, lx = 0.06 * s1 - 0.06 * s2;   // keeps the pushed-in rim out of the right-hand button zone
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180, d = Math.exp(ld);
  return {pos: new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d),
    look: new THREE.Vector3(lx, ly, 0), fov: 30, shiftX: 70 / 1080, shiftY: 28 / 1920};
};
const threeCam = (c: Cam, w: number, h: number, fov = c.fov, look = c.look, shift = c.shiftX, shiftY = c.shiftY) => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.01, 2000);
  cam.position.copy(c.pos); cam.lookAt(look);
  if (shift || shiftY) cam.setViewOffset(w, h, shift * w, shiftY * h, w, h);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const RigV: React.FC<{c: Cam; fov?: number; look?: THREE.Vector3; shift?: number}> = ({c, fov, look, shift}) => {
  const {camera, size} = useThree();
  const p = camera as THREE.PerspectiveCamera, ref = threeCam(c, size.width, size.height, fov, look, shift, shift === 0 ? 0 : c.shiftY);
  p.fov = ref.fov; p.near = 0.01; p.far = 2000; p.up.set(0, 1, 0); p.position.copy(ref.position); p.quaternion.copy(ref.quaternion);
  if (ref.view) p.setViewOffset(size.width, size.height, ref.view.offsetX, ref.view.offsetY, size.width, size.height); else p.clearViewOffset();
  p.updateProjectionMatrix(); p.updateMatrixWorld();
  return null;
};
const proj = (v: THREE.Vector3, cam: THREE.PerspectiveCamera, w: number, h: number) => {
  const p = v.clone().project(cam);
  return {x: (p.x * 0.5 + 0.5) * w, y: (-p.y * 0.5 + 0.5) * h};
};

/** A photo-finish strip: straight down onto the face, the lane running left -> right, its exit at FX of the strip's width.
 * The view's half-width is a fixed fraction of the lane's half-length, so every ball sits at the same strip x at every
 * moment (they share one phase), and k scales the markers so every ball looks the same size. */
const FX = 0.72, BAND_HW = 0.10;
const bandView = (ln: Lane) => {
  const hl = half(ln), hw = BAND_HW * hl;
  const dir = new THREE.Vector3(ln.b[0] - ln.a[0], ln.b[1] - ln.a[1], 0).normalize();
  const up = new THREE.Vector3(-dir.y, dir.x, 0);
  const target = V(ln.b).sub(dir.clone().multiplyScalar((2 * FX - 1) * hw));
  return {hw, k: 0.32 * hl, up, target, flip: ln.b[0] * up.x + ln.b[1] * up.y < -1e-6};   // mirror so the sky is up
};
const BandRig: React.FC<{ln: Lane}> = ({ln}) => {
  const {camera, size} = useThree();
  const p = camera as THREE.PerspectiveCamera, b = bandView(ln), D = 3;
  const hh = (b.hw * size.height) / size.width;
  p.clearViewOffset(); p.near = D - 0.4; p.far = D + 2.2; p.fov = (2 * Math.atan(hh / D) * 180) / Math.PI; p.aspect = size.width / size.height;
  p.position.copy(b.target).add(new THREE.Vector3(0, 0, D)); p.up.copy(b.up); p.lookAt(b.target);
  p.updateProjectionMatrix(); p.updateMatrixWorld();
  return null;
};

// ------------------------------------------------------------------------------------------------ textures
const useTexM = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [handle] = React.useState(() => delayRender(`texture ${file}`, {timeoutInMilliseconds: 120000}));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.anisotropy = 8;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping;
      setTex(t);
    }, undefined, (e) => cancelRender(e));
  }, [file]);
  React.useEffect(() => { if (tex) continueRender(handle); }, [tex, handle]);
  return tex;
};

// ------------------------------------------------------------------------------------------------ materials
const VERT = `varying vec3 vW; varying vec3 vN; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz;
  vN = normalize(mat3(modelMatrix)*normal); gl_Position = projectionMatrix*viewMatrix*w; }`;
const NOISE = `
float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y), f.z); }
float fbm(vec3 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a*noise(p); p *= 2.03; a *= 0.5; } return s; }`;

const w2g = () => {
  const B = TL.basis;                       // rows: world x, y, z in geo coordinates; world -> geo is B^T
  return new THREE.Matrix3().set(B[0][0], B[1][0], B[2][0], B[0][1], B[1][1], B[2][1], B[0][2], B[1][2], B[2][2]);
};

const skinMat = (earth: THREE.Texture, eur: THREE.Texture) => new THREE.ShaderMaterial({
  uniforms: {uE: {value: earth}, uEu: {value: eur}, uM: {value: w2g()}, uL: {value: KEY}},
  vertexShader: VERT,
  fragmentShader: `uniform sampler2D uE, uEu; uniform mat3 uM; uniform vec3 uL; varying vec3 vW; varying vec3 vN;
  void main(){
    if (vW.z > 0.0) discard;                                   // the near half is cut away
    vec3 n = normalize(vW), g = uM*n;
    float lat = asin(clamp(g.z,-1.0,1.0)), lon = atan(g.y, g.x);
    vec3 c = texture2D(uE, vec2(lon/6.2831853 + 0.5, lat/3.14159265 + 0.5)).rgb;
    float ld = degrees(lon), la = degrees(lat);
    vec2 ue = vec2((ld + 12.0)/28.0, (la - 40.0)/20.0);
    float we = smoothstep(0.0, 0.04, ue.x)*smoothstep(1.0, 0.96, ue.x)*smoothstep(0.0, 0.05, ue.y)*smoothstep(1.0, 0.95, ue.y);
    if (we > 0.0) c = mix(c, texture2D(uEu, ue).rgb, we);
    c = pow(c, vec3(2.2));
    vec3 V = normalize(cameraPosition - vW);
    float ndl = dot(n, uL);
    float day = smoothstep(-0.12, 0.35, ndl);
    float ocean = smoothstep(0.02, 0.10, c.b - max(c.r, c.g)*0.9);
    vec3 col = c*(0.035 + 1.35*day*max(ndl, 0.0) + 0.25*day);
    vec3 H = normalize(uL + V);
    col += vec3(0.75,0.85,1.0)*pow(max(dot(n,H),0.0), 60.0)*ocean*0.35*day;
    float fr = pow(1.0 - max(dot(n,V),0.0), 2.5);
    col = mix(col, vec3(0.20,0.45,0.85)*(0.15 + 0.85*day), fr*0.55);
    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }`,
});

/** The cut face: crust, mantle, outer core, inner core (true radii), lit by the key light, the core glowing. */
const faceMat = () => new THREE.ShaderMaterial({
  uniforms: {uL: {value: KEY}, uT: {value: 0}, uEdge: {value: 1}},
  vertexShader: VERT,
  fragmentShader: `uniform vec3 uL; uniform float uT; uniform float uEdge; varying vec3 vW; varying vec3 vN;
  ${NOISE}
  void main(){
    float r = length(vW.xy);
    vec3 p = vW*3.0;
    float n1 = fbm(p*2.0 + vec3(0.0,0.0,uT*0.02)), n2 = noise(p*24.0), n3 = noise(p*90.0);
    // radii (fractions of 6,371 km): inner core 1,220 km, outer core 3,480 km, 660 km discontinuity, crust ~35 km
    float ic = 0.1915, oc = 0.5462, lm = 0.8964, cr = 0.9945;
    vec3 crust = vec3(0.16,0.14,0.13)*(0.8 + 0.4*n2);
    vec3 q = p*1.6 + vec3(fbm(p*1.3), fbm(p*1.3 + 5.2), 0.0)*1.8;               // domain-warped convection
    float cv = fbm(q*1.7);
    vec3 um = mix(vec3(0.17,0.065,0.035), vec3(0.10,0.045,0.03), smoothstep(lm, cr, r));
    vec3 lmC = mix(vec3(0.40,0.095,0.03), vec3(0.17,0.06,0.035), smoothstep(oc, lm, r));
    vec3 ocC = mix(vec3(1.05,0.46,0.10), vec3(0.72,0.22,0.045), smoothstep(ic, oc, r));
    vec3 icC = mix(vec3(1.55,1.12,0.55), vec3(1.2,0.72,0.25), smoothstep(0.0, ic, r));
    float strat = 0.5 + 0.5*sin(r*38.0 + cv*9.0);
    vec3 c = crust;
    c = mix(um*(0.8 + 0.25*strat + 0.3*cv), c, smoothstep(cr - 0.002, cr + 0.002, r));
    c = mix(lmC*(0.62 + 0.6*cv + 0.1*strat), c, smoothstep(lm - 0.004, lm + 0.004, r));
    c = mix(ocC*(0.7 + 0.55*cv), c, smoothstep(oc - 0.006, oc + 0.006, r));
    c = mix(icC*(0.9 + 0.2*n1), c, smoothstep(ic - 0.01, ic + 0.01, r));
    float rock = smoothstep(oc - 0.006, oc + 0.006, r);
    c *= mix(1.0, 0.82 + 0.25*n3, rock);
    float ndl = max(uL.z, 0.0);
    vec3 lit = c*mix(1.0, 0.30 + 0.95*ndl, rock);
    lit += vec3(1.0,0.35,0.08)*0.22*exp(-pow((r - oc)/0.05, 2.0));             // heat at the core-mantle boundary
    lit += vec3(0.85,0.9,1.0)*0.5*uEdge*smoothstep(0.996, 0.9995, r);                 // the cut edge catches the light
    vec3 V = normalize(cameraPosition - vW), Hh = normalize(uL + V);
    lit += vec3(1.0,0.95,0.9)*0.06*pow(max(Hh.z, 0.0), 24.0)*rock;              // a soft polished-stone sheen
    gl_FragColor = vec4(lit, 1.0);
    #include <colorspace_fragment>
  }`,
  side: THREE.FrontSide,
});

const atmoMat = () => new THREE.ShaderMaterial({
  uniforms: {uC: {value: new THREE.Color('#5FA8FF')}, uL: {value: KEY}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vW; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0);
    vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); vW = (modelMatrix*vec4(position,1.0)).xyz; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform vec3 uL; varying vec3 vN; varying vec3 vV; varying vec3 vW;
    void main(){ if (vW.z > 0.0) discard;
      float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 4.0);
      float lit = 0.35 + 0.65*smoothstep(-0.4, 0.6, dot(normalize(vW), uL));
      gl_FragColor = vec4(uC*f*0.75*lit, 1.0);
      #include <colorspace_fragment>
    }`,
  transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
});

/** Polished coloured metal: a procedural studio environment (cool sky above, the core's warm glow below, a key highlight),
 * tinted by the ball's colour. */
const ballMat = (tint: string) => new THREE.ShaderMaterial({
  uniforms: {uL: {value: KEY}, uC: {value: new THREE.Color(tint)}},
  vertexShader: VERT,
  fragmentShader: `uniform vec3 uL; uniform vec3 uC; varying vec3 vW; varying vec3 vN;
  void main(){
    vec3 n = normalize(vN), V = normalize(cameraPosition - vW), R = reflect(-V, n);
    vec3 env = mix(vec3(0.06,0.07,0.09), vec3(0.75,0.80,0.88), smoothstep(-0.1, 0.9, R.y));
    env += vec3(1.2,0.5,0.15)*0.35*smoothstep(0.2, -0.8, R.y);
    float hi = smoothstep(0.985, 0.998, dot(R, uL));
    float rim = smoothstep(0.75, 0.95, dot(R, normalize(vec3(0.8,0.2,-0.4))));
    float fr = 0.55 + 0.45*pow(1.0 - max(dot(n,V),0.0), 3.0);
    vec3 c = env*fr*uC*1.25 + uC*0.10*(0.4 + 0.6*max(dot(n,uL),0.0)) + vec3(1.0)*hi*5.0 + vec3(0.8,0.9,1.0)*rim*0.5;
    gl_FragColor = vec4(c, 1.0);
    #include <colorspace_fragment>
  }`,
});

// ------------------------------------------------------------------------------------------------ 3D pieces
const Tube: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; color: string; o: number; additive?: boolean; order?: number}> =
  ({a, b, r, color, o, additive = false, order = 2}) => {
  if (o <= 0.002) return null;
  const mid = a.clone().add(b).multiplyScalar(0.5), len = a.distanceTo(b);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  return (
    <mesh position={mid} quaternion={q} renderOrder={order}>
      <cylinderGeometry args={[r, r, len, 12, 1, false]} />
      <meshBasicMaterial color={color} transparent opacity={o} depthWrite={!additive} blending={additive ? THREE.AdditiveBlending : THREE.NormalBlending} />
    </mesh>
  );
};

type SceneProps = {t: number; k: number | number[]; earth: THREE.Texture; eur: THREE.Texture; stars?: THREE.BufferGeometry; only?: number};
/** The whole world. k scales the markers (balls, bores, glows, streaks): 1 in the main view, ~1/ZOOM in the loupe, per lane
 * in a photo-finish strip (`only` = that lane's index; the other lanes are left out). */
const World: React.FC<SceneProps> = ({t, k: kk, earth, eur, stars, only}) => {
  const skin = useMemo(() => skinMat(earth, eur), [earth, eur]);
  const face = useMemo(faceMat, []);
  const atmo = useMemo(atmoMat, []);
  const metal = useMemo(() => COL.map(ballMat), []);
  const faceGeo = useMemo(() => new THREE.CircleGeometry(1, 384), []);
  face.uniforms.uT.value = t; face.uniforms.uEdge.value = Array.isArray(kk) && only !== 1 ? 0 : 1;
  const m = raceM(t);
  const pulse = (t >= 0 && t < 0.9) ? t / 0.9 : -1;        // the release pulse runs mouth -> exit
  const flash = t >= 0 && t < 1.2 ? Math.min(1, t / 0.05) * Math.exp(-t * 3.2) : 0;   // 0 on frame 0 itself
  const finA = (t - TL.finish) / 1.1;
  const spdF = Math.abs(Math.sin((Math.PI * m) / TRIP));      // every ball's |v| / v_max (one shared phase)
  const settle = decay(t, TL.settle, 2.2);
  const core = bump(t, TL.mid - 0.55, TL.mid + 0.9);
  return (
    <group>
      {stars && <Stars geo={stars} opacity={0.5} />}
      <mesh renderOrder={0}><sphereGeometry args={[1, 256, 192]} /><primitive object={skin} attach="material" /></mesh>
      <mesh geometry={faceGeo} renderOrder={1}><primitive object={face} attach="material" /></mesh>
      <mesh scale={1.028}><sphereGeometry args={[1, 128, 96]} /><primitive object={atmo} attach="material" /></mesh>
      <Glow pos={new THREE.Vector3(0, 0, 0.02)} scale={1.4} color={'#FF7A2E'} opacity={0.10 + 0.25 * core} depth />
      <Glow pos={new THREE.Vector3(0, 0, 0.02)} scale={0.55 + 0.5 * core} color={'#FFD38A'} opacity={0.10 + 0.55 * core} depth />
      {LANES.map((ln, i) => {
        if (only !== undefined && only !== i) return null;
        const k = Array.isArray(kk) ? kk[i] : kk, col = COL[i];
        const zl = 0.0025 * k;                                   // bores sit just proud of the face
        const A = V(ln.a, zl), B = V(ln.b, zl), p = lanePos(ln, m);
        p.z = 0.016 * k + zl;
        const NS = 30;
        const streak = Array.from({length: NS}, (_, j) => {
          const mj = m - ((j + 1) * STREAK_M) / NS;
          if (mj < 0) return null;
          const q = lanePos(ln, mj); q.z = p.z; return q;
        });
        const ps = pulse >= 0 ? lerpV(A, B, 1 - (1 - pulse) ** 2) : null;
        return (
          <group key={ln.n}>
            <Tube a={A} b={B} r={0.0034 * k} color={'#E8F4FF'} o={0.9} />
            <Tube a={A} b={B} r={0.011 * k} color={col} o={0.22 + 0.6 * flash} additive order={3} />
            <Tube a={A} b={B} r={0.026 * k} color={col} o={0.07 + 0.25 * flash} additive order={3} />
            <Glow pos={A} scale={0.06 * k} color={col} opacity={0.9} />
            <Glow pos={B} scale={0.05 * k} color={ICE} opacity={0.6} />
            {ps && <><Glow pos={ps} scale={0.42 * k} color={col} opacity={Math.min(1, pulse * 8) * (1 - pulse) ** 0.7} />
              <Glow pos={ps} scale={0.12 * k} color={'#ffffff'} opacity={Math.min(1, pulse * 8) * (1 - pulse) ** 0.7} /></>}
            {flash > 0 && <Glow pos={A} scale={0.5 * k * (1 + t)} color={col} opacity={flash} />}
            {streak.map((q, j) => q && <Glow key={j} pos={q} scale={0.15 * k * (1 - (0.6 * j) / NS)} color={col}
              opacity={0.85 * spdF * (1 - j / NS) ** 1.1} />)}
            <sprite position={p.clone().add(new THREE.Vector3(0.016 * k, -0.016 * k, -0.014 * k))} scale={[0.16 * k, 0.16 * k, 1]} renderOrder={5}>
              <spriteMaterial map={shadowTex()} color={'#000000'} transparent opacity={0.75} depthWrite={false} />
            </sprite>
            <mesh position={p} renderOrder={6}><sphereGeometry args={[0.05 * k, 48, 32]} /><primitive object={metal[i]} attach="material" /></mesh>
            <Glow pos={p} scale={0.28 * k} color={col} opacity={0.5 + 0.5 * settle} />
            {finA > 0 && finA < 1 && <Glow pos={B} scale={0.7 * k * (0.4 + finA)} color={LIME} opacity={(1 - finA) ** 1.5} />}
          </group>
        );
      })}
    </group>
  );
};
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
let _sh: THREE.Texture | null = null;
/** Soft contact shadow (alpha falloff) for the balls in their grooves. */
const shadowTex = () => {
  if (_sh) return _sh;
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!, gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  _sh = new THREE.CanvasTexture(c); return _sh;
};

// ------------------------------------------------------------------------------------------------ 2D
const shadow = '0 2px 18px rgba(0,0,0,0.85), 0 0 4px rgba(0,0,0,0.6)';
const Txt: React.FC<{x: number; y: number; o: number; size: number; weight?: number; color?: string; children: React.ReactNode;
  spacing?: number; rise?: number; scale?: number; glow?: string}> =
  ({x, y, o, size, weight = 700, color = INK, children, spacing = 0, rise = 0, scale = 1, glow}) =>
  o <= 0.003 ? null : (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * rise}px) scale(${scale})`,
                 opacity: o, fontFamily: SANS, fontSize: size, fontWeight: weight, color, letterSpacing: spacing, whiteSpace: 'nowrap',
                 textShadow: glow ? `0 0 34px ${glow}, ${shadow}` : shadow, fontVariantNumeric: 'tabular-nums', lineHeight: 1.05}}>{children}</div>
  );
const Badge: React.FC<{n: number; size: number; color: string; x: number; y: number; o?: number}> = ({n, size, color, x, y, o = 1}) =>
  o <= 0.003 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', opacity: o, width: size, height: size, borderRadius: '50%',
               border: `${size * 0.075}px solid ${color}`, background: 'rgba(8,12,18,0.78)', color, display: 'flex', alignItems: 'center',
               justifyContent: 'center', fontFamily: SANS, fontWeight: 800, fontSize: size * 0.58, boxShadow: `0 0 18px ${color}66, 0 0 10px rgba(0,0,0,0.7)`}}>{n}</div>
);

// ------------------------------------------------------------------------------------------------ the shot
export const GravityTunnelReel: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const W = p.width, H = p.height, u = W / 1080;
  const earth = useTexM('gtr_earth.jpg'), eur = useTexM('gtr_europe.jpg');
  const stars = useStars(2200, 400, 23);
  const c = camAt(t);
  const cam = threeCam(c, W, H);
  const m = raceM(t);
  const L1 = LANES[0];

  // loupe: an in-place 8x magnifier centred on the London -> Paris lane
  const l1mid = new THREE.Vector3((L1.a[0] + L1.b[0]) / 2, (L1.a[1] + L1.b[1]) / 2, 0);
  const lc = proj(l1mid, cam, W, H);
  const LR = 158 * u;
  const fovL = (2 * Math.atan(Math.tan((c.fov * Math.PI) / 360) * ((2 * LR) / ZOOM) / H) * 180) / Math.PI;
  const lcam = threeCam(c, 2 * LR, 2 * LR, fovL, l1mid, 0, 0);
  const lp = (v: THREE.Vector3) => proj(v, lcam, 2 * LR, 2 * LR);

  // states
  const T0 = TL.bands, FIN = TL.finish;
  const bandsIn = S(t, T0 - 0.2, T0 + 0.5);
  const mainO = 1 - 0.85 * bandsIn;
  const fin = t >= FIN;
  const finFlash = decay(t, FIN, 3.0);
  const settle = decay(t, TL.settle, 2.2);
  const hookO = t < 0.02 ? 1 : fade(t, -1, TL.hook[1], 0.4);
  const setO = fade(t, TL.setup[0], TL.setup[1], 0.35);
  const whyO = fade(t, TL.why[0], TL.why[1], 0.35);
  const clockO = fade(t, TL.clock, DUR + 1, 0.35);
  const clockY = (t < T0 ? 1430 : 455) * u, clockDip = 1 - bump(t, T0 - 0.45, T0 + 0.45);   // dips out low, back in above the strips
  const badgeO = 1 - S(t, 3.6, 4.4);                         // the badges serve the bet; the colours carry on
  const loupeO = (1 - S(t, 4.2, 5.2) + S(t, 9.8, 10.8)) * (1 - S(t, TL.bands - 0.3, TL.bands + 0.3));   // off-frame while pushed in; gone under the strips

  // photo-finish strips
  const BX = 60 * u, BW = 840 * u, BH = 250 * u, BG_ = 22 * u, BY = 560 * u;
  const lineX = BX + FX * BW;
  const stackPunch = 1 + 0.03 * finFlash;

  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 44% 50%, #0C1420 0%, ${BG} 62%)`}}>
      {earth && eur && <div style={{position: 'absolute', inset: 0, opacity: mainO}}>
        <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true}} flat linear={false}>
          <RigV c={c} />
          <World t={t} k={1} earth={earth} eur={eur} stars={stars} />
        </ThreeCanvas>
        {/* the loupe */}
        {loupeO > 0.003 && <div style={{position: 'absolute', left: lc.x - LR, top: lc.y - LR, width: 2 * LR, height: 2 * LR, borderRadius: '50%', overflow: 'hidden', opacity: loupeO,
                     background: BG, boxShadow: `0 0 0 ${3 * u}px ${COL[0]}, 0 0 0 ${7 * u}px rgba(20,28,38,0.85), 0 ${10 * u}px ${40 * u}px rgba(0,0,0,0.8)`}}>
          <ThreeCanvas width={2 * LR} height={2 * LR} gl={{antialias: true, alpha: true}} flat linear={false}>
            <RigV c={c} fov={fovL} look={l1mid} shift={0} />
            <World t={t} k={0.13} earth={earth} eur={eur} only={0} />
          </ThreeCanvas>
          <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: 'radial-gradient(circle at 30% 22%, rgba(255,255,255,0.16), rgba(255,255,255,0) 42%)'}} />
          {[[L1.a, 'LONDON', -1], [L1.b, 'PARIS', 1]].map(([q, name, side]) => {
            const s = lp(V(q as number[]).multiplyScalar(1.0075));
            return <Txt key={name as string} x={s.x + (side as number) * 6 * u} y={s.y - 26 * u} o={1} size={34 * u} weight={800} spacing={1.5 * u}>{name as string}</Txt>;
          })}
        </div>}
        {/* lane badges at the mouths */}
        {LANES.map((ln, i) => {
          const at = i === 0 ? {x: lc.x - LR * 0.78, y: lc.y - LR * 0.78} : proj(V(ln.a).multiplyScalar(1.12), cam, W, H);
          return <Badge key={ln.n} n={ln.n} size={66 * u} color={COL[i]} x={at.x} y={at.y - (i === 0 ? 0 : 22 * u)} o={badgeO * (i === 0 ? loupeO : 1)} />;
        })}
      </div>}

      {/* photo-finish strips */}
      {earth && eur && t >= T0 - 0.25 && (
        <div style={{position: 'absolute', inset: 0, transform: `scale(${stackPunch})`, transformOrigin: `${lineX}px ${BY + 1.5 * BH + BG_}px`}}>
          {LANES.map((ln, i) => {
            const a = S(t, T0 - 0.2 + 0.12 * i, T0 + 0.35 + 0.12 * i);
            if (a <= 0.002) return null;
            const y = BY + i * (BH + BG_);
            return (
              <div key={ln.n} style={{position: 'absolute', left: BX, top: y + (1 - a) * 90 * u, width: BW, height: BH, opacity: a, borderRadius: 26 * u,
                                     overflow: 'hidden', background: BG, boxShadow: `0 0 0 ${3 * u}px ${COL[i]}cc, 0 ${12 * u}px ${40 * u}px rgba(0,0,0,0.85)`}}>
                <div style={{position: 'absolute', inset: 0, transform: bandView(ln).flip ? 'scaleY(-1)' : undefined}}>
                <ThreeCanvas width={BW} height={BH} gl={{antialias: true, alpha: true}} flat linear={false}>
                  <BandRig ln={ln} />
                  <World t={t} k={LANES.map((l) => bandView(l).k)} earth={earth} eur={eur} only={i} />
                </ThreeCanvas></div>
                <div style={{position: 'absolute', inset: 0, background: '#ffffff', opacity: 0.6 * finFlash}} />
                <Badge n={ln.n} size={70 * u} color={COL[i]} x={62 * u} y={BH / 2} />
              </div>
            );
          })}
          {/* the finish line through all three strips */}
          <div style={{position: 'absolute', left: lineX - 3 * u, top: BY - 26 * u, width: 6 * u, height: 3 * BH + 2 * BG_ + 52 * u, borderRadius: 3 * u,
                       opacity: S(t, T0 + 0.3, T0 + 0.8), background: fin ? LIME : 'rgba(198,244,50,0.55)',
                       boxShadow: `0 0 ${(fin ? 22 : 8) + 60 * finFlash}px ${LIME}`}} />
        </div>
      )}

      {/* text: the bet, the setup, the why, the clock, the payoff, the quiet full-video line */}
      <Txt x={470 * u} y={282 * u} o={hookO} size={88 * u} rise={18 * u}>Which ball wins?</Txt>
      <Txt x={470 * u} y={376 * u} o={setO} size={44 * u} weight={600} rise={14 * u}>Tunnels through Earth. No friction.</Txt>
      <Txt x={470 * u} y={300 * u} o={whyO} size={56 * u} rise={16 * u}>Longer tunnel <span style={{color: DIM}}>=</span> faster ball.</Txt>
      <Txt x={470 * u} y={clockY} o={clockO * clockDip * (fin ? 0 : 1)} size={(t < T0 ? 84 : 96) * u}>{clock(m)}</Txt>
      <Txt x={470 * u} y={300 * u} o={fin ? 1 : 0} size={116 * u} color={LIME} scale={1 + 0.25 * decay(t, FIN, 6)} glow={'rgba(198,244,50,0.45)'}>Dead heat.</Txt>
      <Txt x={470 * u} y={440 * u} o={fin ? 1 : 0} size={76 * u} scale={1 + 0.12 * decay(t, FIN + 0.08, 6) + 0.04 * settle}>42 minutes</Txt>
      <Txt x={470 * u} y={1420 * u} o={fade(t, TL.cta, DUR + 1, 0.45)} size={42 * u} weight={600} color={DIM} rise={10 * u}>
        Full story <span style={{color: ICE}}>→</span> full video</Txt>
    </AbsoluteFill>
  );
};
