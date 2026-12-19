/** tv_4k: the living room (one world, one comp; props.shot picks the move).
 * hook   0:00 already moving: slow dolly from behind the sofa toward the glowing TV; ~4.3-5.2 s the floor flashes the
 *        4K zone (payoff, unexplained); "box promised": the sticker; "wrong": ROSE stamp + light hit; "never makes it":
 *        a lens on the TV's real pixels, each 1.61-pixel hole blending them (what the eye keeps from the sofa); then the
 *        camera rises over the room and the iris closes on the TV (Manim opens on the 2D plan).
 * net    side-on cutaway: the net cast from the sofa eye; holes drawn huge but at the true ratio (a hole = 1.61 drawn
 *        pixels from the sofa); two dots in one hole fuse; a second eye at the 4K line gets one hole per pixel; the lens
 *        shows the real pixels with the real 1.61-pixel holes swallowing them.
 * walk   POV from the sofa toward the TV, one hole outline shrinking on the screen; the 4K line glows on the floor at
 *        1.71 m; "Cross": hole = pixel, the lens sharpens (hit); crane up to the floor heatmap; iris closes on the zone.
 * ending pull out to the opening framing seen differently: net from the sofa, the 4K zone by the TV, 8 MILLION SENT /
 *        3 MILLION SEEN, then hold. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {LABEL, Px} from './tv4k_common';
import {Cam, ShotProps, cue, useT} from '../lib';
import {Big, EYE, HoleOnScreen, Lines, screenPt, Iris, Lens, LightHit, Net, Note, Pal, Room, RoomEnv, RigN, S_Z, SEAT, SOFA, SceneBgColor, ScreenGrid, Sticker, TV55,
  Tag, TvGlow, Zone, d4k, lerp, mixCam, pal, projectN, pxWorld, shake, shakeCam, smooth, smoother, tvSize, usePhotos, usePx} from './tv4k_common';

const PXD = TV55.w / 32;                              // drawn pixel (NOT TO SCALE): 32 across the screen
const holeAt = (d: number) => PXD * 1.61 * d / SEAT;  // a hole's landing width at distance d (1.61 px from the sofa, 1 px at the 4K line)
const SCREEN_C = new THREE.Vector3(0, tvSize().cy, S_Z);
const TV_COL = '#b4a2b8';
const look = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const cam = (pos: THREE.Vector3, at: THREE.Vector3, fov: number): Cam => ({pos, look: at, fov});

/** Opening framing (also the ending's last frame): behind the sofa, big glowing TV, sofa in the foreground. */
export const OPEN_A = cam(look(0.62, 1.68, 5.15), look(0.04, 0.68, S_Z), 34);
const OPEN_B = cam(look(0.42, 1.58, 4.65), look(0.0, 0.7, S_Z), 34);
const TOP = cam(look(0.0, 7.2, 2.35), look(0.0, 0.0, 2.2), 40);

export const Tv4kRoom: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height;
  const tex = usePhotos(['tv4k_frame.jpg']);
  const px = usePx();
  const shot = (p.shot as string) ?? 'hook';
  const s = shot === 'net' ? netShot(p, t, P) : shot === 'walk' ? walkShot(p, t, P) : shot === 'ending' ? endShot(p, t, P)
    : shot === 'magnifier' ? magShot(p, t, P, px) : shot === 'matters' ? mattersShot(p, t, P, tex?.['tv4k_frame.jpg']) : hookShot(p, t, P);
  const c = s.cam;
  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2}} shadows={{type: THREE.PCFSoftShadowMap}}>
        <SceneBgColor color="#06080d" />
        <RoomEnv tvCol={TV_COL} />
        <RigN cam={c} />
        <Room P={P} frame={tex?.['tv4k_frame.jpg']} scale={s.scale ?? 1} lamp={s.lamp ?? 1} tvBright={s.bright ?? 1} screenOverride={s.screen} />
        <TvGlow col={TV_COL} scale={s.scale ?? 1} o={s.bright ?? 1} />
        {s.three}
      </ThreeCanvas>
      {s.hud(c, px)}
    </AbsoluteFill>
  );
};

type S = {cam: Cam; three: React.ReactNode; hud: (c: Cam, px: ReturnType<typeof usePx>) => React.ReactNode; scale?: number; lamp?: number;
  bright?: number; screen?: React.ReactNode};

