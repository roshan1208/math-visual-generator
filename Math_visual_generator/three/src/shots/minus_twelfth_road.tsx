/** minus_twelfth: THE TILE ROAD (3D hero). Every number is an engraved tile on one endless road of glossy black stone
 * running to a black horizon under one low, cold light (look preset core/looks/number_road.json). Red (#FF3B30) only
 * ever means -1/12.
 *
 * World: tile n (1-based) is centred at (0, 0, -(n - 1) * P); its top face is y = 0; +x is the road's right side.
 * Fog weights come from videos/minus_twelfth/fog_data.py (data/minus_twelfth_fog.json): numeral n shines by eta(n/N).
 *
 * modes: open (cold + impossible: racing counter, the red flip, the number line), fog (road: fog rolls in, thins, the
 * total climbs, no fog = infinity), anyfog (three fog shapes reshape the road), print (fingerprint: the numerals lift
 * away, a red -1/12 whorl glows in the stone), ending (crane out to the whole road + the final card),
 * plate (a still of the fogged road for the 2D split screen: props.N, props.shape).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, Rig, ShotProps, cue, project, rng, useT} from '../lib';
import {Env, canvasTex, puffTex} from './pizza_table';
import FOG from './data/minus_twelfth_fog.json';

const P = 1.15, TW = 1.5, TD = 1.0, TH = 0.16;      // tile pitch, width, depth, height (1 unit ~ 40 cm)
const NT = FOG.tiles as number;
const FONT = "'Century Gothic', 'Futura', 'Segoe UI', sans-serif";
const RED = '#FF3B30', INK = '#F5F5F5', DIM = '#8A8A8A', WARM = '#F3EBDD', BG = '#0A0A0A';
const tz = (n: number) => -(n - 1) * P;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const smoother = (x: number) => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const win = (t: number, a: number, b: number, f = 0.4) => smooth((t - a) / f) * (1 - smooth((t - b) / f));
const fmt = (v: number) => Math.round(v).toLocaleString('en-US');

// ---------- fog data: weights and totals at any N (log-interpolated on the baked grid) ----------
type Shape = 'exp' | 'gauss' | 'sech';
const NG = FOG.N as number[];
const gridAt = (N: number) => {
  const l = Math.log(Math.min(Math.max(N, NG[0]), NG[NG.length - 1]));
  let i = 0; while (i < NG.length - 2 && Math.log(NG[i + 1]) < l) i++;
  return {i, k: clamp01((l - Math.log(NG[i])) / (Math.log(NG[i + 1]) - Math.log(NG[i])))};
};
/** eta(n/N) for tiles 1..NT; N = Infinity -> no fog (all 1). */
const weights = (shape: Shape, N: number): number[] => {
  if (!isFinite(N)) return Array(NT).fill(1);
  const {i, k} = gridAt(N), W = (FOG.fogs as any)[shape].weights as number[][];
  return W[i].map((a, n) => lerp(a, W[i + 1][n], k));
};
const totalAt = (shape: Shape, N: number) => {
  const f = (FOG.fogs as any)[shape];
  return f.C * N * N + lerp(f.gap[gridAt(N).i], f.gap[gridAt(N).i + 1], gridAt(N).k);   // = sum n eta(n/N)
};

