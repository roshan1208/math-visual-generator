/** cicada_primes thumbnail stills (periodical cicadas: black body, red eyes, orange-veined clear wings).
 * view "A": a cross-section of soil under grass: a nymph in its chamber beside a tree root, years underground.
 * view "B": two adults on one twig (a 13-year and a 17-year brood meeting). */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const wingTex = () => canvasTex(512, 256, (g) => {
  g.clearRect(0, 0, 512, 256);
  g.fillStyle = 'rgba(230,240,255,0.22)'; g.beginPath(); g.moveTo(10, 128); g.bezierCurveTo(140, 10, 420, 30, 505, 110); g.bezierCurveTo(470, 200, 200, 240, 10, 128); g.fill();
  g.strokeStyle = 'rgba(255,140,30,0.95)'; g.lineWidth = 7; g.beginPath(); g.moveTo(10, 128); g.bezierCurveTo(140, 10, 420, 30, 505, 110); g.bezierCurveTo(470, 200, 200, 240, 10, 128); g.stroke();
  g.lineWidth = 4; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(20, 128); g.quadraticCurveTo(220, 60 + k * 18, 360 + k * 18, 50 + k * 22); g.stroke(); }
  for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(330 + k * 25, 40 + k * 8); g.lineTo(350 + k * 25, 200 - k * 12); g.stroke(); }
});

