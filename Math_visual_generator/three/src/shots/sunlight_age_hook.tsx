/** sunlight_age: the hook (0 -> bet). Opening 5: the belief first, stamped, then the real answer.
 * 0-2.6 s the real Sun (NASA/SDO HMI time-lapse) with a small Earth; on "left" one ray leaves the limb for Earth;
 * "eight": 8 MINUTES OLD; 2.4-3.0 s dissolve into the 3D Sun, same framing, same SDO colours, still turning at the
 * time-lapse rate; "last": ROSE stamp ONLY THE LAST LEG; "deep": flash, the Sun slices open on the glowing tangle
 * (the payoff image, unexplained), the tangle fades and the camera settles on the cutaway the bet starts from.
 */
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {CUT_CAM, FACING} from './sunlight_age_cut';
import {Flash, Glow, Halo, Label, Note, RigS, SceneBg, Seg, Sky, Stamp, Sun, Thread, WALK_HOPS, clamp01, mixCam, pal, pt,
  shakeCam, smooth, smoother, useEarthTex, useSky, useSunTex} from './sunlight_age_common';

export const HOOK_CAM: Cam = {pos: new THREE.Vector3(0.98, 0.0, 5.75), look: new THREE.Vector3(0.98, 0.0, 0), fov: 28};
const EARTH = new THREE.Vector3(2.92, -0.02, 0);
const SPIN = 0.052;  // rad/s: the SDO clip's own rate (48 h in 9.6 s; solar rotation ~25 d)

export const SunlightAgeHook: React.FC<ShotProps> = (p) => p.mode === 'ending' ? <HookEnding {...p} /> : <HookOpen {...p} />;

