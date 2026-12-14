/** line_universe thumbnail stills.
 * view "A": a steel ruler with one centimetre glowing (the video's centimetre), floating against space.
 * view "B": the video's finale: one unbroken gold wire (a Hilbert curve) filling a square. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const hilbert = (order: number) => {
  const n = 1 << order, pts: number[][] = [];
  for (let d = 0; d < n * n; d++) {
    let x = 0, y = 0, t = d;
    for (let s = 1; s < n; s *= 2) {
      const rx = 1 & (t >> 1), ry = 1 & (t ^ rx);
      if (ry === 0) { if (rx === 1) { x = s - 1 - x; y = s - 1 - y; } [x, y] = [y, x]; }
      x += s * rx; y += s * ry; t >>= 2;
    }
    pts.push([(x + 0.5) / n, (y + 0.5) / n]);
  }
  return pts;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const ruler = useMemo(() => canvasTex(4096, 512, (g) => {
    g.fillStyle = '#DADDE2'; g.fillRect(0, 0, 4096, 512);
    for (let i = 0; i <= 150; i++) { const x = 60 + i * 26; g.fillStyle = '#16181C'; g.fillRect(x - 2, 0, 4, i % 10 ? (i % 5 ? 70 : 110) : 170); }
    g.font = 'bold 72px Segoe UI'; g.textAlign = 'center'; for (let c = 0; c <= 15; c++) g.fillText(String(c), 60 + c * 260, 260);
    const k = (p.cm as number) ?? 7;   // the glowing centimetre
    g.fillStyle = 'rgba(255,190,0,0.95)'; g.fillRect(60 + k * 260, 0, 260, 512); g.fillStyle = '#16181C'; g.font = 'bold 72px Segoe UI'; g.fillText('1 cm', 60 + k * 260 + 130, 420);
  }), [p.cm]);
  const M = useMemo(() => ({
    rule: new THREE.MeshPhysicalMaterial({map: ruler, metalness: 0.7, roughness: 0.2, clearcoat: 0.8, emissive: new THREE.Color('#FFB000'), emissiveMap: ruler, emissiveIntensity: 0.3}),
    steel: new THREE.MeshPhysicalMaterial({color: '#DADDE2', metalness: 1, roughness: 0.15}),
    gold: new THREE.MeshPhysicalMaterial({color: '#FFC94A', metalness: 1, roughness: 0.15, clearcoat: 1, emissive: new THREE.Color('#FF9F00'), emissiveIntensity: 0.15}),
    base: new THREE.MeshPhysicalMaterial({color: '#0E1B4D', roughness: 0.4, clearcoat: 0.6}),
  }), [ruler]);
  const wire = useMemo(() => {
    const pts = hilbert((p.order as number) ?? 5).map(([x, y]) => new THREE.Vector3((x - 0.5) * 3.2, 0.05, (y - 0.5) * 3.2));
    const path = new THREE.CurvePath<THREE.Vector3>();
    for (let i = 0; i < pts.length - 1; i++) path.add(new THREE.LineCurve3(pts[i], pts[i + 1]));
    return new THREE.TubeGeometry(path, pts.length * 4, 0.022, 8, false);
  }, [p.order]);
  if (view === 'A') {
    return (
      <Stage p={p} orbit={[5.4, 90, 20, 30]} look={(p.look as number[]) ?? [1.2, 0, 0]}>
        <group rotation={[-0.9, 0.0, 0.18]}>
          <mesh position={[0, 0, 0]} castShadow material={[M.steel, M.steel, M.steel, M.steel, M.rule, M.steel]}><boxGeometry args={[6.0, 0.75, 0.04]} /></mesh>
        </group>
      </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[6.6, 70, 52, 30]} look={(p.look as number[]) ?? [-1.1, 0, 0]}>
      <mesh geometry={wire} material={M.gold} castShadow />
      <mesh material={M.base} position={[0, -0.02, 0]} receiveShadow><boxGeometry args={[3.5, 0.04, 3.5]} /></mesh>
      <ShadowFloor y={-0.04} opacity={0.3} />
    </Stage>
  );
};
export const ThumbLineUniverse = batchable(Thumb);