const Cicada: React.FC<{nymph?: boolean}> = ({nymph}) => {
  const wing = useMemo(wingTex, []);
  const M = useMemo(() => ({
    body: new THREE.MeshPhysicalMaterial({color: nymph ? '#8A5A2B' : '#141416', roughness: nymph ? 0.5 : 0.25, clearcoat: nymph ? 0.6 : 1, sheen: 0.4}),
    eye: new THREE.MeshPhysicalMaterial({color: nymph ? '#EDE3CF' : '#E3261B', roughness: 0.1, clearcoat: 1, emissive: new THREE.Color(nymph ? '#000' : '#7A0A04'), emissiveIntensity: 0.4}),
    leg: new THREE.MeshStandardMaterial({color: nymph ? '#7A4C22' : '#D9701E', roughness: 0.5}),
    wing: new THREE.MeshPhysicalMaterial({map: wing, transparent: true, side: THREE.DoubleSide, roughness: 0.1, clearcoat: 1, depthWrite: false}),
  }), [nymph, wing]);
  return (
    <group>
      {/* abdomen: segments tapering back (−x) */}
      {[0, 1, 2, 3, 4, 5].map((i) => <mesh key={i} material={M.body} position={[-0.2 - i * 0.16, 0, 0]} scale={[0.14, 0.2 - i * 0.022, 0.22 - i * 0.024]} castShadow><sphereGeometry args={[1, 24, 16]} /></mesh>)}
      <mesh material={M.body} position={[0.12, 0.02, 0]} scale={[0.26, 0.24, 0.27]} castShadow><sphereGeometry args={[1, 32, 24]} /></mesh>
      <mesh material={M.body} position={[0.42, 0.0, 0]} scale={[0.13, 0.16, 0.3]} castShadow><sphereGeometry args={[1, 32, 24]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} material={M.eye} position={[0.47, 0.05, s * 0.29]}><sphereGeometry args={[0.085, 24, 16]} /></mesh>)}
      {[-1, 1].flatMap((s) => [0.2, 0.05, -0.1].map((x, i) => (
        <group key={`${s}${i}`} position={[x, -0.15, s * 0.16]} rotation={[s * 0.9, 0, -0.5 + i * 0.5]}>
          <mesh material={M.leg} position={[0, -0.12, 0]}><cylinderGeometry args={[0.018, 0.012, 0.26, 8]} /></mesh>
          <mesh material={M.leg} position={[0.06, -0.27, 0]} rotation={[0, 0, 0.9]}><cylinderGeometry args={[0.012, 0.008, 0.18, 8]} /></mesh>
        </group>)))}
      {!nymph && [-1, 1].map((s) => <group key={s} position={[0.22, 0.17, s * 0.03]} rotation={[s * 0.35, 0, -0.07]}>
        <mesh material={M.wing} position={[-0.68, 0, s * 0.12]} rotation={[-Math.PI / 2, 0, Math.PI]} renderOrder={5}><planeGeometry args={[1.5, 0.66]} /></mesh>
      </group>)}
      {nymph && [-1, 1].map((s) => <mesh key={s} material={M.body} position={[0.0, 0.12, s * 0.17]} scale={[0.3, 0.06, 0.1]}><sphereGeometry args={[1, 16, 12]} /></mesh>)}
    </group>
  );
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const soil = useMemo(() => canvasTex(2048, 1024, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#5B3A1E'); gr.addColorStop(0.15, '#6E4724'); gr.addColorStop(1, '#3A2412');
    g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024); const r = rng(12);
    for (let i = 0; i < 26000; i++) { const v = r(); g.fillStyle = v < 0.5 ? 'rgba(30,18,8,0.35)' : 'rgba(150,110,70,0.3)'; g.fillRect(r() * 2048, r() * 1024, 2 + r() * 5, 2 + r() * 4); }
    for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(${150 + r() * 60},${140 + r() * 50},${120 + r() * 40},0.9)`; g.beginPath(); g.ellipse(r() * 2048, 120 + r() * 900, 6 + r() * 22, 5 + r() * 16, r() * 3, 0, Math.PI * 2); g.fill(); }
    // the nymph's chamber, a dark hollow
    g.fillStyle = 'rgba(20,10,4,0.85)'; g.beginPath(); g.ellipse(1180, 640, 230, 110, -0.1, 0, Math.PI * 2); g.fill();
    // fine roots
    g.strokeStyle = 'rgba(210,170,120,0.55)'; g.lineWidth = 3;
    for (let i = 0; i < 40; i++) { let x = 300 + r() * 1500, y = 40; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 60; y += 20 + r() * 40; g.lineTo(x, y); } g.stroke(); }
  }), []);
  const M = useMemo(() => ({
    grass: new THREE.MeshStandardMaterial({color: '#5DBB3F', roughness: 0.7}),
    grass2: new THREE.MeshStandardMaterial({color: '#3E9A2C', roughness: 0.7}),
    root: new THREE.MeshPhysicalMaterial({color: '#8B5E34', roughness: 0.7}),
    twig: new THREE.MeshPhysicalMaterial({color: '#6B4A2F', roughness: 0.75}),
    leaf: new THREE.MeshStandardMaterial({color: '#4CAF50', roughness: 0.6, side: THREE.DoubleSide}),
  }), []);
  const r = rng(21);
  if (view === 'A') {
    const root = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[1.3, 1.6, 0.0], [1.2, 0.9, 0.05], [0.9, 0.2, 0.05], [0.8, -0.5, 0.05], [1.0, -1.2, 0.05]].map((q) => new THREE.Vector3(...q))), 64, 0.09, 12, false);
    return (
      <Stage p={p} orbit={[7.6, 90, 6, 30]} look={(p.look as number[]) ?? [-0.6, 0.2, 0]}>
        <mesh position={[0, -0.1, -0.6]} receiveShadow material={[M.root, M.root, M.grass2, M.root, new THREE.MeshStandardMaterial({map: soil, roughness: 0.95}), M.root]}><boxGeometry args={[5.2, 2.6, 1.2]} /></mesh>
        {Array.from({length: 520}, (_, i) => { const x = -2.6 + r() * 5.2, z = -1.2 + r() * 1.2, h = 0.15 + r() * 0.3;
          return <mesh key={i} material={i % 3 ? M.grass : M.grass2} position={[x, 1.2 + h / 2, z]} rotation={[(r() - 0.5) * 0.5, 0, (r() - 0.5) * 0.5]}><coneGeometry args={[0.018, h, 4]} /></mesh>; })}
        <mesh geometry={root} material={M.root} castShadow />
        <group position={[0.35, -0.38, 0.02]} rotation={[0.2, 0.1, 0.15]} scale={0.82}><Cicada nymph /></group>
      </Stage>
    );
  }
  const twig = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[-3.2, -0.6, 0], [-1, -0.2, 0.05], [1, 0.05, 0], [3.2, 0.5, -0.1]].map((q) => new THREE.Vector3(...q))), 64, 0.08, 12, false);
  return (
    <Stage p={p} orbit={[6.2, 90, 14, 30]} look={(p.look as number[]) ?? [0.6, 0.2, 0]}>
      <mesh geometry={twig} material={M.twig} castShadow receiveShadow />
      <group position={[-0.55, 0.02, 0.0]} rotation={[0, 0, 0.2]}><Cicada /></group>
      <group position={[1.6, 0.4, 0.0]} rotation={[0, Math.PI, -0.18]}><Cicada /></group>
      {[[-2.4, -0.4], [2.6, 0.45], [0.5, 0.05]].map(([x, y], i) => <mesh key={i} material={M.leaf} position={[x, y + 0.35, -0.4]} rotation={[0.6, 0.3 * i, 0.8 - i]} scale={[0.5, 0.9, 1]}><circleGeometry args={[0.6, 24]} /></mesh>)}
      <ShadowFloor y={-1.8} opacity={0.0} />
    </Stage>
  );
};
export const ThumbCicadaPrimes = batchable(Thumb);