// ------------------------------------------------------------------ hook (+ the case rise)
function hookShot(p: ShotProps, t: number, P: Pal): S {
  const W = p.width, H = p.height, T = p.dur;
  const c = (w: string, k = 1, sec = 'hook') => cue(p, w, k, sec);
  const tBox = c('box'), tWrong = c('wrong'), tNever = c('never'), tHere = c("Here's", 1, 'case');
  let k = mixCam(OPEN_A, OPEN_B, smooth(t / 12));
  k = mixCam(k, TOP, smoother((t - tHere + 1.6) / 2.4));
  k = shakeCam(k, shake(t, tWrong, 0.02));
  const flash = smooth((t - 4.25) / 0.25) * (1 - smooth((t - 4.95) / 0.3));          // <= 1 s payoff flash
  const zoneTop = smooth((t - tHere + 0.6) / 0.8);                                     // faint zone as the plan forms
  const lensO = smooth((t - tNever + 1.1) / 0.5) * (1 - smooth((t - tHere + 1.8) / 0.5));
  const merge = smoother((t - tNever + 0.2) / 1.4);
  const iris = (t - (T - 0.55)) / 1.1;                                                 // closes by the shot's end
  return {
    cam: k,
    three: <Zone fill={Math.max(flash * 1.1, 0.5 * zoneTop)} edge={Math.max(flash, 0.6 * zoneTop)} fall={flash * 0.8} col={P.AMBER} />,
    hud: (cm, px) => {
      const a = projectN(px ? pxWorld(px) : SCREEN_C, cm, W, H), tvp = projectN(SCREEN_C, cm, W, H);
      return <>
        <Sticker o={smooth((t - tBox + 0.2) / 0.45) * (1 - smooth((t - tNever + 1.3) / 0.4))} stamp={(t - tWrong + 0.05) / 0.28} W={W} P={P} x={470} y={300} />
        <LightHit t={t} t0={tWrong} x={470 * W / 1920} y={310 * W / 1920} color={P.ROSE} W={W} H={H} />
        <Lens px={px} x={1480 * W / 1920} y={420 * W / 1920} r={250 * W / 1920} o={lensO} n={13} hole={1.61} holes={0.75 * merge} merge={merge} P={P} W={W}
          ax={a.x} ay={a.y} label={merge > 0.5 ? 'what reaches you' : 'the real pixels'} sub="from 9 ft" />
        <Note text="55-inch TV, 9 ft away" o={smooth((t - 0.3) / 0.6) * (1 - smooth((t - tHere + 1.6) / 0.5))} P={P} W={W} />
        <Iris a={iris} x={tvp.x} y={tvp.y} W={W} H={H} P={P} />
      </>;
    },
  };
}