// ---------- textures ----------
const numTex: Record<string, THREE.Texture> = {};
/** An engraved numeral for a tile top (warm white, a dark groove under each stroke). */
const numeral = (s: string, color = WARM) => {
  const key = s + color;
  if (numTex[key]) return numTex[key];
  numTex[key] = canvasTex(512, 344, (g) => {
    const size = s.length > 3 ? 150 : s.length > 2 ? 190 : 230;
    g.font = `700 ${size}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = 'rgba(0,0,0,0.85)'; g.fillText(s, 256 + 5, 180 + 6);            // groove shadow
    g.fillStyle = color; g.fillText(s, 256, 176);
    g.globalCompositeOperation = 'source-atop';
    const gr = g.createLinearGradient(0, 80, 0, 280); gr.addColorStop(0, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(0,0,0,0.25)');
    g.fillStyle = gr; g.fillRect(0, 0, 512, 344);
  }, 1);
  return numTex[key];
};
let _stone: THREE.Texture | null = null;
const stoneTex = () => _stone ?? (_stone = canvasTex(1024, 1024, (g, r) => {
  g.fillStyle = '#7a7a7a'; g.fillRect(0, 0, 1024, 1024);                         // roughness map: mid grey, mottled
  for (let k = 0; k < 2600; k++) {
    const v = 90 + r() * 90; g.fillStyle = `rgba(${v},${v},${v},0.18)`;
    g.beginPath(); g.arc(r() * 1024, r() * 1024, 3 + r() * 26, 0, Math.PI * 2); g.fill();
  }
}, 4, false));
// Sky dome: the distance fog colour (HZ) below the horizon, so the far road dissolves into it; a cool glow + thin bright
// band right at elevation 0, strongest down the road (-z), fading to near-black overhead.
const HZ = '#1F252C';
let _sky: THREE.ShaderMaterial | null = null;
const skyMat = () => _sky ?? (_sky = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {hz: {value: new THREE.Color(HZ)}, glow: {value: new THREE.Color('#323B46')}, band: {value: new THREE.Color('#7E8C9A')},
    zen: {value: new THREE.Color('#050607')}},
  vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `uniform vec3 hz, glow, band, zen; varying vec3 vW;
    void main(){ vec3 d = normalize(vW - cameraPosition); float y = d.y;
      float road = pow(0.45 + 0.55 * max(0.0, -d.z), 2.0);
      vec3 c = mix(glow, zen, smoothstep(0.0, 0.22, y)) + band * road * exp(-max(y, 0.0) / 0.018) * 0.55;
      c = y < 0.0 ? mix(hz, c, exp(y / 0.004)) : c;
      gl_FragColor = vec4(c, 1.0); }`,
}));
let _print: THREE.Texture | null = null;
/** The fingerprint: red whorl ridges around a centred -1/12 (alpha texture, additive). */
const printTex = () => _print ?? (_print = canvasTex(2048, 2048, (g, r) => {
  g.clearRect(0, 0, 2048, 2048);
  g.strokeStyle = RED; g.lineCap = 'round';
  for (let k = 0; k < 44; k++) {
    const rad = 260 + k * 19, a0 = r() * 6, ph = r() * 6;
    g.globalAlpha = 0.75 * (1 - k / 52); g.lineWidth = 7;
    g.beginPath();
    for (let a = 0; a <= Math.PI * 2 * 0.97; a += 0.02) {
      const q = rad * (1 + 0.06 * Math.sin(3 * a + ph) + 0.03 * Math.sin(7 * a + k)) ;
      const x = 1024 + Math.cos(a + a0) * q * 1.18, y = 1024 + Math.sin(a + a0) * q * 0.86;
      if (a === 0) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.stroke();
  }
  g.globalAlpha = 1;
  const gr = g.createRadialGradient(1024, 1024, 0, 1024, 1024, 430); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.globalCompositeOperation = 'destination-out'; g.fillStyle = gr; g.fillRect(0, 0, 2048, 2048);
  g.globalCompositeOperation = 'source-over';
  g.font = `700 330px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = RED;
  g.shadowColor = RED; g.shadowBlur = 40; g.fillText('\u22121/12', 1024, 1030);
}, 9));

