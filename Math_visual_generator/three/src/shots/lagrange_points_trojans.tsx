/** lagrange_points "trojans" (trojans → the end): the Sun–Jupiter landscape. 1906: Achilles 60° ahead of Jupiter, then
 * Patroclus 60° behind; the swarms bloom (7,000 drawn points standing for 15,000+ known), each rock looping round its
 * hilltop (the long-period libration of linear theory: inside = faster = moves ahead); four loops traced; then the
 * ending: five beacons, the three passes pulse, the two hilltops glow LIME, and a slow pull-out to hold. mu = 0.012. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Glow, Rig, ShotProps, cue, ramp, rng, useT, win} from '../lib';
import {
  Beacon, Card, DeepStars, Jupiter, Key, Labels, Landscape, Note, RimLight, S, SUNC, SceneBg, Sun, V,
  camKeys, drift, sunVis, makeLand, pal, setFat, smooth, useBg, useDeepStars, useFat,
} from './lagrange_points_common';

const MU = 0.012;
const N_PER = 3500;
const OMEGA = 0.55;          // visual libration rate (rad/s): one loop ≈ 11 s on screen (≈ 150 years in reality)

type Rock = {c: number; A: number; B: number; ph: number; dr: number; lift: number; d: number; b: number};

export const LagrangePointsTrojans: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const land = React.useMemo(() => makeLand(MU), []);
  const L = land.L;
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 33);
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  const t1906 = c('1906'), tSixty = c('sixty', 1), tRight = c('Right'), tMonths = c('Months'), tBehind = c('behind');
  const tToday = c('Today'), tThousand = c('thousand'), tTwo = c('Two'), tOrbit = c('orbit');
  const tTrojans = c('Trojans'), tAch = c('Achilles'), tEach = c('each'), tLoop = c('loop', 1, 'swarm'), tLap = c('lap');
  const tSo = c('So', 1, 'ending'), tFive = c('five', 1, 'ending'), tThree = c('Three'), tBal = c('balancing'), tHills = c('hilltops', 1, 'ending');
  const tSome = c('Some'), tRiding = c('riding');

  // ---- the swarms (seeded) ----
  const rocks = React.useMemo(() => {
    const r = rng(1906); const out: Rock[] = [];
    for (let k = 0; k < 2 * N_PER; k++) {
      const A = (4 + 27 * Math.pow(r(), 1.25)) * Math.PI / 180;
      out.push({c: k < N_PER ? 60 : -60, A, B: A * (0.18 + 0.12 * r()), ph: r() * Math.PI * 2, dr: (r() - 0.5) * 0.07,
                lift: 0.015 + 0.22 * Math.pow(r(), 2.2), d: r(), b: 0.35 + 0.65 * Math.pow(r(), 2)});
    }
    return out;
  }, []);
  const rockAt = (q: Rock, tt: number): [number, number, number] => {
    const th = OMEGA * tt + q.ph;
    const ang = (q.c * Math.PI / 180) + q.A * Math.cos(th), rr = 1 - MU + q.B * Math.sin(th) * 0.55 + q.dr;
    return [rr * Math.cos(ang) - MU, rr * Math.sin(ang), q.lift];
  };
  const swarmO = (q: Rock) => smooth((t - (tThousand - 0.6 + q.d * 1.8)) / 0.5);
  const pts = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(rocks.length * 3), 3));
    g.setAttribute('a', new THREE.BufferAttribute(new Float32Array(rocks.length), 1));
    const m = new THREE.ShaderMaterial({
      uniforms: {uS: {value: 1}, uC: {value: new THREE.Color()}, uD: {value: new THREE.Color()}},
      vertexShader: `attribute float a; varying float vA; uniform float uS;
        void main(){ vA = a; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = uS * (2.2 + 3.0*a) * (9.0 / -mv.z); gl_Position = projectionMatrix*mv; }`,
      fragmentShader: `varying float vA; uniform vec3 uC; uniform vec3 uD; void main(){ vec2 d = gl_PointCoord - 0.5; float f = exp(-dot(d,d)*14.0);
        gl_FragColor = vec4(mix(uD, uC, vA) * f * vA * 1.3, 1.0); }`,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    });
    const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 7; return o;
  }, [rocks]);
  const safe = ramp(t, tHills - 0.2, tHills + 0.9);
  const lk = ramp(t, tEach + 0.4 + 0.0, tLap + 0.5);
  const lO = win(t, tEach, tSo + 0.6, 0.6);
  {
    const Pp = pts.geometry.getAttribute('position') as THREE.BufferAttribute, Aa = pts.geometry.getAttribute('a') as THREE.BufferAttribute;
    rocks.forEach((q, i) => {
      const [x, y, lift] = rockAt(q, t); const v = V(land, x, y, 1, lift);
      Pp.setXYZ(i, v.x, v.y, v.z); Aa.setX(i, q.b * swarmO(q) * (1 - 0.55 * lO));
    });
    Pp.needsUpdate = true; Aa.needsUpdate = true;
    const m = pts.material as THREE.ShaderMaterial;
    m.uniforms.uS.value = u * 1.5;
    m.uniforms.uC.value.set('#F2E6D0').lerp(new THREE.Color(P.LIME), 0.55 * safe);
    m.uniforms.uD.value.set('#6F86B8');
  }

  // ---- named rocks ----
  const ach: Rock = {c: 60, A: 0.09, B: 0.02, ph: 1.0, dr: 0.004, lift: 0.05, d: 0, b: 1};
  const pat: Rock = {c: -60, A: 0.12, B: 0.025, ph: 3.6, dr: -0.006, lift: 0.05, d: 0, b: 1};
  const [ax, ay] = rockAt(ach, t), [px, py] = rockAt(pat, t);
  const aPos = V(land, ax, ay, 1, 0.06), pPos = V(land, px, py, 1, 0.06);
  const aOn = ramp(t, tSixty + 0.2, tSixty + 1.0), pOn = ramp(t, tBehind - 0.6, tBehind + 0.2);
  const aPulse = Math.exp(-Math.max(0, t - tAch) / 0.6) * (t > tAch ? 1 : 0);

  // ---- 60° wedges from the Sun ----
  const wedgeA = useFat(3 * u, p.width, p.height), wedgeB = useFat(3 * u, p.width, p.height);
  const wedge = (sign: number, k: number) => {
    const out: THREE.Vector3[] = [];
    const lift = 0.04, R = 1 - MU;
    const a1 = sign * 60 * Math.PI / 180 * k;
    for (let i = 0; i <= 30; i++) { const q = i / 30; out.push(V(land, -MU + R * q, 0, 1, lift)); }
    for (let i = 0; i <= 60; i++) { const a = a1 * i / 60, rr = 0.45; out.push(V(land, -MU + rr * Math.cos(a), rr * Math.sin(a), 1, lift)); }
    out.push(V(land, -MU + 0.45 * Math.cos(a1), 0.45 * Math.sin(a1), 1, lift));
    for (let i = 0; i <= 30; i++) { const q = i / 30 * k; out.push(V(land, -MU + R * q * Math.cos(a1), R * q * Math.sin(a1), 1, lift)); }
    return out;
  };
  const wAo = win(t, tSixty - 0.3, tMonths + 0.4, 0.4), wBo = win(t, c('sixty', 2) - 0.3, tToday + 0.4, 0.4);
  setFat(wedgeA, wedge(1, ramp(t, tSixty - 0.2, tSixty + 1.2)), P.ICE, 0.85 * wAo, 0);
  setFat(wedgeB, wedge(-1, ramp(t, c('sixty', 2) - 0.2, c('sixty', 2) + 1.0)), P.ICE, 0.85 * wBo, 0);

  // ---- four traced loops ----
  const loopRocks = React.useMemo(() => [rocks[11], rocks[47], rocks[N_PER + 5], rocks[N_PER + 90]].map((q, i) => ({...q, A: [0.42, 0.26, 0.36, 0.2][i], lift: 0.04})), [rocks]);
  const loopLines = [useFat(5.5 * u, p.width, p.height), useFat(5.5 * u, p.width, p.height), useFat(5.5 * u, p.width, p.height), useFat(5.5 * u, p.width, p.height)];
  loopRocks.forEach((q, i) => {
    const out: THREE.Vector3[] = []; const span = (2 * Math.PI / OMEGA) * lk;
    for (let j = 0; j <= 220; j++) { const tt = t - span + span * j / 220; const [x, y] = rockAt(q, tt); out.push(V(land, x, y, 1, 0.045)); }
    setFat(loopLines[i], out, P.LIME, (lk > 0.01 ? 0.7 : 0) * lO, 0.6);
  });

  // ---- ending: beacons ----
  const bOn = ramp(t, tFive - 0.1, tFive + 0.7);
  const bal = win(t, tThree - 0.2, tHills - 0.1, 0.4);
  const balPulse = bal * (0.6 + 0.4 * Math.sin((t - tThree) * 7));
  const spots = L.map((q, k) => k < 3 ? {x: q.x, y: q.y, i: 0.25 * bOn + 0.5 * balPulse, r: 0.07, color: balPulse > 0.05 ? P.ROSE : P.CYAN} :
    {x: q.x, y: q.y, i: 0.1 + 0.3 * safe, r: 0.08 + 0.08 * safe, color: P.LIME});

  // ---- camera ----
  const l4 = V(land, L[3].x, L[3].y, 1, 0);
  const keys: Key[] = [
    {t: 0, look: [0.1, -0.85, 0.35], dist: 11.6, az: 92, el: 40},
    {t: t1906 - 0.2, look: [0.1, -0.85, 0.35], dist: 11.4, az: 93, el: 41},
    {t: tSixty + 0.6, look: [0.75, -0.8, -0.9], dist: 8.4, az: 98, el: 56},
    {t: tMonths - 0.2, look: [0.8, -0.8, -0.95], dist: 8.2, az: 99, el: 57},
    {t: tBehind + 0.4, look: [0.5, -0.85, 0.55], dist: 10.6, az: 102, el: 60},
    {t: tToday - 0.1, look: [0.5, -0.85, 0.55], dist: 10.5, az: 102, el: 60},
    {t: tThousand + 1.4, look: [0.15, -0.85, 0.6], dist: 12.2, az: 96, el: 48},
    {t: tTwo, look: [0.15, -0.85, 0.6], dist: 12.1, az: 95, el: 48},
    {t: tOrbit + 1.0, look: [0.0, -0.85, 0.4], dist: 12.0, az: 62, el: 44},
    {t: tAch - 1.0, look: [0.0, -0.85, 0.4], dist: 11.8, az: 58, el: 44},
    {t: tEach + 0.4, look: [l4.x - 0.2, l4.y - 0.5, l4.z + 0.5], dist: 6.4, az: 72, el: 52},
    {t: tLap + 1.0, look: [l4.x - 0.25, l4.y - 0.5, l4.z + 0.55], dist: 6.2, az: 76, el: 53},
    {t: tSo + 0.3, look: [l4.x - 0.25, l4.y - 0.5, l4.z + 0.55], dist: 6.2, az: 77, el: 53},
    {t: tFive + 1.0, look: [0.1, -0.85, 0.55], dist: 12.0, az: 88, el: 46},
    {t: tSome, look: [0.1, -0.85, 0.55], dist: 12.2, az: 88, el: 46},
    {t: tRiding + 2.4, look: [0.0, -0.9, 0.5], dist: 13.6, az: 90, el: 50},
  ];
  const cam0 = camKeys(keys, t);
  const da = drift(t, p.dur, 0.22, 5.2) * Math.PI / 180;
  const cam = {...cam0, pos: cam0.pos.clone().sub(cam0.look).applyAxisAngle(new THREE.Vector3(0, 1, 0), da).add(cam0.look)};

  const sunX = -MU * S;
  const jPos = V(land, 1 - MU, 0, 1, 0).setY(land.h(1 - MU, 0) * 0.62 + 0.24);
  const sPos = V(land, -MU, 0, 1, 0).setY(land.h(-MU, 0) * 0.8 + 0.25);
  const up = (v: THREE.Vector3, k = 0.45) => v.clone().add(new THREE.Vector3(0, k, 0));
  const lift = (k: number) => V(land, L[k].x, L[k].y, 1, 0.012);

  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} o={0.8} u={u * 1.4} />
        <ambientLight intensity={0.12} />
        <directionalLight position={[2, 6, 6]} intensity={0.35} color={'#BFD4FF'} />
        <RimLight x={sunX} y={jPos.y + 0.2} />
        <Landscape land={land} rise={1} cam={cam} P={P} crit={0.28} spots={spots} />
        <Sun pos={sPos} r={0.36} amber={SUNC} t={t + 140} bloom={sunVis(land, cam, sPos)} />
        <Jupiter pos={jPos} r={0.27} spin={t * 0.5} rim={'#F2D3A0'} />
        {[0, 1, 2, 3, 4].map((k) => <Beacon key={k} pos={lift(k)} color={k < 3 ? (balPulse > 0.05 ? P.ROSE : P.CYAN) : P.LIME} o={k < 3 ? bOn : Math.max(bOn, 0) * (0.5 + 0.5 * safe)} t={t + k * 0.21} beam={0.6} />)}
        <primitive object={pts} />
        <primitive object={wedgeA} />
        <primitive object={wedgeB} />
        {loopLines.map((l, i) => <primitive key={i} object={l} />)}
        <Glow pos={aPos} scale={0.001 + 0.42 * aOn * (1 + 1.5 * aPulse)} color={'#FFF4DC'} opacity={aOn} />
        <Glow pos={pPos} scale={0.001 + 0.42 * pOn} color={'#FFF4DC'} opacity={pOn} />
        <mesh position={aPos} scale={aOn}><icosahedronGeometry args={[0.035, 1]} /><meshStandardMaterial color={'#CBB89A'} roughness={0.9} /></mesh>
        <mesh position={pPos} scale={pOn}><icosahedronGeometry args={[0.035, 1]} /><meshStandardMaterial color={'#CBB89A'} roughness={0.9} /></mesh>
      </ThreeCanvas>}
      <Labels cam={cam} width={p.width} height={p.height} ink={P.INK} size={32 * u} tags={[
        {at: up(jPos, 0.5), text: 'JUPITER', color: '#F2D3A0', o: win(t, 0.3, tToday, 0.5), side: 'u'},
        {at: up(aPos, 0.18), text: '588 ACHILLES', sub: 'FOUND 1906', color: '#FFF4DC', o: Math.max(win(t, tRight - 0.4, tToday + 0.3, 0.4), win(t, tAch - 0.3, tEach + 0.6, 0.4)), side: 'r'},
        {at: up(pPos, 0.18), text: '617 PATROCLUS', sub: 'FOUND 1906', color: '#FFF4DC', o: win(t, tBehind - 0.2, tToday + 0.3, 0.4), side: 'r'},
        {at: V(land, -MU + 0.62 * Math.cos(0.52), 0.62 * Math.sin(0.52), 1, 0.12), text: '60°', color: P.ICE, o: wAo, side: 'u'},
        {at: V(land, -MU + 0.62 * Math.cos(-0.52), 0.62 * Math.sin(-0.52), 1, 0.12), text: '60°', color: P.ICE, o: wBo, side: 'u'},
        {at: up(lift(3), 0.75), text: 'GREEK CAMP', sub: 'L4', color: P.INK, o: win(t, tTrojans - 0.2, tAch - 0.3, 0.5), side: 'u'},
        {at: V(land, -MU + Math.cos(-1.45), Math.sin(-1.45), 1, 0.25), text: 'TROJAN CAMP', sub: 'L5', color: P.INK, o: win(t, tTrojans + 0.2, tAch - 0.3, 0.5), side: 'l'},
        ...[0, 1, 2, 3, 4].map((k) => ({at: up(lift(k), 0.55), text: `L${k + 1}`, color: k < 3 ? (balPulse > 0.05 ? P.ROSE : P.CYAN) : P.LIME,
          o: win(t, tFive - 0.1, p.dur + 5, 0.5), side: 'u' as const})),
      ]} />
      <Card big={'1906'} sub={'THE FIRST TROJAN ASTEROID'} color={'#F2D3A0'} o={win(t, t1906 - 0.2, tToday - 0.3, 0.5)} P={P} u={u} />
      <Card big={'15,000+ known'} sub={'JUPITER TROJANS · 2025'} color={P.LIME} o={win(t, tThousand - 0.2, tTrojans + 0.2, 0.5)} P={P} u={u} />
      <Card big={'1 loop ≈ 150 years'} sub={'EACH ROCK, AROUND ITS HILLTOP'} color={P.LIME} o={win(t, tLap - 0.3, tSo + 0.3, 0.5)} P={P} u={u} />
      <Note P={P} u={u} o={win(t, 0, p.dur + 5, 0.4)} lines={['JUPITER’S DENT EXAGGERATED', 'NOT TO SCALE · SPED UP']} />
    </AbsoluteFill>
  );
};
