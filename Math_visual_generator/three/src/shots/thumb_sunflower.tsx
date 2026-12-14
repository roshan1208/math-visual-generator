/** sunflower thumbnail stills: a real-looking flower head built by the video's rule (seed n at angle n·turn,
 * radius ∝ √n). props.turn = fraction of a turn per seed (golden: 0.381966 = 137.5°; π's leftover: 0.14159).
 * props.mark: highlight two consecutive outer seeds with rays and the angle arc between them. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Stage, batchable} from './thumb_common';

const Thumb: React.FC<ShotProps> = (p) => {
  const turn = (p.turn as number) ?? (3 - Math.sqrt(5)) / 2;
  const N = (p.n as number) ?? 1100, R = 1.0;
  const dome = (r: number) => 0.16 * (1 - (r / R) ** 2) + 0.02;
  const seedsMesh = useMemo(() => {
    const geo = new THREE.SphereGeometry(1, 14, 10);
    const mat = new THREE.MeshPhysicalMaterial({roughness: 0.55, metalness: 0, clearcoat: 0.35, clearcoatRoughness: 0.4});
    const m = new THREE.InstancedMesh(geo, mat, N); m.castShadow = true; m.receiveShadow = true;
    const r0 = rng(4), M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), pos = new THREE.Vector3(), e = new THREE.Euler();
    const c = new THREE.Color();
    const size = 0.92 * R * Math.sqrt(Math.PI / N) * 0.62;      // each seed's share of the disc
    for (let n = 0; n < N; n++) {
      const r = R * Math.sqrt((n + 0.5) / N), a = n * turn * Math.PI * 2;
      pos.set(r * Math.cos(a), r * Math.sin(a), dome(r));
      e.set(0, 0, a); q.setFromEuler(e);
      const k = 0.75 + 0.5 * (r / R);
      s.set(size * 1.15 * k, size * 0.85 * k, size * 0.7);
      M.compose(pos, q, s); m.setMatrixAt(n, M);
      // centre: green-yellow florets; middle: deep brown; rim: warmer brown with pollen flecks
      const u = r / R;
      if (u < 0.22) c.set('#8C8A2A').lerp(new THREE.Color('#4A3A12'), u / 0.22);
      else c.set('#3B230F').lerp(new THREE.Color('#5E3A18'), Math.max(0, (u - 0.5) / 0.5));
      if (u > 0.55 && r0() < 0.18) c.lerp(new THREE.Color('#D8A520'), 0.55);
      c.offsetHSL(0, 0, (r0() - 0.5) * 0.06);
      m.setColorAt(n, c);
    }
    return m;
  }, [N, turn]);
  const petals = useMemo(() => {
    const sh = new THREE.Shape();   // a petal: pointed, slightly wider near the tip
    sh.moveTo(0, -0.05); sh.bezierCurveTo(0.16, 0.1, 0.17, 0.5, 0, 0.78); sh.bezierCurveTo(-0.17, 0.5, -0.16, 0.1, 0, -0.05);
    const g = new THREE.ShapeGeometry(sh, 24);
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) { const y = pos.getY(i), x = pos.getX(i); pos.setZ(i, -0.12 * y * y - 0.4 * x * x); }   // a gentle cup along and across the petal
    g.computeVertexNormals();
    return g;
  }, []);
  const M = useMemo(() => ({
    petal: new THREE.MeshPhysicalMaterial({color: '#FFC21A', roughness: 0.55, sheen: 1, sheenColor: new THREE.Color('#FFE38A'), side: THREE.DoubleSide,
      emissive: new THREE.Color('#5A3A00'), emissiveIntensity: 0.25}),
    petal2: new THREE.MeshPhysicalMaterial({color: '#F2A90E', roughness: 0.6, sheen: 1, sheenColor: new THREE.Color('#FFD060'), side: THREE.DoubleSide}),
    sepal: new THREE.MeshStandardMaterial({color: '#4E7A22', roughness: 0.7, side: THREE.DoubleSide}),
    disc: new THREE.MeshStandardMaterial({color: '#2A170A', roughness: 0.9}),
    mark: new THREE.MeshBasicMaterial({color: (p.markC as string) ?? '#FFFFFF', depthTest: false, transparent: true, toneMapped: false}),
  }), [p.markC]);
  const ring = (count: number, len: number, tilt: number, phase: number, mat: THREE.Material, z: number, seed: number) => {
    const r = rng(seed);
    return Array.from({length: count}, (_, i) => {
      const a = ((i + phase) / count) * Math.PI * 2 + (r() - 0.5) * 0.08;
      const L = len * (0.9 + r() * 0.2);
      // ZXY: point the petal outward (z), then tip it toward the viewer (local x)
      return <mesh key={i} geometry={petals} material={mat} position={[Math.cos(a) * R * 0.97, Math.sin(a) * R * 0.97, z]}
                   rotation={new THREE.Euler(tilt + (r() - 0.5) * 0.25, 0, a - Math.PI / 2, 'ZXY')} scale={[L * (0.9 + r() * 0.25), L, L]} castShadow />;
    });
  };
  const mark = p.mark as boolean | undefined;
  let rays: React.ReactNode = null;
  if (mark) {
    const k = (p.markN as number) ?? N - 60;
    const pt = (n: number) => { const r = R * Math.sqrt((n + 0.5) / N), a = n * turn * Math.PI * 2; return new THREE.Vector3(r * Math.cos(a), r * Math.sin(a), dome(r) + 0.05); };
    const A = pt(k), B = pt(k + 1);
    const a0 = Math.atan2(A.y, A.x), a1raw = Math.atan2(B.y, B.x);
    let da = a1raw - a0; while (da < 0) da += Math.PI * 2;            // measured anticlockwise: 137.5°
    const arcR = 0.42;
    const arc = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length: 48}, (_, i) => {
      const a = a0 + (da * i) / 47; return new THREE.Vector3(arcR * Math.cos(a), arcR * Math.sin(a), 0.3); })), 96, (p.markW as number) ?? 0.012, 8, false);
    const ray = (P: THREE.Vector3) => new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(0, 0, 0.3), new THREE.Vector3(P.x, P.y, 0.3)), 4, (p.markW as number) ?? 0.011, 8, false);
    rays = <group renderOrder={50}>
      <mesh geometry={ray(A)} material={M.mark} renderOrder={50} />
      <mesh geometry={ray(B)} material={M.mark} renderOrder={50} />
      <mesh geometry={arc} material={M.mark} renderOrder={50} />
      {[A, B].map((P, i) => <mesh key={i} material={M.mark} position={[P.x, P.y, 0.3]} renderOrder={51}><ringGeometry args={[0.04, 0.04 + ((p.markW as number) ?? 0.012) * 1.6, 32]} /></mesh>)}
    </group>;
  }
  const tilt = (p.tilt as number[]) ?? [0.32, -0.25, 0.1];
  return (
    <Stage p={p} orbit={[5.2, 90, 0, 30]} look={[0, 0, 0]}>
      <group rotation={[tilt[0], tilt[1], tilt[2]]}>
        <primitive object={seedsMesh} />
        <mesh material={M.disc} position={[0, 0, -0.02]}><circleGeometry args={[R * 1.01, 96]} /></mesh>
        {ring(34, 0.95, 0.3, 0, M.petal2, -0.06, 1)}
        {ring(21, 1.0, 0.2, 0.5, M.petal, -0.02, 2)}
        {ring(18, 0.5, 0.6, 0.25, M.sepal, -0.12, 3)}
        {rays}
      </group>
    </Stage>
  );
};
export const ThumbSunflower = batchable(Thumb);
