/** gravity_tunnel 6:43–end: the whole picture. The cut-away Earth with tunnels drawn across both rock faces, the
 * through-centre tunnel and the satellite on the orbit-clock, all on one clock. The camera pulls back; on "So dig a
 * hole..." every traveller starts from its mouth together and on "Forty-two minutes" all arrive at once; then hold. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Rig, ShotProps, Stars, cue, project, ramp, useStars, useT, win} from '../lib';
import {
  Backdrop, Bore, Cover, Earth, Glow, Label, Note, OrbitClock, Pose, R, RR, Satellite, SANS, Shock, TRIP, Timer, Traveller,
  breathe, poseAt, poseCam, ringPt, theta, travY, useTex,
} from './gravity_tunnel_common';

const D2R = Math.PI / 180;
const onA = (deg: number) => new THREE.Vector3(R * Math.cos(deg * D2R), R * Math.sin(deg * D2R), 0.006);   // face z=0, x>0
const onB = (deg: number) => new THREE.Vector3(0.006, R * Math.sin(deg * D2R), R * Math.cos(deg * D2R));   // face x=0, z>0
const FACE_CHORDS: [THREE.Vector3, THREE.Vector3][] = [
  [onA(72), onA(-18)], [onA(38), onA(-74)], [onA(84), onA(26)], [onA(-40), onA(-86)],
  [onB(62), onB(-48)], [onB(16), onB(-82)], [onB(86), onB(40)],
];

export const GravityTunnelFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const u = p.width / 1920, W = p.width, H = p.height;
  const pal = p.palette, LIME = pal.LIME ?? '#C6F432', ICE = pal.ICE ?? '#6FD3FF', INK = pal.INK ?? '#E6EAED', DIM = pal.DIM ?? '#7D8A94';
  const c = (w: string, k = 1) => cue(p, w, k, 'finale');
  const stars = useStars(1800, 300, 11);
  const land = useTex('gt_land.png');

  const tGrav = c('gravity'), tSpring = c('spring'), tAny = c('Any'), tSo = c('So'), tJump = c('jump'), tFT = c('Forty-two');
  const rate = TRIP / (tFT - tSo);
  const mAt = (s: number) => Math.min(TRIP, rate * (s - tSo));
  const m = mAt(t);
  const th = theta(m);

  const CLOSE: Pose = {look: new THREE.Vector3(-0.85, 0.05, 0.85), dist: 4.2, az: 36, el: 18};
  const WIDEF: Pose = {look: new THREE.Vector3(0.0, -0.5, 0.0), dist: 8.5, az: 28, el: 23};
  const base = poseAt(t, [[0, 0, CLOSE], [0.2, 5.6, WIDEF]]);
  const cam = poseCam(breathe({...base, az: base.az + 6 * ramp(t, 5.6, p.dur), dist: base.dist * (1 + 0.05 * ramp(t, 5.6, p.dur))}, t + 400, 0.7));

  const chordPt = (a: THREE.Vector3, b: THREE.Vector3, mm: number) => {
    const mid = a.clone().add(b).multiplyScalar(0.5);
    return mid.clone().add(a.clone().sub(mid).multiplyScalar(Math.cos(theta(mm))));
  };
  const hero = ramp(t, tSo - 0.2, tJump);            // the through-centre tunnel takes the spotlight
  const others = 1 - 0.45 * hero;
  const arrive = (t - tFT) / 0.9;
  const tp = new THREE.Vector3(0, travY(m), 0);
  const satP = ringPt(th), satT = ringPt(th + 0.01).sub(satP);
  const trailOf = (f: (mm: number) => THREE.Vector3) => (t < tFT ? [1, 2, 3, 4, 5, 6, 7, 8].map((k) => f(mAt(t - k * 0.03))) : []);
  const titleO = win(t, tGrav - 0.15, p.dur + 2, 0.5);
  const tlx = 330 * u;

  return (
    <AbsoluteFill style={{background: pal.BG ?? '#101418'}}>
      <Backdrop />
      {land && <ThreeCanvas width={W} height={H} gl={{antialias: true, alpha: true}} flat linear={false}>
        <Rig cam={cam} />
        <Stars geo={stars} opacity={0.4} />
        <Earth land={land} pal={pal} cut={1} glass={0} />
        {FACE_CHORDS.map(([a, b], i) => {
          const d = ramp(t, 0.4 + 0.35 * i, 1.4 + 0.35 * i);
          return (
            <group key={i}>
              <Bore a={a} b={b} draw={d} color={LIME} core={INK} glow={0.7 * others} o={0.85 * others} r={0.0055} />
              <Traveller pos={chordPt(a, b, m)} color={LIME} o={others * ramp(t, 1.0 + 0.35 * i, 1.5 + 0.35 * i)} s={1.0}
                trail={trailOf((mm) => chordPt(a, b, mm))} />
              {arrive > 0 && arrive < 1 && <Glow pos={b} scale={0.6 * (1 - arrive)} color={LIME} opacity={1 - arrive} />}
            </group>
          );
        })}
        <Bore a={new THREE.Vector3(0, RR, 0)} b={new THREE.Vector3(0, -RR, 0)} glow={0.6 + 0.9 * hero} color={LIME} r={0.0065 * (1 + 0.5 * hero)} />
        <OrbitClock pal={pal} th={th} o={1} arcO={ramp(t, tSo, tSo + 0.3)} marker={0} />
        <Satellite pos={satP} tangent={satT} color={ICE} s={1.1} />
        <Traveller pos={tp} color={LIME} s={1.3 + 0.6 * hero} trail={trailOf((mm) => new THREE.Vector3(0, travY(mm), 0))} />
        {arrive > 0 && arrive < 1 && <Glow pos={new THREE.Vector3(0, -RR, 0)} scale={1.2 * (1 - arrive)} color={LIME} opacity={1 - arrive} />}
      </ThreeCanvas>}

      <Label x={tlx} y={400 * u} text="GRAVITY" color={INK} size={92 * u} weight={700} font={SANS} spacing={6} align="center" o={titleO}
        scale={1 + 0.05 * Math.exp(-Math.max(0, t - tGrav) * 4)} />
      <Label x={tlx} y={500 * u} text="TRAIN" color={LIME} size={92 * u} weight={700} font={SANS} spacing={14} align="center" o={win(t, c('train') - 0.1, p.dur + 2, 0.5)} />
      <Label x={tlx} y={590 * u} text="A PLANET-SIZED SPRING" color={DIM} size={26 * u} align="center" o={win(t, tSpring - 0.1, p.dur + 2, 0.5)} />
      <Label x={tlx} y={632 * u} text="ANY STRAIGHT LINE · SAME RIDE" color={DIM} size={26 * u} align="center" o={win(t, tAny - 0.1, p.dur + 2, 0.5)} />
      <Timer x={1600 * u} y={450 * u} m={Math.max(0, m)} pal={pal} size={124 * u} o={win(t, tSo - 0.3, p.dur + 2, 0.4)} caption="ANY TUNNEL"
        flash={t >= tFT ? Math.exp(-(t - tFT) * 2.5) : 0} />
      {(() => { const q = project(new THREE.Vector3(0, -RR, 0), cam, W, H); return <Shock x={q.x} y={q.y} age={arrive} color={LIME} reach={220 * u} />; })()}
      <Note text="NOT TO SCALE · TIME SPED UP · NO AIR" pal={pal} o={1} width={W} />
      <Cover o={1 - ramp(t, 0, 0.4)} />
    </AbsoluteFill>
  );
};