// ---------- the road ----------
type RoadState = {
  cam: Cam; W: number; H: number; t: number;
  bright?: number[];        // per tile numeral brightness 0..1 (default 1)
  fog?: number[];           // per tile fog density 0..1 (default 0)
  lift?: number;            // fingerprint: numerals rise away as a sheet (0..1)
  print?: number;           // fingerprint glow (0..1)
  pool?: number;            // ending: the lamp's warm pool at tile 1
  arcs?: number;            // ending: faint racer arcs on a side lane
  flash?: number[];         // per tile extra glow (impossible: the + wave)
  printScale?: number;      // fingerprint size (ending: bigger, read from the crane)
};
const Road: React.FC<RoadState> = ({cam, W, H, t, bright, fog, lift = 0, print = 0, pool = 0, arcs = 0, flash, printScale = 1}) => {
  const slabs = React.useMemo(() => {
    const geo = new THREE.BoxGeometry(TW, TH, TD);
    const mat = new THREE.MeshPhysicalMaterial({color: '#0E0E0F', roughness: 0.32, roughnessMap: stoneTex(), metalness: 0,
      clearcoat: 1, clearcoatRoughness: 0.12});
    const m = new THREE.InstancedMesh(geo, mat, NT);
    const o = new THREE.Object3D();
    const R = rng(21);
    for (let n = 1; n <= NT; n++) {           // tiny hand-laid jitter so the road isn't a CG strip
      o.position.set((R() - 0.5) * 0.03, -TH / 2 + (R() - 0.5) * 0.008, tz(n)); o.rotation.set(0, (R() - 0.5) * 0.012, 0); o.updateMatrix();
      m.setMatrixAt(n - 1, o.matrix);
    }
    m.castShadow = true; m.receiveShadow = true;
    return m;
  }, []);
  const nums = React.useMemo(() => Array.from({length: NT}, (_, i) => new THREE.MeshBasicMaterial({
    map: numeral(String(i + 1)), transparent: true, depthWrite: false, toneMapped: false})), []);
  const plane = React.useMemo(() => new THREE.PlaneGeometry(TW * 0.86, TD * 0.58), []);
  const key = React.useMemo(() => {
    const l = new THREE.DirectionalLight('#E8EEF5', 3.4);
    l.position.set(1.5, 5.5, -70); l.target.position.set(0, 0, -8);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03;
    Object.assign(l.shadow.camera, {left: -6, right: 6, top: 60, bottom: -60, near: 1, far: 160});
    return l;
  }, []);
  key.target.updateMatrixWorld();
  // fog banks: three flat layers per tile (ground-hugging, waist, high wisps), wide low sprites so they read as banks
  const puffs = React.useMemo(() => {
    const R = rng(31);
    return Array.from({length: NT * 3}, (_, i) => {
      const L = i % 3;
      return {n: Math.floor(i / 3) + 1, L, x: (R() - 0.5) * (5 + L * 5), y: [0.12, 0.5, 1.1][L] + R() * 0.25,
        sx: 5.5 + R() * 4.5, sy: [0.55, 0.85, 1.2][L] * (0.8 + R() * 0.4), ph: R() * 9};
    });
  }, []);
  const lit = (n: number) => (bright ? bright[n - 1] : 1);
  return (
    <ThreeCanvas width={W} height={H} shadows={{type: THREE.PCFSoftShadowMap}}
      gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.3}}>
      <color attach="background" args={[BG]} />
      <fog attach="fog" args={[HZ, 30, 165]} />
      <Env intensity={0.16} />
      <Rig cam={cam} />
      <primitive object={key} />
      <primitive object={key.target} />
      <hemisphereLight args={['#5A6470', '#0A0A0A', 0.85]} />
      <directionalLight color={RED} intensity={0.25} position={[-6, 2, 10]} />
      <mesh rotation-x={-Math.PI / 2} position={[0, -TH, -80]} receiveShadow>
        <planeGeometry args={[2400, 2400]} /><meshStandardMaterial color="#09090A" roughness={0.95} envMapIntensity={0.3} />
      </mesh>
      <mesh material={skyMat()}><sphereGeometry args={[600, 48, 24]} /></mesh>
      <primitive object={slabs} />
      {nums.map((m, i) => {
        const n = i + 1, z = tz(n);
        const b = clamp01(lit(n)) + (flash ? flash[i] : 0);
        const up = lift > 0 ? smoother(lift * 1.6 - (n / NT) * 0.6) : 0;     // the sheet peels from the near end
        m.color.setScalar(0.05 + 0.95 * b); m.opacity = (0.25 + 0.75 * Math.min(1, b + 0.1)) * (1 - up);
        return up >= 0.999 ? null : <mesh key={n} geometry={plane} material={m} rotation-x={-Math.PI / 2} position={[0, 0.003 + up * 9, z]} />;
      })}
      {fog && puffs.map((q, i) => {
        const d = fog[q.n - 1]; if (d < 0.02) return null;
        const drift = Math.sin(t * 0.18 + q.ph) * (0.5 + q.L * 0.3);
        const bank = 0.55 + 0.45 * Math.sin(q.n * 0.45 + q.L * 2.1);           // gaps between banks along the road
        return (
          <sprite key={i} position={[q.x + drift, q.y, tz(q.n) + Math.cos(t * 0.15 + q.ph) * 0.3]} scale={[q.sx, q.sy, 1]}>
            <spriteMaterial map={puffTex()} color="#C9D2DC" transparent opacity={[0.85, 0.6, 0.36][q.L] * d * bank} depthWrite={false} />
          </sprite>
        );
      })}
      {print > 0.005 && (
        <mesh rotation-x={-Math.PI / 2} position={[0, 0.006, tz(9)]}>
          <planeGeometry args={[TW * 2.6 * printScale, TW * 2.6 * printScale]} />
          <meshBasicMaterial map={printTex()} transparent opacity={print} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
      )}
      <spotLight color="#FFD9A0" intensity={6 * pool} position={[0.4, 4, 1.2]} angle={0.5} penumbra={0.8} decay={0} />{/* always mounted: a light appearing mid-shot recompiles every material */}
      {arcs > 0.005 && <RacerLane o={arcs} />}
    </ThreeCanvas>
  );
};

