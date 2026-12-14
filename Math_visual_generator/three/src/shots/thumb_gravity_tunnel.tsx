/** gravity_tunnel thumbnail stills: the Earth cut in half (layers to scale-ish: crust, mantle, outer + inner core),
 * with straight tunnels on the cut face and a capsule in each.
 * props.tunnels: [[a0, a1]...] chord end angles (deg, on the cut circle); props.phase: 0..1 along each tunnel (all
 * capsules share it: every tunnel takes the same 42 minutes, so they keep pace). */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex, useEarth} from './thumb_common';

const Thumb: React.FC<ShotProps> = (p) => {
  const R = 1.6;
  const earth = useEarth();
  const layers = useMemo(() => canvasTex(1024, 1024, (g) => {
    const c = 512, r = 512;
    const ring = (rr: number, col: string) => { g.fillStyle = col; g.beginPath(); g.arc(c, c, rr * r, 0, Math.PI * 2); g.fill(); };
    ring(1.0, '#6B4A2E'); ring(0.985, '#C2471C');                                  // crust, upper mantle
    const gm = g.createRadialGradient(c, c, 0.55 * r, c, c, 0.98 * r); gm.addColorStop(0, '#FF7A1A'); gm.addColorStop(1, '#B8321A');
    g.fillStyle = gm; g.beginPath(); g.arc(c, c, 0.98 * r, 0, Math.PI * 2); g.fill();  // mantle
    const go = g.createRadialGradient(c, c, 0.19 * r, c, c, 0.55 * r); go.addColorStop(0, '#FFE066'); go.addColorStop(1, '#FFA51F');
    g.fillStyle = go; g.beginPath(); g.arc(c, c, 0.55 * r, 0, Math.PI * 2); g.fill();  // outer core
    const gi = g.createRadialGradient(c, c, 0, c, c, 0.19 * r); gi.addColorStop(0, '#FFFFFF'); gi.addColorStop(1, '#FFF3B0');
    g.fillStyle = gi; g.beginPath(); g.arc(c, c, 0.19 * r, 0, Math.PI * 2); g.fill();  // inner core
  }, true), []);
  const back = useMemo(() => new THREE.SphereGeometry(R, 128, 96, Math.PI, Math.PI), []);   // the half behind the cut (z < 0)
  const tunnels = (p.tunnels as number[][]) ?? [[90, 270]];
  const phase = (p.phase as number) ?? 0.32;
  const M = useMemo(() => ({
    tunnel: new THREE.MeshStandardMaterial({color: '#1A0E0A', roughness: 0.9}),
    pod: new THREE.MeshPhysicalMaterial({color: '#F5F7FA', metalness: 0.3, roughness: 0.15, clearcoat: 1}),
    podGlass: new THREE.MeshPhysicalMaterial({color: '#2EC4F1', metalness: 0.2, roughness: 0.05, clearcoat: 1, emissive: new THREE.Color('#2EC4F1'), emissiveIntensity: 0.4}),
  }), []);
  const rot = (p.rot as number[]) ?? [0.15, -0.55, 0];
  return (
    <Stage p={p} orbit={[7.2, 90, 8, 30]} look={(p.look as number[]) ?? [0, 0, 0]}>
      <group rotation={[rot[0], rot[1], rot[2]]}>
        <mesh geometry={back} castShadow><meshStandardMaterial key={earth ? "tex" : "plain"} map={earth ?? null} color={earth ? "#FFFFFF" : "#2A5FA8"} roughness={0.75} side={THREE.DoubleSide} /></mesh>
        <mesh position={[0, 0, 0]}><circleGeometry args={[R, 128]} /><meshStandardMaterial map={layers} roughness={0.8}
          emissive={new THREE.Color('#FF8A2A')} emissiveMap={layers} emissiveIntensity={(p.glow as number) ?? 0.55} /></mesh>
        {tunnels.map(([a0, a1], i) => {
          const A = new THREE.Vector3(R * Math.cos((a0 * Math.PI) / 180), R * Math.sin((a0 * Math.PI) / 180), 0.004);
          const B = new THREE.Vector3(R * Math.cos((a1 * Math.PI) / 180), R * Math.sin((a1 * Math.PI) / 180), 0.004);
          const d = B.clone().sub(A), L = d.length(), ang = Math.atan2(d.y, d.x);
          // simple harmonic motion along the chord: start at A, through the middle, to B; same period for every chord
          const s = (1 - Math.cos(Math.PI * phase)) / 2;
          const pos = A.clone().add(d.clone().multiplyScalar(s)).setZ(0.05);
          return <group key={i}>
            <mesh material={M.tunnel} position={A.clone().add(B).multiplyScalar(0.5)} rotation={[0, 0, ang]}><boxGeometry args={[L, 0.075, 0.006]} /></mesh>
            <group position={pos} rotation={[0, 0, ang]}>
              <mesh material={M.pod} rotation={[0, 0, Math.PI / 2]} castShadow><capsuleGeometry args={[0.055, 0.14, 8, 20]} /></mesh>
              <mesh material={M.podGlass} position={[0.07, 0, 0.03]}><sphereGeometry args={[0.035, 16, 12]} /></mesh>
            </group>
          </group>;
        })}
      </group>
      <ShadowFloor y={-R - 0.05} opacity={(p.shadow as number) ?? 0.0} />
    </Stage>
  );
};
export const ThumbGravityTunnel = batchable(Thumb);
