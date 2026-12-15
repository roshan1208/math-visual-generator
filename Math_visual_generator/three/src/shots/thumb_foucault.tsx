/** foucault thumbnail stills.
 * view "A": a big polished brass bob on a wire over a pale floor ring; a bright swing line crosses the floor, a faint ghost line
 *           is turned away from it (the drift).
 * view "B": the Earth, a small brass pendulum hung at Paris with a glowing swing arc. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex, useEarth, v3} from './thumb_common';
import {geo} from './foucault_globe';

const basic = (c: string, o = 1) => new THREE.MeshBasicMaterial({color: c, toneMapped: false, transparent: o < 1, opacity: o, depthWrite: o >= 1});
const brass = new THREE.MeshPhysicalMaterial({color: '#E0A84A', metalness: 1, roughness: 0.14, clearcoat: 1});
const wire = new THREE.MeshPhysicalMaterial({color: '#E8E8EE', metalness: 1, roughness: 0.2});

const Floor: React.FC<{ang: number}> = ({ang}) => {
  const tex = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = '#EFE3CC'; g.fillRect(0, 0, 1024, 1024);
    g.translate(512, 512);
    for (let k = 0; k < 24; k++) { g.rotate(Math.PI / 12); g.fillStyle = k % 2 ? '#C9B28A' : '#F6EEDD'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 500, 0, Math.PI / 12); g.fill(); }
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.strokeStyle = '#3B2B22'; g.lineWidth = 14; [498, 380, 120].forEach((r) => { g.beginPath(); g.arc(512, 512, r, 0, 7); g.stroke(); });
  }), []);
  return <mesh rotation={[-Math.PI / 2, 0, ang]} position={[0, 0, 0]} receiveShadow><circleGeometry args={[3.2, 96]} /><meshStandardMaterial map={tex} roughness={0.5} metalness={0.05} /></mesh>;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const earth = useEarth();
  if (view === 'A') {
    const top = v3([0, 5.2, 0]), bob = v3((p.bob as number[]) ?? [0.9, 0.62, 0.3]);
    const dir = (a: number) => [Math.cos(a) * 3.0, 0.02, Math.sin(a) * 3.0];
    const A0 = (p.a0 as number) ?? 0.15, A1 = A0 + ((p.drift as number) ?? 0.5);
    return (
      <Stage p={p} orbit={[6.4, 60, 12, 34]} look={[0.2, 1.8, 0]}>
        <Floor ang={0} />
        <Rod a={top} b={bob} r={0.014} mat={wire} cast={false} />
        <mesh material={brass} position={bob} castShadow><sphereGeometry args={[0.46, 64, 48]} /></mesh>
        <Rod a={v3([-dir(A0)[0], 0.03, -dir(A0)[2]])} b={v3(dir(A0))} r={0.05} mat={basic('#FFC23A')} cast={false} />
        <Rod a={v3([-dir(A1)[0], 0.025, -dir(A1)[2]])} b={v3(dir(A1))} r={0.04} mat={basic('#FFC23A', 0.35)} cast={false} />
        <ShadowFloor opacity={0.2} />
      </Stage>
    );
  }
  const P = geo(48.85, 2.35, 1);
  const up = P.clone().normalize();
  const arm = new THREE.Vector3(0, 1, 0).cross(up).normalize();     // east-west across Paris
  const bobPos = up.clone().multiplyScalar(1.0 + 0.34).addScaledVector(arm, 0.1);
  const arc = useMemo(() => Array.from({length: 40}, (_, i) => {
    const s = (i / 39 - 0.5) * 2 * 0.28;
    return up.clone().multiplyScalar(1.0 + 0.012).addScaledVector(arm, s);
  }), []);
  return (
    <Stage p={p} orbit={[3.9, (p.az as number) ?? 28, (p.el as number) ?? 28, 30]} look={(p.look as number[]) ?? [0.2, 0.25, 0]}>
      {earth && <mesh rotation={[0, 0, 0]} castShadow receiveShadow><sphereGeometry args={[1, 96, 64]} /><meshStandardMaterial map={earth} roughness={0.7} metalness={0} /></mesh>}
      <Rod a={up.clone().multiplyScalar(1.34).addScaledVector(up, 0.5)} b={bobPos} r={0.007} mat={wire} cast={false} />
      <mesh material={brass} position={bobPos} castShadow><sphereGeometry args={[0.07, 48, 32]} /></mesh>
      <Rod a={arc[0]} b={arc[39]} r={0.012} mat={basic('#FFC23A')} cast={false} />
    </Stage>
  );
};
export const ThumbFoucault = batchable(Thumb);
