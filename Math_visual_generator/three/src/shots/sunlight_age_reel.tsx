/** sunlight_age reel hero (vertical 1080x1920): "Is sunlight 8 minutes old?" (REELS_PLANS #31).
 * Frame 0 = the real SDO Sun (NASA) with one warm beam to a small Earth; the camera plunges into the cut-open Sun;
 * a ghost dot takes the clear road in 2 s while the real light only trembles at the core; zoom: 100 hops of the
 * seeded walk, then the same thread pulled straight (it would reach the top) vs the ICE line (only ~10 hops away);
 * fast-forward clock (log time) while the thread fills; at the surface: flare, 10,000 YEARS; pull back, the last
 * 8 minutes in a blink along frame 0's beam; held; the tail returns to frame 0 exactly (seamless picture loop).
 * Times come from shots.json events (vars), so retiming is a JSON edit. Models: sunlight_age_common.tsx (long video).
 * Clock honesty: drawn hops are proportional to time (10,061 drawn hops = 10,000 years, the models' floor), so the
 * thread length and ICE line at each clock stop are the real walk's at that time (verify.py checks the stops). */
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Line2} from 'three/examples/jsm/lines/Line2.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
import {LineGeometry} from 'three/examples/jsm/lines/LineGeometry.js';
import {Cam} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {Flash, Glow, Halo, RigS, SceneBg, Seg, Sky, StraightLine, Sun, Thread, WALK_HOPS, clamp01, lerp, mixCam, pt, shakeCam, smooth,
  smoother, useEarthTex, useSky, useSunTex, walkPt} from './sunlight_age_common';

const C = {BG: '#07150F', INK: '#F4EBDD', DIM: '#B9A796', AMBER: '#E9C46A', ICE: '#8FD3C1', ROSE: '#E0605A', WARM: '#FFE2A8'};
const FONT = 'Bahnschrift, "Segoe UI", sans-serif';
const FACING = 78;                       // wedge centre azimuth (deg from +x toward +z); the camera sits at az 90
const SPIN = 0.052;                      // the SDO clip's own rotation rate (rad/s)
const HOP = 0.01;                        // one drawn hop (Sun radius = 1)
const YEAR = 3.15576e7;
const DH = 1920;                         // design height
const O = new THREE.Vector3();
const AXIS_Y = new THREE.Vector3(0, 1, 0);
const toWorld = (v: THREE.Vector3) => v.clone().applyAxisAngle(AXIS_Y, -FACING * Math.PI / 180);

/** Camera at az/el (deg) around `target` with `target` drawn at design pixel (sx, sy) and `ppu` design px per unit. */
const frame = (target: THREE.Vector3, azDeg: number, elDeg: number, ppu: number, fov: number, sx: number, sy: number): Cam => {
  const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
  const d = (DH / 2) / (ppu * Math.tan(fov * Math.PI / 360));
  const back = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  const fwd = back.clone().negate();
  const right = fwd.clone().cross(AXIS_Y).normalize(), up = right.clone().cross(fwd).normalize();
  const look = target.clone().add(right.multiplyScalar(-(sx - 540) / ppu)).add(up.multiplyScalar((sy - 960) / ppu));
  return {pos: look.clone().add(back.multiplyScalar(d)), look, fov};
};
const scaleCam = (c: Cam, f: number): Cam => ({pos: c.look.clone().add(c.pos.clone().sub(c.look).multiplyScalar(f)), look: c.look.clone(), fov: c.fov});

// Frame 0: Sun centre at (470, 800), 355 px per unit; Earth lower right. INSIDE: the open wedge, core at (470, 880).
const HOME = frame(O, 90, 0, 355, 28, 470, 800);
const EARTH = new THREE.Vector3((700 - 470) / 355, -(1385 - 800) / 355, 0);
const ER = 0.115;                        // Earth radius (not to scale, said in the description)
const LIMB = EARTH.clone().normalize();
const INSIDE = frame(O, 90, 14, 420, 30, 470, 880);
const INSIDE2 = frame(O, 84, 17, 455, 30, 470, 880);
const ZOOM = frame(O, 90, 14, 3000, 30, 470, 960);

