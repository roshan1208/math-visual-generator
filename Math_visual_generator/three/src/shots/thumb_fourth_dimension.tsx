/** fourth_dimension thumbnail stills.
 * view "A": the familiar cube-in-cube picture (the perspective shadow of a 4D cube, exactly as in the video:
 *           vertices (±1)^4, turned props.xw in the x–w plane, lamp at w = props.d) as a gold wire sculpture.
 * view "B": the video's analogy: a wire cube under a bare bulb, its shadow on paper = a square inside a square. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps, rng} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex, useTex} from './thumb_common';

const tesseract = (xw: number, yw: number, d: number, s: number) => {
  const V: number[][] = [];
  for (let i = 0; i < 16; i++) V.push([0, 1, 2, 3].map((b) => ((i >> b) & 1 ? 1 : -1)));
  const P = V.map(([x, y, z, w]) => {
    let X = x * Math.cos(xw) - w * Math.sin(xw), W = x * Math.sin(xw) + w * Math.cos(xw);
    const Y = y * Math.cos(yw) - W * Math.sin(yw); W = y * Math.sin(yw) + W * Math.cos(yw);
    const k = d / (d - W);                       // perspective from the lamp out in w
    return new THREE.Vector3(X * k * s, Y * k * s, z * k * s);
  });
  const E: [number, number][] = [];
  for (let i = 0; i < 16; i++) for (let b = 0; b < 4; b++) { const j = i ^ (1 << b); if (i < j) E.push([i, j]); }
  return {P, E, V};
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const M = useMemo(() => ({
    gold: new THREE.MeshPhysicalMaterial({color: '#F2C14E', metalness: 1, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.05}),
    inner: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', metalness: 1, roughness: 0.1, clearcoat: 1}),
    black: new THREE.MeshPhysicalMaterial({color: '#1A1A1E', metalness: 0.7, roughness: 0.3, clearcoat: 0.6}),
    glass: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', metalness: 0, roughness: 0.05, transmission: 0.95, thickness: 0.2, transparent: true, opacity: 0.3}),
  }), []);
  const paper = useTex('pf_paper.jpg');
  const desk = useMemo(() => canvasTex(1024, 1024, (g) => {
    g.fillStyle = '#5E6B7A'; g.fillRect(0, 0, 1024, 1024);
    const q = rng(6); for (let i = 0; i < 4000; i++) { const v = q() * 40 - 20; g.fillStyle = `rgba(${94 + v},${107 + v},${122 + v},0.5)`; g.fillRect(q() * 1024, q() * 1024, 2, 2); }
  }), []);
  const spot = useMemo(() => {
    const l = new THREE.SpotLight('#FFE2B0', 60, 0, 1.0, 0.75, 1.6); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0002;
    return l;
  }, []);
  if (view === 'A') {
    const {P, E, V} = tesseract((p.xw as number) ?? 0.0, (p.yw as number) ?? 0.0, (p.d as number) ?? 3.2, 0.62);
    // the cell nearer the lamp (w = +1) projects big: colour the outer cube gold, the inner one white-silver
    return (
      <Stage p={p} orbit={[7, 62, 18, 30]} look={[0, 0.95, 0]}>
        <group position={[0, 1.15, 0]} rotation={[(p.rx as number) ?? 0.32, (p.ry as number) ?? 0.55, 0]}>
          {E.map(([i, j], k) => {
            const inner = V[i][3] < 0 && V[j][3] < 0, rung = V[i][3] !== V[j][3];
            return <Rod key={k} a={P[i]} b={P[j]} r={inner ? 0.026 : rung ? 0.022 : 0.034} mat={inner ? M.inner : rung ? M.gold : M.gold} />;
          })}
          {P.map((q, i) => <mesh key={i} material={V[i][3] > 0 ? M.gold : M.inner} position={q} castShadow><sphereGeometry args={[V[i][3] > 0 ? 0.075 : 0.055, 32, 24]} /></mesh>)}
        </group>
        <ShadowFloor opacity={(p.shadow as number) ?? 0.3} />
      </Stage>
    );
  }
  // B: wire cube under a bulb; a spot light at the bulb casts the square-in-square shadow onto paper
  const bulb = new THREE.Vector3(...((p.bulb as number[]) ?? [0, 3.1, 0]));
  const s = 0.55, cy = 1.55;
  const C: THREE.Vector3[] = [];
  for (let i = 0; i < 8; i++) C.push(new THREE.Vector3(i & 1 ? s : -s, cy + (i & 2 ? s : -s), i & 4 ? s : -s));
  const CE: [number, number][] = [];
  for (let i = 0; i < 8; i++) for (let b = 0; b < 3; b++) { const j = i ^ (1 << b); if (i < j) CE.push([i, j]); }
  spot.position.copy(bulb); spot.intensity = (p.spotI as number) ?? 60; spot.target.position.set(0, 0, 0);
  const rot = (p.cubeRot as number[]) ?? [0, 0.0, 0];
  return (
    <Stage p={p} orbit={[7.5, 75, 26, 30]} look={[0, 1.2, 0]}>
      <primitive object={spot} /><primitive object={spot.target} />
      <group position={[0, cy, 0]} rotation={[rot[0], rot[1], rot[2]]}>
        <group position={[0, -cy, 0]}>{CE.map(([i, j], k) => <Rod key={k} a={C[i]} b={C[j]} r={0.03} mat={M.black} />)}
          {C.map((q, i) => <mesh key={i} material={M.black} position={q} castShadow><sphereGeometry args={[0.045, 20, 16]} /></mesh>)}</group>
      </group>
      {/* the bulb, its glow, a little shade */}
      <mesh position={bulb}><sphereGeometry args={[0.16, 32, 24]} /><meshBasicMaterial color={'#FFF3D6'} toneMapped={false} /></mesh>
      <mesh material={M.black} position={[bulb.x, bulb.y + 0.32, bulb.z]}><coneGeometry args={[0.55, 0.45, 48, 1, true]} /></mesh>
      <mesh material={M.black} position={[bulb.x, bulb.y + 2.6, bulb.z]}><cylinderGeometry args={[0.012, 0.012, 4.2, 8]} /></mesh>
      {paper && <mesh rotation={[-Math.PI / 2, 0, 0.08]} position={[0, 0.002, 0]} receiveShadow>
        <planeGeometry args={[3.4, 2.6]} /><meshStandardMaterial map={paper} roughness={0.9} color={'#FFFFFF'} />
      </mesh>}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <planeGeometry args={[30, 30]} /><meshStandardMaterial map={desk} roughness={0.85} />
      </mesh>
    </Stage>
  );
};
export const ThumbFourthDimension = batchable(Thumb);