/** The race (1 - 1/2 + 1/3 ...) as a side lane beside the road: a thin line, each move a flat half-ring hop from the
 * last partial sum to the next (forward hops on the outer side, backward on the inner, like the 2D lanes). */
const RacerLane: React.FC<{o: number}> = ({o}) => {
  const hops = React.useMemo(() => {
    const out: {z: number; r: number; fwd: boolean}[] = [];
    let sum = 0;
    for (let k = 1; k <= 12; k++) { const nx = sum + (k % 2 ? 1 : -1) / k; out.push({z: -(sum + nx) / 2, r: Math.abs(nx - sum) / 2, fwd: nx > sum}); sum = nx; }
    return out;
  }, []);
  const X = 3.0, S = 6.5, Z0 = 0.8;                      // lane x, units per 1.0 of value, z of value 0
  return (
    <group>
      <mesh position={[X, 0.008, Z0 - S * 0.6]} rotation-x={-Math.PI / 2}>
        <planeGeometry args={[0.035, S * 1.3]} /><meshBasicMaterial color={INK} transparent opacity={0.3 * o} toneMapped={false} />
      </mesh>
      {hops.map((h, i) => (
        <mesh key={i} position={[X, 0.01, Z0 + S * h.z]} rotation-x={-Math.PI / 2}>
          <ringGeometry args={[h.r * S, h.r * S + 0.035, 48, 1, h.fwd ? -Math.PI / 2 : Math.PI / 2, Math.PI]} />
          <meshBasicMaterial color={INK} transparent opacity={0.4 * o * Math.pow(0.86, i)} toneMapped={false} side={THREE.DoubleSide} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- overlays ----------
const u0 = (p: ShotProps) => p.width / 1920;
const shadowTxt = (u: number) => `0 ${2 * u}px ${10 * u}px rgba(0,0,0,0.85), 0 0 ${24 * u}px rgba(0,0,0,0.6)`;
const CapScrim: React.FC = () => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '26%',
    background: 'linear-gradient(to top, rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.3) 50%, rgba(10,10,10,0) 100%)'}} />
);
/** The type form: a centred Century Gothic card with a thin rule (red for -1/12 cards), the picture dimmed behind. */
const Card: React.FC<{o: number; u: number; lines: [string, string, number][]; rule?: string}> = ({o, u, lines, rule = RED}) => o < 0.01 ? null : (
  <AbsoluteFill style={{background: `rgba(6,6,6,${0.55 * o})`, alignItems: 'center', justifyContent: 'center', opacity: o}}>
    <div style={{textAlign: 'center', transform: `translateY(${(1 - o) * 14 * u - 40 * u}px)`}}>
      {lines.map(([s, col, size], i) => (
        <div key={i} style={{fontFamily: FONT, fontWeight: 700, fontSize: size * u, color: col, lineHeight: 1.12, letterSpacing: 1.5 * u,
          textShadow: col === RED ? `0 0 ${30 * u}px rgba(255,59,48,0.45)` : shadowTxt(u)}}>{s}</div>
      ))}
      <div style={{margin: `${26 * u}px auto 0`, width: 420 * u * o, height: 3 * u, background: rule}} />
    </div>
  </AbsoluteFill>
);
const Note: React.FC<{s: string; o: number; u: number}> = ({s, o, u}) => o < 0.01 ? null : (
  <div style={{position: 'absolute', right: 60 * u, top: 50 * u, fontFamily: FONT, fontSize: 26 * u, letterSpacing: 4 * u, color: DIM, opacity: o}}>{s}</div>
);
/** TRUE / FALSE chips (top corners); `fill` = how much of each word is lit from its own side (0..1). */
const Chips: React.FC<{o: number; u: number; tf: number; ff: number}> = ({o, u, tf, ff}) => o < 0.01 ? null : (
  <>{[['TRUE', tf, 'left'], ['FALSE', ff, 'right']].map(([s, f, side]) => (
    <div key={s as string} style={{position: 'absolute', top: 46 * u, [side as string]: 70 * u, opacity: o, fontFamily: FONT, fontWeight: 700,
      fontSize: 56 * u, letterSpacing: 4 * u, color: 'rgba(245,245,245,0.22)'}}>
      {s as string}
      <span style={{position: 'absolute', left: 0, top: 0, color: INK, clipPath: side === 'left' ? `inset(0 ${100 - 100 * (f as number)}% 0 0)` : `inset(0 0 0 ${100 - 100 * (f as number)}%)`}}>{s as string}</span>
    </div>
  ))}</>
);

// ---------- camera ----------
const camAt = (look: THREE.Vector3, dist: number, az: number, el: number, fov: number): Cam => {
  const a = az * Math.PI / 180, e = el * Math.PI / 180;
  return {pos: new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(dist).add(look), look, fov};
};
const mixCam = (a: Cam, b: Cam, k: number): Cam => k <= 0 ? a : k >= 1 ? b : ({pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)});
const FOV35 = 37.8;   // 35 mm on full frame, vertical
// fog / any fog: low, long three-quarter view down the road with the horizon glow in the top fifth
const FOGCAM = (k: number, dz = 0) => camAt(new THREE.Vector3(0.4, 0.2, tz(8) + dz), lerp(15, 12.5, k), lerp(26, 17, k), lerp(10.5, 9, k), 38);

// ---------- modes ----------
export const MinusTwelfthRoad: React.FC<ShotProps> = (p) => {
  const m = p.mode as string;
  if (m === 'fog') return <Fog {...p} />;
  if (m === 'anyfog') return <AnyFog {...p} />;
  if (m === 'print') return <Print {...p} />;
  if (m === 'ending') return <Ending {...p} />;
  if (m === 'plate') return <Plate {...p} />;
  return <Open {...p} />;
};

/** cold + impossible. Frame 0 already gliding low along the road; tile k passes under the camera on the spoken "k";
 * after "forever" the glide accelerates and the counter (running total) races ahead into a blur; on "minus" the camera
 * stops dead, the digits collapse, and on "twelfth" the counter flips to a red -1/12. impossible: "positive" a wave of
 * light runs up the road; the red value shrinks to a chip top right; "million" the counter climbs again, "name" its
 * digits run off the frame; "below" the camera tilts down to the road edge: a white number line, 0, the red chip drops
 * just left of 0. */
const Open: React.FC<ShotProps> = (p) => {
  const t = useT(p), u = u0(p), W = p.width, H = p.height;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const words = [c('One', 1, 'cold'), c('two', 1, 'cold'), c('three', 1, 'cold'), c('four', 1, 'cold')];
  const tFor = c('forever', 1, 'cold'), tAdd = c('Add', 1, 'cold'), tMinus = c('minus', 1, 'cold'), tTw = c('twelfth', 1, 'cold');
  const tPos = c('positive', 1, 'impossible'), tMil = c('million', 1, 'impossible'), tName = c('name', 1, 'impossible');
  const tBelow = c('below', 1, 'impossible');
  // s = tiles passed (continuous): word-synced for 1..4, then accelerating; dead stop on "minus"
  const S_END = 64;
  let s: number;
  if (t < words[0]) s = 1 - 0.55 * (words[0] - t) / Math.max(words[0], 0.01);
  else if (t < words[3]) { let i = 0; while (t > words[i + 1]) i++; s = i + 1 + (t - words[i]) / (words[i + 1] - words[i]); }
  else { const x = clamp01((t - words[3]) / (tMinus - words[3])); s = 4 + (S_END - 4) * (0.35 * x + 0.65 * Math.pow(x, 2.6)); }
  const vel = t > words[3] && t < tMinus ? 1 : 0;
  const zc = tz(s) + 2.1;
  const shake = t > tMinus ? Math.exp(-(t - tMinus) * 9) * 0.05 * Math.sin((t - tMinus) * 70) : 0;
  let cam: Cam = {pos: new THREE.Vector3(0.05, 0.95 + shake, zc), look: new THREE.Vector3(0, 0.25 + shake, zc - 7.5), fov: FOV35};
  // impossible: settle back a little, then tilt down to the road edge for the number line
  const tilt = smoother((t - tBelow + 0.5) / 1.6);
  cam = mixCam(cam, {pos: new THREE.Vector3(2.6, 2.4, zc - 1), look: new THREE.Vector3(0.6, 0, zc - 3.2), fov: 40}, tilt);
  // counter value
  const tri = (n: number) => n * (n + 1) / 2;
  let V = tri(Math.max(0, Math.floor(s + 0.02)));
  if (t > tAdd) V = Math.max(V, tri(Math.floor(s)) * Math.pow(10, 6.2 * Math.pow(clamp01((t - tAdd) / (tMinus - tAdd)), 1.8)));
  const collapse = smooth((t - tMinus) / Math.max(0.2, tTw - tMinus));
  const flip = smooth((t - tTw + 0.02) / 0.14);
  const chip = smoother((t - tPos + 0.2) / 0.8);                         // red value -> small chip, top right
  const climb = clamp01((t - tMil + 1.4) / 1.6), runoff = smooth((t - tName + 0.2) / 1.0);
  const V2 = Math.pow(10, lerp(2, 6, climb)) * Math.pow(10, 14 * runoff * runoff);
  const second = smooth((t - tPos - 0.4) / 0.5) * (1 - smooth((t - tBelow + 0.2) / 0.4));
  const wave = Array.from({length: NT}, (_, i) => 0.9 * Math.exp(-Math.pow((t - tPos) * 26 - (i + 1 - s) * 1.0, 2) / 30) * (i + 1 > s ? 1 : 0));
  // number line (screen space, lower third) on "below"
  const nl = smooth((t - tBelow + 0.1) / 0.6), drop = smoother((t - tBelow - 0.5) / 0.8);
  const x0 = W * 0.56, unit = W * 0.9;                                       // 0 at x0; -1/12 -> x0 - unit/12
  const big = 170 * u;
  const digits = second > 0 ? fmt(V2) : fmt(V);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={cam} W={W} H={H} t={t} flash={wave} />
      {vel > 0 && <div style={{position: 'absolute', inset: 0, boxShadow: `inset 0 0 ${220 * u}px rgba(0,0,0,${0.5 * smooth((t - tFor) / 2)})`}} />}
      {/* the racing counter -> red -1/12 */}
      {flip < 1 && second <= 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.13, textAlign: 'center', fontFamily: FONT, fontWeight: 700,
          fontSize: big, color: INK, letterSpacing: 2 * u, textShadow: shadowTxt(u), opacity: 1 - flip,
          transform: `scaleY(${1 - collapse}) scaleX(${1 - 0.3 * collapse})`, filter: `blur(${vel * 6 * u * smooth((t - tAdd) / (tMinus - tAdd))}px)`}}>{digits}</div>
      )}
      {flip > 0 && (
        <div style={{position: 'absolute', left: lerp(W / 2, W - 190 * u, chip) - (W / 2) * 0, top: lerp(H * 0.13, H * 0.06, chip),
          transform: `translate(-50%,0) scale(${lerp(lerp(1.25, 1, flip), 0.34, chip)})`, transformOrigin: '50% 0',
          fontFamily: FONT, fontWeight: 700, fontSize: big * 1.05, color: RED, textShadow: `0 0 ${40 * u}px rgba(255,59,48,0.5)`,
          opacity: flip * (1 - smooth(drop * 8))}}>{'\u22121/12'}</div>
      )}
      {second > 0 && (
        <div style={{position: 'absolute', left: W / 2, top: H * 0.15, whiteSpace: 'nowrap', transform: `translate(-${lerp(50, 30, runoff)}%,0)`,
          fontFamily: FONT, fontWeight: 700, fontSize: big * 0.85, color: INK, opacity: second, textShadow: shadowTxt(u),
          filter: `blur(${runoff * 3 * u}px)`}}>{digits}</div>
      )}
      {nl > 0.01 && <div style={{position: 'absolute', inset: 0, background: `rgba(8,8,8,${0.78 * nl})`}} />}
      {nl > 0.01 && (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: nl}}>
          <line x1={W * 0.06} x2={W * 0.06 + (W * 0.88) * nl} y1={H * 0.6} y2={H * 0.6} stroke={INK} strokeWidth={4 * u} />
          <line x1={x0} x2={x0} y1={H * 0.6 - 22 * u} y2={H * 0.6 + 22 * u} stroke={INK} strokeWidth={4 * u} />
          <text x={x0} y={H * 0.6 + 82 * u} fill={INK} fontFamily={FONT} fontWeight={700} fontSize={64 * u} textAnchor="middle">0</text>
          {drop > 0 && <>
            <circle cx={lerp(W - 190 * u, x0 - unit / 12, drop)} cy={lerp(H * 0.08, H * 0.6, drop)} r={12 * u} fill={RED} />
            <text x={lerp(W - 150 * u, x0 - unit / 12 - 10 * u, drop)} y={lerp(H * 0.08, H * 0.6, drop) - 34 * u} fill={RED} fontFamily={FONT} fontWeight={700} fontSize={60 * u} textAnchor="end">{'\u22121/12'}</text>
          </>}
        </svg>
      )}
      <CapScrim />
    </AbsoluteFill>
  );
};