const HookOpen: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920;
  const tex = useSunTex(), earthTex = useEarthTex(), sky = useSky();
  const c = (w: string, k = 1) => cue(p, w, k, 'hook');
  const tLeft = c('left'), tEight = c('eight'), tEight2 = c('eight', 2), tLast = c('last'), tDeep = c('deep');
  const tEnd = p.dur;

  const real = 1 - smooth((t - 2.4) / 0.6);
  const open = smoother((t - tDeep + 0.05) / 0.4);
  let cam = HOOK_CAM;
  cam = mixCam(cam, {pos: HOOK_CAM.pos.clone().multiplyScalar(0.93), look: HOOK_CAM.look.clone().multiplyScalar(0.93), fov: 28}, smooth((t - tLast) / 3.6));
  cam = mixCam(cam, CUT_CAM, smoother((t - tDeep - 0.9) / Math.max(0.8, tEnd - tDeep - 1.3)));
  cam = shakeCam(cam, t, tDeep, 0.02);

  // the ray: from the limb point facing Earth, to Earth, in 1.3 s (NOT TO SCALE)
  const limb = new THREE.Vector3(1, 0, 0);
  const ray = smooth((t - tLeft + 0.15) / 1.3);
  const lastLeg = smooth((t - tLast) / 0.35);
  const rayO = 1 - smooth((t - tDeep + 0.6) / 0.5);
  const tip = limb.clone().lerp(EARTH, ray);
  const sp = pt(new THREE.Vector3(), cam, W, H);
  const mid = pt(limb.clone().lerp(EARTH, 0.5), cam, W, H);
  // the real clip sits exactly on the projected disk (its disk radius is 483 of 1024 px)
  const d = HOOK_CAM.pos.length(), rr = d / Math.sqrt(d * d - 1);
  const rimP = pt(new THREE.Vector3(0, rr, 0), HOOK_CAM, W, H), cP = pt(new THREE.Vector3(), HOOK_CAM, W, H);
  const rDisk = Math.abs(cP.y - rimP.y), vid = rDisk * 1024 / 483;
  const labO = clamp01((t - tEight + 0.05) / 0.18) * (1 - smooth((t - tDeep + 0.7) / 0.5));
  const threadO = smooth((t - tDeep) / 0.25) * (1 - smooth((t - tDeep - 1.0) / 0.6));

  if (!tex || !earthTex) return null;
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: 1.0}}>
        <SceneBg color={P.BG} />
        <RigS cam={cam} />
        <Sky geo={sky} o={0.55} />
        <ambientLight intensity={0.03} />
        <pointLight position={[0, 0, 0]} intensity={40} distance={0} decay={2} color="#fff1dc" />
        <Halo o={smooth((t - 2.6) / 1.2)} from={cam.pos} />
        <Sun tex={tex} open={open} facing={FACING} t={t} spin={SPIN * t} faceTo={HOOK_CAM.pos} layers={0} glass={0.18 * open} />
        <Thread n={WALK_HOPS} o={threadO} W={W} H={H} facing={FACING} ink={P.INK} u={u} />
        <Glow pos={new THREE.Vector3()} scale={0.9} color="#fff4d0" o={0.9 * threadO} />
        <mesh position={EARTH} rotation={[0.2, 2.4 + t * 0.05, 0.4]}>
          <sphereGeometry args={[0.052, 64, 48]} />
          <meshStandardMaterial map={earthTex} roughness={0.9} metalness={0} />
        </mesh>
        <Seg a={limb} b={EARTH} k={ray} o={0.85 * rayO} color="#ffe2a8" W={W} H={H} width={2.6 * u} additive />
        <Seg a={limb} b={EARTH} k={1} o={0.5 * lastLeg * rayO} color={P.ROSE} W={W} H={H} width={6 * u} additive />
        {ray > 0 && ray < 1 && <Glow pos={tip} scale={0.22} color="#fff2c8" o={rayO} />}
      </ThreeCanvas>
      {real > 0.003 && t < 3.2 && (
        <OffthreadVideo src={staticFile('sa_sdo.mp4')} muted
          style={{position: 'absolute', left: cP.x - vid / 2, top: cP.y - vid / 2, width: vid, height: vid, opacity: real, mixBlendMode: 'lighten'}} />
      )}
      <Label x={mid.x} y={mid.y - 92 * u} text="8 MINUTES OLD" o={labO} color={P.INK} u={u} size={62} align="center" />
      <Stamp x={mid.x} y={mid.y + 92 * u} text="ONLY THE LAST LEG" k={smooth((t - tLast + 0.05) / 0.25) * (1 - smooth((t - tDeep + 0.7) / 0.5))}
        color={P.ROSE} u={u} size={40} rot={-5} />
      <Note text="NASA SDO · real Sun · time-lapse" o={real} P={P} u={u} />
      <Note text="Time-lapse · not to scale" o={smooth((t - 3.0) / 0.4) * (1 - smooth((t - tDeep + 0.5) / 0.4))} P={P} u={u} />
      <Note text="Not to scale" o={smooth((t - tDeep) / 0.4)} P={P} u={u} />
      <Flash t={t} t0={tDeep} x={sp.x} y={sp.y} W={W} H={H} />
    </AbsoluteFill>
  );
};

/** The ending (finale = frame 0). Sunlight reaches Earth ("your face"); on "walk" the Sun opens once more on the
 * whole tangle; on "Eight" it closes, the camera returns to HOOK_CAM and the beam gets its 8 MINUTES; on "Thousands"
 * the AMBER years. In the tail every label and the beam fade, the spin runs back to 0 and the real SDO frame 0
 * fades in, so the last frame is the hook's first frame (seamless loop). */
