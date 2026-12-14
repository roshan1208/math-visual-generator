/** Thumbnail stills for the three solar-system long-form videos (Earth/Moon maps real; other planets procedural).
 * view "helix":     the Sun moving through space, planet trails as tilted helices behind it (the spiral is real)
 * view "orrery":    a brass orrery, the Sun-centred school picture
 * view "tape":      Earth and Venus with a tape measure stretched between them
 * view "neighbour": a small grey Mercury with a line to every other planet
 * view "loops":     the familiar picture: the Moon looping along Earth's path, the Sun glaring above
 * view "moon":      the Moon in a daytime sky, its gently curving path behind it */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex, useEarth, useTex} from './thumb_common';

const planetTex = (base: string, bands: string[], seed: number, craters = 0) => canvasTex(1024, 512, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, 1024, 512); const r = rng(seed);
  for (let y = 0; y < 512; y += 4) { if (!bands.length) break; g.fillStyle = bands[Math.floor((Math.sin(y * 0.045 + r() * 0.4) * 0.5 + 0.5) * bands.length) % bands.length]; g.globalAlpha = 0.35; g.fillRect(0, y, 1024, 4); }
  g.globalAlpha = 1;
  for (let i = 0; i < craters; i++) { const x = r() * 1024, y = r() * 512, s = 2 + Math.pow(r(), 3) * 30; g.fillStyle = `rgba(0,0,0,${0.12 + r() * 0.15})`; g.beginPath(); g.arc(x, y, s, 0, Math.PI * 2); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.12)'; g.beginPath(); g.arc(x - s * 0.25, y - s * 0.25, s * 0.7, 0, Math.PI * 2); g.fill(); }
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'helix';
  const earth = useEarth();
  const moon = useTex('pf_moon.jpg');
  const T = useMemo(() => ({
    mercury: planetTex('#9E9890', [], 3, 900), venus: planetTex('#E9D3A2', ['#F4E3BE', '#D9B97E', '#EFD9A8'], 4),
    mars: planetTex('#C1532E', ['#A9411F', '#D06A3C'], 5, 120), jupiter: planetTex('#D8B48A', ['#B07A4E', '#EAD7B8', '#C99A6A', '#8E5A36'], 6),
    saturn: planetTex('#E3CB94', ['#CDAE70', '#EFDDB0'], 7), uranus: planetTex('#9FE1E8', ['#B7EEF2'], 8), neptune: planetTex('#3E66D6', ['#2E54C0', '#5A82E6'], 9),
  }), []);
  const M = useMemo(() => ({
    sun: new THREE.MeshBasicMaterial({color: '#FFE7A6', toneMapped: false}),
    halo: [0.3, 0.13, 0.05].map((o) => new THREE.MeshBasicMaterial({color: '#FFB347', transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false})),
    brass: new THREE.MeshPhysicalMaterial({color: '#D9A441', metalness: 1, roughness: 0.2, clearcoat: 0.8}),
    wood: new THREE.MeshPhysicalMaterial({color: '#5B3A22', roughness: 0.45, clearcoat: 0.8}),
    tape: new THREE.MeshStandardMaterial({color: '#FFD23F', roughness: 0.45, side: THREE.DoubleSide}),
    case: new THREE.MeshPhysicalMaterial({color: '#E63946', roughness: 0.3, clearcoat: 1}),
    line: new THREE.MeshBasicMaterial({color: '#FFFFFF', transparent: true, opacity: 0.85, toneMapped: false}),
  }), []);
  const P = (tex: THREE.Texture | null, r: number, pos: number[], key: string, rot = 0.3) =>
    <mesh key={key} position={[pos[0], pos[1], pos[2]]} rotation={[0.2, rot, 0.1]} castShadow>
      <sphereGeometry args={[r, 96, 64]} /><meshStandardMaterial key={tex ? 't' : 'p'} map={tex ?? null} color={tex ? '#FFFFFF' : '#8899AA'} roughness={0.8} />
    </mesh>;
  const Sun = ({pos, r}: {pos: number[]; r: number}) => <group position={[pos[0], pos[1], pos[2]]}>
    <mesh material={M.sun}><sphereGeometry args={[r, 64, 48]} /></mesh>
    {[1.35, 1.9, 2.8].map((k, i) => <mesh key={i} material={M.halo[i]}><sphereGeometry args={[r * k, 48, 32]} /></mesh>)}
    <pointLight intensity={(p.sunI as number) ?? 40} distance={0} decay={1.2} color={'#FFE2B8'} />
  </group>;
  const tape = useMemo(() => canvasTex(4096, 128, (g) => {
    g.fillStyle = '#FFD23F'; g.fillRect(0, 0, 4096, 128); g.fillStyle = '#1B1B1F';
    for (let i = 0; i < 200; i++) { const x = i * 20.48; g.fillRect(x, 0, 3, i % 10 ? 30 : 60); if (i % 10 === 0) { g.font = 'bold 40px Segoe UI'; g.fillText(String(i / 10 * 10), x + 6, 105); } }
  }), []);

  if (view === 'helix') {
    // Sun moving along +x; each planet's orbit plane tilted ~60° to the motion, so its trail is a stretched helix
    const trails = [[0.9, '#9FD8FF', 3.2], [1.4, '#FFB070', 2.2], [1.95, '#6FE3A1', 1.6], [2.6, '#FF6B8B', 1.1]] as [number, string, number][];
    const tilt = new THREE.Matrix4().makeRotationZ(-0.52);
    return (
      <Stage p={p} orbit={[13, 70, 14, 34]} look={(p.look as number[]) ?? [-2.5, 0, 0]}>
        <Sun pos={[2.2, 0, 0]} r={0.55} />
        {trails.map(([R, col, turns], i) => {
          const pts = Array.from({length: 600}, (_, k) => { const u = k / 599, x = 2.2 - u * 11, a = u * turns * Math.PI * 2 + i;
            return new THREE.Vector3(0, R * Math.cos(a), R * Math.sin(a)).applyMatrix4(tilt).add(new THREE.Vector3(x, 0, 0)); });
          const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 900, 0.035, 8, false);
          return <group key={i}>
            <mesh geometry={g}><meshBasicMaterial color={col} toneMapped={false} transparent opacity={0.85} /></mesh>
            <mesh position={pts[0]}><sphereGeometry args={[0.12, 32, 24]} /><meshBasicMaterial color={col} toneMapped={false} /></mesh>
          </group>;
        })}
      </Stage>
    );
  }
  if (view === 'orrery') {
    const arms = [[0.9, T.mercury, 0.07, 0.7], [1.35, T.venus, 0.12, 2.1], [1.85, earth, 0.13, 3.6], [2.35, T.mars, 0.1, 5.0]] as [number, THREE.Texture | null, number, number][];
    return (
      <Stage p={p} orbit={[8, 70, 26, 30]} look={(p.look as number[]) ?? [-1.2, 1.0, 0]}>
        <mesh material={M.wood} position={[0, 0.15, 0]} castShadow receiveShadow><cylinderGeometry args={[1.1, 1.25, 0.3, 64]} /></mesh>
        <mesh material={M.brass} position={[0, 0.9, 0]} castShadow><cylinderGeometry args={[0.06, 0.08, 1.3, 24]} /></mesh>
        <mesh material={M.brass} position={[0, 1.6, 0]} castShadow><sphereGeometry args={[0.32, 48, 32]} /></mesh>
        {arms.map(([R, tex, r, a], i) => { const y = 0.55 + i * 0.12, x = R * Math.cos(a), z = R * Math.sin(a);
          return <group key={i}>
            <Rod a={new THREE.Vector3(0, y, 0)} b={new THREE.Vector3(x, y, z)} r={0.018} mat={M.brass} />
            <Rod a={new THREE.Vector3(x, y, z)} b={new THREE.Vector3(x, 1.45, z)} r={0.014} mat={M.brass} />
            {P(tex, r, [x, 1.45 + r, z], `o${i}`)}
            <mesh material={M.brass} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.31 + i * 0.002, 0]}><ringGeometry args={[R - 0.006, R + 0.006, 128]} /></mesh>
          </group>; })}
        <ShadowFloor opacity={0.3} />
      </Stage>
    );
  }
  if (view === 'tape') {
    const E = new THREE.Vector3(-1.6, 0, 0), V = new THREE.Vector3(1.9, 0.25, -0.4);
    const d = V.clone().sub(E), L = d.length() - 1.75, ang = Math.atan2(d.y, d.x);
    return (
      <Stage p={p} orbit={[8.5, 90, 8, 30]} look={(p.look as number[]) ?? [-0.9, 0.1, 0]}>
        {P(earth, 0.95, [E.x, E.y, E.z], 'e', 2.4)}
        {P(T.venus, 0.9, [V.x, V.y, V.z], 'v')}
        <group position={E.clone().add(d.clone().normalize().multiplyScalar(0.95))} rotation={[0, -Math.atan2(d.z, Math.hypot(d.x, d.y)), ang]}>
          <mesh position={[L / 2, 0, 0]}><planeGeometry args={[L, 0.16]} /><meshStandardMaterial map={tape} roughness={0.5} side={THREE.DoubleSide} /></mesh>
          <mesh material={M.case} position={[0.05, -0.05, 0.1]} castShadow><boxGeometry args={[0.42, 0.42, 0.16]} /></mesh>
        </group>
        <ShadowFloor y={-1.2} opacity={0.25} />
      </Stage>
    );
  }
  if (view === 'neighbour') {
    const others = [[earth, 0.34, -2.4, 1.0], [T.venus, 0.33, 2.2, 1.3], [T.mars, 0.24, 2.6, -1.0], [T.jupiter, 0.62, -2.9, -1.2], [T.saturn, 0.5, 0.2, 2.0], [T.uranus, 0.36, -0.6, -2.1], [T.neptune, 0.36, 3.6, 0.2]] as [THREE.Texture | null, number, number, number][];
    return (
      <Stage p={p} orbit={[11, 90, 6, 34]} look={(p.look as number[]) ?? [1.6, 0, 0]}>
        {P(T.mercury, 0.3, [0, 0, 0], 'm')}
        {others.map(([tex, r, x, y], i) => <group key={i}>
          {P(tex, r, [x, y, -0.6], `n${i}`)}
          <Rod a={new THREE.Vector3(0, 0, 0)} b={new THREE.Vector3(x, y, -0.6)} r={0.012} mat={M.line} cast={false} />
        </group>)}
        <mesh position={[0.2, 2.0, -0.6]} rotation={[1.2, 0, 0.3]}><ringGeometry args={[0.62, 0.95, 96]} /><meshStandardMaterial color={'#D9C08A'} side={THREE.DoubleSide} transparent opacity={0.8} /></mesh>
        <directionalLight position={[-6, 3, 8]} intensity={2.2} />
      </Stage>
    );
  }
  if (view === 'loops') {
    // the familiar (wrong) picture: epicycle loops along Earth's path around the Sun above the frame
    const pts = Array.from({length: 900}, (_, k) => { const u = k / 899, a = -1.0 + 2.0 * u, Rr = 6, m = 0.5, w = 9;
      const cx = Rr * Math.sin(a), cy = -Rr * Math.cos(a) + 3.4; return new THREE.Vector3(cx + m * Math.sin(a * w * 6), cy + m * Math.cos(a * w * 6), 0); });
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 1800, 0.03, 8, false);
    const eA = 0.62, ex = 6 * Math.sin(eA), ey = -6 * Math.cos(eA) + 3.4;
    return (
      <Stage p={p} orbit={[9, 90, 0, 34]} look={(p.look as number[]) ?? [0, 0, 0]}>
        <Sun pos={[0, 3.4, -1]} r={1.1} />
        <mesh geometry={g}><meshBasicMaterial color={'#CFE6FF'} toneMapped={false} transparent opacity={0.9} /></mesh>
        {P(earth, 0.3, [ex, ey, 0.3], 'e', 2.0)}
        {P(moon, 0.12, [ex + 0.5 * Math.sin(eA * 54), ey + 0.5 * Math.cos(eA * 54), 0.4], 'm')}
      </Stage>
    );
  }
  // moon: the Moon by day, its real path (always curving toward the Sun) as a soft arc
  const arc = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length: 200}, (_, k) => { const u = k / 199; return new THREE.Vector3(-6 + 12 * u, -1.6 + 2.6 * Math.sin(u * Math.PI) * 0.6, -1); })), 400, 0.02, 8, false);
  return (
    <Stage p={p} orbit={[7, 90, 0, 30]} look={(p.look as number[]) ?? [-1.2, 0, 0]}>
      {P(moon, 1.2, [0, 0, 0], 'moon', 1.6)}
      <mesh geometry={arc}><meshBasicMaterial color={'#FFFFFF'} transparent opacity={0.65} toneMapped={false} /></mesh>
    </Stage>
  );
};
export const ThumbSolar = batchable(Thumb);
