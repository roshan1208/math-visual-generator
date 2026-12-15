/** magenta: brown (brown section). One square patch of light on the back wall, from a small projector on the plinth.
 * The patch's pixels never change (an unlit, untone-mapped colour, with a readout that says so). It opens in a lit
 * room (the patch reads brown; "Brown." flash), the room goes dark (the same patch reads orange), then the room
 * lights come back up around it (brown again), and once more on "next to something brighter". Ends inside the wipe. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {mixCam} from './magenta_common';
import {Chip, Env, Flash, LABEL, P0, Print, usePhotos, Prism, Room, RoomDust, Tag, SceneBgColor, Shaft, TABLE_TOP, WALL_Z, Wipe, camAt, pal, projectN, RigN, shake, shakeCam, smooth, smoother} from './magenta_common';

const PATCH_RGB = [158, 84, 24];
const PATCH = new THREE.Vector3(-2.2, 0.75, WALL_Z + 0.01);
const PROJ = new THREE.Vector3(P0.x - 0.9, TABLE_TOP + 0.16, P0.z + 0.2);
const BROWNS = [
  {file: 'mg_chocolate.jpg', name: 'chocolate', aspect: 1.5, at: new THREE.Vector3(-0.55, 0.85, WALL_Z + 0.03)},
  {file: 'mg_wood.jpg', name: 'wood', aspect: 1.494, at: new THREE.Vector3(1.15, 0.85, WALL_Z + 0.03)},
  {file: 'mg_coffee.jpg', name: 'coffee', aspect: 1.333, at: new THREE.Vector3(2.75, 0.85, WALL_Z + 0.03)}];

export const MagentaBrown: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const ph_ = usePhotos(BROWNS.map((b) => b.file));
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920, T = p.dur;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tBrown = c('Brown', 1, 'brown'), tThere = c('There\'s', 1, 'brown'), tHere = c('Here\'s', 1, 'brown'), tWatch = c('Watch', 1, 'brown');
  const tRoom = c('room', 1, 'brown'), tSame = c('Same', 1, 'brown'), tNow = c('Now', 1, 'brown'), tNext = c('next', 1, 'brown');
  const tTakes = c('takes', 1, 'brown'), tOr2 = c('orange', 2, 'brown');
  const wipe0 = T - 0.45;

  // lights: on -> off (no brown light) -> on (around it) -> dip and back (next to something brighter)
  let lights = 1 - smoother((t - tThere) / 1.6);
  lights += smoother((t - tRoom + 0.3) / 2.6);
  lights -= 0.75 * smooth((t - tNext + 0.8) / 0.7) * (1 - smooth((t - tTakes + 0.2) / 0.9));
  lights = Math.max(0, Math.min(1, lights));

  // wide enough for the plinth and the floor (the lit room has to read as a room); a slow dolly in, then across to the
  // real browns on "Brown is orange"
  const cam0: Cam = camAt(new THREE.Vector3(0.1, -0.55, -2.6), 9.6, 80, 9, 38);
  const cam1: Cam = camAt(new THREE.Vector3(-0.6, -0.35, -3.0), 8.2, 84, 8, 36);
  const cam2: Cam = camAt(new THREE.Vector3(0.0, 0.35, -3.6), 6.4, 88, 6, 36);
  let cam = mixCam(cam0, cam1, smoother((t - tHere) / 7));
  cam = mixCam(cam, cam2, smoother((t - tOr2 + 0.6) / 2.0));
  cam = shakeCam(cam, shake(t, tBrown, 0.025));
  const pp = projectN(PATCH, cam, W, H);
  const hex = '#' + PATCH_RGB.map((v) => v.toString(16).padStart(2, '0')).join('');
  const readO = smooth((t - tHere - 0.4) / 0.5) * (1 - smooth((t - wipe0) / 0.3));
  const same = smooth((t - tSame) / 0.3) * (1 - smooth((t - tNow - 1.2) / 0.5));
  const word = t < tThere ? 'brown' : t < tRoom + 1.5 ? 'orange' : 'brown';
  const wordO = smooth((t - tBrown) / 0.4) * (1 - smooth((t - tThere + 0.2) / 0.4)) + smooth((t - tHere) / 0.4) * (1 - smooth((t - tWatch) / 0.4))
    + smooth((t - tNow) / 0.4) * (1 - smooth((t - tNext + 0.4) / 0.4));

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color={P.BG} />
        <Env lights={lights} />
        <RigN cam={cam} />
        <Room P={P} lights={lights} />
        <Prism P={P} />
        <mesh position={PROJ}><boxGeometry args={[0.36, 0.22, 0.3]} /><meshStandardMaterial color="#26223f" metalness={0.6} roughness={0.35} /></mesh>
        <Shaft a={PROJ.clone().add(new THREE.Vector3(-0.18, 0.02, -0.05))} b={PATCH} r={0.18} color="#ffb070" s={0.06 * (1 - lights)} power={2} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.4)} size={8} o={1 - 0.6 * lights} />
        {BROWNS.map((b, i) => <Print key={b.file} tex={ph_?.[b.file]} at={b.at} h={0.95} aspect={b.aspect} o={smooth((t - tOr2 - 0.25 * i) / 0.5)}
          drop={smooth((t - tOr2 - 0.25 * i) / 0.6)} rotZ={[0.03, -0.02, 0.025][i]} light={lights} />)}
        <mesh position={PATCH} renderOrder={20}>
          <planeGeometry args={[1.25, 1.25]} />
          <meshBasicMaterial color={new THREE.Color(hex)} toneMapped={false} />
        </mesh>
      </ThreeCanvas>
      <Flash t={t} t0={tBrown} x={pp.x} y={pp.y} color="#ffcf9a" W={W} H={H} power={0.6} />
      {wordO > 0.01 && <div style={{position: 'absolute', left: pp.x, top: pp.y - 190 * u, transform: 'translate(-50%,-50%)', opacity: Math.min(1, wordO),
        fontFamily: "Garamond, Georgia, serif", fontStyle: 'italic', fontSize: 84 * u, color: lights > 0.5 ? '#2a2218' : '#f6e9dc',
        textShadow: lights > 0.5 ? 'none' : '0 0 20px rgba(0,0,0,0.9)'}}>{word}</div>}
      {readO > 0.01 && <div style={{position: 'absolute', left: pp.x - 170 * u, top: pp.y + 150 * u, opacity: readO, padding: `${16 * u}px ${22 * u}px`,
        borderRadius: 14 * u, background: 'rgba(12,10,30,0.8)', boxShadow: '0 8px 30px rgba(0,0,0,0.4)', fontFamily: LABEL, color: '#ECEBFF'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14 * u}}>
          <div style={{width: 40 * u, height: 40 * u, borderRadius: 8 * u, background: hex}} />
          <div style={{fontSize: 26 * u, letterSpacing: 2 * u}}>R {PATCH_RGB[0]} · G {PATCH_RGB[1]} · B {PATCH_RGB[2]}</div>
        </div>
        <div style={{fontSize: 18 * u, letterSpacing: 3 * u, marginTop: 8 * u, color: same > 0.5 ? '#FFC857' : '#8C89B8'}}>
          {same > 0.5 ? 'SAME PIXELS THE WHOLE TIME' : 'THE PATCH, PIXEL FOR PIXEL'}</div>
      </div>}
      {BROWNS.map((b, i) => <Tag key={b.file} at={b.at.clone().add(new THREE.Vector3(0, -0.62, 0))} cam={cam} W={W} H={H} text={b.name}
        o={smooth((t - tOr2 - 0.25 * i - 0.3) / 0.4) * (1 - smooth((t - wipe0) / 0.3))} side="d" P={P} color={lights > 0.5 ? '#3a2a1c' : '#f0dcc8'} />)}
      <Chip o={1} W={W} P={P} state="found" found={1} />
      <Wipe a={(t - wipe0) / 0.9} W={W} H={H} P={P} />
    </AbsoluteFill>
  );
};