// ------------------------------------------------------------------ net (side-on cutaway)
const NET_W = cam(look(3.05, 1.55, 1.75), look(-0.15, 0.95, 1.72), 42);
const NET_SCREEN = cam(look(1.15, 1.2, 1.55), look(0.0, 1.0, S_Z), 34);
const NET_SOFA = cam(look(2.55, 1.4, 2.25), look(-0.1, 0.98, 1.4), 40);
function netShot(p: ShotProps, t: number, P: Pal): S {
  const W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'net');
  const tNet = c('net'), tTwo = c('Two'), tMelt = c('melt'), tNear = c('Near'), tGrow = c('grow'), tBy = c('By'), tSwallow = c('swallow');
  let k = mixCam(NET_W, NET_SCREEN, smoother((t - tTwo + 0.6) / 1.4));
  k = mixCam(k, NET_W, smoother((t - tNear + 0.3) / 1.4));
  k = mixCam(k, NET_SOFA, smoother((t - tBy + 0.8) / 1.6));
  const reach = (t - tNet + 0.2) / 1.6;
  const near = smooth((t - tNear) / 0.7);
  const NEAR_EYE = new THREE.Vector3(0.0, 1.06, S_Z + d4k());
  const nearReach = (t - tNear - 0.2) / 1.2;
  const sofaO = 1 - 0.75 * near * (1 - smooth((t - tGrow + 0.3) / 0.8));
  const pixO = smooth((t - tNear + 0.2) / 0.6);
  // two dots inside one hole (drawn huge): they slide together and fuse
  const fuse = smoother((t - tMelt + 0.3) / 0.9);
  const dotsO = smooth((t - tTwo + 0.2) / 0.4) * (1 - smooth((t - tNear + 0.4) / 0.4));
  const hc = new THREE.Vector3(holeAt(SEAT) * 0.5, tvSize().cy + holeAt(SEAT) * 0.5, S_Z + 0.006);
  const dx = holeAt(SEAT) * 0.26 * (1 - fuse);
  const lensO = smooth((t - tBy + 0.2) / 0.5);
  const merge = smoother((t - tSwallow + 0.1) / 1.2);
  return {
    cam: k,
    three: <>
      <Net eye={EYE} hole={holeAt(SEAT)} reach={reach} o={sofaO} col={P.AMBER} W={W} H={H} />
      {near > 0.01 && <Net eye={NEAR_EYE} hole={holeAt(d4k())} reach={nearReach} o={near * (1 - smooth((t - tGrow + 0.3) / 0.8))} col={P.AMBER} W={W} H={H} slices={[0.5]} rays={0.8} />}
      <ScreenGrid cell={PXD} o={0.55 * pixO} col={P.ICE} W={W} H={H} width={1.2} />
      <EyeDot at={EYE} o={smooth((t - tNet + 0.4) / 0.4)} col={P.AMBER} />
      <EyeDot at={NEAR_EYE} o={near * (1 - smooth((t - tGrow + 0.3) / 0.8))} col={P.AMBER} />
      {dotsO > 0.01 && [-1, 1].map((sg) => <group key={sg} position={[hc.x + sg * dx, hc.y, hc.z]}>
        <mesh renderOrder={12}><circleGeometry args={[holeAt(SEAT) * (0.3 + 0.06 * fuse), 40]} /><meshBasicMaterial color="#05070c" transparent opacity={0.85 * dotsO} toneMapped={false} depthWrite={false} /></mesh>
        <mesh renderOrder={13} position={[0, 0, 0.001]}><circleGeometry args={[holeAt(SEAT) * (0.22 + 0.06 * fuse), 40]} /><meshBasicMaterial color={P.ICE} transparent opacity={dotsO} toneMapped={false} depthWrite={false} /></mesh>
      </group>)}
    </>,
    hud: (cm, px) => {
      const a = projectN(px ? pxWorld(px) : SCREEN_C, cm, W, H);
      return <>
        <Tag at={EYE} cam={cm} W={W} H={H} text="your eye" o={smooth((t - tNet) / 0.5) * (1 - smooth((t - tTwo + 0.6) / 0.4))} side="u" P={P} color={P.AMBER} />
        <Tag at={screenTop()} cam={cm} W={W} H={H} text="each hole: the smallest angle you can see" o={smooth((t - c('Each')) / 0.5) * (1 - smooth((t - tTwo + 0.6) / 0.4))} side="u" P={P} />
        <Tag at={new THREE.Vector3(0, 1.12, S_Z + d4k())} cam={cm} W={W} H={H} text="here: one hole = one pixel" o={near * (1 - smooth((t - tGrow + 0.3) / 0.6))} side="d" P={P} color={P.AMBER} />
        <Tag at={new THREE.Vector3(-TV55.w / 2, tvSize().cy - TV55.h / 2 - 0.02, S_Z)} cam={cm} W={W} H={H} text="pixels" o={pixO * (1 - smooth((t - tBy + 0.6) / 0.4))} side="d" P={P} color={P.ICE} />
        <Lens px={px} x={560 * W / 1920} y={340 * W / 1920} r={250 * W / 1920} o={lensO} n={11} hole={1.61} holes={1} merge={merge} P={P} W={W} ax={a.x} ay={a.y}
          label="real pixels, real holes" sub="one hole = 1.6 pixels wide, from the sofa" />
        <Note text="NOT TO SCALE: real holes are 1/94 of a degree" o={smooth((t - tNet) / 0.6) * (1 - smooth((t - tBy + 0.4) / 0.4))} P={P} W={W} />
      </>;
    },
  };
}
const holeRays = (e: THREE.Vector3, c: THREE.Vector3, h: number) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].flatMap(([a, b]) => [e.clone(), new THREE.Vector3(c.x + a * h / 2, c.y + b * h / 2, c.z)]);
const screenTop = () => new THREE.Vector3(0.25, tvSize().cy + TV55.h / 2 + 0.02, S_Z);
const EyeDot: React.FC<{at: THREE.Vector3; o: number; col: string}> = ({at, o, col}) => o < 0.01 ? null : (
  <mesh position={at} renderOrder={13}><sphereGeometry args={[0.015, 24, 16]} /><meshBasicMaterial color={col} transparent opacity={o} toneMapped={false} /></mesh>
);