const HookEnding: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920;
  const tex = useSunTex(), earthTex = useEarthTex(), sky = useSky();
  const c = (w: string, k = 1) => cue(p, w, k, 'ending');
  const tStep = c('Step'), tFace = c('face'), tWalk = c('walk'), tPyr = c('pyramids'), tEight = c('Eight'), tThou = c('Thousands');
  const tEnd = p.dur, tHome = tEnd - 2.2;               // the tail: everything returns to frame 0
  const home = smooth((t - tHome) / 1.6);

  const open = smoother((t - tWalk + 0.3) / 1.0) * (1 - smoother((t - tEight + 0.6) / 0.9));
  const near: Cam = {pos: HOOK_CAM.pos.clone().multiplyScalar(0.93), look: HOOK_CAM.look.clone().multiplyScalar(0.93), fov: 28};
  let cam = mixCam(near, CUT_CAM, smoother((t - tWalk + 0.4) / 1.6));
  cam = mixCam(cam, near, smoother((t - tEight + 0.8) / 1.4));
  cam = mixCam(cam, HOOK_CAM, smoother((t - tThou) / Math.max(1, tHome + 1.6 - tThou)));

  const limb = new THREE.Vector3(1, 0, 0);
  const ray = smooth((t - tStep + 0.2) / 1.4);
  const rayO = (1 - 0.7 * open) * (1 - home);
  const sp = pt(new THREE.Vector3(), cam, W, H);
  const mid = pt(limb.clone().lerp(EARTH, 0.5), cam, W, H);
  const warm = smooth((t - tFace + 0.3) / 0.6) * (1 - smooth((t - tWalk) / 0.8));     // sunlight landing on us
  const threadO = open;
  const d = HOOK_CAM.pos.length(), rr = d / Math.sqrt(d * d - 1);
  const rimP = pt(new THREE.Vector3(0, rr, 0), HOOK_CAM, W, H), cP = pt(new THREE.Vector3(), HOOK_CAM, W, H);
  const rDisk = Math.abs(cP.y - rimP.y), vid = rDisk * 1024 / 483;
  const real = smooth((t - tHome - 0.4) / 1.4);
  const fadeIn = smooth(t / 0.5);
  const earthP = pt(EARTH, cam, W, H);

  if (!tex || !earthTex) return null;
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: 1.0}}>
        <SceneBg color={P.BG} />
        <RigS cam={cam} />
        <Sky geo={sky} o={0.55} />
        <ambientLight intensity={0.03} />
        <pointLight position={[0, 0, 0]} intensity={40} distance={0} decay={2} color="#fff1dc" />
        <Halo o={(1 - home) * fadeIn} from={cam.pos} />
        <Sun tex={tex} open={open} facing={FACING} t={t} spin={SPIN * (t - tEnd)} faceTo={HOOK_CAM.pos} layers={0.6 * open} glass={0.18 * open} />
        <Thread n={WALK_HOPS} o={threadO} W={W} H={H} facing={FACING} ink={P.INK} u={u} />
        <Glow pos={new THREE.Vector3()} scale={0.9} color="#fff4d0" o={0.8 * threadO} />
        <mesh position={EARTH} rotation={[0.2, 2.4 + (t - tEnd) * 0.05, 0.4]}>
          <sphereGeometry args={[0.052, 64, 48]} />
          <meshStandardMaterial map={earthTex} roughness={0.9} metalness={0} />
        </mesh>
        <Glow pos={EARTH} scale={0.5} color="#ffe2a8" o={0.9 * warm} />
        <Seg a={limb} b={EARTH} k={ray} o={0.85 * rayO} color="#ffe2a8" W={W} H={H} width={(2.6 + 3 * warm) * u} additive />
        {ray > 0 && ray < 1 && <Glow pos={limb.clone().lerp(EARTH, ray)} scale={0.22} color="#fff2c8" o={rayO} />}
      </ThreeCanvas>
      {real > 0.003 && (
        <Img src={staticFile('sa_sdo0.png')}
          style={{position: 'absolute', left: cP.x - vid / 2, top: cP.y - vid / 2, width: vid, height: vid, opacity: real, mixBlendMode: 'lighten'}} />
      )}
      <Label x={earthP.x} y={earthP.y + 70 * u} text="you" o={warm} color={P.INK} u={u} size={40} align="center" />
      <Label x={sp.x + 260 * u} y={sp.y - 300 * u} text="set off before the pyramids" o={smooth((t - tPyr + 0.2) / 0.4) * open} color={P.INK} u={u} size={44} />
      <Label x={mid.x} y={mid.y - 92 * u} text="8 MINUTES" o={smooth((t - tEight + 0.05) / 0.3) * (1 - smooth((t - tHome) / 0.8))} color={P.INK} u={u} size={62} align="center" />
      <Label x={sp.x} y={sp.y + 330 * u} text="THOUSANDS OF YEARS" o={smooth((t - tThou + 0.05) / 0.3) * (1 - smooth((t - tHome) / 0.8))} color={P.AMBER} u={u} size={62} align="center" />
      <Note text="NASA SDO · real Sun · time-lapse" o={real} P={P} u={u} />
      <Note text="Not to scale" o={fadeIn * (1 - smooth((t - tHome) / 0.6))} P={P} u={u} />
    </AbsoluteFill>
  );
};
