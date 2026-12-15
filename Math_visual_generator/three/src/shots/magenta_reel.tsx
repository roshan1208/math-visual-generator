/** magenta reel hero (vertical 1080x1920): "Find this pink" (REELS_PLANS #32).
 * Frame 0: the dark room's rainbow on the wall, a hot-pink target chip, "≠" and the picker's chip. An eyedropper ring
 * walks the band one colour per beat (its chip shows what it samples; the "≠" jolts each time), slides past violet into
 * the dark wall (chip goes black): NOT THERE. Two lamps, red and violet, aim at that dark spot; their spots slide into
 * one; magenta blooms, the chips match ("="). Pull back: the band lifts off the wall and bends until its ends meet, the
 * magenta spot rides into the gap and floods it (payoff); held on the closed ring. Hard cut back to frame 0.
 * Times come from shots.json events (vars). Models: magenta_common.tsx (the long video's room, band and ring). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam} from '../lib';
import type {HeroCtx} from '../kit/heroes';
import {BAND, Env, Fan, Flash, MAG, Prism, RingBand, Room, RoomDust, SceneBgColor, Shaft, Spill, Spot, WallBand, WallPool,
  bandPt, camAt, clamp01, fNm, lerp, mixCam, pal, projectN, ringFrame, RigN, shake, shakeCam, smooth, smoother, wlRGB} from './magenta_common';

const RED = '#FF2A14', VIO = '#7A2CFF';
const RED_RGB = [255, 42, 20], VIO_RGB = [122, 44, 255], MAG_RGB = [255, 63, 210], DARK_RGB = [20, 16, 44];
const UI = '"Lucida Sans Unicode", "Lucida Grande", sans-serif';
const AXIS = 470;                                    // the text column's centre (design px), clear of the right safe zone
const CHIP_Y = 600, CHIP_S = 168, CHIP_DX = 128;     // the two chips' centre line: target (left) and sampled (right)
const TH = 2.2;                                      // band thickness vs the long video's (spread exaggerated: description)
const SPOT = bandPt(1.22, 0);                        // the dark wall past violet
const F_STOPS = [0.05, 0.30, 0.41, 0.57, 0.77, 0.92];  // red 685, orange 610, yellow 577, green 529, blue 469, violet 424 nm
const envF = (f: number) => smooth(f / 0.07) * smooth((1 - f) / 0.1);
const mixRGB = (a: number[], b: number[], k: number) => a.map((x, i) => x + (b[i] - x) * k);
const css = (c: number[]) => `rgb(${c.map((x) => Math.round(Math.max(0, Math.min(255, x)))).join(',')})`;
const bumpAt = (t: number, t0: number, life = 0.35) => (t < t0 ? 0 : Math.exp(-(t - t0) / life));

/** The band on the wall at thickness s (scaled about its own centre line). */
const ThickBand: React.FC<{o: number; s: number}> = ({o, s}) => (
  <group position={[0, BAND.y * (1 - s), 0]} scale={[1, s, 1]}><WallBand o={o} /></group>
);

/** The magenta that fills the ring's gap (our own soft arc, same linear profile as the ribbon, feathered into both
 * rainbow ends so no seam shows). fill 0..1 grows from both ends to the middle. Angles: the gap is a in [0.8pi, 1.2pi]
 * measured from the top (magenta_common ringFrame), i.e. theta in [-0.7pi, -0.3pi] from +x. */