/** road (until "But the growth"): high three-quarter view. "fog" the fog rolls in from the horizon (N = 6); numerals
 * dim by eta(n/N); "real" a white total appears; "Thin" N 6 -> 24, "faster" 24 -> 120 (the total climbs faster);
 * "No" the fog draws back to nothing and the total blurs to infinity. */
const Fog: React.FC<ShotProps> = (p) => {
  const t = useT(p), u = u0(p), W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'road');
  const tFog = c('fog'), tReal = c('real'), tThin = c('Thin'), tFaster = c('faster'), tNo = c('No'), tInf = c('infinite');
  const roll = smoother((t - tFog + 0.2) / 2.4);
  const lnN = lerp(lerp(Math.log(6), Math.log(24), smoother((t - tThin) / 1.6)), Math.log(120), smoother((t - tFaster + 0.4) / 2.0));
  const gone = smoother((t - tNo) / Math.max(1, tInf - tNo + 0.2));
  const N = Math.exp(lnN);
  const w = weights('exp', N);
  const bright = w.map((x) => lerp(1, lerp(x, 1, gone), roll));
  const fog = w.map((x, i) => roll * (1 - gone) * clamp01((1 - x) * (0.4 + 0.6 * Math.min(1, (t - tFog) * 6 / (i + 6)))));
  const x = clamp01(t / Math.max(1, p.dur)), cam = FOGCAM(1 - (1 - x) * (1 - x));        // ease-out: moving from frame 0
  const tot = smooth((t - tReal + 0.2) / 0.4);
  const val = totalAt('exp', N);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={cam} W={W} H={H} t={t} bright={bright} fog={fog} />
      {tot > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: H * 0.07, textAlign: 'center', fontFamily: FONT, fontWeight: 700,
          fontSize: 132 * u, color: INK, opacity: tot, textShadow: shadowTxt(u), filter: `blur(${gone * 4 * u}px)`}}>
          {gone > 0.85 ? '\u221E' : fmt(val)}
        </div>
      )}
      <CapScrim />
    </AbsoluteFill>
  );
};

