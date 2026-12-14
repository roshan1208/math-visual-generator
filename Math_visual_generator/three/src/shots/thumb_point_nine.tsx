/** point_nine thumbnail stills.
 * view "A": the video's jaws as a steel caliper-style gauge on the line from 0 to 1: one jaw pressed to 1, the other
 *           at 0.999…, the readout showing the nines (generic, no brand).
 * view "B": a paper ribbon printed 0.999999… curling away without end. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const rule = useMemo(() => canvasTex(4096, 256, (g) => {
    g.fillStyle = '#D9DDE3'; g.fillRect(0, 0, 4096, 256);
    for (let i = 0; i <= 100; i++) { const x = 140 + i * 38; g.fillStyle = '#1A1C20'; g.fillRect(x - 2, 0, 4, i % 10 ? (i % 5 ? 50 : 80) : 120); }
    g.font = 'bold 84px Segoe UI'; g.textAlign = 'center'; g.fillText('0', 140, 210); g.fillText('1', 140 + 100 * 38, 210);
    g.font = '44px Segoe UI'; for (let k = 1; k < 10; k++) g.fillText('0.' + k, 140 + k * 380, 200);
  }), []);
  const lcd = useMemo(() => canvasTex(1024, 256, (g) => {
    g.fillStyle = '#B9C7A8'; g.fillRect(0, 0, 1024, 256);
    g.fillStyle = '#1E2A1C'; g.font = 'bold 150px Consolas'; g.textBaseline = 'middle'; g.fillText((p.readout as string) ?? '0.99999999', 40, 138);
  }), [p.readout]);
  const ribbon = useMemo(() => {
    const t = canvasTex(8192, 256, (g) => {
      g.fillStyle = '#FFFDF6'; g.fillRect(0, 0, 8192, 256);
      g.fillStyle = '#1B1B1F'; g.font = 'bold 200px Georgia'; g.textBaseline = 'middle'; g.fillText('0.' + '9'.repeat(80), 40, 140);
    });
    t.wrapS = THREE.ClampToEdgeWrapping; return t;
  }, []);
  const M = useMemo(() => ({
    steel: new THREE.MeshPhysicalMaterial({color: '#E4E7EC', metalness: 1, roughness: 0.14, clearcoat: 0.6}),
    dark: new THREE.MeshPhysicalMaterial({color: '#202329', metalness: 0.4, roughness: 0.3, clearcoat: 0.8}),
    one: new THREE.MeshPhysicalMaterial({color: '#FFB703', roughness: 0.35, clearcoat: 1}),
  }), []);
  // B: ribbon curling away (a path that spirals in toward a vanishing point)
  const geo = useMemo(() => {
    const N = 600, pts: THREE.Vector3[] = [], up: THREE.Vector3[] = [];
    for (let i = 0; i < N; i++) {   // from beside the lens, away in a lazy S toward the horizon, twisting a little
      const u = i / (N - 1), z = -40 * Math.pow(u, 1.6);
      pts.push(new THREE.Vector3(-1.7 + 2.4 * u + 0.7 * Math.sin(u * 7), -0.35 + 0.9 * u + 0.2 * Math.sin(u * 11), 1.6 + z));
      up.push(new THREE.Vector3(Math.sin(u * 9) * 0.35, 1, 0).normalize());
    }
    const pos: number[] = [], uv: number[] = [], idx: number[] = [];
    for (let i = 0; i < N; i++) {
      const w = 0.75, P = pts[i], U = up[i];
      pos.push(P.x - U.x * w / 2, P.y - U.y * w / 2, P.z, P.x + U.x * w / 2, P.y + U.y * w / 2, P.z);
      uv.push(i / (N - 1), 0, i / (N - 1), 1);
      if (i < N - 1) { const k = 2 * i; idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals(); return g;
  }, []);
  if (view === 'A') {
    const L = 4.0, x0 = -L / 2 + (140 / 4096) * L, x1 = -L / 2 + ((140 + 3800) / 4096) * L;   // where 0 and 1 sit on the rule
    const gap = (p.gap as number) ?? 0.012;
    return (
      <Stage p={p} orbit={[5.0, 90, 14, 28]} look={(p.look as number[]) ?? [0.8, 0.1, 0]}>
        {/* the rule (0 to 1) */}
        <mesh position={[0, 0, 0]} castShadow receiveShadow material={[M.steel, M.steel, M.steel, M.steel, new THREE.MeshPhysicalMaterial({map: rule, metalness: 0.6, roughness: 0.25, clearcoat: 0.5}), M.steel]}>
          <boxGeometry args={[L, 0.25, 0.05]} />
        </mesh>
        {/* jaw pressed against 1 (fixed) and the moving jaw at 0.999… */}
        <mesh material={M.steel} position={[x1 + 0.06, -0.32, 0.03]} castShadow><boxGeometry args={[0.12, 0.42, 0.06]} /></mesh>
        <group position={[x1 - gap - 0.06, 0, 0.06]}>
          <mesh material={M.steel} position={[0, -0.32, -0.03]} castShadow><boxGeometry args={[0.12, 0.42, 0.06]} /></mesh>
          <mesh material={M.dark} position={[-0.65, 0.12, 0.02]} castShadow><boxGeometry args={[1.35, 0.55, 0.12]} /></mesh>
          <mesh position={[-0.65, 0.15, 0.081]}><planeGeometry args={[1.12, 0.28]} /><meshBasicMaterial map={lcd} toneMapped={false} /></mesh>
          <mesh material={M.steel} position={[-1.12, -0.1, 0.09]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.07, 0.07, 0.05, 32]} /></mesh>
        </group>
        <mesh material={M.one} position={[x1 + 0.4, -0.32, 0.03]} castShadow><boxGeometry args={[0.6, 0.42, 0.3]} /></mesh>
        <ShadowFloor y={-0.6} opacity={0.3} />
      </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[4.0, 90, 4, 40]} look={(p.look as number[]) ?? [0, 0.4, -3]}>
      <mesh geometry={geo} castShadow><meshPhysicalMaterial map={ribbon} roughness={0.7} side={THREE.DoubleSide} sheen={0.3} /></mesh>
    </Stage>
  );
};
export const ThumbPointNine = batchable(Thumb);
