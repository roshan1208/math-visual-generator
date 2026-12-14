/** screen_yellow dive (screen -> same). A generic phone turns to face us showing Van Gogh's Sunflowers. "go inside":
 * a lime reticle locks onto one petal pixel and the camera dives ~3000x into it: three lights, red, green, blue
 * (blue dark). Labels arrive on each spoken colour, then ON / ON / OFF. "Not anywhere on the screen": a pull back to a
 * neighbourhood of pixels, all red and green. "diamonds": a small inset of another subpixel layout + honest note.
 * "Now back away": a thin hair slides across for scale. "Soon...": the lights blend (the eye's averaging, shown as the
 * subpixels softening into their pixel colour) and the camera recedes; "Yellow": ring; back out to the whole phone.
 * The screen shader also blends automatically once subpixels are smaller than an output pixel (no moire). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {Credit, FONT_LBL, PITCH, Pal, Phone, PhoneLights, Ring, RigN, SceneBg, Soft, ZS, camAt, lerp, pal, projectN, smooth, subPos, useBg, useSunTex} from './screen_yellow_common';

const logLerp = (a: number, b: number, k: number) => Math.exp(lerp(Math.log(a), Math.log(b), k));

type Lbl = {at: THREE.Vector3; text: string; sub?: string; color: string; o: number; dy?: number};
const Labels: React.FC<{l: Lbl[]; cam: Cam; w: number; h: number; u: number; P: Pal}> = ({l, cam, w, h, u, P}) => (
  <>{l.map((x, i) => {
    if (x.o <= 0.01) return null;
    const q = projectN(x.at, cam, w, h);
    if (!q.vis) return null;
    return (
      <div key={i} style={{position: 'absolute', left: q.x, top: q.y + (x.dy ?? -150) * u, transform: 'translate(-50%,-50%)', opacity: x.o, textAlign: 'center'}}>
        <div style={{fontFamily: FONT_LBL, fontSize: 40 * u, letterSpacing: 5 * u, color: x.color, textShadow: '0 0 10px rgba(0,0,0,1), 0 0 26px rgba(0,0,0,0.9)'}}>{x.text}</div>
        {x.sub && <div style={{fontFamily: FONT_LBL, fontSize: 30 * u, letterSpacing: 4 * u, color: P.INK, opacity: 0.85, marginTop: 6 * u}}>{x.sub}</div>}
        <div style={{width: 2 * u, height: 46 * u, background: x.color, opacity: 0.6, margin: `${10 * u}px auto 0`}} />
      </div>);
  })}</>
);

/** Inset: another subpixel layout (diamond arrangement, red/blue shared between neighbouring pixels). */
const Diamonds: React.FC<{o: number; P: Pal; u: number}> = ({o, P, u}) => {
  if (o <= 0.01) return null;
  const cells: React.ReactNode[] = [];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
    const x = 30 + c * 44, y = 30 + r * 44;
    const big = (r + c) % 2 === 0 ? '#FF3B30' : '#3B6BFF';
    cells.push(<rect key={`d${r}${c}`} x={x - 13} y={y - 13} width={26} height={26} fill={big} transform={`rotate(45 ${x} ${y})`} opacity={0.95} />);
    cells.push(<ellipse key={`g${r}${c}`} cx={x + 22} cy={y + 22} rx={7} ry={7} fill="#35E04A" />);
  }
  return (
    <div style={{position: 'absolute', right: 70 * u, top: 120 * u, opacity: o, transform: `translateY(${(1 - o) * 16 * u}px)`,
                 background: 'rgba(8,10,12,0.78)', borderRadius: 18 * u, padding: 22 * u, boxShadow: '0 10px 40px rgba(0,0,0,0.6)'}}>
      <svg width={300 * u} height={200 * u} viewBox="0 0 300 200">{cells}</svg>
      <div style={{fontFamily: FONT_LBL, fontSize: 22 * u, letterSpacing: 3 * u, color: P.DIM, marginTop: 12 * u}}>ANOTHER LAYOUT · STILL ONLY R, G, B</div>
    </div>);
};

