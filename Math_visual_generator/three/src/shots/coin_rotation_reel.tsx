/** coin_rotation reel "1 spin or 2?": a proof gold coin rolls once around its twin on a marble counter, and its face
 * turns upright twice. Hero of videos/coin_rotation/reel/shots.json (look proof_marble); beats come from the events:
 *   bet (frame 0, low 3/4 view) · rules · go (the roll starts; the camera has craned to overhead) · half (upright #1,
 *   at the bottom) · two (back at the start, upright #2: the stamp) · why (the centre's circle, twice as big) · cta · home
 *   (the camera settles back to frame 0's pose for the loop).
 * Rolling without slipping around an equal coin: the centre travels a circle of radius 2R, so the coin turns by 2x the
 * angle it travels (spin = 2*phi). Textures: videos/coin_rotation/reel/make_textures.py (procedural, our own). */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Cam, project} from '../lib';
import type {HeroCtx} from '../kit/heroes';

const C = {BG: '#EEECE5', INK: '#0F2A20', ROSE: '#D23F4A', GOLD: '#F2C46C', CREAM: '#FBF8F0'};
const PAL = "'Palatino Linotype', Palatino, 'Book Antiqua', serif", BAH = "Bahnschrift, 'Segoe UI', sans-serif";
const R = 1, TH = 0.12, ORB = 2 * R;                  // coin radius, thickness; B's centre rides a circle of radius 2R
const DW = 1080, DH = 1920;
const UP = new THREE.Vector3(0, 1, 0);

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const backOut = (x: number, c = 1.7) => { const t = clamp01(x), y = t - 1; return 1 + (c + 1) * y * y * y + c * y * y; };

/** Lap fraction at time t: constant speed with short symmetric ease-in/out (so half the lap lands exactly mid-way). */
const lapAt = (t: number, t0: number, t1: number, a = 0.07) => {
  const u = clamp01((t - t0) / (t1 - t0)), vm = 1 / (1 - a);
  if (u < a) return vm * u * u / (2 * a);
  if (u > 1 - a) return 1 - vm * (1 - u) * (1 - u) / (2 * a);
  return vm * (u - a / 2);
};
/** B's centre for lap fraction s (north = -z at s = 0, rolling counter-clockwise seen from above). */
const bPos = (s: number) => { const f = 2 * Math.PI * s; return new THREE.Vector3(-ORB * Math.sin(f), 0, -ORB * Math.cos(f)); };

// ---------- camera ----------
/** Camera looking north from the south at elevation el (deg), with `target` drawn at design px (sx, sy), ppu px/unit. */
const frame = (target: THREE.Vector3, elDeg: number, ppu: number, fov: number, sx: number, sy: number): Cam => {
  const el = elDeg * Math.PI / 180;
  const d = (DH / 2) / (ppu * Math.tan(fov * Math.PI / 360));
  const back = new THREE.Vector3(0, Math.sin(el), Math.cos(el));
  const fwd = back.clone().negate();
  const right = fwd.clone().cross(UP).normalize(), up = right.clone().cross(fwd).normalize();
  const look = target.clone().add(right.multiplyScalar(-(sx - DW / 2) / ppu)).add(up.multiplyScalar((sy - DH / 2) / ppu));
  return {pos: look.clone().add(back.multiplyScalar(d)), look, fov};
};
const mix = (a: Cam, b: Cam, k: number): Cam => {
  if (k <= 0) return a; if (k >= 1) return b;
  const look = a.look.clone().lerp(b.look, k);
  const da = a.pos.clone().sub(a.look), db = b.pos.clone().sub(b.look);
  const dist = Math.exp(lerp(Math.log(da.length()), Math.log(db.length()), k));
  const dir = da.normalize().lerp(db.normalize(), k).normalize();
  return {pos: look.clone().add(dir.multiplyScalar(dist)), look, fov: lerp(a.fov, b.fov, k)};
};
const jolt = (c: Cam, t: number, t0: number, amp: number): Cam => {
  const k = t - t0; if (k < 0 || k > 0.8) return c;
  const d = c.pos.distanceTo(c.look), a = amp * d * 0.003 * Math.exp(-k * 7) * Math.sin(k * 55);
  const v = new THREE.Vector3(a, 0, a * 0.6);
  return {pos: c.pos.clone().add(v), look: c.look.clone().add(v), fov: c.fov};
};
const pushBy = (c: Cam, f: number): Cam => ({pos: c.look.clone().add(c.pos.clone().sub(c.look).multiplyScalar(f)), look: c.look.clone(), fov: c.fov});

