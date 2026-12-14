/** why_three hook (props.mode = 'hook') and finale (props.mode = 'finale').
 * hook: the Earth already circling the Sun at frame 0, the camera close on it, pulling back. The dial fades in on
 * "dial", glows on "three", and turns to 4 on "four", exactly as the Earth reaches its farthest point (July). From
 * there the exact 4D-gravity fall (same pull at the switch): 7.4 laps into the Sun, the impact landing on "gone".
 * Time runs at one constant speed-up for the whole shot (labelled).
 * finale: the same Sun and Earth on its ordinary orbit, the dial at 3, a slow drift; it holds to the end. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, cue, orbitCam, ramp, useT, win} from '../lib';
import {SERIF, useBg, SceneBg, DeepStars, Dial, Earth, Note, PlaneLight, Sun, WH, Well, julyFall, kepler, orbit4, pal, setTrail, smooth, useDeepStars, useTrail} from './why_three_common';

export const WhyThreeDial: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const hook = (p.mode ?? 'hook') === 'hook';
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 5);
  const trail = useTrail(P.ICE, 0.95);
  const fall = React.useMemo(julyFall, []);

  // ---- timing ----
  const tDial = hook ? cue(p, 'dial', 1, 'hook') : -10;
  const tThree = hook ? cue(p, 'three', 1, 'hook') : -10;
  const tFour = hook ? cue(p, 'four', 2, 'hook') + 0.15 : 1e9;
  const tGone = hook ? cue(p, 'gone', 1, 'fall') : 1e9;
  // one constant speed-up: the fall (to the Sun's surface) spans tFour..tGone
  const yrPerS = hook ? fall.tSun / (tGone - tFour) : 1 / 7;
  const tAgain = hook ? 1e9 : cue(p, 'Again', 1, 'ending');
  const tFreeze = tAgain + 0.7;                      // finale: freeze on the payoff image
  const tm = Math.min(t, tFreeze);
  const tau = hook ? (t - tFour) * yrPerS : (tm - p.dur - 2) * yrPerS;   // years since the switch (finale: always before)

  // ---- the dial (and the law it sets) ----
  const val = hook ? 3 + smooth((t - (tFour - 0.45)) / 0.6) : 3;
  const law = val;
  const RE = 0.15;

  // ---- the Earth ----
  let ex: number, ey: number, gone = 0;
  if (tau < 0) [ex, ey] = kepler(tau);               // aphelion exactly at the switch
  else {
    const o = orbit4(Math.min(tau, fall.tSun), fall.ra, fall.q, fall.k, Math.PI);
    ex = o.x; ey = o.y; gone = smooth((tau - fall.tSun * 0.985) / (fall.tSun * 0.02));
  }
  const earth = WH(ex, ey, law, RE);

  // trail: the last ~0.85 yr before the switch, then the whole fall, riding on the well
  const pts: THREE.Vector3[] = [];
  const back = 0.85;
  const n0 = 300;
  for (let i = 0; i <= n0; i++) {
    const s = Math.min(tau, 0) - back + (back * i) / n0;
    const [x, y] = kepler(s); pts.push(WH(x, y, law, 0.02));
  }
  if (tau > 0) {
    const tt = Math.min(tau, fall.tSun), n1 = 2400;
    for (let i = 1; i <= n1; i++) {
      const a = 1 - Math.pow(1 - i / n1, 3);        // dense near the end, where the laps get fast
      const o = orbit4(tt * a, fall.ra, fall.q, fall.k, Math.PI); pts.push(WH(o.x, o.y, law, 0.02));
    }
  }
  setTrail(trail, hook ? pts : pts.slice(-260));

  // ---- camera: close on the lit Earth -> the whole well, tilted; follows the fall down the funnel ----
  const k = hook ? smooth((t - 0.2) / Math.max(2, tDial - 0.6)) : 1;
  const sink = hook ? smooth(ramp(t, tFour + 1, tGone)) : 0;
  const look0 = earth.clone().add(new THREE.Vector3(0, 0, 0));
  const wideLook = new THREE.Vector3(0, -0.35 - 0.9 * sink, 0);
  const look = look0.clone().lerp(wideLook, k);
  const dist = 0.95 + (8.0 - 0.95) * k - (hook ? 0.6 * sink : -0.5 * ramp(tm, 0, p.dur));
  // close-up starts on the Earth's sunlit three-quarter side, then swings to the wide view
  const e0 = hook ? (() => { const [x, y] = kepler(-tFour * yrPerS); return WH(x, y); })() : earth;
  const azSun = Math.atan2(-e0.z, -e0.x);
  const azWide = (-32 + (hook ? 14 * ramp(t, tFour - 3, tGone + 2) : 12 * ramp(tm, 0, p.dur))) * DEG;
  let az0 = azSun + 62 * DEG;
  while (az0 - azWide > Math.PI) az0 -= 2 * Math.PI;
  while (azWide - az0 > Math.PI) az0 += 2 * Math.PI;
  const az = az0 + (azWide - az0) * k;
  const el = (12 + 20 * k + (hook ? 8 * sink : 0)) * DEG;
  const cam = orbitCam(look, dist, az, el, 38);

  // ---- impact ----
  const hit = hook ? Math.exp(-Math.max(0, t - tGone) / 0.35) * (t > tGone - 0.05 ? 1 : 0) : 0;

  // ---- dial ----
  const dialO = hook ? win(t, tDial - 0.2, p.dur + 5, 0.6) : 1;
  const lit = hook ? ramp(t, tThree - 0.2, tThree + 0.4) : 1;

  // orbit guide: the ordinary path, faint
  const guide = React.useMemo(() => {
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({length: 361}, () => new THREE.Vector3())),
      new THREE.LineBasicMaterial({color: P.INK, transparent: true, opacity: 0.3, depthWrite: false}));
    l.frustumCulled = false; return l;
  }, [P.INK]);
  guide.geometry.setFromPoints(Array.from({length: 361}, (_, i) => { const [x, y] = kepler(i / 360); return WH(x, y, law, 0.01); }));
  (guide.material as THREE.LineBasicMaterial).opacity = 0.3 * (hook ? 1 - ramp(t, tFour, tFour + 2) * 0.6 : 1);

  const dialSize = 250 * u;
  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} u={p.width / 1920} />
        <ambientLight intensity={0.07} />
        <Well law={law} color={law > 3.5 ? P.ROSE : P.ICE} o={0.9} />
        <primitive object={guide} />
        <primitive object={trail.line} />
        <group position={[0, WH(0, 0, law).y, 0]}><Sun amber={P.AMBER} r={0.2} flare={hit} t={t} light={0} /></group>
        <PlaneLight />
        {gone < 1 && <Earth pos={earth} r={RE} o={1 - gone} spin={t * 0.35} />}
        {hook && <Glow pos={WH(0, 0, law)} scale={6 * hit} color={P.ROSE} opacity={0.6 * hit} />}
      </ThreeCanvas>}
      <Dial x={170 * u} y={175 * u} size={dialSize} value={val} P={P} o={dialO} lit={lit} />
      {hook && <Note P={P} u={u} o={win(t, tFour + 0.4, p.dur + 5, 0.5)}
        lines={['SIMULATED: NEWTON’S GRAVITY', 'IN 4 DIRECTIONS, SAME PULL AT THE SWITCH', `TIME SPED UP ${Math.round(yrPerS * 365.25 * 86400 / 1e6)} MILLION×`, 'SIZES NOT TO SCALE', 'SURFACE: GRAVITY’S ENERGY WELL']} />}
      {!hook && <Note P={P} u={u} o={win(t, 0.3, p.dur + 5, 0.5)} lines={['TIME SPED UP', 'SIZES NOT TO SCALE', 'SURFACE: GRAVITY’S ENERGY WELL']} />}
      {!hook && (() => { const k = ramp(t, tFreeze, tFreeze + 1.0); return k > 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: p.height * 0.80, textAlign: 'center', opacity: k}}>
          <div style={{display: 'inline-block', padding: `${18 * u}px ${46 * u}px`, borderRadius: 18 * u, background: 'rgba(6,8,16,0.82)',
                       boxShadow: '0 10px 40px rgba(0,0,0,0.5)'}}>
            <span style={{fontFamily: SERIF, fontSize: 64 * u, color: P.AMBER}}>Three directions.</span>
            <span style={{fontFamily: SERIF, fontSize: 64 * u, color: P.INK}}> The only number that works.</span>
          </div>
        </div>); })()}
    </AbsoluteFill>
  );
};
