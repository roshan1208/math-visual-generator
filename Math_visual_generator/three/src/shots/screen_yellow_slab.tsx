/** screen_yellow hook (0 -> promise). Frame 0: one glass block, close and low, lit from inside: the average colour of
 * a hidden picture; the counter reads 1. On "Four", "Sixteen", "Sixty-four", "Two (hundred)" a lime beam crosses the
 * slab diagonally and every block it passes splits into four, its cut faces flashing, the counter racing to the new
 * number. The camera backs off as the picture appears. "Mona": a shockwave ring and the credit. "flat squares": the
 * blocks drift apart in depth and the camera swings to the side to show they are flat tiles. "sharp line": back to
 * straight on; the last frame is exactly the Manim layout (matchCam). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {ShotProps, cue, useT} from '../lib';
import {Beam, Counter, Credit, Ring, RigN, SceneBg, Slab, SlabPlan, SlabStage, camAt, slabInstances, lerp, matchCam, mixCam, pal, smooth, smoother, useBg} from './screen_yellow_common';

export const ScreenYellowSlab: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();

  const tFour = cue(p, 'Four', 1, 'hook'), tSixteen = cue(p, 'Sixteen', 1, 'hook'), tSixty = cue(p, 'Sixty-four', 1, 'hook');
  const tTwo = cue(p, 'Two', 1, 'hook'), tMona = cue(p, 'Mona', 1, 'name'), tFlat = cue(p, 'flat', 1, 'name');
  const tSharp = cue(p, 'sharp', 1, 'name');
  const DUR = 0.85;
  const plan: SlabPlan = {sweeps: [tFour - 0.15, tSixteen - 0.15, tSixty - 0.15, tTwo - 0.1], sweepDur: DUR,
    spread: 0.9 * smooth((t - tFlat + 0.2) / 1.2) * (1 - smooth((t - tSharp + 0.3) / 1.3))};

  // counter: races to each new value while the beam crosses
  let level = 0;
  const value = slabInstances(t, plan).length;   // the blocks actually on the slab right now
  plan.sweeps.forEach((s, i) => {
    const k = smoother((t - s) / DUR);
    if (k > 0) level = i + k;
  });

  // ---- camera: hero close-up low on the single block, backing off as the picture resolves ----
  const c0 = camAt(new THREE.Vector3(0.1, 0.0, 0), 5.7, 60, 10, 32);
  const c1 = camAt(new THREE.Vector3(0, 0, 0), 6.4, 70, 9, 30);
  const c2 = camAt(new THREE.Vector3(0, -0.05, 0), 8.0, 80, 5, 28);
  const c3 = camAt(new THREE.Vector3(0, 0, 0), 8.6, 90, 2, 26);
  const c4 = camAt(new THREE.Vector3(0, 0, 0), 6.8, 128, 18, 30);
  const cm = matchCam();
  let cam = c0;
  cam = {...cam, pos: cam.pos.clone().add(new THREE.Vector3(0.12 * Math.sin(t * 0.5), 0.05 * Math.sin(t * 0.7), 0))};
  cam = mixCam(cam, c1, smooth((t - tFour) / 2.2));
  cam = mixCam(cam, c2, smooth((t - tSixty + 0.4) / 2.4));
  cam = mixCam(cam, c3, smooth((t - tTwo) / 2.6));
  cam = mixCam(cam, c4, smooth((t - tFlat + 0.4) / 1.8));
  cam = mixCam(cam, cm, smooth((t - tSharp + 0.6) / Math.max(0.8, T - 0.25 - (tSharp - 0.6))));

  const credit = smooth((t - tMona + 0.05) / 0.5) * (1 - smooth((t - tSharp) / 0.6));
  const counterO = smooth((t - 0.1) / 0.5) * (1 - smooth((t - tSharp - 0.2) / 0.6));

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.NoToneMapping}}>
        <SceneBg tex={bg} />
        <RigN cam={cam} />
        <SlabStage P={P} o={1 - 0.6 * smooth((t - tSharp) / 1.0)} />
        <Slab t={t} plan={plan} P={P} />
        <Beam t={t} plan={plan} P={P} />
        <Ring t={t} t0={tMona} P={P} r0={0.9} r1={2.4} />
      </ThreeCanvas>}
      <Counter value={value} level={level} o={counterO} P={P} u={u} />
      <Credit title="Mona Lisa" sub={'LEONARDO DA VINCI · c. 1503–1519\nLOUVRE · PUBLIC DOMAIN'} o={credit} P={P} u={u} />
    </AbsoluteFill>
  );
};