/** any_fog (until the graph takes over): the same view; the fog reshapes on "evenly" (exp), "lingers" (gauss), "slowly"
 * (sech); a small white curve of the fog's shape, top left; footnote ANY SMOOTH FOG. */
const AnyFog: React.FC<ShotProps> = (p) => {
  const t = useT(p), u = u0(p), W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'any_fog');
  const ts: [Shape, number][] = [['exp', c('evenly')], ['gauss', c('lingers')], ['sech', c('slowly')]];
  const N = 10;
  const ws = ts.map(([sh]) => weights(sh, N));
  let w = ws[0];
  for (let j = 1; j < 3; j++) { const k = smoother((t - ts[j][1] + 0.4) / 0.9); w = w.map((x, i) => lerp(x, ws[j][i], k)); }
  const cur = ts.reduce((a, [, tt], j) => (t > tt - 0.4 ? j : a), 0);
  const cam = FOGCAM(0.5 + 0.5 * smooth(t / Math.max(1, p.dur)), -1.5);
  const fn = [(x: number) => Math.exp(-x), (x: number) => Math.exp(-x * x), (x: number) => 1 / Math.cosh(x)][cur];
  const pts = Array.from({length: 41}, (_, i) => `${i * 8 * u},${(1 - fn(i / 10 * 3)) * 150 * u}`).join(' ');
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={cam} W={W} H={H} t={t} bright={w} fog={w.map((x) => 1 - x)} />
      <svg width={420 * u} height={200 * u} style={{position: 'absolute', left: 80 * u, top: 70 * u, opacity: smooth((t - ts[0][1] + 0.3) / 0.4)}}>
        <line x1={0} y1={160 * u} x2={330 * u} y2={160 * u} stroke={DIM} strokeWidth={2 * u} />
        <polyline points={pts} transform={`translate(0,${5 * u})`} fill="none" stroke={INK} strokeWidth={5 * u} />
      </svg>
      <div style={{position: 'absolute', right: 60 * u, bottom: H * 0.3, fontFamily: FONT, fontSize: 26 * u, letterSpacing: 4 * u, color: DIM}}>ANY SMOOTH FOG</div>
      <CapScrim />
    </AbsoluteFill>
  );
};

