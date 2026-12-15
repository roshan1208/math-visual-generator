/** magenta thumbnail stills.
 * view "A": a glass prism fans a white beam into the rainbow on a white card; a hot-pink highlighter lies in front
 *           (the video's challenge: find this colour in the rainbow).
 * view "B": the rainbow bent into a neon ring; the gap where red meets violet glows magenta. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex, v3} from './thumb_common';

/** Spectrum colour, u = 0 red .. 1 violet. */
const spec = (u: number) => new THREE.Color().setHSL((270 * u) / 360, 1, 0.55);
const basic = (c: string, o = 1) => new THREE.MeshBasicMaterial({color: c, toneMapped: false, transparent: o < 1, opacity: o, depthWrite: o >= 1});

const glowTex = (col: string) => canvasTex(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, col); r.addColorStop(0.35, col + '88'); r.addColorStop(1, col + '00');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
});

/** A flat fan of light from apex to the segment top..bot (top = red), white near the apex. */
const Fan: React.FC<{apex: THREE.Vector3; top: THREE.Vector3; bot: THREE.Vector3}> = ({apex, top, bot}) => {
  const geo = useMemo(() => {
    const N = 96, pos: number[] = [], col: number[] = [];
    const white = new THREE.Color('#FFFFFF');
    for (let i = 0; i < N; i++) {
      for (const [k, u] of [[0, 0], [1, i / N], [1, (i + 1) / N]] as [number, number][]) {
        const p = k === 0 ? apex : top.clone().lerp(bot, u);
        const c = k === 0 ? white.clone().lerp(spec((i + 0.5) / N), 0.25) : spec(u);
        pos.push(p.x, p.y, p.z); col.push(c.r, c.g, c.b);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    return g;
  }, [apex, top, bot]);
  return <mesh geometry={geo}><meshBasicMaterial vertexColors toneMapped={false} transparent opacity={0.96} side={THREE.DoubleSide} depthWrite={false} /></mesh>;
};

const Prism: React.FC<{at: number[]; s: number}> = ({at, s}) => {
  const {geo, edges} = useMemo(() => {
    const sh = new THREE.Shape(); sh.moveTo(-s / 2, 0); sh.lineTo(s / 2, 0); sh.lineTo(0, s * 0.866); sh.closePath();
    const g = new THREE.ExtrudeGeometry(sh, {depth: s * 0.8, bevelEnabled: true, bevelSize: 0.025, bevelThickness: 0.025, bevelSegments: 3});
    g.translate(0, 0, -s * 0.4);
    return {geo: g, edges: new THREE.EdgesGeometry(g, 30)};
  }, [s]);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#EAF6FF', roughness: 0.03, clearcoat: 1, transparent: true, opacity: 0.28, depthWrite: false, envMapIntensity: 2.2, side: THREE.DoubleSide}), []);
  return (
    <group position={[at[0], at[1], at[2]]}>
      <mesh geometry={geo} material={glass} castShadow />
      <lineSegments geometry={edges}><lineBasicMaterial color={'#FFFFFF'} transparent opacity={0.85} /></lineSegments>
    </group>
  );
};

const Highlighter: React.FC<{at: number[]; rotY: number}> = ({at, rotY}) => {
  const M = useMemo(() => ({
    body: new THREE.MeshPhysicalMaterial({color: '#FF1FA8', roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, emissive: new THREE.Color('#FF0090'), emissiveIntensity: 0.28}),
    cap: new THREE.MeshPhysicalMaterial({color: '#E0007E', roughness: 0.3, clearcoat: 1, emissive: new THREE.Color('#B0005F'), emissiveIntensity: 0.2}),
    band: new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.35, clearcoat: 0.6}),
  }), []);
  const R = 0.17;
  return (
    <group position={[at[0], at[1], at[2]]} rotation={[0, rotY, 0]}>
      <group rotation={[0, 0, -Math.PI / 2]} scale={[1, 1, 0.82]}>
        <mesh material={M.body} position={[0, 0, 0]} castShadow><cylinderGeometry args={[R, R, 2.0, 48]} /></mesh>
        <mesh material={M.band} position={[0, -0.25, 0]}><cylinderGeometry args={[R + 0.004, R + 0.004, 0.55, 48]} /></mesh>
        <mesh material={M.cap} position={[0, -1.02, 0]} castShadow><cylinderGeometry args={[R * 0.92, R * 0.92, 0.06, 48]} /></mesh>
        <mesh material={M.cap} position={[0, 1.2, 0]} castShadow><cylinderGeometry args={[R + 0.018, R + 0.018, 0.62, 48]} /></mesh>
        <mesh material={M.cap} position={[0, 1.52, 0]}><sphereGeometry args={[R + 0.018, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
        <mesh material={M.cap} position={[R + 0.05, 1.12, 0]} castShadow><boxGeometry args={[0.05, 0.62, 0.11]} /></mesh>
      </group>
    </group>
  );
};

/** The rainbow bent into a ring: spectrum over most of it, magenta (red -> magenta -> violet) across the gap. */
const Ring: React.FC<{R: number; r: number; gapAt: number; gapW: number}> = ({R, r, gapAt, gapW}) => {
  const geo = useMemo(() => {
    const g = new THREE.TorusGeometry(R, r, 32, 600);
    const p = g.attributes.position, col: number[] = [];
    for (let i = 0; i < p.count; i++) {
      let th = Math.atan2(p.getY(i), p.getX(i)) - (gapAt + gapW / 2);   // 0 at the gap's red side, going round
      th = ((th % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      const span = 2 * Math.PI - gapW;
      let c: THREE.Color;
      if (th < span) c = spec(th / span);
      else { const s = (th - span) / gapW; c = new THREE.Color().setHSL(((270 + 90 * s) % 360) / 360, 1, 0.55 + 0.08 * Math.sin(Math.PI * s)); }
      col.push(c.r, c.g, c.b);
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    return g;
  }, [R, r, gapAt, gapW]);
  const shell = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.04, clearcoat: 1, transparent: true, opacity: 0.18, depthWrite: false, envMapIntensity: 2.5}), []);
  return (
    <group>
      <mesh geometry={geo}><meshBasicMaterial vertexColors toneMapped={false} /></mesh>
      <mesh material={shell}><torusGeometry args={[R, r * 1.35, 32, 300]} /></mesh>
    </group>
  );
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const white = useMemo(() => glowTex('#FFFFFF'), []);
  const pink = useMemo(() => glowTex('#FF2BD6'), []);
  if (view === 'A') {
    const FL = -1.6, s = 1.6, PX = -0.7;
    const h = s * 0.866;
    const entry = v3([PX - s / 4, FL + h / 2, 0]), exit = v3([PX + s / 4, FL + h / 2, 0]);
    const from = v3([-6, FL + h / 2 + 1.0, 0]);
    const SX = 3.3, top = v3([SX, FL + 2.75, 0]), bot = v3([SX, FL + 0.35, 0]);
    const band = canvasTex(64, 512, (g) => {
      for (let y = 0; y < 512; y++) { const u = (y - 60) / 392; if (u < 0 || u > 1) continue; g.fillStyle = '#' + spec(u).getHexString(); g.fillRect(0, y, 64, 1); }
    });
    const card = new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.6, clearcoat: 0.2});
    const beam = basic('#FFFFFF');
    return (
      <Stage p={p} orbit={[9.6, 90, 10, 30]} look={(p.look as number[]) ?? [0.9, -0.2, 0]}>
        <Prism at={[PX, FL, 0]} s={s} />
        <Rod a={from} b={entry} r={0.04} mat={beam} cast={false} />
        <Rod a={from} b={entry} r={0.11} mat={basic('#FFFFFF', 0.25)} cast={false} />
        <Rod a={entry} b={exit} r={0.035} mat={basic('#FFFFFF', 0.7)} cast={false} />
        <Fan apex={exit} top={top} bot={bot} />
        <group position={[SX + 0.06, FL + 1.5, 0]} rotation={[0, -0.75, 0]}>
          <mesh material={card} castShadow receiveShadow><boxGeometry args={[0.06, 3.0, 1.9]} /></mesh>
          <mesh position={[-0.035, 0.05, 0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[0.22, 2.75]} /><meshBasicMaterial map={band} toneMapped={false} transparent /></mesh>
        </group>
        <sprite position={[entry.x, entry.y, 0.05]} scale={[0.9, 0.9, 1]}><spriteMaterial map={white} toneMapped={false} depthWrite={false} /></sprite>
        <Highlighter at={(p.pen as number[]) ?? [-1.0, FL + 0.15, 1.9]} rotY={(p.penRot as number) ?? 0.32} />
        <ShadowFloor y={FL} opacity={0.28} />
      </Stage>
    );
  }
  const R = 1.55, gapAt = (p.gapAt as number) ?? 0.75, gapW = 1.15;
  return (
    <Stage p={p} orbit={[7.8, 90, 6, 30]} look={(p.look as number[]) ?? [-1.2, 0.1, 0]}>
      <group rotation={[-0.32, 0.38, 0]}>
        <Ring R={R} r={0.15} gapAt={gapAt} gapW={gapW} />
        {Array.from({length: 13}, (_, k) => {
          const a = gapAt - gapW / 2 + 0.1 + ((gapW - 0.2) * k) / 12, w = Math.sin((Math.PI * (k + 0.5)) / 13);
          return <sprite key={k} position={[R * Math.cos(a), R * Math.sin(a), 0.05]} scale={[1.3, 1.3, 1]}><spriteMaterial map={pink} toneMapped={false} depthWrite={false} opacity={0.22 + 0.2 * w} /></sprite>;
        })}
      </group>
      <ShadowFloor y={-2.0} opacity={0.18} />
    </Stage>
  );
};
export const ThumbMagenta = batchable(Thumb);