/** Seconds on the clock, log-interpolated between keys [t, seconds] (each stop eased, so the clock dwells on it). */
const clockAt = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, y0] = keys[i], [t1, y1] = keys[i + 1];
    if (t <= t1) {
      const k = smooth((t - t0) / (t1 - t0));
      return y0 <= 0 ? lerp(y0, y1, k) : Math.pow(10, lerp(Math.log10(y0), Math.log10(y1), k));
    }
  }
  return keys[keys.length - 1][1];
};
const plural = (v: number, one: string) => `${Math.round(v).toLocaleString('en-US')} ${one}${Math.round(v) === 1 ? '' : 'S'}`;
const clockText = (s: number) => s < 60 ? `${s.toFixed(1)} SECONDS` : s < 3600 ? plural(s / 60, 'MINUTE') : s < 86400 ? plural(s / 3600, 'HOUR')
  : s < YEAR ? plural(s / 86400, 'DAY') : plural(s / YEAR, 'YEAR');

/** A fat line whose points are rewritten every frame (the rope). */
const useLive = (n: number, color: string, width: number, W: number, H: number) => React.useMemo(() => {
  const g = new LineGeometry(); g.setPositions(new Array(3 * n).fill(0));
  const m = new LineMaterial({color: new THREE.Color(color).getHex(), linewidth: width, transparent: true, depthWrite: false, depthTest: false});
  m.resolution.set(W, H);
  const l = new Line2(g, m); l.frustumCulled = false; l.renderOrder = 15; return l;
}, [n, color, width, W, H]);

const Txt: React.FC<{x: number; y: number; k: number; o: number; text: string; size: number; color: string; weight?: number; align?: 'left' | 'center';
  scale?: number}> = ({x, y, k, o, text, size, color, weight = 700, align = 'center', scale = 1}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x * k, top: y * k, opacity: o, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: weight,
    fontSize: size * k, color, letterSpacing: 1.5 * k, fontVariantNumeric: 'tabular-nums',
    transform: `translate(${align === 'center' ? -50 : 0}%, -50%) translateY(${(1 - o) * 12 * k}px) scale(${scale})`,
    textShadow: `0 ${3 * k}px ${18 * k}px rgba(0,0,0,0.85), 0 0 ${36 * k}px rgba(0,0,0,0.55)`}}>{text}</div>
);