const HOME = frame(new THREE.Vector3(0, 0, -1.0), 34, 265, 26, 470, 1060);   // frame 0: low 3/4, both coins big
const topAt = (target: THREE.Vector3, ppu: number, sy = 1080) => frame(target, 89.2, ppu, 20, 470, sy);   // straight down, north up
const WIDE = topAt(new THREE.Vector3(0, 0, 0), 150, 1010);                              // payoff + why: the whole loop
const A_SCREEN = {x: 470, y: 1000};

const Rig: React.FC<{cam: Cam}> = ({cam}) => {
  const {camera, scene} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.fov = cam.fov; c.near = 0.5; c.far = 400;
  const fwd = cam.look.clone().sub(cam.pos).normalize();
  c.up.copy(Math.abs(fwd.y) > 0.999 ? new THREE.Vector3(0, 0, -1) : UP);
  c.position.copy(cam.pos); c.lookAt(cam.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  scene.background = new THREE.Color(C.BG);
  const d = cam.pos.distanceTo(cam.look);
  scene.fog = new THREE.Fog(C.BG, d + 10, d + 45);
  return null;
};
/** Proof-coin photography light: a dark warm ceiling (the mirror field reads deep gold), a bright softbox band near
 * the horizon (the frosted relief and the rims flare), a pale stone floor below. */
const proofEnv = () => {
  const sc = new THREE.Scene();
  const mat = new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: {}, vertexShader: `
    varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `varying vec3 vD;
    void main(){
      float y = vD.y, az = atan(vD.z, vD.x);
      vec3 top = vec3(0.10, 0.075, 0.05), band = vec3(3.2, 3.0, 2.7), floorc = vec3(0.75, 0.73, 0.68);
      float b = smoothstep(0.62, 0.25, y) * smoothstep(-0.05, 0.12, y);
      float box = 0.55 + 0.45 * smoothstep(0.2, 0.9, cos(az * 2.0 + 0.7));     // two big softboxes, gentle falloff between
      vec3 c = mix(top, band * box, b);
      c = y < 0.0 ? mix(c, floorc, smoothstep(0.0, -0.2, y)) : c;
      gl_FragColor = vec4(c, 1.0);
    }`});
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 64, 32), mat));
  return sc;
};
const Env: React.FC = () => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(proofEnv(), 0.02).texture;
    scene.environmentIntensity = 1.0;
    pm.dispose();
  }, [gl, scene]);
  return null;
};

// ---------- textures ----------
const FILES = ['cr_face_a_c.png', 'cr_face_a_n.png', 'cr_face_a_orm.png', 'cr_face_b_c.png', 'cr_face_b_n.png', 'cr_face_b_orm.png',
  'cr_edge_n.png', 'cr_marble.png'];
let _tex: Record<string, THREE.Texture> | null = null;
const useTex = () => {
  const [tx, setTx] = React.useState(_tex);
  const [h] = React.useState(() => (_tex ? null : delayRender('coin textures')));
  React.useEffect(() => {
    if (_tex) return;
    const L = new THREE.TextureLoader();
    Promise.all(FILES.map((f) => new Promise<THREE.Texture>((ok, bad) => L.load(staticFile(f), ok, undefined, bad))))
      .then((ts) => {
        const m: Record<string, THREE.Texture> = {};
        ts.forEach((t, i) => {
          const f = FILES[i];
          if (f.endsWith('_c.png') || f === 'cr_marble.png') t.colorSpace = THREE.SRGBColorSpace;
          t.anisotropy = 16;
          m[f.replace('.png', '')] = t;
        });
        const e = m.cr_edge_n; e.wrapS = e.wrapT = THREE.RepeatWrapping;
        const mb = m.cr_marble; mb.wrapS = mb.wrapT = THREE.RepeatWrapping; mb.repeat.set(4, 4);
        _tex = m; setTx(m);
      })
      .catch((e) => cancelRender(e));
  }, []);
  React.useEffect(() => { if (tx && h !== null) continueRender(h); }, [tx, h]);
  return tx;
};

/** Soft contact shadow under a coin (a radial falloff), so it sits on the stone. */
let _contact: THREE.Texture | null = null;
const contactTex = () => {
  if (_contact) return _contact;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!, gr = g.createRadialGradient(128, 128, 60, 128, 128, 128);
  gr.addColorStop(0, 'rgba(20,30,25,0.55)'); gr.addColorStop(0.5, 'rgba(20,30,25,0.22)'); gr.addColorStop(1, 'rgba(20,30,25,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  _contact = new THREE.CanvasTexture(c); return _contact;
};

const Coin: React.FC<{tx: Record<string, THREE.Texture>; tag: 'a' | 'b'; pos: THREE.Vector3; spin: number; glint: number}> = ({tx, tag, pos, spin, glint}) => {
  const faceMat = useMemo(() => new THREE.MeshPhysicalMaterial({
    map: tx[`cr_face_${tag}_c`], normalMap: tx[`cr_face_${tag}_n`], roughnessMap: tx[`cr_face_${tag}_orm`], metalnessMap: tx[`cr_face_${tag}_orm`],
    aoMap: tx[`cr_face_${tag}_orm`], aoMapIntensity: 0.8, metalness: 1, roughness: 1, normalScale: new THREE.Vector2(1.6, 1.6), envMapIntensity: 1.15,
  }), [tx, tag]);
  const edgeMat = useMemo(() => {
    const n = tx.cr_edge_n.clone(); n.needsUpdate = true; n.wrapS = n.wrapT = THREE.RepeatWrapping;
    return new THREE.MeshPhysicalMaterial({color: '#EDBF66', metalness: 1, roughness: 0.32, normalMap: n, normalScale: new THREE.Vector2(1.2, 1.2), envMapIntensity: 1.1});
  }, [tx]);
  const shadowMat = useMemo(() => new THREE.MeshBasicMaterial({map: contactTex(), transparent: true, depthWrite: false, toneMapped: false}), []);
  faceMat.emissive = new THREE.Color('#FFE2A0'); faceMat.emissiveIntensity = 0.0; faceMat.envMapIntensity = 1.15 + 1.2 * glint;
  return (
    <group position={pos}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.03, 0.002, 0.04]} material={shadowMat} renderOrder={1}><planeGeometry args={[2.5 * R, 2.5 * R]} /></mesh>
      <group rotation={[0, spin, 0]}>
        <mesh position={[0, TH / 2, 0]} material={edgeMat} castShadow receiveShadow><cylinderGeometry args={[R, R, TH, 160, 1, true]} /></mesh>
        <mesh position={[0, TH, 0]} rotation={[-Math.PI / 2, 0, 0]} material={faceMat} castShadow receiveShadow><circleGeometry args={[R, 160]} /></mesh>
      </group>
    </group>
  );
};

const Floor: React.FC<{tx: Record<string, THREE.Texture>}> = ({tx}) => {
  const mat = useMemo(() => new THREE.MeshPhysicalMaterial({map: tx.cr_marble, roughness: 0.45, clearcoat: 0.25, clearcoatRoughness: 0.2, envMapIntensity: 0.2}), [tx]);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={mat}><planeGeometry args={[64, 64]} /></mesh>;
};

/** Thin rose line on the stone: the centre's path so far (a trail that grows with the lap) + the START tick. */
const Trail: React.FC<{s: number; o: number}> = ({s, o}) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: C.ROSE, transparent: true, depthWrite: false, toneMapped: false}), []);
  mat.opacity = o;
  if (s <= 0.002 || o <= 0.01) return null;
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} material={mat} renderOrder={2}>
      <ringGeometry args={[ORB - 0.022, ORB + 0.022, 256, 1, Math.PI / 2, 2 * Math.PI * s]} />
    </mesh>
  );
};
const StartTick: React.FC<{o: number}> = ({o}) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: C.ROSE, transparent: true, depthWrite: false, toneMapped: false}), []);
  mat.opacity = o;
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, -(3 * R + 0.3)]} material={mat} renderOrder={2}>
      <planeGeometry args={[0.07, 0.42]} />
    </mesh>
  );
};
/** The why: the centre's circle (radius 2R) as dashes drawn around from the start, above the coins' tops. */
const CentreCircle: React.FC<{k: number; o: number}> = ({k, o}) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: C.ROSE, transparent: true, depthWrite: false, depthTest: false, toneMapped: false}), []);
  const ink = useMemo(() => new THREE.MeshBasicMaterial({color: C.INK, transparent: true, depthWrite: false, depthTest: false, toneMapped: false}), []);
  mat.opacity = o; ink.opacity = 0.85 * o;
  const n = 40, show = Math.floor(n * clamp01(k) + 0.0001);
  if (o <= 0.01 || show === 0) return null;
  return (
    <group position={[0, TH + 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      {Array.from({length: show}, (_, i) => (
        <mesh key={i} material={mat} renderOrder={5}>
          <ringGeometry args={[ORB - 0.035, ORB + 0.035, 12, 1, Math.PI / 2 + (i / n) * 2 * Math.PI, (0.55 / n) * 2 * Math.PI]} />
        </mesh>
      ))}
      <mesh material={mat} renderOrder={5} position={[0, ORB, 0]}><circleGeometry args={[0.075, 32]} /></mesh>
      <mesh material={ink} renderOrder={5}><ringGeometry args={[R - 0.02, R + 0.03, 160, 1, Math.PI / 2, 2 * Math.PI * clamp01(k * 1.6)]} /></mesh>
    </group>
  );
};

export const CoinRotationReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const tx = useTex();
  const W = p.width, H = p.height, dur = v.dur;
  const s = lapAt(t, v.go, v.two);                     // lap fraction 0..1
  const phi = 2 * Math.PI * s, spin = 2 * phi;          // rolling without slipping around an equal coin
  const spins = Math.floor(2 * s + 1e-6);
  const B = bPos(s);

  // camera: frame 0 low 3/4 -> overhead by `go`; small breathing push during the lap; jolt on the stamp; back home at the end
  const rise = smoother((t + 0.35) / (v.go - 0.1 + 0.35)) - smoother(0.35 / (v.go + 0.25)) * (1 - smooth(t / v.go));
  const back = smoother((t - v.home) / (dur - v.home));
  const follow = topAt(B.clone().multiplyScalar(0.5), 205);                       // the pair, centred, big
  const out = smoother((t - v.two - 0.35) / 1.4);                                  // after the stamp lands, pull out to the loop
  const top = mix(follow, WIDE, out);
  let cam = mix(HOME, top, clamp01(rise) * (1 - back));
  cam = pushBy(cam, 1 - 0.03 * smooth((t - v.go) / (v.two - v.go)) * (1 - out) + 0.03 * smooth((t - v.why) / 1.5) * (1 - back));
  cam = jolt(jolt(cam, t, v.two, 1.4), t, v.half, 0.5);

  // screen positions for overlays
  const aP = project(new THREE.Vector3(0, TH, 0), cam, W, H);
  const bP = project(new THREE.Vector3(B.x, TH, B.z), cam, W, H);
  const glint = Math.exp(-Math.max(0, t - v.two) * 3) * (t >= v.two ? 1 : 0) + 0.5 * Math.exp(-Math.max(0, t - v.half) * 4) * (t >= v.half ? 1 : 0);

  // overlay timing
  const cntO = smooth((t - v.go) / 0.3) * (1 - smooth((t - v.why) / 0.35));
  const labO = cntO * (1 - smooth((t - v.two + 0.05) / 0.1));
  const big = smooth((t - v.two) / 0.05);
  const stamp = t >= v.two ? 1 + 0.55 * (1 - backOut((t - v.two) / 0.3, 2.2)) : 1;
  const pop = t >= v.half && t < v.two ? 1 + 0.35 * Math.exp(-(t - v.half) * 7) : 1;
  const digit = t >= v.two ? 2 : spins;
  const digitSize = lerp(190, 470, big) * stamp * pop;
  const digitCol = t >= v.half ? C.ROSE : C.INK;
  const trailO = smooth((t - v.go) / 0.3) * (1 - smooth((t - v.why) / 0.6));
  const tickO = Math.max(1 - smooth((t - v.go - 0.6) / 0.6) * (1 - smooth((t - v.two + 1.6) / 0.6)), 0) * (1 - smooth((t - v.why) / 0.5) * (1 - smooth((t - v.home) / 0.8)));
  const whyK = (t - v.why - 0.2) / 1.1, whyO = smooth((t - v.why) / 0.2) * (1 - smooth((t - v.home + 0.2) / 0.5));
  const ring = (t0: number, big0: boolean) => {
    const u = (t - t0) / (big0 ? 0.9 : 0.7); if (u < 0 || u > 1) return null;
    const rr = (big0 ? 150 : 110) + (big0 ? 260 : 150) * (1 - (1 - u) * (1 - u));
    return <div style={{position: 'absolute', left: bP.x - rr * k, top: bP.y - rr * k, width: 2 * rr * k, height: 2 * rr * k, borderRadius: '50%',
      border: `${(big0 ? 10 : 7) * (1 - u) * k + 1}px solid ${C.ROSE}`, opacity: 0.9 * (1 - u)}} />;
  };

  if (!tx) return null;
  return (
    <AbsoluteFill style={{background: C.BG}}>
      <ThreeCanvas width={W} height={H} shadows="percentage" gl={{antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0}}>
        <Rig cam={cam} />
        <Env />
        <hemisphereLight args={['#FFFFFF', '#D9D3C5', 1.1]} />
        <KeyLight />
        <Floor tx={tx} />
        <StartTick o={tickO} />
        <Trail s={s} o={0.85 * trailO} />
        <Coin tx={tx} tag="a" pos={new THREE.Vector3(0, 0, 0)} spin={0} glint={0} />
        <Coin tx={tx} tag="b" pos={B} spin={spin} glint={glint} />
        <CentreCircle k={whyK} o={whyO} />
      </ThreeCanvas>
      {ring(v.half, false)}
      {ring(v.two, true)}
      {/* counter on the twin coin: "SPINS" + the live count; on the stamp the 2 grows past the coin */}
      <div style={{position: 'absolute', left: 0, width: W, top: aP.y - 150 * k, textAlign: 'center', transform: `translateX(${(aP.x - W / 2)}px)`,
        fontFamily: BAH, fontWeight: 600, fontSize: 44 * k, letterSpacing: 5 * k, color: C.INK, opacity: labO,
        textShadow: `0 0 ${18 * k}px rgba(251,248,240,0.95), 0 0 ${6 * k}px rgba(251,248,240,0.9)`}}>SPINS</div>
      <div style={{position: 'absolute', left: aP.x - 300 * k, width: 600 * k, top: aP.y - digitSize * 0.56 * k + 18 * k, textAlign: 'center',
        fontFamily: PAL, fontWeight: 700, fontSize: digitSize * k, lineHeight: 1, color: digitCol, opacity: cntO,
        textShadow: `0 ${3 * k}px ${14 * k}px rgba(20,30,25,0.28), 0 0 ${24 * k}px rgba(251,248,240,0.85)`}}>{digit}</div>
      {/* the why: the twin's rim (what the edge rolls along) = 1x, the centre's dashed loop = 2x */}
      {[[-1, '1\u00d7', C.INK, 1.0], [1, '2\u00d7', C.ROSE, 2.0]].map(([side, txt, col, rr], i) => {
        const o = whyO * smooth((t - v.why - 0.6 - 0.35 * i) / 0.3);
        const q = project(new THREE.Vector3((side as number) * ((rr as number) * R + (i ? 0.32 : 0.45)), TH, 0), cam, W, H);
        return <div key={i} style={{position: 'absolute', left: q.x - 80 * k, width: 160 * k, top: q.y - 30 * k, textAlign: 'center', opacity: o,
          fontFamily: BAH, fontWeight: 700, fontSize: 66 * k, lineHeight: 1, color: col as string,
          textShadow: `0 0 ${16 * k}px rgba(251,248,240,0.95), 0 0 ${5 * k}px rgba(251,248,240,0.95)`}}>{txt}</div>;
      })}
      {/* vignette */}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 44% 50%, rgba(0,0,0,0) 55%, rgba(30,40,35,0.16) 100%)'}} />
    </AbsoluteFill>
  );
};

const KeyLight: React.FC = () => {
  const l = useMemo(() => {
    const d = new THREE.DirectionalLight('#FFF4E2', 2.6);
    d.position.set(-4.5, 10, -5.5); d.castShadow = true;
    d.shadow.mapSize.set(4096, 4096); d.shadow.bias = -0.0002; d.shadow.normalBias = 0.01; d.shadow.radius = 8;
    const c = d.shadow.camera as THREE.OrthographicCamera; c.left = -6; c.right = 6; c.top = 6; c.bottom = -6; c.near = 1; c.far = 30;
    return d;
  }, []);
  return <primitive object={l} />;
};

export const CR_LAYOUT = {A_SCREEN};
