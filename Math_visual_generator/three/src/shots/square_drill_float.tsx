/** square_drill float ("wander: Its" -> "corners").
 * The bit turning slowly in its guide, seen from an angle; a LIME marker on its axis traces the centre's real loop
 * (4 ellipse arcs, 3 laps the opposite way per turn), a fixed DIM cross marks where a normal drill's axis would stay.
 * "Three laps": exactly one turn of the bit while the lap counter runs 1·2·3; "the opposite way": two arrows.
 * Watts (1917): the patent card, the camera pulls back to the whole assembly: GUIDE, FLOATING CHUCK (its inner plate
 * slides with the bit, the housing turns glassy to show it), CUTTING EDGES (the flutes lit). Last frame: straight
 * top-down on the guide's opening (432 px) with the bit at θ = 0, matching the Manim corners section. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, MONO, Rig, ShotProps, cue, orbitCam, ramp, useT, win} from '../lib';
import {Bit, Chuck, DEPTH, Env, FONT, Glow, L, Lights, Note, PLATE_T, Pin, SHANK_L, SceneBg, TAU, Workshop,
  bump, centre, integrate, mixCam, pal, smooth, snapPhase, topCam, useBg, useMats, w3} from './square_drill_common';

const arcArrow = (r: number, a0: number, a1: number, y: number, tube: number) => {
  const pts = Array.from({length: 64}, (_, i) => { const a = a0 + ((a1 - a0) * i) / 63; return new THREE.Vector3(r * Math.cos(a), y, -r * Math.sin(a)); });
  const body = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 64, tube, 8, false);
  const end = pts[63], dir = pts[63].clone().sub(pts[61]).normalize();
  const head = new THREE.ConeGeometry(tube * 3.2, tube * 9, 16); head.translate(0, tube * 4.5, 0);
  head.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir)); head.translate(end.x, end.y, end.z);
  return {body, head};
};

export const SquareDrillFloat: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const T = p.dur;
  const bg = useBg();
  const M = useMats(P);

  // ---- cues ----
  const tThree = cue(p, 'Three', 1, 'wander'), tOpp = cue(p, 'opposite', 1, 'wander'), tBitW = cue(p, 'bit', 1, 'wander');
  const tSound = cue(p, 'Sound', 1, 'wander'), tHere = cue(p, 'Here', 1, 'wander');
  const t1917 = cue(p, '1917', 1, 'watts'), tGuide = cue(p, 'guide', 1, 'watts'), tChuck = cue(p, 'chuck', 1, 'watts');
  const tWander = cue(p, 'wander', 1, 'watts'), tTri = cue(p, 'triangle', 1, 'watts'), tGrooves = cue(p, 'grooves', 1, 'watts');

  // ---- spin: exactly one turn from "Three" to "bit"; constant speed; ends on a vertex straight up ----
  const w = -TAU / (tBitW - tThree);
  const slow = (s: number) => w * (1 - 0.55 * smooth((s - (tTri - 0.5)) / 2.5));
  const raw = (s: number) => integrate(slow, s);
  const ph = snapPhase(raw(T));
  const theta = raw(t) + ph;
  const thAt = (s: number) => raw(s) + ph;
  const [cx, cy] = centre(theta);

  // the bit sits in its hole, top 0.2 above the plate, sinking flush at the end (to match the 2D top view)
  const tTop0 = tGrooves + 0.5;
  const yb = PLATE_T + 0.2 - L - 0.2 * smooth((t - tTop0) / (T - 0.2 - tTop0));
  const bitPos = new THREE.Vector3(cx, yb, -cy);
  const topY = yb + L + 0.006;

  // ---- the centre's loop: a LIME trail of the last ~1.25 s (a bit more than one lap) ----
  const trail = useMemo(() => {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * 200), 3));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(3 * 200), 3));
    const l = new THREE.Line(g, new THREE.LineBasicMaterial({vertexColors: true, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending}));
    l.frustumCulled = false; l.renderOrder = 45; return l;
  }, []);
  const lime = new THREE.Color(P.LIME), dimL = win(t, 0.25, tTop0 + 1.5, 0.5);
  {
    const pos = trail.geometry.attributes.position as THREE.BufferAttribute, col = trail.geometry.attributes.color as THREE.BufferAttribute;
    const span = Math.abs((TAU / 3) / w) * 1.08;
    for (let i = 0; i < 200; i++) {
      const s = Math.max(0, t - span + (span * i) / 199); const [x, y] = centre(thAt(s));
      pos.setXYZ(i, x, topY + 0.002, -y); const k = (i / 199) ** 1.5 * dimL; col.setXYZ(i, lime.r * k, lime.g * k, lime.b * k);
    }
    pos.needsUpdate = true; col.needsUpdate = true;
  }

  // ---- arrows on "the opposite way" ----
  const arrows = useMemo(() => ({big: arcArrow(0.64, 1.2, -0.3, 0, 0.011), small: arcArrow(0.13, -0.4, 1.6, 0, 0.006)}), []);
  const arrO = win(t, tOpp - 0.25, tHere + 0.8, 0.4);

  // ---- assembly reveal (Watts) ----
  const asm = smooth((t - (t1917 - 0.3)) / 1.6);                 // shank + chuck come in
  const asmOut = smooth((t - (tTri - 0.3)) / 1.2);           // and leave as the triangle is named                     // and leave for the top view
  const chuckO = asm * (1 - asmOut);
  const glassy = win(t, tChuck - 0.2, tWander + 1.2, 0.5);      // the housing turns see-through to show the float
  const shankO = asm * (1 - asmOut);
  const endK = smooth((t - (T - 1.0)) / 0.9);                   // dim to the backdrop for the 2D cut

  // ---- camera ----
  const c0 = orbitCam(new THREE.Vector3(0.0, topY - 0.08, 0.0), 3.3 - 0.2 * ramp(t, 0, tThree), (-62 + 10 * ramp(t, 0, tSound)) * DEG, 57 * DEG, 25);
  const c1 = orbitCam(new THREE.Vector3(0.03, topY - 0.02, 0.0), 2.55, (-48 + 8 * ramp(t, tThree, tHere)) * DEG, 62 * DEG, 25);
  const c2 = orbitCam(new THREE.Vector3(0, 1.0 - 0.75 * smooth((t - (tTri - 0.3)) / 1.6), 0), 5.6 - 2.2 * smooth((t - (tTri - 0.3)) / 1.6), (-36 + 10 * ramp(t, t1917, tGrooves)) * DEG, (17 + 22 * smooth((t - (tTri - 0.3)) / 1.6)) * DEG, 36);
  const c3 = topCam(0, 0, PLATE_T, 432, 10, 1080);
  let cam = mixCam(c0, c1, smooth((t - (tThree - 1.2)) / 1.4));
  cam = mixCam(cam, c2, smooth((t - (t1917 - 0.4)) / 2.2));
  cam = mixCam(cam, c3, Math.pow(smooth((t - tTop0) / Math.max(0.6, T - 0.9 - tTop0)), 1.15));  // settled before the dissolve

  // ---- labels ----
  const laps = Math.max(0, Math.min(3, (3 * (thAt(tThree) - theta)) / TAU));
  const lapsO = win(t, tThree - 0.2, tSound + 0.6, 0.35);
  const vtx = [0, 1, 2].map((k) => { const a = theta + Math.PI / 2 + (k * TAU) / 3; return w3(cx + Math.cos(a) / Math.sqrt(3), cy + Math.sin(a) / Math.sqrt(3), topY - L * 0.45); });
  const front = vtx.reduce((b, v) => (v.distanceTo(cam.pos) < b.distanceTo(cam.pos) ? v : b), vtx[0]);
  const chuckY = yb + L + SHANK_L - 0.25;

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} shadows
                          gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.98}}>
        <SceneBg tex={bg} />
        <Env intensity={0.5} />
        <Rig cam={cam} />
        <Lights P={P} key_={1 - endK} rim={1 - endK} />
        <Workshop M={M} P={P} depth={DEPTH} o={1 - endK} />
        <Bit M={M} P={P} pos={bitPos} theta={theta} o={1 - 0.8 * endK} shankO={shankO}
             edges={0.85 * win(t, tGrooves - 0.25, T + 1, 0.4)} outline={smooth((t - (T - 1.6)) / 0.8)} />
        <Chuck M={M} y={chuckY} off={new THREE.Vector3(cx, 0, -cy)} o={chuckO * (1 - 0.6 * glassy)} />
        {/* the fixed point a normal drill would turn around */}
        {dimL > 0.01 && <group position={[0, topY + 0.003, 0]} renderOrder={44}>
          <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.07, 0.008]} /><meshBasicMaterial color={P.DIM} transparent opacity={0.9 * dimL} depthTest={false} /></mesh>
          <mesh rotation={[-Math.PI / 2, 0, Math.PI / 2]}><planeGeometry args={[0.07, 0.008]} /><meshBasicMaterial color={P.DIM} transparent opacity={0.9 * dimL} depthTest={false} /></mesh>
        </group>}
        <primitive object={trail} />
        {dimL > 0.01 && <mesh position={[cx, topY + 0.004, -cy]} renderOrder={46}>
          <sphereGeometry args={[0.018, 20, 14]} /><meshBasicMaterial color={P.LIME} transparent opacity={dimL} depthTest={false} />
        </mesh>}
        <Glow pos={new THREE.Vector3(cx, topY + 0.01, -cy)} scale={0.2} color={P.LIME} opacity={0.8 * dimL} />
        {/* the opposite way: the bit clockwise (AMBER), its centre anticlockwise (LIME) */}
        {arrO > 0.01 && <group position={[0, topY + 0.01, 0]}>
          <mesh geometry={arrows.big.body} renderOrder={47}><meshBasicMaterial color={P.AMBER} transparent opacity={arrO} depthTest={false} /></mesh>
          <mesh geometry={arrows.big.head} renderOrder={47}><meshBasicMaterial color={P.AMBER} transparent opacity={arrO} depthTest={false} /></mesh>
          <mesh geometry={arrows.small.body} renderOrder={47}><meshBasicMaterial color={P.LIME} transparent opacity={arrO} depthTest={false} /></mesh>
          <mesh geometry={arrows.small.head} renderOrder={47}><meshBasicMaterial color={P.LIME} transparent opacity={arrO} depthTest={false} /></mesh>
        </group>}
        {/* the guide's opening, outlined for the cut to the 2D square */}
        {endK > 0.01 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, PLATE_T + 0.004, 0]} renderOrder={48}>
          <ringGeometry args={[0.5 * Math.SQRT2 - 0.012, 0.5 * Math.SQRT2, 4, 1, Math.PI / 4]} />
          <meshBasicMaterial color={P.INK} transparent opacity={0.85 * endK} depthTest={false} />
        </mesh>}
        <Glow pos={front} scale={0.35} color={P.AMBER} opacity={0.5 * bump(t, tGrooves + 0.2, 0.5)} />
      </ThreeCanvas>}
      {/* lap counter */}
      {lapsO > 0.01 && <div style={{position: 'absolute', left: 70 * u, top: 64 * u, opacity: lapsO, fontFamily: FONT, color: P.INK, textShadow: '0 2px 20px rgba(0,0,0,0.9)'}}>
        <div style={{fontSize: 40 * u, color: P.AMBER, letterSpacing: 2 * u}}>BIT: {Math.min(1, laps / 3).toFixed(2).replace(/^1\.00$/, '1')} TURN</div>
        <div style={{fontSize: 40 * u, color: P.LIME, letterSpacing: 2 * u, marginTop: 10 * u}}>
          CENTRE: {[1, 2, 3].map((k) => <span key={k} style={{opacity: laps >= k - 0.98 ? 1 : 0.25, marginRight: 14 * u}}>{k}</span>)}LAPS
        </div>
      </div>}
      {/* the patents */}
      {(() => { const o = win(t, t1917 - 0.2, tGuide - 0.4, 0.5); return o > 0.01 && (
        <div style={{position: 'absolute', left: 70 * u, top: 60 * u, opacity: o, fontFamily: FONT, color: P.INK, textShadow: '0 2px 20px rgba(0,0,0,0.9)'}}>
          <div style={{fontSize: 30 * u, color: P.DIM, letterSpacing: 4 * u, fontFamily: MONO}}>US PATENTS 1,241,175 &amp; 1,241,176</div>
          <div style={{fontSize: 52 * u, marginTop: 8 * u}}>Harry J. Watts · <span style={{color: P.AMBER}}>1917</span></div>
        </div>); })()}
      <Pin at={new THREE.Vector3(0.95, PLATE_T + 0.02, 1.0)} cam={cam} width={p.width} height={p.height} text="GUIDE" color={P.INK} o={win(t, tGuide - 0.15, tTri - 0.2, 0.4)} u={u} />
      <Pin at={new THREE.Vector3(0.62, chuckY + 0.5, 0)} cam={cam} width={p.width} height={p.height} text="FLOATING CHUCK" color={P.LIME} o={win(t, tChuck - 0.15, tTri - 0.1, 0.4)} u={u} />
      <Pin at={front} cam={cam} width={p.width} height={p.height} text="CUTTING EDGES" color={P.AMBER} o={win(t, tGrooves - 0.1, T - 0.9, 0.4)} u={u} side="l" />
      <Note text="SLOWED DOWN" o={0.85 * win(t, 0.3, T - 0.8, 0.4)} P={P} u={u} />
    </AbsoluteFill>
  );
};
