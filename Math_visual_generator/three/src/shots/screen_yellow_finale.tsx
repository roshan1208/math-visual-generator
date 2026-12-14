/** screen_yellow finale (ending -> end). "Back to the slab": the 256-block slab, slightly turned. "every block": the
 * camera pushes into one block of her cheek and its face resolves into a grid of tiny red/green/blue lights.
 * "Three lights into one colour": the lights blend back into the block's single colour; "a few hundred colours
 * into a face": back out to the whole slab, square-on. "Next time": the beam cuts twice more (1,024, 4,096 blocks),
 * then the full painting settles onto the glass, and the camera pulls out and holds: the whole picture. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {ShotProps, cue, useT} from '../lib';
import {Beam, Counter, RigN, SLAB, SceneBg, Slab, SlabPlan, SlabStage, ZF, camAt, slabInstances, lerp, mixCam, pal, smooth, smoother, useBg, useMonaFullTex, useMonaTex} from './screen_yellow_common';

const BR = 5, BC = 7;   // the cheek block we push into (row, column of the 16 x 16 grid)

export const ScreenYellowFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();
  const mona = useMonaTex();
  const monaFull = useMonaFullTex();

  const tEvery = cue(p, 'every', 1, 'ending'), tThree = cue(p, 'three', 1, 'ending'), tSee = cue(p, 'see', 1, 'ending');
  const tThree2 = cue(p, 'Three', 2, 'ending'), tColour = cue(p, 'colour', 1, 'ending'), tFew = cue(p, 'few', 1, 'ending');
  const tFace = cue(p, 'face', 1, 'ending'), tNext = cue(p, 'Next', 1, 'ending'), tLean = cue(p, 'lean', 1, 'ending');
  const tIt = cue(p, 'It', 1, 'ending');

  const DUR = 0.9;
  const plan: SlabPlan = {sweeps: [-20, -19, -18, -17, tNext + 0.1, tNext + 1.15], sweepDur: DUR};
  const sub = smooth((t - tThree + 0.1) / 1.1) * (1 - smooth((t - tThree2) / (tColour + 0.3 - tThree2)));
  const full = smooth((t - tLean + 0.2) / 1.4);
  // the whole painting the square was cut from (crop 150,150,980 of 1280 x 1908): it grows around the slab
  const whole = smooth((t - tIt - 0.4) / 1.8);
  const FW = SLAB * 1280 / 980, FH = SLAB * 1908 / 980, FY = -(954 - 640) / 980 * SLAB;

  const cell = SLAB / 16;
  const blk = new THREE.Vector3(-SLAB / 2 + (BC + 0.5) * cell, SLAB / 2 - (BR + 0.5) * cell, ZF);
  const c0 = camAt(new THREE.Vector3(0, 0, 0), 8.2, 74, 8, 28);
  const c1 = camAt(blk, 0.62, 80, 10, 30);
  const c2 = camAt(new THREE.Vector3(0, -0.05, 0), 8.4, 90, 2, 26);
  const c3 = camAt(new THREE.Vector3(0, -0.62, 0), 12.6, 93, 3, 26);
  let cam = c0;
  cam = {...cam, pos: cam.pos.clone().add(new THREE.Vector3(0.1 * Math.sin(t * 0.4), 0, 0))};
  cam = mixCam(cam, c1, smoother((t - tEvery + 0.2) / (tSee - tEvery + 0.4)));
  cam = mixCam(cam, c2, smoother((t - tColour + 0.2) / (tFace + 0.3 - tColour)));
  cam = mixCam(cam, c3, smooth((t - tLean + 0.4) / Math.max(1.5, tIt + 2.4 - tLean)));

  const value = slabInstances(t, plan).length, level = 4;
  const counterO = smooth((t - tNext + 0.1) / 0.4) * (1 - smooth((t - tLean - 0.3) / 0.6));
  const tail = 1 - 0.25 * smooth((t - (T - 1.2)) / 1.2);

  return (
    <AbsoluteFill>
      {bg && mona && monaFull && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.NoToneMapping}}>
        <SceneBg tex={bg} />
        <RigN cam={cam} />
        <SlabStage P={P} o={1 - 0.4 * smooth((t - tEvery) / 0.8) + 0.4 * smooth((t - tColour) / 1.0)} />
        <Slab t={t} plan={plan} P={P} sub={sub} subRes={6} dim={tail} />
        <Beam t={t} plan={plan} P={P} />
        {full > 0.002 && <mesh position={[0, 0, ZF + 0.004]} renderOrder={5}>
          <planeGeometry args={[SLAB, SLAB]} />
          <meshBasicMaterial map={mona} transparent opacity={full * tail} toneMapped={false} depthWrite={false} />
        </mesh>}
        {whole > 0.002 && <mesh position={[0, FY, ZF + 0.006]} renderOrder={6}>
          <planeGeometry args={[FW, FH]} />
          <meshBasicMaterial map={monaFull} transparent opacity={whole * tail} toneMapped={false} depthWrite={false} />
        </mesh>}
      </ThreeCanvas>}
      <Counter value={value} level={level} o={counterO} P={P} u={u} />
    </AbsoluteFill>
  );
};