const GapArc: React.FC<{at: THREE.Vector3; R: number; w: number; fill: number; o: number; glow: number}> = ({at, R, w, fill, o, glow}) => {
  const mat = React.useMemo(() => new THREE.ShaderMaterial({
    uniforms: {uFill: {value: 0}, uO: {value: 1}, uGlow: {value: 0}, uR: {value: R}, uW: {value: w}},
    vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform float uFill; uniform float uO; uniform float uGlow; uniform float uR; uniform float uW; varying vec2 vP;
      void main(){ float PI = 3.14159265; float r = length(vP); float th = atan(vP.y, vP.x);
        float g = (th + 0.3 * PI) / (-0.4 * PI);                       // 0 at the violet end, 1 at the red end
        float ends = smoothstep(-0.42, 0.04, g) * (1.0 - smoothstep(0.96, 1.42, g));
        float vis = smoothstep(0.0, 0.1, uFill * 0.62 - min(g, 1.0 - g));
        float x = abs(r - uR) / (uW * 0.5); float a = max(0.0, 1.0 - x);
        vec3 vio = pow(vec3(0.36, 0.07, 0.77), vec3(2.2)), red = pow(vec3(0.69, 0.0, 0.0), vec3(2.2)), mag = pow(vec3(1.0, 0.25, 0.82), vec3(2.2));
        float m = 1.0 - smoothstep(0.0, 0.5, abs(g - 0.5));           // 1 in the middle of the gap
        vec3 c = g < 0.5 ? mix(vio, mag, smoothstep(0.0, 0.5, g)) : mix(mag, red, smoothstep(0.5, 1.0, g));
        c *= 1.0 + uGlow * 0.8 * m;
        gl_FragColor = vec4(c * a * ends * vis * uO, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  }), [R, w]);
  mat.uniforms.uFill.value = fill; mat.uniforms.uO.value = o; mat.uniforms.uGlow.value = glow;
  return <mesh position={at} material={mat} renderOrder={10}><ringGeometry args={[R - w / 2, R + w / 2, 200, 1, -0.88 * Math.PI, 0.76 * Math.PI]} /></mesh>;
};

export const MagentaReel: React.FC<HeroCtx> = ({p, t, k, vars: v}) => {
  const W = p.width, H = p.height;
  const P = pal({});
  const dur = v.dur;

  // ---- the eyedropper's walk: one colour per beat, arriving on the beat; then past violet into the dark
  const keys: [number, number][] = [[v.red, F_STOPS[0]], [v.orange, F_STOPS[1]], [v.yellow, F_STOPS[2]], [v.green, F_STOPS[3]],
    [v.blue, F_STOPS[4]], [v.violet, F_STOPS[5]]];
  let f = F_STOPS[0];
  for (let i = 1; i < keys.length; i++) f = lerp(f, keys[i][1], smoother((t - keys[i][0] + 0.3) / 0.3));
  f = lerp(f, 1.22, smoother((t - v.past + 0.85) / 0.85));
  const steps = keys.map(([tk]) => tk).concat([v.past]);

  // ---- band, lamps, ring
  const thick = 1.9 + 0.3 * smoother((t - v.flare + 0.08) / 0.16) + 0.45 * bumpAt(t, v.flare, 0.22) * smooth((t - v.flare + 0.08) / 0.08);
  const bandGlow = 1 + 0.6 * bumpAt(t, v.flare, 0.3);
  const rOn = smooth((t - v.lampr + 0.15) / 0.3), vOn = smooth((t - v.lampv + 0.15) / 0.3);
  const join = smoother((t - v.lampv - 0.35) / (v.match - v.lampv - 0.35));
  const rAt = SPOT.clone().add(new THREE.Vector3(-0.9 * (1 - join), 0.14 * (1 - join), 0));
  const vAt = SPOT.clone().add(new THREE.Vector3(0.9 * (1 - join), -0.14 * (1 - join), 0));
  const LAMP_R = SPOT.clone().add(new THREE.Vector3(-2.1, 2.75, 2.6)), LAMP_V = SPOT.clone().add(new THREE.Vector3(2.0, 2.75, 2.6));
  const meet = v.gap - 0.6;
  const bend = smoother((t - v.bend - 0.25) / (meet - v.bend - 0.25));
  const fill = smoother((t - meet) / (v.gap - meet));
  const fr = ringFrame(0, 1);
  const ringMid = new THREE.Vector3(fr.centre.x, fr.centre.y - fr.R, fr.centre.z);
  const gapPt = new THREE.Vector3(fr.centre.x, fr.centre.y - 2 * fr.R, fr.centre.z);
  const ride = smoother((t - v.bend - 0.2) / (meet - v.bend - 0.2));
  const spotPos = SPOT.clone().lerp(gapPt, ride);
  const lampsO = 1 - smooth((t - v.bend) / 0.9);
  const wallBandO = 1 - smooth((t - v.bend - 0.1) / 0.3);
  const ringO = smooth((t - v.bend - 0.1) / 0.3);
  const magOnWall = Math.min(rOn, vOn) * (0.3 + 0.7 * join) * (1 - smooth((t - v.bend - 0.2) / 0.4));
  const travel = smooth((t - v.bend - 0.1) / 0.4) * (1 - smooth((t - v.gap) / 0.5));
  const pay = smooth((t - v.gap + 0.05) / 0.25);
  const breath = 0.85 + 0.15 * Math.sin((t - v.gap) * 2.2);

  // ---- camera: frame 0 (whole band) -> follow the picker -> the dark spot -> lamps -> pull back to the ring -> slow push
  const lookBand = (ff: number, dy = -0.35) => bandPt(ff, dy);
  const C0 = camAt(lookBand(0.5), 15.5, 97, 5, 40);
  let cam: Cam = camAt(lookBand(0.5), lerp(15.5, 15.0, smooth(t / v.red)), 97, 5, 40);
  const walkF = 0.5 + 0.42 * (Math.min(f, 1.0) - 0.5);
  cam = mixCam(cam, camAt(lookBand(walkF), 13.6, 96, 5, 40), smoother((t - v.red + 0.4) / 0.8));
  if (t > v.red) cam = mixCam(cam, camAt(lookBand(walkF), 13.6, 96, 5, 40), 1);
  cam = mixCam(cam, camAt(lookBand(1.04, -0.3), 11.8, 95, 5, 40), smoother((t - v.violet - 0.05) / (v.past - v.violet - 0.05)));
  cam = mixCam(cam, camAt(SPOT.clone().add(new THREE.Vector3(-0.15, 0.55, 0)), 11.2, 92, 7, 40), smoother((t - v.two + 0.2) / 1.1));
  const RING = camAt(ringMid.clone().add(new THREE.Vector3(0, 0.3, 0)), 12.2, 90, 6, 40);
  cam = mixCam(cam, RING, smoother((t - v.bend) / (meet + 0.3 - v.bend)));
  if (t > meet + 0.3) cam = camAt(ringMid.clone().add(new THREE.Vector3(0, 0.3, 0)), lerp(12.2, 11.3, smooth((t - meet - 0.3) / (dur - meet - 0.3))),
    90 + 1.6 * Math.sin((t - meet - 0.3) * 0.35), 6, 40);
  const drift = new THREE.Vector3(0.05 * Math.sin(t * 0.41), 0.03 * Math.sin(t * 0.33 + 1), 0);
  cam = {pos: cam.pos.clone().add(drift), look: cam.look, fov: cam.fov};
  cam = shakeCam(cam, shake(t, v.flare, 0.02).add(shake(t, v.nope, 0.025)).add(shake(t, v.match, 0.03)).add(shake(t, v.gap, 0.06)));
  void C0;

  // ---- what the picker samples
  let sample: number[];
  if (t < v.two) {
    const fb = Math.min(f, 1);
    const onBand = wlRGB(fNm(fb)).map((x) => x * (0.25 + 0.75 * envF(fb)));
    sample = mixRGB(onBand, DARK_RGB, clamp01((f - 0.98) / 0.1));
  } else {
    const cov = (a: THREE.Vector3) => Math.exp(-((a.distanceTo(SPOT) / 0.6) ** 2));
    const lit = DARK_RGB.map((x, i) => x + rOn * cov(rAt) * RED_RGB[i] + vOn * cov(vAt) * VIO_RGB[i]);
    sample = mixRGB(lit, MAG_RGB, smooth((t - v.match + 0.35) / 0.35));
  }
  const matched = smooth((t - v.match) / 0.2);
  const unread = 1 - smooth((t - v.red + 0.25) / 0.2);
  sample = mixRGB(sample, DARK_RGB, unread);

  // ---- HUD positions (design px)
  const pPick = t < v.bend ? projectN(f <= 1.1 ? bandPt(f) : SPOT, cam, W, H) : projectN(spotPos, cam, W, H);
  const pickO = smooth((t - v.red + 0.55) / 0.3) * (1 - smooth((t - meet + 0.2) / 0.4));
  const pickDrop = (1 - smoother((t - v.red + 0.55) / 0.5)) * 60;
  const chipsO = 1 - smooth((t - v.bend - 0.4) / 0.5);
  const jolt = steps.reduce((a, s) => a + bumpAt(t, s, 0.12), 0) * (1 - matched);
  const signPop = 1 + 0.35 * bumpAt(t, v.match, 0.18);
  const sp = projectN(SPOT, cam, W, H), gp = projectN(gapPt, cam, W, H), bp = projectN(bandPt(0.5), cam, W, H);
  const pickR = 74;

  return (
    <AbsoluteFill style={{background: '#0B0A1F'}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color="#0B0A1F" />
        <Env />
        <RigN cam={cam} />
        <Room P={P} window={0} />
        <Prism P={P} />
        <pointLight position={[bandPt(0.5).x, 0.6, -2.6]} intensity={2.4 * wallBandO} distance={7} color="#ff9fd0" />
        <Spill o={wallBandO} caustic={0} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.3)} size={8} />
        <Fan grow={1} o={wallBandO} wall={0} />
        <ThickBand o={wallBandO * bandGlow} s={thick} />
        {ringO > 0.01 && <RingBand k={bend} fill={0} o={ringO * (1 + 0.25 * pay * breath)} w={BAND.h * TH} />}
        {fill > 0.001 && <GapArc at={new THREE.Vector3(fr.centre.x, fr.centre.y - fr.R, fr.centre.z + 0.001)} R={fr.R} w={BAND.h * TH} fill={fill} o={ringO * (1 + 0.25 * pay * breath)} glow={pay * breath} />}
        {/* the room floods with magenta at the payoff */}
        <WallPool at={ringMid} w={9} h={7} color={MAG} o={0.32 * pay * breath} />
        <Spot pos={gapPt} scale={2.4} color={MAG} o={0.3 * pay * breath} order={14} />
        
        {lampsO > 0.01 && <>
          <Shaft a={LAMP_R} b={rAt} r={0.05} color={RED} s={0.6 * rOn * lampsO} power={2.5} />
          <Shaft a={LAMP_R} b={rAt} r={0.18} color={RED} s={0.13 * rOn * lampsO} power={2} />
          <Shaft a={LAMP_V} b={vAt} r={0.05} color={VIO} s={0.75 * vOn * lampsO} power={2.5} />
          <Shaft a={LAMP_V} b={vAt} r={0.18} color={VIO} s={0.16 * vOn * lampsO} power={2} />
          <WallPool at={rAt} w={1.2} h={1.2} color={RED} o={0.9 * rOn * lampsO * (1 - 0.5 * join)} />
          <WallPool at={vAt} w={1.2} h={1.2} color={VIO} o={1.0 * vOn * lampsO * (1 - 0.5 * join)} />
        </>}
        {magOnWall > 0.01 && <>
          <WallPool at={spotPos} w={1.7} h={1.7} color={MAG} o={0.85 * magOnWall} />
          <Spot pos={spotPos} scale={0.75} color="#ffe0f6" o={0.35 * magOnWall * smooth((t - v.match) / 0.3)} order={14} />
        </>}
        {travel > 0.01 && <Spot pos={spotPos} scale={1.2} color={MAG} o={0.75 * travel} order={14} />}
      </ThreeCanvas>
      <Flash t={t} t0={v.flare} x={bp.x} y={bp.y} color="#ffffff" W={W} H={H} power={0.55} />
      <Flash t={t} t0={v.match} x={sp.x} y={sp.y} color={MAG} W={W} H={H} power={0.8} />
      <Flash t={t} t0={v.gap} x={gp.x} y={gp.y} color={MAG} W={W} H={H} power={1.5} />

      {/* the eyedropper: a colour-picker ring filled with what it samples, a leader up to its chip */}
      {pickO > 0.01 && (() => {
        const x = pPick.x, y = pPick.y - pickDrop * k, r = pickR * k;
        const cx = (AXIS + CHIP_DX) * k, cy = (CHIP_Y + CHIP_S / 2 + 10) * k;
        return <>
          {chipsO > 0.01 && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.55 * pickO * chipsO}}>
            <path d={`M ${x} ${y - r} C ${x} ${(y - r + cy) / 2}, ${cx} ${(y - r + cy) / 2 + 40 * k}, ${cx} ${cy}`} fill="none"
              stroke="#ECEBFF" strokeWidth={2.5 * k} strokeDasharray={`${6 * k} ${7 * k}`} />
          </svg>}
          <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', opacity: pickO,
            border: `${22 * k}px solid ${css(sample)}`, boxSizing: 'border-box',
            boxShadow: `0 0 0 ${3 * k}px #ffffff, inset 0 0 0 ${3 * k}px #ffffff, 0 ${10 * k}px ${30 * k}px rgba(0,0,0,0.6), 0 0 ${26 * k}px ${css(sample)}`}} />
          <div style={{position: 'absolute', left: x - 5 * k, top: y - 5 * k, width: 10 * k, height: 10 * k, borderRadius: '50%', opacity: pickO,
            background: '#ffffff', boxShadow: `0 0 ${8 * k}px rgba(0,0,0,0.8)`}} />
        </>;
      })()}

      {/* the chips: target pink vs what the picker reads */}
      {chipsO > 0.01 && <div style={{position: 'absolute', inset: 0, opacity: chipsO}}>
        {[[AXIS - CHIP_DX, MAG_RGB], [AXIS + CHIP_DX, sample]].map(([cxv, col], i) => {
          const cx = cxv as number, c = col as number[], s = CHIP_S * (i === 1 ? 1 + 0.06 * jolt : 1);
          return <div key={i} style={{position: 'absolute', left: (cx - s / 2) * k, top: (CHIP_Y - s / 2) * k,
            width: s * k, height: s * k, borderRadius: 26 * k, background: css(c),
            boxShadow: `0 ${10 * k}px ${34 * k}px rgba(0,0,0,0.55), 0 0 ${(i === 0 || matched > 0.5 ? 46 : 22) * k}px ${css(c)}, inset 0 0 0 ${3 * k}px rgba(255,255,255,0.22)`}} />;
        })}
        <div style={{position: 'absolute', left: AXIS * k, top: CHIP_Y * k, transform: `translate(-50%, -52%) translateX(${Math.sin(t * 60) * 7 * jolt * k}px) scale(${signPop})`,
          fontFamily: UI, fontWeight: 700, fontSize: 110 * k, lineHeight: 1, color: matched > 0.5 ? '#ffe3f7' : '#ECEBFF',
          textShadow: matched > 0.5 ? `0 0 ${30 * k}px ${MAG}, 0 0 ${60 * k}px ${MAG}` : `0 ${3 * k}px ${16 * k}px rgba(0,0,0,0.85)`}}>
          {matched > 0.5 ? '=' : '≠'}</div>
        {unread > 0.01 && <div style={{position: 'absolute', left: (AXIS + CHIP_DX) * k, top: CHIP_Y * k, transform: 'translate(-50%, -52%)', opacity: unread,
          fontFamily: UI, fontWeight: 700, fontSize: 96 * k, lineHeight: 1, color: '#ECEBFF', textShadow: `0 ${3 * k}px ${16 * k}px rgba(0,0,0,0.85)`}}>?</div>}
      </div>}
    </AbsoluteFill>
  );
};
