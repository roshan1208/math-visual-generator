/** infinite_jar thumbnail stills.
 * view "A": a glass jar packed with numbered balls, ten more dropping in, one (the lowest number) leaving.
 * view "B": midnight: the same jar empty, numbered balls everywhere around it, a clock at 12. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const COLS = ['#E63946', '#F4A261', '#2A9D8F', '#457B9D', '#8E44AD', '#FFB703', '#3A86FF', '#FB5607'];
/** A lottery ball: coloured, with a white disc and its number on both sides. */
const ballTex = (n: number, col: string) => canvasTex(256, 128, (g) => {
  g.fillStyle = col; g.fillRect(0, 0, 256, 128);
  for (const cx of [64, 192]) {
    g.fillStyle = '#FFFFFF'; g.beginPath(); g.ellipse(cx, 64, 34, 44, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#16161A'; g.font = `bold ${n > 99 ? 30 : 40}px Segoe UI`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), cx, 67);
  }
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const r = 0.13;
  const texs = useMemo(() => Array.from({length: 24}, (_, i) => ballTex([7, 12, 23, 31, 44, 58, 63, 71, 86, 95, 102, 117, 128, 136, 149, 157, 163, 178, 184, 191, 205, 9, 66, 140][i], COLS[i % COLS.length])), []);
  const ballMats = useMemo(() => texs.map((t) => new THREE.MeshPhysicalMaterial({map: t, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05})), [texs]);
  const jar = useMemo(() => {
    const prof = [[0, 0], [0.95, 0], [1.02, 0.06], [1.05, 0.2], [1.05, 1.9], [0.98, 2.1], [0.78, 2.25], [0.76, 2.42], [0.8, 2.45], [0.8, 2.56], [0.75, 2.58]];
    const g = new THREE.LatheGeometry(prof.map(([x, y]) => new THREE.Vector2(x, y)), 128); return g;
  }, []);
  const M = useMemo(() => ({
    glass: new THREE.MeshPhysicalMaterial({color: '#E8F4FF', metalness: 0, roughness: 0.02, clearcoat: 1, clearcoatRoughness: 0, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 2.2}),   // no transmission: the backdrop is painted in later
    lid: new THREE.MeshPhysicalMaterial({color: '#C8A24A', metalness: 1, roughness: 0.25}),
    wood: new THREE.MeshStandardMaterial({color: '#8A5A34', roughness: 0.6}),
    clockFace: new THREE.MeshStandardMaterial({map: canvasTex(512, 512, (g) => {
      g.fillStyle = '#FFFDF6'; g.fillRect(0, 0, 512, 512); g.fillStyle = '#1B1B1F';
      for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2; const L = i % 5 ? 14 : 34; g.save(); g.translate(256, 256); g.rotate(a); g.fillRect(-3, -236, 6, L); g.restore(); }
      g.font = 'bold 64px Georgia'; g.textAlign = 'center'; g.fillText('12', 256, 110);
      g.fillRect(250, 80, 12, 182); g.fillRect(247, 120, 18, 142); g.beginPath(); g.arc(256, 256, 16, 0, Math.PI * 2); g.fill();
    }), roughness: 0.5}),
    rim: new THREE.MeshPhysicalMaterial({color: '#B22B37', metalness: 0.3, roughness: 0.3, clearcoat: 1}),
  }), []);
  const rr = rng(3);
  if (view === 'A') {
    // packed balls inside: jittered hexagonal layers within radius 0.9 up to height 1.75
    const inside: THREE.Vector3[] = [];
    for (let y = r; y < 1.75; y += r * 1.7) {
      const off = Math.floor(y / (r * 1.7)) % 2 ? r : 0;
      for (let x = -0.9; x <= 0.9; x += 2 * r + 0.005) for (let z = -0.9; z <= 0.9; z += r * 1.75) {
        const X = x + off * 0.5 + (rr() - 0.5) * 0.03, Z = z + (rr() - 0.5) * 0.03;
        if (X * X + Z * Z < 0.84 * 0.84) inside.push(new THREE.Vector3(X, y, Z));
      }
    }
    const falling = Array.from({length: 10}, (_, i) => new THREE.Vector3(-0.35 + (i % 4) * 0.24 + (rr() - 0.5) * 0.1, 2.95 + Math.floor(i / 4) * 0.34 + rr() * 0.1, (rr() - 0.5) * 0.3));
    return (
      <Stage p={p} orbit={[7.2, 90, 14, 30]} look={(p.look as number[]) ?? [-0.9, 1.6, 0]}>
        {inside.map((q, i) => <mesh key={i} material={ballMats[i % 24]} position={q} rotation={[rr() * 6, rr() * 6, rr() * 6]} castShadow><sphereGeometry args={[r, 32, 20]} /></mesh>)}
        {falling.map((q, i) => <mesh key={`f${i}`} material={ballMats[(i * 7) % 24]} position={q} rotation={[0.2, -1.2 + rr() * 0.6, 0]} castShadow><sphereGeometry args={[r, 32, 20]} /></mesh>)}
        <mesh material={ballMats[21]} position={[1.75, 2.75, 0.2]} rotation={[0.1, -1.4, 0]} castShadow><sphereGeometry args={[r, 32, 20]} /></mesh>
        <mesh geometry={jar} material={M.glass} />
        <ShadowFloor opacity={0.3} />
      </Stage>
    );
  }
  const out = Array.from({length: 70}, () => { const a = rr() * Math.PI * 2, d = 1.25 + Math.pow(rr(), 0.8) * 2.4; return new THREE.Vector3(Math.cos(a) * d, r, Math.sin(a) * d); });
  return (
    <Stage p={p} orbit={[8.4, 90, 22, 30]} look={(p.look as number[]) ?? [-0.6, 1.0, 0]}>
      <mesh geometry={jar} material={M.glass} />
      {out.map((q, i) => <mesh key={i} material={ballMats[i % 24]} position={q} rotation={[rr() * 6, rr() * 6, rr() * 6]} castShadow><sphereGeometry args={[r, 32, 20]} /></mesh>)}
      <group position={[2.3, 1.15, -1.6]} rotation={[0, -0.45, 0]}>
        <mesh material={M.rim} rotation={[Math.PI / 2, 0, 0]} castShadow><cylinderGeometry args={[0.95, 0.95, 0.24, 64]} /></mesh>
        <mesh material={M.clockFace} position={[0, 0, 0.125]}><circleGeometry args={[0.85, 64]} /></mesh>
        <mesh material={M.rim} position={[0, -1.0, -0.1]}><boxGeometry args={[0.18, 0.3, 0.18]} /></mesh>
      </group>
      <ShadowFloor opacity={0.3} />
    </Stage>
  );
};
export const ThumbInfiniteJar = batchable(Thumb);
