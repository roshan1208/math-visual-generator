/** lagrange_points thumbnail stills.
 * view "A": the video's gravity landscape as a physical surface: a smooth hill, a polished ball parked on the
 *           summit and a cluster of rocks parked there too (the Trojans), grid lines on the surface.
 * view "B": a generic gold hexagon-mirror space telescope with its layered sunshield, parked in space. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const hill = (x: number, z: number) => 1.15 * Math.exp(-(x * x + z * z) / 1.6) - 0.35 * Math.exp(-((x - 3.2) ** 2 + (z + 1.5) ** 2) / 2.5);

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const grid = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = '#1D8FA0'; g.fillRect(0, 0, 1024, 1024);
    g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 4;
    for (let i = 0; i <= 1024; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke(); }
  }), []);
  const surf = useMemo(() => {
    const g = new THREE.PlaneGeometry(14, 14, 220, 220); g.rotateX(-Math.PI / 2);
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) pos.setY(i, hill(pos.getX(i), pos.getZ(i)));
    g.computeVertexNormals(); return g;
  }, []);
  const M = useMemo(() => ({
    surf: new THREE.MeshPhysicalMaterial({map: grid, roughness: 0.35, clearcoat: 0.6, emissive: new THREE.Color('#0B4A55'), emissiveIntensity: 0.2}),
    ball: new THREE.MeshPhysicalMaterial({color: '#FFC23D', metalness: 1, roughness: 0.08, clearcoat: 1}),
    rock: new THREE.MeshStandardMaterial({color: '#9C8F84', roughness: 0.85, flatShading: true}),
    gold: new THREE.MeshPhysicalMaterial({color: '#F5C542', metalness: 1, roughness: 0.12, clearcoat: 1}),
    shield: new THREE.MeshPhysicalMaterial({color: '#C9B7E8', metalness: 0.9, roughness: 0.25, side: THREE.DoubleSide, iridescence: 0.6}),
    dark: new THREE.MeshStandardMaterial({color: '#2B2D33', metalness: 0.6, roughness: 0.35}),
  }), [grid]);
  const rocks = useMemo(() => {
    const r = rng(7); return Array.from({length: 40}, () => { const a = r() * Math.PI * 2, d = 0.25 + Math.pow(r(), 0.6) * 0.75;
      const x = Math.cos(a) * d, z = Math.sin(a) * d; return {x, z, s: 0.035 + r() * 0.07, rot: [r() * 3, r() * 3, r() * 3]}; });
  }, []);
  if (view === 'A') {
    return (
      <Stage p={p} orbit={[8.6, 70, 24, 30]} look={(p.look as number[]) ?? [-1.3, 0.6, 0]}>
        <mesh geometry={surf} material={M.surf} receiveShadow />
        <mesh material={M.ball} position={[0, hill(0, 0) + 0.22, 0]} castShadow><sphereGeometry args={[0.22, 64, 48]} /></mesh>
        {rocks.map((q, i) => <mesh key={i} material={M.rock} position={[q.x, hill(q.x, q.z) + q.s * 0.6, q.z]} rotation={q.rot as [number, number, number]} castShadow>
          <dodecahedronGeometry args={[q.s, 0]} /></mesh>)}
      </Stage>
    );
  }
  // B: the telescope: 18 hexagons (a ring of 6 + a ring of 12 around an empty centre), secondary on struts, sunshield
  const hexes: number[][] = [];
  const s = 0.36;
  for (let q = -2; q <= 2; q++) for (let r = -2; r <= 2; r++) { const d = Math.max(Math.abs(q), Math.abs(r), Math.abs(-q - r)); if (d >= 1 && d <= 2) hexes.push([s * Math.sqrt(3) * (q + r / 2), s * 1.5 * r]); }
  return (
    <Stage p={p} orbit={[9.5, 60, 18, 30]} look={(p.look as number[]) ?? [-1.2, 0.6, 0]}>
      <group rotation={[0.25, -0.5, 0.1]}>
        <group position={[0, 1.4, 0]} rotation={[-0.35, 0, 0]}>
          {hexes.map(([x, y], i) => <mesh key={i} material={M.gold} position={[x, y, 0]} rotation={[Math.PI / 2, Math.PI / 6, 0]} castShadow><cylinderGeometry args={[s * 0.97, s * 0.97, 0.04, 6]} /></mesh>)}
          <mesh material={M.dark} position={[0, 0, -0.06]}><cylinderGeometry args={[0.2, 0.2, 0.06, 24]} /></mesh>
          <mesh material={M.gold} position={[0, 0, 2.2]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.2, 0.2, 0.05, 24]} /></mesh>
          {[0, 1, 2].map((k) => { const a = (k / 3) * Math.PI * 2 + Math.PI / 2; return <Rod key={k} a={new THREE.Vector3(Math.cos(a) * 1.5, Math.sin(a) * 1.5, 0.05)} b={new THREE.Vector3(0, 0, 2.2)} r={0.02} mat={M.dark} />; })}
        </group>
        {[0, 1, 2, 3, 4].map((k) => <mesh key={k} material={M.shield} position={[0, -0.35 - k * 0.09, 0]} rotation={[-Math.PI / 2, 0, Math.PI / 4]} scale={[1 - k * 0.03, 1.6 - k * 0.04, 1]}>
          <circleGeometry args={[2.4, 4]} /></mesh>)}
        <mesh material={M.dark} position={[0, -0.9, 0]}><boxGeometry args={[0.8, 0.5, 0.8]} /></mesh>
      </group>
    </Stage>
  );
};
export const ThumbLagrangePoints = batchable(Thumb);
