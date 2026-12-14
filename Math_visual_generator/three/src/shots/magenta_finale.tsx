/** magenta: the ending (ending -> end), v2. Opens inside the wipe on the room exactly as the hook framed it (the
 * callback): "One beam": glide along the beam to the window gap; "One block of glass": the prism; "Every colour ...
 * came out of it": the fan and the band; "Except one.": into the dark past violet, empty; "never came from the beam":
 * close on the white beam and its dust; "It came from you.": the band bends into the ring, magenta fills the gap (flash),
 * the running card stamps FOUND · MADE BY YOU, and the camera pulls back to the whole room, lit by the ring, and holds
 * while the music resolves; then the episode-3 pointer (top right). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {Beam, Chip, ENTRY, Env, Fan, Flash, LABEL, MAG, Prism, RING_C, RingBand, Room, RoomDust, SERIF, SRC, SceneBgColor, Spill, Spot, WIN,
  WallPool, Wipe, bandPt, camAt, mixCam, pal, projectN, ringFrame, RigN, shake, shakeCam, smooth, smoother} from './magenta_common';

export const MagentaFinale: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tBeam = c('beam', 1, 'ending'), tBlock = c('block', 1, 'ending'), tEvery = c('Every', 1, 'ending');
  const tExcept = c('Except', 1, 'ending'), tNever = c('never', 1, 'ending'), tBeam2 = c('beam', 2, 'ending');
  const tIt = c('It', 1, 'ending'), tYou = c('you', 1, 'ending');
  const tEp = c('Episode', 1, 'next');

  const wide = camAt(new THREE.Vector3(-0.3, 0.1, -1.5), 8.3, 80, 12, 34);
  const alongBeam = camAt(WIN.clone().lerp(ENTRY, 0.45), 3.4, 62, 10, 34);
  const glass = camAt(ENTRY.clone().add(new THREE.Vector3(-0.3, 0.05, -0.1)), 2.6, 70, 14, 30);
  const fanCam = camAt(new THREE.Vector3(-1.1, 0.2, -2.4), 7.6, 80, 10, 34);
  const dark = camAt(bandPt(1.25, 0.05), 5.2, 90, 4, 30);
  const beamClose = camAt(SRC.clone().lerp(ENTRY, 0.8), 1.0, 75, 6, 28);
  const fr = ringFrame(0, 1);
  const ringCam = camAt(new THREE.Vector3(RING_C.x + 0.4, fr.centre.y - fr.R + 0.05, RING_C.z), 5.6, 86, 6, 34);
  const room = camAt(new THREE.Vector3(-0.9, 0.0, -1.6), 10.8, 78, 11, 38);
  let cam: Cam = wide;
  cam = mixCam(cam, alongBeam, smoother((t - tBeam + 0.5) / 1.6));
  cam = mixCam(cam, glass, smoother((t - tBlock + 0.4) / 1.3));
  cam = mixCam(cam, fanCam, smoother((t - tEvery + 0.2) / 1.6));
  cam = mixCam(cam, dark, smoother((t - tExcept + 0.3) / 1.2));
  cam = mixCam(cam, beamClose, smoother((t - tNever + 0.1) / 1.2));
  cam = mixCam(cam, ringCam, smoother((t - tBeam2 + 0.1) / (tYou + 0.3 - tBeam2)));
  cam = mixCam(cam, room, smoother((t - tYou - 0.5) / 2.6));          // the pull-back to the whole room, then the hold
  cam = {pos: cam.pos.clone().add(new THREE.Vector3(0.06 * Math.sin(t * 0.31), 0.035 * Math.sin(t * 0.23), 0.05 * Math.sin(t * 0.17))),
    look: cam.look, fov: cam.fov};
  cam = shakeCam(cam, shake(t, tYou, 0.03));

  const bend = smoother((t - tBeam2 + 0.2) / (tYou + 0.05 - tBeam2 + 0.2));
  const fill = smoother((t - tYou + 0.35) / 0.7);
  const gapPt = new THREE.Vector3(fr.centre.x, fr.centre.y - 2 * fr.R, fr.centre.z);
  const gp = projectN(gapPt, cam, W, H);
  const cardO = smooth((t - tEp + 0.2) / 0.6);
  const glowMag = smooth((t - tYou) / 1.0) * (0.8 + 0.2 * Math.sin(t * 2.2));
  const lit = smooth((t - tYou) / 2.2);                              // the ring lights the room
  const exceptDim = smooth((t - tExcept) / 0.4) * (1 - smooth((t - tNever) / 0.6));

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color={P.BG} />
        <Env lights={0.25 * lit} />
        <RigN cam={cam} />
        <Room P={P} lights={0.12 * lit} />
        <Prism P={P} />
        <Spill o={1 - 0.5 * bend} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.35)} size={8} />
        <Beam t={t} />
        <Fan grow={1} o={(1 - 0.6 * bend) * (1 - 0.35 * exceptDim)} wall={bend > 0.002 ? 0 : 1} />
        {bend > 0.002 && <RingBand k={bend} fill={fill} o={1} glowMag={glowMag} />}
        <Spot pos={gapPt} scale={1.4} color={MAG} o={0.35 * fill * (0.8 + 0.2 * Math.sin(t * 2.2))} order={14} />
        <WallPool at={RING_C.clone().add(new THREE.Vector3(0, -0.6, 0))} w={9} h={6} color="#ff7ad8" o={0.28 * lit} />
        <pointLight position={[RING_C.x, RING_C.y - 0.8, RING_C.z + 1.2]} intensity={3.5 * lit} distance={12} color="#ffb0ea" />
      </ThreeCanvas>
      <Flash t={t} t0={tYou} x={gp.x} y={gp.y} color={MAG} W={W} H={H} power={1.1} />
      <Chip o={1} W={W} P={P} state="you" found={1} stamp={smooth((t - tYou - 0.12) / 0.35)} />
      {cardO > 0.01 && <div style={{position: 'absolute', right: 70 * u, top: 64 * u, opacity: cardO, padding: `${18 * u}px ${26 * u}px`,
        transform: `translateY(${(1 - cardO) * -12 * u}px)`, borderRadius: 18 * u, background: 'rgba(12,10,30,0.74)', boxShadow: '0 10px 40px rgba(0,0,0,0.55)'}}>
        <div style={{fontFamily: LABEL, fontSize: 18 * u, letterSpacing: 4 * u, color: P.DIM}}>NEXT · EPISODE 3</div>
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 40 * u, color: P.INK, marginTop: 6 * u}}>Stare, and a grey photo turns colour</div>
      </div>}
      <Wipe a={(t + 0.45) / 0.9} W={W} H={H} P={P} />
    </AbsoluteFill>
  );
};