export const ScreenYellowDive: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();
  const sun = useSunTex();

  const tGogh = cue(p, "Gogh's", 1, 'screen'), tPhone = cue(p, 'phone', 1, 'screen'), tGo = cue(p, 'go', 1, 'screen');
  const tThree = cue(p, 'three', 1, 'inside'), tRed = cue(p, 'Red', 1, 'inside'), tGreen = cue(p, 'Green', 1, 'inside'), tBlue = cue(p, 'Blue', 1, 'inside');
  const tOn1 = cue(p, 'on', 1, 'inside'), tOn2 = cue(p, 'on', 2, 'inside'), tOff = cue(p, 'off', 1, 'inside');
  const tThats = cue(p, "That's", 1, 'inside'), tNot1 = cue(p, 'Not', 1, 'inside'), tNot2 = cue(p, 'Not', 2, 'inside');
  const tSome = cue(p, 'Some', 1, 'inside'), tStill = cue(p, 'still', 1, 'inside');
  const tBack = cue(p, 'back', 1, 'pullback'), tWhole = cue(p, 'whole', 1, 'pullback'), tHair = cue(p, 'hair', 1, 'pullback');
  const tSoon = cue(p, 'Soon', 1, 'pullback'), tStop = cue(p, 'stop', 1, 'pullback'), tYellow = cue(p, 'Yellow', 1, 'pullback');

  // ---- the phone turns to face us, then stays square-on for the dive ----
  const turn = smooth((t - 0.0) / (tPhone - 0.2));
  const rotY = lerp(-0.75, 0, turn), rotX = lerp(0.12, 0, turn);
  const ph = new THREE.Vector3(0, lerp(-0.25, 0, smooth(t / 3)), 0);

  // ---- camera distance (log scale) and angle ----
  const D0 = 3.9, DPIX = 0.00118, DNB = 0.0042, DHAIR = 0.0078, DBLEND = 0.05;
  let d = D0;
  d = logLerp(d, DPIX, smooth((t - tGo) / (tThree - tGo)));
  d = logLerp(d, DPIX * 1.25, smooth((t - tThats) / 2.0));
  d = logLerp(d, DNB, smooth((t - tNot1) / 2.4));
  d = logLerp(d, DHAIR, smooth((t - tBack + 0.1) / 1.4));
  d = logLerp(d, DBLEND, smooth((t - tSoon) / (tYellow - tSoon)));
  d = logLerp(d, D0, smooth((t - tYellow - 0.4) / Math.max(1, T - 0.6 - tYellow)));
  const target = subPos(1);
  const look0 = new THREE.Vector3(0, -0.15, 0);
  const kTo = Math.min(1, Math.max(0, (D0 - d) / (D0 - DPIX)));
  const look = look0.clone().lerp(target, Math.pow(kTo, 0.35));
  const close = 1 - smooth((Math.log(d) - Math.log(0.02)) / (Math.log(0.3) - Math.log(0.02)));   // 1 when we're down among the pixels
  const az = 90 - 16 * close * (1 - 0.0) + 8 * close * smooth((t - tThats) / 3) * (1 - smooth((t - tNot1) / 2));
  const el = 4 + 13 * close;
  const cam = camAt(look, d, az, el, 32);

  // ---- the eye's blending of the subpixels ----
  const blend = smooth((t - tSoon - 0.3) / (tStop + 0.6 - tSoon)) * (1 - smooth((t - T + 0.5) / 0.4) * 0);

  // ---- labels ----
  const lblO = (t0: number) => smooth((t - t0 + 0.1) / 0.35) * (1 - smooth((t - tNot1 + 0.2) / 0.5));
  const near = 1 - smooth((d - 0.0025) / 0.004);
  const labels: Lbl[] = [
    {at: subPos(0), text: 'RED', sub: t > tOn1 - 0.1 ? 'ON' : undefined, color: '#FF5A4E', o: lblO(tRed) * near},
    {at: subPos(1), text: 'GREEN', sub: t > tOn2 - 0.1 ? 'ON' : undefined, color: '#5BEA6A', o: lblO(tGreen) * near},
    {at: subPos(2), text: 'BLUE', sub: t > tOff - 0.1 ? 'OFF' : undefined, color: '#6F8CFF', o: lblO(tBlue) * near},
  ];
  const hairO = smooth((t - tWhole + 0.2) / 0.8) * (1 - smooth((t - tSoon - 0.2) / 0.8));
  const hairSlide = (1 - smooth((t - tWhole + 0.3) / 1.2)) * 0.012 + smooth((t - tSoon) / 1.4) * 0.014;
  const hairDir = new THREE.Vector3(Math.cos(0.42), Math.sin(0.42), 0);
  const hairN = new THREE.Vector3(-hairDir.y, hairDir.x, 0);
  const hairC = target.clone().add(hairN.clone().multiplyScalar(-1.7 * PITCH - hairSlide)).add(new THREE.Vector3(0, 0, 0.0004));
  const scaleLbl: Lbl[] = [
    {at: target.clone().add(new THREE.Vector3(0, PITCH * 0.6, 0)), text: 'ONE PIXEL', sub: '≈ 0.05 mm', color: P.LIME, o: smooth((t - tWhole) / 0.4) * (1 - smooth((t - tSoon) / 0.5)), dy: -170},
    {at: hairC.clone().add(hairDir.clone().multiplyScalar(4.2 * PITCH)), text: 'A THIN HAIR', sub: '≈ 0.05 mm', color: P.INK, o: smooth((t - tHair + 0.1) / 0.4) * (1 - smooth((t - tSoon) / 0.5)), dy: -150},
  ];

  // reticle on "go inside"
  const ret = smooth((t - tGo + 0.6) / 0.4) * (1 - smooth((t - tGo - 1.6) / 0.5));
  const rp = projectN(target, cam, p.width, p.height);
  const retS = lerp(120, 34, smooth((t - tGo + 0.6) / 1.4)) * u;

  const credit = smooth((t - tGogh + 0.2) / 0.5) * (1 - smooth((t - tGo) / 0.5));
  const inset = smooth((t - tSome) / 0.5) * (1 - smooth((t - tStill - 1.4) / 0.6));
  const glowO = (t0: number) => (0.55 + 0.45 * Math.exp(-((t - t0) ** 2) / 0.08)) * smooth((t - t0 + 0.2) / 0.3);

  return (
    <AbsoluteFill>
      {bg && sun && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.NoToneMapping}}>
        <SceneBg tex={bg} />
        <RigN cam={cam} />
        <PhoneLights P={P} />
        <Soft pos={new THREE.Vector3(0, 0, -0.6)} scale={4.5} color="#E8C24A" opacity={0.10 * (1 - close)} />
        <Phone tex={sun} blend={blend} P={P} rotY={rotY} rotX={rotX} pos={[ph.x, ph.y, ph.z]} />
        {/* bloom on the two lit subpixels while we are among them */}
        <Soft pos={subPos(0).add(new THREE.Vector3(0, 0, 0.00005))} scale={PITCH * 0.9} color="#FF3B30" opacity={0.5 * near * glowO(tRed) * (1 - blend)} />
        <Soft pos={subPos(1).add(new THREE.Vector3(0, 0, 0.00005))} scale={PITCH * 0.9} color="#35E04A" opacity={0.5 * near * glowO(tGreen) * (1 - blend)} />
        {hairO > 0.01 && <mesh position={hairC} rotation={[0, 0, 0.42 + Math.PI / 2]}>
          <cylinderGeometry args={[0.000275, 0.000275, 0.03, 24]} />
          <meshStandardMaterial color="#5A3F2C" roughness={0.42} metalness={0.05} transparent opacity={hairO} />
        </mesh>}
        <Ring t={t} t0={tYellow} P={P} at={[target.x, target.y, ZS + 0.0002]} r0={d * 0.05} r1={DBLEND * 0.42} />
      </ThreeCanvas>}
      <Labels l={[...labels, ...scaleLbl]} cam={cam} w={p.width} h={p.height} u={u} P={P} />
      {ret > 0.01 && rp.vis && <div style={{position: 'absolute', left: rp.x - retS / 2, top: rp.y - retS / 2, width: retS, height: retS,
        border: `${3 * u}px solid ${P.LIME}`, opacity: ret, boxShadow: `0 0 18px ${P.LIME}`}} />}
      <Credit title="Sunflowers" sub={'VINCENT VAN GOGH · 1888\nNATIONAL GALLERY, LONDON · PUBLIC DOMAIN'} o={credit} P={P} u={u} x={170} y={300} />
      <Diamonds o={inset} P={P} u={u} />
    </AbsoluteFill>
  );
};
