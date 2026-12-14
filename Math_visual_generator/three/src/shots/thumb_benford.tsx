/** benford thumbnail stills.
 * view "A": Newcomb's clue (1881): a book of logarithm tables whose first pages are grubby from thumbs and whose
 *           last pages are clean, seen from the fore-edge.
 * view "B": nine glossy blocks, one per leading digit, at Benford's heights (30.1%, 17.6%, ... 4.6%). */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Label, ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const edge = useMemo(() => canvasTex(2048, 512, (g) => {
    // the fore-edge: x = along the page, y = through the stack (top rows = first pages). Thumbs grimed the first pages.
    g.fillStyle = '#F2E6C9'; g.fillRect(0, 0, 2048, 512); const r = rng(9);
    for (let y = 0; y < 512; y += 2) { const v = 205 + r() * 35; g.fillStyle = `rgba(${v},${v - 18},${v - 50},0.45)`; g.fillRect(0, y, 2048, 1); }   // page lines
    for (let i = 0; i < 14000; i++) {
      const y = 512 - Math.pow(r(), 2.2) * 512, k = y / 512, x = 1024 + (r() - 0.5) * 2048 * (0.35 + 0.65 * r());
      g.fillStyle = `rgba(${70 + r() * 40},${48 + r() * 25},${25 + r() * 15},${0.08 + 0.55 * k * k})`;
      g.beginPath(); g.ellipse(x, y, 4 + r() * 40 * k, 2 + r() * 6 * k, 0, 0, Math.PI * 2); g.fill();
    }
  }), []);
  edge.flipY = false;   // canvas bottom rows (the grimy first pages) go to the top of the stack, under the front cover
  const cover = useMemo(() => canvasTex(1024, 1400, (g) => {
    g.fillStyle = '#5A1F1A'; g.fillRect(0, 0, 1024, 1400); const r = rng(4);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.12})`; g.fillRect(r() * 1024, r() * 1400, 2 + r() * 6, 2 + r() * 6); }
    g.strokeStyle = '#C9A24A'; g.lineWidth = 10; g.strokeRect(60, 60, 904, 1280);
    g.fillStyle = '#D9B45A'; g.textAlign = 'center'; g.font = 'bold 92px Georgia'; g.fillText('TABLES OF', 512, 520); g.font = 'bold 120px Georgia'; g.fillText('LOGARITHMS', 512, 660);
    g.font = 'italic 64px Georgia'; g.fillText('1 to 100,000', 512, 790);
  }), []);
  const M = useMemo(() => ({
    leather: new THREE.MeshPhysicalMaterial({color: '#5A1F1A', roughness: 0.6, sheen: 0.4}),
    coverTop: new THREE.MeshPhysicalMaterial({map: cover, roughness: 0.55, clearcoat: 0.2}),
    edgeMat: new THREE.MeshStandardMaterial({map: edge, roughness: 0.9}),
    pages: new THREE.MeshStandardMaterial({color: '#EADCB9', roughness: 0.95}),
    white: new THREE.MeshPhysicalMaterial({color: '#F7F8FA', roughness: 0.18, clearcoat: 1}),
    hot: new THREE.MeshPhysicalMaterial({color: '#FF4D3D', roughness: 0.15, clearcoat: 1, emissive: new THREE.Color('#FF2A1A'), emissiveIntensity: 0.15}),
  }), [cover, edge]);
  if (view === 'A') {
    const W = 2.4, D = 3.2, T = 0.75, c = 0.06;   // page block: W wide (fore-edge length), D deep, T thick
    return (
      <Stage p={p} orbit={[6.6, 62, 30, 30]} look={(p.look as number[]) ?? [-0.9, 0.3, 0]}>
        <group rotation={[0, (p.yaw as number) ?? -1.1, 0]}>
          {/* covers */}
          <mesh material={[M.leather, M.leather, M.coverTop, M.leather, M.leather, M.leather]} position={[0, c + T + c / 2, 0]} castShadow><boxGeometry args={[W + 0.12, c, D + 0.12]} /></mesh>
          <mesh material={M.leather} position={[0, c / 2, 0]} castShadow receiveShadow><boxGeometry args={[W + 0.12, c, D + 0.12]} /></mesh>
          <mesh material={M.leather} position={[-W / 2 - 0.06, (T + 3 * c) / 2, 0]}><boxGeometry args={[0.08, T + 3 * c, D + 0.12]} /></mesh>
          {/* page block: the fore-edge (+x face) carries the grime gradient; first pages are at the top (under the front cover) */}
          <mesh position={[0.02, c + T / 2, 0]} castShadow receiveShadow
                material={[M.edgeMat, M.pages, M.pages, M.pages, M.pages, M.pages]}>
            <boxGeometry args={[W, T, D]} />
          </mesh>
        </group>
        <ShadowFloor opacity={0.3} />
      </Stage>
    );
  }
  const P = [30.1, 17.6, 12.5, 9.7, 7.9, 6.7, 5.8, 5.1, 4.6];
  return (
    <Stage p={p} orbit={[8.6, 80, 16, 30]} look={(p.look as number[]) ?? [1.1, 1.5, 0]}>
      {P.map((v, i) => { const h = v * 0.13, x = -2.4 + i * 0.6;
        return <group key={i}>
          <mesh material={i === 0 ? M.hot : M.white} position={[x, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[0.5, h, 0.5]} /></mesh>
          <Label lines={[String(i + 1)]} pos={[x, h + 0.2, 0.01]} w={0.5} bg={i === 0 ? '#FF4D3D' : '#FFFFFF'} fg={i === 0 ? '#FFFFFF' : '#16161A'} />
        </group>; })}
      <ShadowFloor opacity={0.3} />
    </Stage>
  );
};
export const ThumbBenford = batchable(Thumb);