// ------------------------------------------------------------------ walk (POV to the 4K line, then the heatmap)
const ZONE_CRANE = cam(look(1.55, 4.6, 5.25), look(0.0, 0.0, 1.75), 40);
function walkShot(p: ShotProps, t: number, P: Pal): S {
  const W = p.width, H = p.height, T = p.dur;
  const c = (w: string, k = 1) => cue(p, w, k, 'walk');
  const tWalk = c('walk'), tFive = c('five'), tCross = c('Cross'), tSmall = c('small'), tSofa = c('sofa');
  // eye distance from the screen: sofa -> just short of the line -> across it
  let d = SEAT;
  d = lerp(d, 2.05, smoother((t - tWalk + 0.2) / (tFive - tWalk - 0.4)));
  d = lerp(d, d4k() + 0.02, smoother((t - tFive + 0.3) / 1.3));
  d = lerp(d, 1.32, smoother((t - tCross + 0.1) / 1.0));
  const bob = 0.012 * Math.sin(t * 5.2) * smooth((t - tWalk) / 0.5) * (1 - smooth((t - tCross - 1.2) / 0.5));
  const eyeP = new THREE.Vector3(0.0, 1.12 + bob, S_Z + d);   // the walking viewer's eye; the camera trails it
  const pov = cam(eyeP.clone().add(new THREE.Vector3(0.6, 0.48, 1.15)), new THREE.Vector3(-0.05, 0.62, S_Z + d * 0.42), 44);
  let k = mixCam(pov, ZONE_CRANE, smoother((t - tSmall + 1.5) / 2.2));
  k = shakeCam(k, shake(t, tCross, 0.015));
  const hole = holeAt(d);
  const hcU = 0.5 + PXD * 2.5 / TV55.w, hcV = 0.5 - PXD * 1.5 / TV55.h, hc = screenPt(hcU, hcV);
  const holeO = smooth((t - c('holes') + 0.2) / 0.5) * (1 - smooth((t - tSmall + 1.6) / 0.5));
  const line = smooth((t - tFive + 0.2) / 0.6);
  const zone = smooth((t - tSmall + 0.4) / 0.9);
  const lensO = smooth((t - tCross + 0.3) / 0.4) * (1 - smooth((t - tSmall + 1.7) / 0.4));
  const hp = 1.61 * d / SEAT;
  const iris = (t - (T - 0.55)) / 1.1;
  return {
    cam: k,
    three: <>
      <ScreenGrid cell={PXD} o={0.4 * holeO} col={P.ICE} W={W} H={H} width={1.1} />
      <HoleOnScreen u={hcU} v={hcV} size={hole} o={holeO} col={P.AMBER} W={W} H={H} />
      <Zone fill={zone} edge={Math.max(line, zone)} fall={zone} col={P.AMBER} />
      <EyeDot at={eyeP} o={1 - smooth((t - tSmall + 1.6) / 0.5)} col={P.AMBER} />
      <Lines pairs={[eyeP, new THREE.Vector3(eyeP.x, 0.01, eyeP.z)]} color={P.AMBER} width={1.6 * W / 1920} o={0.6 * (1 - smooth((t - tSmall + 1.6) / 0.5))} W={W} H={H} />
      <Lines pairs={holeRays(eyeP, hc, hole)} color={P.AMBER} width={1.4 * W / 1920} o={0.45 * holeO} W={W} H={H} />
    </>,
    hud: (cm, px) => {
      const zc = projectN(new THREE.Vector3(0, 0, S_Z + d4k() * 0.55), cm, W, H);
      return <>
        <Tag at={new THREE.Vector3(d4k() * Math.sin(0.7), 0.0, S_Z + d4k() * Math.cos(0.7))} cam={cm} W={W} H={H} text="5.5 ft" o={line * (1 - smooth((t - tCross + 0.2) / 0.3)) + zone} side="r" P={P} color={P.AMBER} />
        <Tag at={new THREE.Vector3(0.55, 0.0, S_Z + 0.6)} cam={cm} W={W} H={H} text="4K zone" o={zone} side="r" P={P} color={P.AMBER} />
        <Tag at={new THREE.Vector3(-0.6, 0.95, (SOFA.zf + SOFA.zb) / 2)} cam={cm} W={W} H={H} text="your sofa: 1 m past the line" o={smooth((t - tSofa + 0.2) / 0.5)} side="u" P={P} />
        <Lens px={px} x={1500 * W / 1920} y={380 * W / 1920} r={220 * W / 1920} o={lensO} n={9} hole={Math.max(1, hp)} holes={1} merge={1 - smooth((t - tCross) / 0.8)} P={P} W={W}
          label={t > tCross + 0.4 ? 'every pixel: its own hole' : ''} />
        <LightHit t={t} t0={tCross} x={W / 2} y={H * 0.72} color={P.AMBER} W={W} H={H} />
        <Note text="NOT TO SCALE: real holes are 1/94 of a degree" o={holeO} P={P} W={W} />
        <Iris a={iris} x={zc.x} y={zc.y} W={W} H={H} P={P} />
      </>;
    },
  };
}

