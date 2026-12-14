/** why_three thumbnail stills.
 * view "A": a rope trefoil knot (the video's knot), one crossing lit in the 4th-direction colour where the strand
 *           slips through in four dimensions.
 * view "B": the 4D orbit: the Earth on its 7-lap death spiral into the Sun (spiral from Python, props.spiral). */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex, useTex} from './thumb_common';

const trefoil = (t: number) => new THREE.Vector3(Math.sin(t) + 2 * Math.sin(2 * t), Math.cos(t) - 2 * Math.cos(2 * t), -Math.sin(3 * t));

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const rope = useMemo(() => {
    const t = canvasTex(512, 64, (g) => {     // twisted strands: diagonal light/dark bands
      g.fillStyle = (p.ropeC as string) ?? '#F07A1A'; g.fillRect(0, 0, 512, 64);
      for (let i = -64; i < 576; i += 21) {
        const gr = g.createLinearGradient(i, 0, i + 21, 0); gr.addColorStop(0, 'rgba(0,0,0,0.35)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(0,0,0,0.35)');
        g.fillStyle = gr; g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 21, 0); g.lineTo(i + 21 + 32, 64); g.lineTo(i + 32, 64); g.closePath(); g.fill();
      }
    });
    t.repeat.set(60, 1); return t;
  }, [p.ropeC]);
  const earthTex = useTex('gtr_earth.jpg');
  const knot = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(Array.from({length: 400}, (_, i) => trefoil((i / 400) * Math.PI * 2)), true);
    return new THREE.TubeGeometry(curve, 800, 0.32, 32, true);
  }, []);
  const spiralSegs = useMemo(() => {   // the path fades toward its start and thickens toward the Earth
    const pts = ((p.spiral as number[][]) ?? []).map(([x, z]) => new THREE.Vector3(x, 0, z));
    if (pts.length < 2) return [];
    const K = 14, out: {g: THREE.TubeGeometry; o: number}[] = [];
    for (let k = 0; k < K; k++) {
      const i0 = Math.floor((k * (pts.length - 1)) / K), i1 = Math.floor(((k + 1) * (pts.length - 1)) / K) + 1;
      const s = pts.slice(i0, i1 + 1);
      out.push({g: new THREE.TubeGeometry(new THREE.CatmullRomCurve3(s), s.length * 3, 0.012 + 0.03 * ((k + 1) / K) ** 2, 8, false), o: 0.12 + 0.88 * ((k + 1) / K) ** 2});
    }
    return out;
  }, [p.spiral]);
  if (view === 'A') {
    const glowAt = (p.glowAt as number) ?? 0.0;      // curve parameter of the lit crossing
    const g = trefoil(glowAt);
    return (
      <Stage p={p} orbit={[16, 90, 30, 30]} look={[0, 1.2, 0]}>
        <group position={[0, 3.4, 0]} rotation={[(p.rx as number) ?? -0.9, (p.ry as number) ?? 0, (p.rz as number) ?? 0.2]} scale={0.95}>
          <mesh geometry={knot} castShadow receiveShadow>
            <meshPhysicalMaterial map={rope} roughness={0.75} sheen={1} sheenColor={'#FFD2A0'} />
          </mesh>
          <mesh position={g}><sphereGeometry args={[0.55, 32, 24]} /><meshBasicMaterial color={(p.glowC as string) ?? '#B6FF4A'} transparent opacity={0.35} toneMapped={false} depthWrite={false} /></mesh>
          <mesh position={g}><sphereGeometry args={[0.36, 32, 24]} /><meshBasicMaterial color={(p.glowC as string) ?? '#B6FF4A'} transparent opacity={0.55} toneMapped={false} depthWrite={false} /></mesh>
        </group>
        <ShadowFloor opacity={0.28} />
      </Stage>
    );
  }
  const e = (p.earth as number[]) ?? [1.4, 0, 0.6];
  return (
    <Stage p={p} orbit={[12, 75, 24, 30]} look={[0.6, 0, 0]}>
      <mesh><sphereGeometry args={[0.9, 64, 48]} /><meshBasicMaterial color={'#FFE6A8'} toneMapped={false} /></mesh>
      {[1.25, 1.7, 2.4].map((r, i) => <mesh key={i}><sphereGeometry args={[r, 48, 32]} />
        <meshBasicMaterial color={'#FFB860'} transparent opacity={[0.28, 0.12, 0.05][i]} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>)}
      <pointLight position={[0, 0, 0]} intensity={(p.sunI as number) ?? 60} distance={0} decay={1.4} color={'#FFE2B8'} />
      {earthTex && <mesh position={[e[0], e[1], e[2]]} rotation={[0.41, 2.2, 0]}><sphereGeometry args={[(p.earthR as number) ?? 0.32, 64, 48]} />
        <meshStandardMaterial map={earthTex} roughness={0.7} /></mesh>}
      {spiralSegs.map((q, i) => <mesh key={i} geometry={q.g}><meshBasicMaterial color={(p.trailC as string) ?? '#7FD4FF'} toneMapped={false} transparent opacity={q.o} depthWrite={false} /></mesh>)}
    </Stage>
  );
};
export const ThumbWhyThree = batchable(Thumb);
