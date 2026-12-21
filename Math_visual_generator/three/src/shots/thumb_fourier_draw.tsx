/** fourier_draw thumbnail stills: a chain of polished rings lying on a surface, each pivoting on the rim of the one
 * before, the last arm's pen drawing a glowing neon line. The rings, chain and trace come from Python
 * (videos/fourier_draw/thumb_hook.py sums the video's own circles for cat.py's drawings), drawing-plane (x, y) -> world (x, 0, -y).
 * props: rings [[cx, cy, r]], chain [[x, y]], trace [[x, y]] (or machines: [{rings, chain, trace, neon}] side by side); ringC, disc, neon (colours). (Not "rim": Stage uses it for the rim light.) */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, ShadowFloor, Stage, batchable} from './thumb_common';

const W = (q: number[], y: number) => new THREE.Vector3(q[0], y, -q[1]);

const Neon: React.FC<{pts: THREE.Vector3[]; color: string; r: number; halo: number}> = ({pts, color, r, halo}) => {
  const g = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
    const seg = Math.min(5000, pts.length * 2);
    return [0.5, 1, 2.1].map((k) => new THREE.TubeGeometry(curve, seg, r * k, 14, false));
  }, [pts, r]);
  // a glass neon tube: white-hot core, saturated sleeve, soft halo (normal blending: a bright backdrop washes out additive glow)
  const m = useMemo(() => [
    new THREE.MeshBasicMaterial({color: new THREE.Color(color).lerp(new THREE.Color('#FFFFFF'), 0.75), toneMapped: false}),
    new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0.9, depthWrite: false, toneMapped: false}),
    new THREE.MeshBasicMaterial({color, transparent: true, opacity: halo, depthWrite: false, toneMapped: false}),
  ], [color, halo]);
  return <>{g.map((geo, i) => <mesh key={i} geometry={geo} material={m[i]} renderOrder={2 - i} />)}</>;
};

type Mach = {rings: number[][]; chain: number[][]; trace: number[][]; neon?: string};

const Machine: React.FC<{q: Mach; p: ShotProps; M: Record<string, THREE.Material>}> = ({q, p, M}) => {
  const {rings, chain, trace} = q;
  const lift = (p.lift as number) ?? 0.08, step = (p.step as number) ?? 0.05, fine = (p.fine as number) ?? 0.008;
  const ty = (p.traceY as number) ?? 0.04;
  const pts = useMemo(() => trace.map((v) => W(v, ty)), [trace, ty]);
  const R0 = rings.length ? rings[0][2] : 1;
  const tk = (p.thick as number) ?? 0.05;
  const tube = (r: number) => Math.max(0.007, Math.min(tk * 1.3, tk * Math.sqrt(r / R0) + 0.005));
  // big rings stack in clear steps; the tiny fast ones sit almost level (a tall spire of them looked like a spring)
  const yOf = (i: number) => lift + step * Math.min(i, 5) + fine * Math.max(0, i - 5);
  const n = rings.length;
  const pen = chain.length ? chain[chain.length - 1] : [0, 0];
  const top = yOf(Math.max(0, n - 1)) + 0.01;
  return <>
    {rings.map(([cx, cy, r], i) => {
      const y = yOf(i), t = tube(r);
      return <group key={i} position={[cx, y, -cy]}>
        <mesh material={M.rim} rotation={[Math.PI / 2, 0, 0]} castShadow={i < 6}><torusGeometry args={[r, t, 24, Math.max(64, Math.round(220 * Math.sqrt(r)))]} /></mesh>
        {r > 0.04 && <mesh material={M.disc} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[r, 128]} /></mesh>}
        <mesh material={M.hub} castShadow={i < 6}><sphereGeometry args={[t * 1.7, 24, 16]} /></mesh>
      </group>;
    })}
    {chain.slice(0, -1).map((v, i) => {
      const a = W(v, yOf(Math.min(i, n - 1)) + 0.01), b = W(chain[i + 1], yOf(Math.min(i, n - 1)) + 0.01);
      if (a.distanceTo(b) < 1e-4) return null;
      const r = i < n ? Math.max(0.005, tube(rings[i][2]) * 0.6) : 0.005;
      return <Rod key={i} a={a} b={b} r={r} mat={M.arm} cast={i < 6} />;
    })}
    {/* the pen: a short stylus hanging from the last joint down to the glowing line */}
    <Rod a={W(pen, top)} b={W(pen, ty + 0.02)} r={(p.penW as number) ?? 0.014} mat={M.arm} cast={false} />
    <mesh material={M.tip} position={W(pen, ty + 0.01)}><sphereGeometry args={[(p.penR as number) ?? 0.05, 24, 16]} /></mesh>
    {pts.length > 2 && <Neon pts={pts} color={q.neon ?? (p.neon as string) ?? '#FF2E9A'} r={(p.traceR as number) ?? 0.04} halo={(p.halo as number) ?? 0.35} />}
  </>;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const M = useMemo(() => ({
    rim: new THREE.MeshPhysicalMaterial({color: (p.ringC as string) ?? '#E8B64C', metalness: 1, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.06}),
    disc: new THREE.MeshPhysicalMaterial({color: (p.disc as string) ?? '#FFFFFF', metalness: 0, roughness: 0.04, clearcoat: 1,
      transparent: true, opacity: (p.discO as number) ?? 0.16, depthWrite: false, side: THREE.DoubleSide}),
    arm: new THREE.MeshPhysicalMaterial({color: (p.armC as string) ?? '#F2F3F6', metalness: 1, roughness: 0.1, clearcoat: 1}),
    hub: new THREE.MeshPhysicalMaterial({color: '#23252B', metalness: 0.7, roughness: 0.22, clearcoat: 1}),
    tip: new THREE.MeshBasicMaterial({color: '#FFFFFF', toneMapped: false}),
  }), [p.ringC, p.disc, p.discO, p.armC]);
  const machines = (p.machines as Mach[]) ?? [{rings: (p.rings as number[][]) ?? [], chain: (p.chain as number[][]) ?? [], trace: (p.trace as number[][]) ?? []}];
  return (
    <Stage p={p} orbit={[9, 90, 58, 30]} look={[0, 0, 0]} far={60}>
      {machines.map((q, i) => <Machine key={i} q={q} p={p} M={M} />)}
      <ShadowFloor opacity={(p.shadow as number) ?? 0.22} />
    </Stage>
  );
};
export const ThumbFourierDraw = batchable(Thumb);