// ------------------------------------------------------------------ ending (pull out, the whole picture)
const END_A = cam(look(0.35, 1.08, 1.35), look(0.0, 1.0, S_Z), 40);
function endShot(p: ShotProps, t: number, P: Pal): S {
  const W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'ending');
  const tBack = c('Back'), tSends = c('sends'), tKeeps = c('keeps'), tFrom = c('From');
  const k = mixCam(END_A, OPEN_A, smoother((t - tBack + 0.2) / 4.2));
  const net = (t - tBack - 1.2) / 2.2;
  const zone = smooth((t - tBack - 2.0) / 1.2);
  const sent = smooth((t - tSends + 0.2) / 0.5), seen = smooth((t - tKeeps + 0.2) / 0.5);
  const count = (a: number, b: number, k2: number) => Math.round(lerp(a, b, smoother(k2)));
  return {
    cam: k,
    three: <>
      <Net eye={EYE} hole={holeAt(SEAT)} reach={net} o={0.75} col={P.AMBER} W={W} H={H} land={0.6} />
      <Zone fill={zone} edge={zone} fall={0.7 * zone} col={P.AMBER} />
      <EyeDot at={EYE} o={smooth((t - tBack - 1.0) / 0.4)} col={P.AMBER} />
    </>,
    hud: (cm) => <>
      <Big at={new THREE.Vector3(0, tvSize().cy + TV55.h / 2 + 0.2, S_Z)} cam={cm} W={W} H={H} text={`${count(0, 8, (t - tSends) / 0.8)} MILLION`} sub="pixels sent" o={sent} color={P.ICE} size={70} P={P} />
      <Big at={EYE.clone().add(new THREE.Vector3(-0.42, 0.4, 0))} cam={cm} W={W} H={H} text={`${count(0, 3, (t - tKeeps) / 0.8)} MILLION`} sub="detail you see" o={seen} color={P.AMBER} size={70} P={P} />
      <Note text="NOT TO SCALE: real holes are 1/94 of a degree" o={smooth((t - tBack - 1.2) / 0.6) * (1 - smooth((t - tFrom) / 0.6))} P={P} W={W} />
    </>,
  };
}

