/** magenta: the payoff (mix -> screen). Two lamps, red and violet, aim at the dark wall past the rainbow's end; their
 * spots slide into one spot and magenta appears; the cone triangle (HUD) shows long + short awake, middle asleep, the
 * dot on the triangle's empty floor; "Magenta." flash. Ring: thin threads tie the spot to both ends of the band; the
 * band lifts off the wall and bends until its ends meet; magenta fills the gap ("gap": flash); the ring turns into a
 * colour wheel; a ghost straight band below ("Light runs in a straight line"); push into the magenta segment. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {BAND, Beam, Chip, ConeTri, RoomDust, Spill, Env, Fan, Flash, MAG, Note, Prism, RING_C, RingBand, Room, SceneBgColor, Shaft, Spot, Tag, WallBand, WallPool,
  bandPt, camAt, lerp, lms, mixCam, pal, projectN, ringFrame, RigN, shake, shakeCam, smooth, smoother, wlHex} from './magenta_common';

const RED = '#FF2A14', VIO = '#7A2CFF';
const LAMP_R = new THREE.Vector3(-3.4, 3.1, 1.6), LAMP_V = new THREE.Vector3(4.6, 3.1, 1.2);

const Lamp: React.FC<{at: THREE.Vector3; aim: THREE.Vector3; color: string; on: number}> = ({at, aim, color, on}) => {
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), aim.clone().sub(at).normalize());
  return (
    <group position={at} quaternion={q}>
      <mesh><cylinderGeometry args={[0.16, 0.22, 0.42, 32]} /><meshStandardMaterial color="#2b2747" roughness={0.35} metalness={0.8} /></mesh>
      <mesh position={[0, -0.215, 0]} rotation={[Math.PI / 2, 0, 0]}><circleGeometry args={[0.19, 32]} />
        <meshBasicMaterial color={new THREE.Color(color).multiplyScalar(0.15 + 0.85 * on)} toneMapped={false} /></mesh>
    </group>
  );
};

export const MagentaRing: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920, T = p.dur;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  const tBut = c('But', 1, 'mix'), tRed = c('red', 1, 'mix'), tVio = c('violet', 1, 'mix'), tSpot = c('spot', 1, 'mix');
  const tLong = c('Long', 1, 'mix'), tShortC = c('Short', 1, 'mix'), tMiddle = c('Middle', 1, 'mix'), tNo = c('No', 1, 'mix');
  const tBrain = c('brain', 1, 'mix'), tMag = c('Magenta', 1, 'mix');
  const tNow = c('Now', 1, 'ring'), tPartR = c('red', 1, 'ring'), tPartV = c('violet', 1, 'ring'), tBoth = c('Both', 1, 'ring');
  const tBend = c('bend', 1, 'ring'), tMeet = c('meet', 1, 'ring'), tFills = c('fills', 1, 'ring'), tGap = c('gap', 1, 'ring');
  const tWheel = c('wheel', 1, 'ring'), tLight = c('Light', 1, 'ring'), tStraight = c('straight', 1, 'ring'), tCircle = c('circle', 1, 'ring');
  const tHead = c('head', 1, 'ring');

  // ---------------- the spots
  const SPOT = bandPt(1.2, 0);
  const rOn = smooth((t - tRed + 0.2) / 0.4), vOn = smooth((t - tVio + 0.2) / 0.4);
  const join = smoother((t - tSpot + 0.6) / 1.0);
  const rAt = SPOT.clone().add(new THREE.Vector3(-0.85 * (1 - join), 0.12 * (1 - join), 0));
  const vAt = SPOT.clone().add(new THREE.Vector3(0.85 * (1 - join), -0.12 * (1 - join), 0));
  const bend = smoother((t - tBend + 0.1) / (tMeet + 1.1 - tBend));
  const fill = smoother((t - tFills + 0.5) / (tGap + 0.2 - tFills + 0.5));
  const lampsO = 1 - smooth((t - tBend) / 1.2);
  const fr = ringFrame(0, 1);
  const gapPt = new THREE.Vector3(fr.centre.x, fr.centre.y - 2 * fr.R, fr.centre.z);   // bottom of the ring
  const spotPos = SPOT.clone().lerp(gapPt, smoother((t - tBend) / (tMeet + 0.9 - tBend)));
  const magO = Math.min(rOn, vOn) * (0.35 + 0.65 * join) * (1 - smooth((t - tBend) / 1.0));
  const travel = smooth((t - tBend) / 0.8) * (1 - smooth((t - tGap - 0.2) / 0.6));
  const wheel = smooth((t - tWheel + 0.6) / 1.2) * (1 - 0.4 * smooth((t - tLight) / 0.8));
  const ghost = smooth((t - tLight + 0.2) / 0.6) * (1 - smooth((t - tCircle) / 0.8));
  const spin = 0.06 * smooth((t - tWheel) / 2) * (t - tWheel);
  const magGlow = smooth((t - tCircle) / 0.8);

  // ---------------- camera
  const c0 = camAt(new THREE.Vector3(-0.2, 0.6, -2.6), 7.6, 82, 9, 34);
  const c1 = camAt(SPOT.clone().add(new THREE.Vector3(-1.3, 0, 0)), 5.8, 88, 5, 34);
  const c2 = camAt(new THREE.Vector3(BAND.x0 + 2.9, BAND.y, -3), 6.4, 90, 4, 36);
  const c3 = camAt(new THREE.Vector3(RING_C.x, fr.centre.y - fr.R, RING_C.z), 6.0, 90, 2, 34);
  const c4 = camAt(gapPt.clone().add(new THREE.Vector3(0, 0.1, 0)), 1.6, 90, 3, 34);
  let cam: Cam = c0;
  cam = mixCam(cam, c1, smoother((t - tSpot + 0.4) / 1.6));
  cam = mixCam(cam, c2, smoother((t - tNow + 0.2) / 1.8));
  cam = mixCam(cam, c3, smoother((t - tBend + 0.3) / (tMeet + 1.2 - tBend)));
  cam = mixCam(cam, c4, smoother((t - tCircle + 0.3) / (T - tCircle + 0.2)));
  const dolly = 1 - smooth((t - tBend) / 1.5);   // a slow lateral dolly while the lamps work (never a still frame)
  cam = {pos: cam.pos.clone().add(new THREE.Vector3(0.05 * Math.sin(t * 0.33) + 0.55 * dolly * Math.sin(t * 0.21), 0.03 * Math.sin(t * 0.27) + 0.12 * dolly * Math.sin(t * 0.16), 0.3 * dolly * Math.cos(t * 0.19))), look: cam.look, fov: cam.fov};
  cam = shakeCam(cam, shake(t, tMag, 0.03).add(shake(t, tGap, 0.035)));

  // ---------------- HUD
  const triO = smooth((t - tLong + 0.4) / 0.5) * (1 - smooth((t - tNow) / 0.6));
  const lit: [number, number, number] = [smooth((t - tLong) / 0.4), 0.12 * smooth((t - tMiddle) / 0.4), smooth((t - tShortC) / 0.4)];
  const dot: [number, number, number] | null = t > tLong - 0.1 ? [lit[0] + 0.01, 0.13 * lms(690)[1] / lms(690)[0] + 0.03, lit[2] + 0.01] : null;
  const sp = projectN(spotPos, cam, W, H);
  const gp = projectN(gapPt, cam, W, H);
  const tagR = smooth((t - tPartR) / 0.4) * (1 - smooth((t - tBend) / 0.5));
  const tagV = smooth((t - tPartV) / 0.4) * (1 - smooth((t - tBend) / 0.5));
  const threads = smooth((t - tBoth + 0.3) / 0.6) * (1 - smooth((t - tBend + 0.2) / 0.5));
  const magTag = smooth((t - tMag) / 0.4) * (1 - smooth((t - tNow) / 0.5));
  const gapTag = smooth((t - tGap - 0.3) / 0.5) * (1 - smooth((t - tWheel) / 0.5));
  const ringBand = bend > 0.001 || t > tBend;

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color={P.BG} />
        <Env />
        <RigN cam={cam} />
        <Room P={P} />
        <Prism P={P} />
        <Spill o={1 - smooth((t - tBend) / 1.0)} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.35)} size={7} />
        <Beam t={t} o={1 - 0.5 * smooth((t - tBend) / 1.5)} />
        <Fan grow={1} o={1 - smooth((t - tBend) / 1.0)} wall={0} />
        {!ringBand && <WallBand o={1} />}
        {ringBand && <RingBand k={bend} fill={fill} o={1} glowMag={magGlow} />}
        {ghost > 0.01 && <WallBand o={0.6 * ghost} dy={-2.35} />}
        {wheel > 0.01 && <group position={[fr.centre.x, fr.centre.y - fr.R, fr.centre.z - 0.01]} rotation={[0, 0, spin]}>
          <WheelDisc r={fr.R - BAND.h * 0.12} o={0.9 * wheel} />
        </group>}
        {/* the lamps and their light */}
        {lampsO > 0.01 && <>
          <Lamp at={LAMP_R} aim={rAt} color={RED} on={rOn} />
          <Lamp at={LAMP_V} aim={vAt} color={VIO} on={vOn} />
          <Shaft a={LAMP_R} b={rAt} r={0.05} color={RED} s={0.55 * rOn * lampsO} power={2.5} />
          <Shaft a={LAMP_R} b={rAt} r={0.16} color={RED} s={0.12 * rOn * lampsO} power={2} />
          <Shaft a={LAMP_V} b={vAt} r={0.05} color={VIO} s={0.7 * vOn * lampsO} power={2.5} />
          <Shaft a={LAMP_V} b={vAt} r={0.16} color={VIO} s={0.15 * vOn * lampsO} power={2} />
          <WallPool at={rAt} w={1.1} h={1.1} color={RED} o={0.9 * rOn * lampsO} />
          <WallPool at={vAt} w={1.1} h={1.1} color={VIO} o={1.0 * vOn * lampsO} />
        </>}
        {magO > 0.01 && <>
          <WallPool at={spotPos} w={1.5} h={1.5} color={MAG} o={0.75 * magO} />
          <Spot pos={spotPos} scale={0.7} color="#ffe0f6" o={0.3 * magO * smooth((t - tMag) / 0.3)} order={14} />
        </>}
        {travel > 0.01 && <Spot pos={spotPos} scale={1.1} color={MAG} o={0.7 * travel} order={14} />}
        {threads > 0.01 && [0.0, 1.0].map((f) => {
          const a = spotPos, b = bandPt(f, 0);
          return <Shaft key={f} a={a.clone().add(new THREE.Vector3(0, 0, 0.05))} b={b.clone().add(new THREE.Vector3(0, 0, 0.05))} r={0.012}
            color={f === 0 ? '#ff7a8a' : '#c48aff'} s={0.9 * threads} power={1.5} />;
        })}
      </ThreeCanvas>
      <Flash t={t} t0={tMag} x={sp.x} y={sp.y} color={MAG} W={W} H={H} />
      <Flash t={t} t0={tGap} x={gp.x} y={gp.y} color={MAG} W={W} H={H} power={1.1} />
      <ConeTri o={triO} lit={lit} dot={dot} arch={smooth((t - tNo + 0.2) / 1.6)} floor={smooth((t - tBrain) / 0.8)}
        label="magenta" labelO={smooth((t - tMag) / 0.4)} W={W} P={P} x={1920 - 70 - 392} />
      <Chip o={1} W={W} P={P} state={t > tMag ? 'found' : 'find'} found={smooth((t - tMag) / 0.4)} />
      <Tag at={spotPos.clone().add(new THREE.Vector3(0, -0.55, 0))} cam={cam} W={W} H={H} text="magenta" o={magTag} side="d" P={P} color="#ffb8ec" />
      <Tag at={bandPt(0.02, 0.32)} cam={cam} W={W} H={H} text="part red" o={tagR} side="u" P={P} color={wlHex(650)} />
      <Tag at={bandPt(0.97, 0.32)} cam={cam} W={W} H={H} text="part violet" o={tagV} side="u" P={P} color={wlHex(420)} />
      <Tag at={gapPt.clone().add(new THREE.Vector3(0, -0.36, 0))} cam={cam} W={W} H={H} text="no wavelength here" o={gapTag} side="d" P={P} color="#ffb8ec" />
      <Tag at={bandPt(-0.01, -2.35)} cam={cam} W={W} H={H} text="red" o={ghost} side="l" P={P} color={wlHex(650)} />
      <Tag at={bandPt(1.01, -2.35)} cam={cam} W={W} H={H} text="violet" o={ghost} side="r" P={P} color={wlHex(420)} />
      <Note text="SPREAD EXAGGERATED" o={(1 - smooth((t - tBend) / 0.8)) * (1 - triO)} P={P} W={W} />
      <div style={{position: 'absolute', inset: 0, background: MAG, opacity: 0.0 * lerp(0, 1, smooth((t - tHead) / 1.2)), mixBlendMode: 'screen'}} />
    </AbsoluteFill>
  );
};

