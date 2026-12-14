/** chaos_pendulum thumbnail stills. The poses and trails come from Python (videos/chaos_pendulum/make_thumbs_v2.py
 * integrates the real double-pendulum equations), so what you see is what the physics does.
 * props.pends: [{pivot: [x, y, z], a: [x1, y1], b: [x2, y2] (bob positions, pivot-relative), color, trail: [[x, y]...], o}]
 * props.frame: draw the chrome stand (crossbar + posts). */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, v3} from './thumb_common';

type Pend = {pivot: number[]; a: number[]; b: number[]; color: string; trail: number[][]; o?: number; arm?: number};

const Trail: React.FC<{pts: THREE.Vector3[]; color: string; r: number}> = ({pts, color, r}) => {
  // split into segments that fade toward the old end (tube opacity per segment)
  const segs = useMemo(() => {
    const out: {g: THREE.TubeGeometry; o: number}[] = []; const K = 8, n = pts.length;
    for (let k = 0; k < K; k++) {
      const i0 = Math.floor((k * (n - 1)) / K), i1 = Math.floor(((k + 1) * (n - 1)) / K) + 1;
      const s = pts.slice(i0, i1 + 1); if (s.length < 2) continue;
      const curve = new THREE.CatmullRomCurve3(s);
      out.push({g: new THREE.TubeGeometry(curve, Math.max(8, s.length * 2), r * (0.35 + 0.65 * (k + 1) / K), 10, false), o: Math.pow((k + 1) / K, 1.6)});
    }
    return out;
  }, [pts, r]);
  return <>{segs.map((s, i) => <mesh key={i} geometry={s.g}>
    <meshBasicMaterial color={color} transparent opacity={s.o} depthWrite={false} toneMapped={false} />
  </mesh>)}</>;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const pends = (p.pends as Pend[]) ?? [];
  const M = useMemo(() => ({
    chrome: new THREE.MeshPhysicalMaterial({color: '#E6E8EC', metalness: 1, roughness: 0.08, clearcoat: 1}),
    dark: new THREE.MeshPhysicalMaterial({color: '#2B2E34', metalness: 0.8, roughness: 0.25, clearcoat: 0.8}),
  }), []);
  const bobMats = useMemo(() => pends.map((q) => new THREE.MeshPhysicalMaterial({color: q.color, metalness: 0.6, roughness: 0.15, clearcoat: 1,
    emissive: new THREE.Color(q.color), emissiveIntensity: 0.15, transparent: (q.o ?? 1) < 1, opacity: q.o ?? 1})), [pends]);
  const armMats = useMemo(() => pends.map((q) => (q.o ?? 1) < 1
    ? new THREE.MeshPhysicalMaterial({color: q.color, metalness: 0.7, roughness: 0.2, transparent: true, opacity: q.o, depthWrite: false})
    : M.chrome), [pends, M]);
  const frame = p.frame as {x: number[]; y: number; z: number} | undefined;
  return (
    <Stage p={p} orbit={[6, 90, 6, 30]} look={[0, 1.4, 0]}>
      {frame && <>
        <Rod a={v3([frame.x[0], frame.y, frame.z])} b={v3([frame.x[1], frame.y, frame.z])} r={0.045} mat={M.chrome} />
        <Rod a={v3([frame.x[0], frame.y, frame.z])} b={v3([frame.x[0], 0, frame.z])} r={0.05} mat={M.chrome} />
        <Rod a={v3([frame.x[1], frame.y, frame.z])} b={v3([frame.x[1], 0, frame.z])} r={0.05} mat={M.chrome} />
        {[frame.x[0], frame.x[1]].map((x) => <mesh key={x} material={M.dark} position={[x, 0.03, frame.z]} castShadow><cylinderGeometry args={[0.22, 0.25, 0.06, 48]} /></mesh>)}
      </>}
      {pends.map((q, i) => {
        const P = v3(q.pivot), A = P.clone().add(new THREE.Vector3(q.a[0], q.a[1], 0)), B = P.clone().add(new THREE.Vector3(q.b[0], q.b[1], 0));
        const arm = q.arm ?? 0.025;
        return <group key={i}>
          <Rod a={P} b={A} r={arm} mat={armMats[i]} />
          <Rod a={A} b={B} r={arm} mat={armMats[i]} />
          <mesh material={M.dark} position={P}><sphereGeometry args={[arm * 2.4, 24, 16]} /></mesh>
          <mesh material={bobMats[i]} position={A} castShadow><sphereGeometry args={[arm * 3.4, 32, 24]} /></mesh>
          <mesh material={bobMats[i]} position={B} castShadow><sphereGeometry args={[arm * 4.2, 32, 24]} /></mesh>
          {q.trail.length > 2 && <Trail pts={q.trail.map(([x, y]) => P.clone().add(new THREE.Vector3(x, y, -0.01)))} color={q.color} r={(p.trailR as number) ?? 0.02} />}
        </group>;
      })}
      <ShadowFloor opacity={(p.shadow as number) ?? 0.25} />
    </Stage>
  );
};
export const ThumbChaosPendulum = batchable(Thumb);