// ------------------------------------------------------------------ magnifier (walk up to the screen, the real pixels, back)
const SOFA_POV = cam(look(0.3, 1.42, 4.35), look(0.2, 0.9, S_Z), 36);   // just behind the sofa eye, the sofa backs in the foreground
const PIX_MM = TV55.w / 3840 * 1000;                     // 0.317 mm
const NEAR_D = 0.30;                                      // "walk right up": 30 cm
function magShot(p: ShotProps, t: number, P: Pal, px: Px | null): S {
  const W = p.width, H = p.height, T = p.dur, u = W / 1920;
  const c = (w: string, k = 1) => cue(p, w, k, 'magnifier');
  const tWalk = c('Walk'), tThere = c('there'), tTiny = c('Tiny'), tThird = c('third'), tStep = c('Step'), tMelt = c('melt'),
    tPix = c('pixels'), tHow = c('How');
  const tgt = px ? pxWorld(px) : SCREEN_C;
  const CLOSE = cam(tgt.clone().add(new THREE.Vector3(0.045, 0.02, NEAR_D)), tgt.clone(), 34);
  let k = mixCam(SOFA_POV, CLOSE, smoother((t - tWalk + 0.1) / 1.8));
  k = mixCam(k, SOFA_POV, smoother((t - tStep + 0.05) / 1.7));
  k = mixCam(k, cam(look(0.35, 1.6, 5.15), look(0.0, 0.92, S_Z), 36), smoother((t - tHow + 1.2) / 2.4));
  const lensO = smooth((t - tThere + 0.15) / 0.45);
  const merge = smoother((t - tMelt + 0.35) / 1.0);
  const LX = 1500 * u, LY = 370 * u, LR = 225 * u, N = 11;
  const pinO = smooth((t - tTiny + 0.1) / 0.4) * (1 - smooth((t - tStep + 0.2) / 0.4));
  const sameO = smooth((t - tPix + 0.1) / 0.4);
  const lesson = smooth((t - tHow + 0.2) / 0.5);
  const iris = (t - (T - 0.55)) / 1.1;
  const sz = 2 * LR / N;   // one real pixel inside the lens
  return {
    cam: k,
    three: null,
    hud: (cm, pxx) => {
      const a = projectN(tgt, cm, W, H);
      return <>
        <div style={{position: 'absolute', left: LX - 430 * u, top: LY - 380 * u, width: 860 * u, height: 860 * u, borderRadius: '50%', pointerEvents: 'none',
          opacity: lensO * (1 - smooth((t - tStep - 0.3) / 0.8)), background: 'radial-gradient(circle, rgba(5,8,16,0.82) 30%, rgba(5,8,16,0.5) 52%, transparent 70%)'}} />
        <Lens px={pxx} x={LX} y={LY} r={LR} o={lensO} n={N} hole={1.61} holes={0} merge={merge} P={P} W={W} ax={a.x} ay={a.y}
          label={merge > 0.5 ? 'from the sofa' : 'the real pixels'} sub={merge > 0.5 ? 'the same pixels, blended' : '30 cm from the screen'} />
        {pinO > 0.01 && <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity: pinO, pointerEvents: 'none'}}>
          <rect x={LX} y={LY} width={sz} height={sz} fill="none" stroke={P.ICE} strokeWidth={4 * u} style={{filter: `drop-shadow(0 0 ${6 * u}px ${P.ICE})`}} />
          <line x1={LX + sz / 2} y1={LY + sz + 6 * u} x2={LX + sz / 2} y2={LY + sz + 40 * u} stroke={P.ICE} strokeWidth={2 * u} />
          <rect x={LX + sz / 2 - 92 * u} y={LY + sz + 40 * u} width={184 * u} height={50 * u} rx={25 * u} fill="rgba(8,12,22,0.82)" />
          <text x={LX + sz / 2} y={LY + sz + 75 * u} textAnchor="middle" fontFamily={LABEL} fontWeight={600} fontSize={30 * u} letterSpacing={2 * u} fill={P.ICE}>{PIX_MM.toFixed(2)} mm</text>
        </svg>}
        <Same o={sameO * (1 - lesson)} x={LX} y={LY - LR - 52 * u} P={P} W={W} />
        <Lesson o={lesson} P={P} W={W} />
        <Iris a={iris} x={LX} y={LY} W={W} H={H} P={P} />
      </>;
    },
  };
}
const Same: React.FC<{o: number; x: number; y: number; P: Pal; W: number}> = ({o, x, y, P, W}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', opacity: o, fontFamily: LABEL, fontWeight: 600, fontSize: 26 * W / 1920,
    letterSpacing: 4 * W / 1920, color: P.ICE, textTransform: 'uppercase', whiteSpace: 'nowrap', textShadow: '0 0 12px #000'}}>same pixels: still {PIX_MM.toFixed(2)} mm</div>
);
/** "How big they look to you": the same pixel from 30 cm and from 9 ft, as the wedge of view it fills (9x narrower). */
const Lesson: React.FC<{o: number; P: Pal; W: number}> = ({o, P, W}) => {
  if (o <= 0.01) return null;
  const u = W / 1920, x0 = 110 * u, wd = 470 * u, sq = 46 * u, ratio = SEAT / NEAR_D;
  const row = (y: number, dist: number, lab: string, k: number) => {
    const ex = x0 + 40 * u, px0 = ex + dist, a = Math.atan((sq / 2) / dist) * 180 / Math.PI;
    return <g key={lab} opacity={smooth(k)}>
      <polygon points={`${ex},${y} ${px0},${y - sq / 2} ${px0},${y + sq / 2}`} fill={P.AMBER} opacity={0.22} />
      <line x1={ex} y1={y} x2={px0} y2={y - sq / 2} stroke={P.AMBER} strokeWidth={2 * u} />
      <line x1={ex} y1={y} x2={px0} y2={y + sq / 2} stroke={P.AMBER} strokeWidth={2 * u} />
      <circle cx={ex} cy={y} r={9 * u} fill={P.INK} />
      <rect x={px0} y={y - sq / 2} width={sq * 0.6} height={sq} fill={P.ICE} />
      <text x={ex - 4 * u} y={y - 34 * u} fontFamily={LABEL} fontWeight={600} fontSize={24 * u} letterSpacing={3 * u} fill={P.INK} style={{textTransform: 'uppercase'}}>{lab}</text>
      <text x={ex + 18 * u} y={y + 8 * u + (a > 10 ? 50 * u : 34 * u)} fontFamily={LABEL} fontWeight={600} fontSize={20 * u} letterSpacing={2 * u} fill={P.AMBER}>{a > 10 ? 'wide angle' : 'tiny angle'}</text>
    </g>;
  };
  return <svg style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', opacity: o, pointerEvents: 'none'}}>
    <rect x={x0 - 30 * u} y={230 * u} width={wd + 120 * u} height={430 * u} rx={22 * u} fill="rgba(8,12,22,0.78)" stroke="#2A3A5C" strokeWidth={2 * u} />
    {row(350 * u, wd / ratio, '30 cm away', 1)}
    {row(540 * u, wd, '9 ft away', 1)}
    <text x={x0 + wd / 2 + 30 * u} y={630 * u} textAnchor="middle" fontFamily={LABEL} fontWeight={600} fontSize={22 * u} letterSpacing={3 * u} fill={P.DIM}
      style={{textTransform: 'uppercase'}}>same pixel · about 9× smaller angle</text>
  </svg>;
};