/** fingerprint: "peel" the numerals lift off the road like a sheet into the sky (the infinity); a red -1/12 whorl glows
 * in the stone where they were; slow 20 degree orbit to "alone". */
const Print: React.FC<ShotProps> = (p) => {
  const t = useT(p), W = p.width, H = p.height;
  const tPeel = cue(p, 'peel', 1, 'fingerprint');
  const lift = smooth((t - tPeel + 0.2) / 3.0);
  const glow = smooth((t - tPeel - 1.2) / 1.6);
  const k = smooth(t / Math.max(1, p.dur));
  const cam = camAt(new THREE.Vector3(0, 0, tz(9)), lerp(13, 10.5, k), lerp(-10, 10, k), lerp(46, 52, k), 36);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={cam} W={W} H={H} t={t} lift={lift} print={glow} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** ending: the road from low (the opening framing) cranes up to see it all: fog at the horizon, the lamp's pool at tile
 * 1, faint racer arcs on a side lane, the red fingerprint. TRUE/FALSE chips: "false" lights FALSE's half, "half right"
 * TRUE's; "fingerprint" the final card (1 + 2 + 3 + ... = infinity / fingerprint: -1/12); "And point" dims for the end screen. */
const Ending: React.FC<ShotProps> = (p) => {
  const t = useT(p), u = u0(p), W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'ending');
  const tTrue = c('true'), tFalse = c('false', 2), tUnder = c('under'), tHalf = c('half'), tFp = c('fingerprint'), tPoint = c('point');
  const creep = Math.min(t, tUnder + 0.3) * 0.16;                     // the low shot glides forward until the crane
  const low: Cam = {pos: new THREE.Vector3(0.05, 0.95, 2.1 - creep), look: new THREE.Vector3(0, 0.25, -5.4 - creep), fov: FOV35};
  const drift = Math.max(0, t - tUnder - 5.3);                         // after the crane: a slow orbit, never a frozen hold
  const wide = camAt(new THREE.Vector3(0.6, 0, tz(10)), 24 - 0.12 * drift, 26 + 0.55 * drift, 34 + 0.08 * drift, 40);
  const cam = mixCam(low, wide, smoother((t - tUnder + 0.3) / 5.0));
  const w = weights('exp', 40);
  const reveal = smooth((t - tUnder) / 3);
  const chips = smooth((t - tTrue + 0.3) / 0.4) * (1 - smooth((t - tFp + 0.3) / 0.4));
  const card = smooth((t - tFp + 0.3) / 0.5), dim = 0.6 * smooth((t - tPoint) / 1.0);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={cam} W={W} H={H} t={t} bright={w.map((x) => lerp(1, x, reveal))} fog={w.map((x) => reveal * (1 - x))}
        print={0.9 * reveal} printScale={1.9} pool={reveal} arcs={reveal} />
      <Chips o={chips} u={u} tf={0.5 * smooth((t - tHalf) / 0.5)} ff={0.5 * smooth((t - tFalse) / 0.5)} />
      <Card o={card} u={u} lines={[['1 + 2 + 3 + \u00B7\u00B7\u00B7 = \u221E', INK, 92], ['fingerprint: \u22121/12', RED, 104]]} />
      <div style={{position: 'absolute', inset: 0, background: '#050505', opacity: dim}} />
      <CapScrim />
    </AbsoluteFill>
  );
};

/** A still of the road for the 2D split screen: the fog shot's last camera (so the cut matches), props.N (0 = no fog),
 * props.shape. */
const Plate: React.FC<ShotProps> = (p) => {
  const N0 = Number((p as any).N ?? 8), sh = ((p as any).shape ?? 'exp') as Shape;
  const w = weights(sh, N0 > 0 ? N0 : Infinity);
  return (
    <AbsoluteFill style={{background: BG}}>
      <Road cam={FOGCAM(1)} W={p.width} H={p.height} t={0} bright={w} fog={w.map((x) => 1 - x)} />
    </AbsoluteFill>
  );
};

export {Card as MinusTwelfthCard, Chips as MinusTwelfthChips, Note as MinusTwelfthNote, Road as MinusTwelfthRoadWorld, numeral as mtNumeral};