export const SunlightReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height, u = k;
  const tex = useSunTex(), earthTex = useEarthTex(), sky = useSky(1600, 23);
  const N100 = 100;
  const rope = useLive(N100 + 1, '#4A1804', 4 * u, W, H);
  const ropeGlow = useLive(N100 + 1, '#FFF1D6', 9 * u, W, H);
  const dur = v.dur;

  // ---- camera ----
  const HOME_FAR = scaleCam(HOME, 1.075);
  let cam = scaleCam(HOME, 1 - 0.01 * t);                                       // frame 0 already pushing in
  cam = mixCam(cam, INSIDE, smoother((t - v.plunge) / (v.road - v.plunge)));
  cam = mixCam(cam, ZOOM, smoother((t - v.zoom) / 0.9));
  cam = mixCam(cam, INSIDE, smoother((t - v.unspool - 0.4) / 1.3));
  cam = mixCam(cam, INSIDE2, smooth((t - v.ff) / (v.out - v.ff)));
  cam = mixCam(cam, HOME_FAR, smoother((t - v.out - 0.5) / (v.home - v.out - 0.5)));
  if (t > v.home) cam = scaleCam(HOME, 1 + 0.01 * (dur - t));                   // the same 1%/s push as frame 0
  cam = shakeCam(cam, t, v.open, 0.02);
  cam = shakeCam(cam, t, v.out, 0.05);

  // ---- the Sun ----
  const open = smoother((t - v.open + 0.2) / 0.55) * (1 - smoother((t - v.out - 0.7) / 0.9));
  const spin = SPIN * (t - dur * smooth((t - 4) / 12));                         // 0 at frame 0 and at the last frame
  const real0 = 1 - smooth((t - v.plunge + 0.5) / 0.5);                          // the SDO clip, frame 0
  const real1 = smooth((t - v.tail - 0.1) / 1.3);                                // the SDO frame 0 still, the seam
  const zoomK = smooth((t - v.zoom) / 0.6) * (1 - smooth((t - v.unspool - 0.4) / 1.0));   // inside the core: dim it so the thread reads
  const ffK = smooth((t - v.ff) / 0.5) * (1 - smooth((t - v.out) / 0.3));
  const coreB = 1 - 0.5 * zoomK - 0.35 * ffK;
  const homeK = 1 - open;

  // ---- the walk ----
  // road: a ghost dot takes the straight road (2 s on the clock); the real light trembles at the core (sub-pixel hops)
  const roadK = clamp01((t - v.road) / (v.nope - v.road));
  const ghostO = smooth((t - v.road + 0.1) / 0.2) * (1 - smooth((t - v.zoom) / 0.4));
  const tremble = walkPt(60 * roadK).multiplyScalar(0.25);
  // why: 100 hops drawn, then pulled straight up the road
  const whyN = N100 * smooth((t - v.zoom - 0.3) / (v.unspool - v.zoom - 0.5));
  const whyO = smooth((t - v.zoom) / 0.3) * (1 - smooth((t - v.back) / 0.6));
  const straight = smoother((t - v.unspool) / 0.9) * (1 - smoother((t - v.back) / 0.8));
  const pts: number[] = [];
  for (let i = 0; i <= N100; i++) {
    const a = toWorld(walkPt(Math.min(i, whyN))), b = new THREE.Vector3(0, i * HOP, 0);
    const q = a.lerp(b, straight); pts.push(q.x, q.y, q.z);
  }
  (rope.geometry as LineGeometry).setPositions(pts); (ropeGlow.geometry as LineGeometry).setPositions(pts);
  (rope.material as LineMaterial).opacity = 0.95 * whyO * (straight > 0.002 ? 1 : 0);
  (ropeGlow.material as LineMaterial).opacity = 0.35 * whyO * (straight > 0.002 ? 1 : 0);
  rope.visible = ropeGlow.visible = whyO > 0.003 && straight > 0.002;
  const tip100 = toWorld(walkPt(N100));
  // fast-forward: drawn hops proportional to time; 10,061 hops (first passage) = 10,000 years
  const T_OUT = 10000 * YEAR;
  const ROAD = 2.32;                                              // 6.957e10 cm / c
  const secs = t < v.ff ? ROAD * roadK : clockAt(t, [[v.ff, ROAD], [v.day, 86400], [v.year, YEAR], [v.kyear, 1000 * YEAR], [v.out, T_OUT]]);
  const ffN = t < v.ff ? 0 : WALK_HOPS * Math.min(1, secs / T_OUT);
  const ffO = smooth((t - v.ff) / 0.3) * (1 - smooth((t - v.out - 0.9) / 0.6));
  const tipFF = toWorld(walkPt(ffN));
  const exit = toWorld(walkPt(WALK_HOPS));
  // the photon's ring marker (HTML, always readable over the bright core): road tremble -> why tip -> fast-forward tip
  const whyTip = toWorld(walkPt(whyN)).lerp(new THREE.Vector3(0, whyN * HOP, 0), straight);
  const ringAt = t < v.zoom ? toWorld(tremble) : t < v.ff ? whyTip : tipFF;
  const ringO = open * clamp01(smooth((t - v.road) / 0.3) - smooth((t - v.out) / 0.2)) * (t > v.back && t < v.ff ? 1 - smooth((t - v.back) / 0.3) : 1);

  // ---- the beam (frame 0's, and the last 8 minutes) ----
  const beamO = (1 - smooth((t - v.plunge) / 0.4)) + smooth((t - v.out - 1.0) / 0.3);
  const beamK = t < v.out ? 1 : smooth((t - v.out - 1.0) / (v.home - v.out - 1.0));
  const warm = smooth((t - v.home + 0.1) / 0.3) * (1 - smooth((t - v.tail) / 1.2));
  const earthO = 1 - smooth((t - v.plunge) / 0.5) + smooth((t - v.out - 0.6) / 0.6);

  // ---- 2D overlay positions (render px) ----
  const sp = pt(O, cam, W, H);
  const d = cam.pos.length(), rr = d / Math.sqrt(d * d - 1);
  const rimP = pt(new THREE.Vector3(0, rr, 0), cam, W, H);
  const rDisk = Math.hypot(rimP.x - sp.x, rimP.y - sp.y), vid = rDisk * 1024 / 483;
  const mid = pt(LIMB.clone().lerp(EARTH, 0.5), cam, W, H);
  const topP = pt(new THREE.Vector3(0, 1, 0), cam, W, H);
  const tip100P = pt(tip100, cam, W, H), exitP = pt(exit, cam, W, H);
  const ghost = new THREE.Vector3(0, smooth(roadK) * 1.0, 0);
  const ghostP = pt(ghost, cam, W, H);

  // clock: road -> nope (0 -> 2 s), hidden for the why, fast-forward, slam on "out"
  const clockO = (smooth((t - v.road) / 0.25) * (1 - smooth((t - v.zoom) / 0.3)) + smooth((t - v.ff) / 0.25)) * (1 - smooth((t - v.home + 0.6) / 0.4));
  const slam = t >= v.out ? 1 + 0.35 * Math.exp(-(t - v.out) * 9) : 1;
  const clockCol = t >= v.out ? C.AMBER : C.INK;

  if (!tex || !earthTex) return null;
  return (
    <AbsoluteFill style={{background: C.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: 1.0}}>
        <SceneBg color={C.BG} />
        <RigS cam={cam} />
        <Sky geo={sky} o={0.6} />
        <ambientLight intensity={0.04} />
        <pointLight position={[0, 0, 0]} intensity={40} distance={0} decay={2} color="#fff1dc" />
        <Halo o={1 - 0.6 * open} from={cam.pos} />
        <Halo o={0.75 * homeK} from={cam.pos} s={6.2} />
        <Sun tex={tex} open={open} facing={FACING} t={t} spin={spin} faceTo={HOME.pos} layers={0.6 * open} glass={0.12 * open} core={coreB} />
        {/* the core and the light */}
        <Glow pos={O} scale={0.55} color="#fff4d0" o={0.85 * open * coreB} />
        <Glow pos={toWorld(tremble)} scale={0.12 + 0.03 * Math.sin(t * 40)} color="#ffffff" o={open * (1 - whyO) * (1 - ffO)} />
        {/* the clear road and its ghost */}
        <Seg a={O} b={new THREE.Vector3(0, 1, 0)} k={1} o={0.35 * ghostO} color={C.ICE} W={W} H={H} width={2 * u} />
        <Glow pos={ghost} scale={0.16} color={C.ICE} o={ghostO * (1 - 0.6 * smooth((t - v.nope) / 0.5))} />
        {/* why: 100 hops, then the same thread straight */}
        <Thread n={whyN} o={whyO * (straight > 0.002 ? 0 : 1)} W={W} H={H} facing={FACING} ink="#4A1804" u={u * 2.4} />
        <primitive object={ropeGlow} />
        <primitive object={rope} />
        <StraightLine to={tip100} o={whyO * smooth((t - v.unspool - 0.2) / 0.4)} color={C.ICE} W={W} H={H} u={u} width={6} />
        <Glow pos={toWorld(walkPt(whyN)).lerp(new THREE.Vector3(0, whyN * HOP, 0), straight)} scale={0.06} color={C.ICE} o={whyO} />
        {/* fast-forward */}
        <Thread n={ffN} o={ffO} W={W} H={H} facing={FACING} ink={C.INK} u={u * 1.2} />
        <StraightLine to={tipFF} o={ffO * (ffN > 1 ? 1 : 0)} color={C.ICE} W={W} H={H} u={u} width={6} />
        <Glow pos={tipFF} scale={0.2} color={C.ICE} o={ffO} />
        <Glow pos={tipFF} scale={0.07} color="#ffffff" o={ffO} />
        <Glow pos={exit} scale={1.2} color={C.WARM} o={t >= v.out ? Math.exp(-(t - v.out) * 1.6) : 0} />
        {/* Earth and the beam */}
        <mesh position={EARTH} rotation={[0.2, 2.4 + (t - dur) * 0.05, 0.4]} visible={earthO > 0.01}>
          <sphereGeometry args={[ER, 96, 64]} />
          <meshStandardMaterial map={earthTex} roughness={0.9} metalness={0} transparent opacity={clamp01(earthO)} />
        </mesh>
        <Glow pos={EARTH.clone().add(LIMB.clone().multiplyScalar(-0.02))} scale={ER * 3.2} color="#7fb8ff" o={0.35 * clamp01(earthO)} />
        <Glow pos={EARTH} scale={0.5} color={C.WARM} o={0.55 * warm} />
        <Seg a={LIMB} b={EARTH} k={beamK} o={0.85 * clamp01(beamO)} color={C.WARM} W={W} H={H} width={(4.5 + 2.5 * warm) * u} additive />
        {/* light packets along the beam: frame 0 already moves (period 1.3 s divides the loop: 26 = 20 x 1.3) */}
        {[0, 1, 2].map((i) => {
          const f = (((t / 1.3) + i / 3) % 1 + 1) % 1;
          return <Glow key={i} pos={LIMB.clone().lerp(EARTH, f)} scale={0.24} color="#fff2c8" o={0.9 * clamp01(beamO) * (t < v.out ? 1 : beamK >= 1 ? 1 : 0) * Math.sin(Math.PI * f)} />;
        })}
        {beamK > 0 && beamK < 1 && <Glow pos={LIMB.clone().lerp(EARTH, beamK)} scale={0.3} color="#fff2c8" o={1} />}
      </ThreeCanvas>
      {real0 > 0.003 && (
        <OffthreadVideo src={staticFile('sa_sdo.mp4')} muted
          style={{position: 'absolute', left: sp.x - vid / 2, top: sp.y - vid / 2, width: vid, height: vid, opacity: real0, mixBlendMode: 'lighten'}} />
      )}
      {real1 > 0.003 && (
        <Img src={staticFile('sa_sdo0.png')}
          style={{position: 'absolute', left: sp.x - vid / 2, top: sp.y - vid / 2, width: vid, height: vid, opacity: real1, mixBlendMode: 'lighten'}} />
      )}
      {/* beam label: frame 0 and the hold */}
      <Txt x={mid.x / k + 150} y={mid.y / k} k={k} o={1 - smooth((t - v.plunge + 0.4) / 0.3) + clamp01((t - dur + 0.3) / 0.28)} text="8 MIN" size={54} color={C.WARM} />
      <Txt x={mid.x / k - 200} y={mid.y / k + 20} k={k} o={smooth((t - v.home) / 0.3) * (1 - smooth((t - v.cta + 0.2) / 0.4))}
        text="LAST 8 MIN" size={50} color={C.WARM} />
      {/* why pins */}
      <Txt x={topP.x / k + 40} y={(topP.y + sp.y) / k / 2 - 40} k={k} o={smooth((t - v.unspool - 0.9) / 0.3) * (1 - smooth((t - v.back) / 0.4))}
        text="pulled straight" size={44} color={C.INK} weight={500} align="left" />
      <Txt x={tip100P.x / k + 120} y={tip100P.y / k + 10} k={k} o={smooth((t - v.unspool - 0.4) / 0.3) * (1 - smooth((t - v.back) / 0.4))}
        text="10" size={64} color={C.ICE} />
      {/* the ghost's finish */}
      <Txt x={ghostP.x / k + 120} y={ghostP.y / k} k={k} o={smooth((t - v.nope + 0.05) / 0.2) * (1 - smooth((t - v.zoom) / 0.3))}
        text="clear road" size={44} color={C.ICE} weight={500} />
      {/* the clock */}
      <Txt x={470} y={1400} k={k} o={clockO} text={clockText(secs)} size={92} color={clockCol} scale={slam} />
      <Txt x={470} y={1292} k={k} o={smooth((t - v.out) / 0.2) * (1 - smooth((t - v.home + 0.6) / 0.4))} text="AT LEAST" size={46} color={C.AMBER} weight={500} />
      {ringO > 0.01 && (() => { const q = pt(ringAt, cam, W, H), r = 21 * k; return (
        <div style={{position: 'absolute', left: q.x - r, top: q.y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: ringO,
          border: `${3.5 * k}px solid ${C.ICE}`, boxShadow: `0 0 ${10 * k}px ${C.ICE}, inset 0 0 ${8 * k}px rgba(0,0,0,0.6)`}} />); })()}
      <Flash t={t} t0={v.open} x={sp.x} y={sp.y} W={W} H={H} power={0.8} />
      <Flash t={t} t0={v.out} x={exitP.x} y={exitP.y} W={W} H={H} power={1.6} />
      <Flash t={t} t0={v.home} x={pt(EARTH, cam, W, H).x} y={pt(EARTH, cam, W, H).y} W={W} H={H} power={0.7} />
    </AbsoluteFill>
  );
};