// ------------------------------------------------------------------ matters (55 -> 75 inch, the line moves back; the night sky)
const S75 = 75 / 55;
const MAT_POV = cam(look(0.55, 1.6, 5.0), look(0.0, 0.88, S_Z), 36);
const MAT_CRANE = cam(look(-1.95, 4.3, 5.25), look(0.1, 0.45, 1.5), 44);   // lamp side is +x: crane from -x
const MAT_FAR = cam(look(-0.45, 1.78, 5.45), look(0.0, 0.92, S_Z), 40);
let _sky: THREE.Texture | null = null;
/** A drawn night sky (not a photo): true-black space, a faint band of stars, bright points, a black ridge line. */
const skyTex = () => {
  if (_sky) return _sky;
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1152;
  const g = c.getContext('2d')!;
  let seed = 7;
  const R = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 1152);
  const hz = g.createLinearGradient(0, 760, 0, 1000); hz.addColorStop(0, 'rgba(0,0,0,0)'); hz.addColorStop(1, 'rgba(26,34,70,0.55)');
  g.fillStyle = hz; g.fillRect(0, 760, 2048, 240);
  for (let i = 0; i < 260; i++) {   // the band: soft clouds along a diagonal
    const f = R(), x = f * 2048, y = 980 - f * 820 + (R() - 0.5) * 160, r = 40 + R() * 110;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(120,135,190,0.05)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  for (let i = 0; i < 3200; i++) {
    const band = R() < 0.55, f = R();
    const x = band ? f * 2048 : R() * 2048, y = band ? 980 - f * 820 + (R() - 0.5) * 220 : R() * 1000;
    const m = Math.pow(R(), 3.2), r = 0.9 + 2.6 * m, a = 0.35 + 0.65 * Math.min(1, m * 2.2);
    const tint = R(); g.fillStyle = tint < 0.15 ? `rgba(255,220,190,${a})` : tint < 0.3 ? `rgba(190,210,255,${a})` : `rgba(255,255,255,${a})`;
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    if (m > 0.55) { const gr = g.createRadialGradient(x, y, 0, x, y, r * 7); gr.addColorStop(0, 'rgba(220,230,255,0.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr; g.fillRect(x - r * 7, y - r * 7, r * 14, r * 14); }
  }
  g.fillStyle = '#000'; g.beginPath(); g.moveTo(0, 1152);    // ridge
  for (let x = 0; x <= 2048; x += 16) g.lineTo(x, 945 + 55 * Math.sin(x / 260) + 30 * Math.sin(x / 97 + 1.3) + 12 * Math.sin(x / 31));
  g.lineTo(2048, 1152); g.closePath(); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
  _sky = t; return t;
};
function mattersShot(p: ShotProps, t: number, P: Pal, frame?: THREE.Texture): S {
  const W = p.width, H = p.height;
  const c = (w: string, k = 1) => cue(p, w, k, 'matters');
  const tSize = c('Size'), tBigger = c('bigger'), tMoves = c('moves'), tSeventy = c('seventyfive'), tContrast = c('contrast'),
    tDeep = c('Deep'), tBright = c('bright'), tBlur = c('blur'), tNight = c('night');
  let k = mixCam(MAT_POV, cam(MAT_POV.pos.clone().add(new THREE.Vector3(-0.1, -0.04, -0.3)), MAT_POV.look, 36), smooth(t / 3.2));
  k = mixCam(k, MAT_CRANE, smoother((t - tSize + 0.5) / 2.0));
  k = mixCam(k, MAT_POV, smoother((t - tContrast + 0.2) / 1.7));
  k = mixCam(k, MAT_FAR, smoother((t - tBlur + 0.4) / 3.6));
  const grow = smoother((t - tBigger + 0.1) / 1.4);
  const sc = lerp(1, S75, grow);
  const lineSc = lerp(1, S75, smoother((t - tMoves + 0.1) / 1.6));
  const zoneO = smooth((t - tSize + 0.2) / 0.6) * (1 - smooth((t - tContrast + 0.1) / 0.6));
  const sky = smooth((t - tContrast - 0.3) / 0.8);
  const s = tvSize(sc);
  const screen = <>
    {frame && <mesh position={[0, s.cy, S_Z + 0.0005]} renderOrder={1}><planeGeometry args={[s.w, s.h]} />
      <meshBasicMaterial map={frame} color={new THREE.Color(0.94, 0.94, 0.94)} toneMapped={false} /></mesh>}
    {sky > 0.001 && <mesh position={[0, s.cy, S_Z + 0.0008]} renderOrder={2}><planeGeometry args={[s.w, s.h]} />
      <meshBasicMaterial map={skyTex()} transparent opacity={sky} toneMapped={false} depthWrite={false} /></mesh>}
  </>;
  const lineAt = (sca: number) => new THREE.Vector3(d4k(sca) * Math.sin(0.62), 0.0, S_Z + d4k(sca) * Math.cos(0.62));
  return {
    cam: k, scale: sc, screen, bright: lerp(1, 0.42, sky), lamp: lerp(1, 0.75, sky),
    three: <Zone scale={lineSc} fill={0.75 * zoneO} edge={zoneO} fall={0.5 * zoneO} col={P.AMBER} />,
    hud: (cm) => <>
      <Tag at={new THREE.Vector3(s.w / 2 + 0.02, s.cy + s.h / 2 - 0.05, S_Z)} cam={cm} W={W} H={H} text={grow > 0.5 ? '75-inch' : '55-inch'}
        o={smooth((t - tSize + 0.3) / 0.5) * (1 - smooth((t - tContrast + 0.3) / 0.5))} side="r" P={P} color={P.ICE} />
      <Tag at={lineAt(lineSc)} cam={cm} W={W} H={H} text={lineSc > 1.2 ? '4K line: 7.5 ft' : '4K line: 5.5 ft'}
        o={zoneO * (1 - 0.6 * smooth((t - tMoves) / 0.3) * (1 - smooth((t - tSeventy + 0.6) / 0.4)))} side="r" P={P} color={P.AMBER} />
      <Tag at={new THREE.Vector3(-0.6, 0.95, (SOFA.zf + SOFA.zb) / 2)} cam={cm} W={W} H={H} text="same sofa, same spot"
        o={smooth((t - tBigger + 0.2) / 0.5) * (1 - smooth((t - tContrast + 0.3) / 0.5))} side="u" P={P} />
      <Tag at={screenPt(0.2, 0.25, sc)} cam={cm} W={W} H={H} text="deep black" o={smooth((t - tDeep + 0.1) / 0.4) * (1 - smooth((t - tNight - 0.4) / 0.6))} side="l" P={P} />
      <Tag at={screenPt(0.62, 0.38, sc)} cam={cm} W={W} H={H} text="bright highlights" o={smooth((t - tBright + 0.1) / 0.4) * (1 - smooth((t - tNight - 0.4) / 0.6))} side="r" P={P} color={P.AMBER} />
      <Note text="Night sky: drawn, not a photo" o={sky} P={P} W={W} />
    </>,
  };
}