/** A soft colour wheel inside the ring: hue by angle (the ring's own colours), fading to white light at the centre. */
const WheelDisc: React.FC<{r: number; o: number}> = ({r, o}) => {
  const mat = React.useMemo(() => new THREE.ShaderMaterial({
    uniforms: {uO: {value: 1}},
    vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform float uO; varying vec2 vP;
      vec3 hue(float h){ return clamp(abs(mod(h*6.0+vec3(0.0,4.0,2.0),6.0)-3.0)-1.0,0.0,1.0); }
      void main(){ float r = length(vP); float a = atan(vP.x, vP.y);           // 0 at the top, like the ring's middle
        float PI = 3.14159265; float b = a < -0.8 * PI ? a + 2.0 * PI : a;      // red end at -0.8pi, violet at +0.8pi
        float s = (b + 0.8 * PI) / (1.6 * PI);
        float h = s <= 1.0 ? s * 0.75 : 0.75 + (s - 1.0);                        // the gap runs violet -> magenta -> red
        vec3 c = hue(fract(h));
        c = mix(vec3(1.0), c, smoothstep(0.0, 0.75, r));
        float edge = 1.0 - smoothstep(0.92, 1.0, r);
        gl_FragColor = vec4(pow(c, vec3(2.2)) * uO * edge * 0.8, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  }), []);
  mat.uniforms.uO.value = o;
  return <mesh material={mat} scale={[r, r, 1]} renderOrder={6}><circleGeometry args={[1, 128]} /></mesh>;
};
