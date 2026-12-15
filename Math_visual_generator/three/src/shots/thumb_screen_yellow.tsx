/** screen_yellow v2 thumbnail stills (challengers to the live lemon thumbnail).
 * view "A": a phone lying on a table shows a bright lemon; a loupe above the screen reveals only red and green
 *           lights, no yellow ones.
 * view "B": macro of the screen itself: rows of pixels, red and green lit, blue dark, a yellow glow where they blend. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {Rod, ShadowFloor, Stage, batchable, canvasTex, v3} from './thumb_common';

const basic = (c: string, o = 1) => new THREE.MeshBasicMaterial({color: c, toneMapped: false, transparent: o < 1, opacity: o, depthWrite: o >= 1});

const roundRect = (w: number, h: number, r: number) => {
  const s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  return s;
};

const glowTex = (col: string) => canvasTex(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, col); r.addColorStop(0.3, col + '99'); r.addColorStop(1, col + '00');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
});

/** Phone screen: a big lemon on a soft white screen (what you think you see). */
const screenTex = () => canvasTex(1240, 600, (g) => {
  const bg = g.createLinearGradient(0, 0, 1240, 600);
  bg.addColorStop(0, '#F4F1E8'); bg.addColorStop(1, '#D9D4C6');
  g.fillStyle = bg; g.fillRect(0, 0, 1240, 600);
  g.save(); g.translate(560, 300); g.rotate(-0.12); g.scale(1.45, 1.3);
  g.fillStyle = 'rgba(0,0,0,0.18)';
  g.beginPath(); g.ellipse(18, 30, 330, 200, 0, 0, Math.PI * 2); g.fill();
  const body = g.createRadialGradient(-110, -80, 20, 0, 0, 360);
  body.addColorStop(0, '#FFF6A0'); body.addColorStop(0.35, '#FFE01A'); body.addColorStop(0.8, '#F2B800'); body.addColorStop(1, '#C98F00');
  g.fillStyle = body;
  g.beginPath();
  g.moveTo(-360, 0);
  g.bezierCurveTo(-330, -60, -280, -200, 0, -205);
  g.bezierCurveTo(280, -200, 330, -60, 360, 0);
  g.bezierCurveTo(330, 60, 280, 200, 0, 205);
  g.bezierCurveTo(-280, 200, -330, 60, -360, 0);
  g.fill();
  g.fillStyle = 'rgba(255,255,255,0.55)';
  g.beginPath(); g.ellipse(-120, -105, 90, 28, -0.25, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#7A8A1A'; g.beginPath(); g.ellipse(-362, 0, 14, 11, 0, 0, Math.PI * 2); g.fill();
  g.restore();
});

/** What the loupe sees: pixel cells, each three vertical stripes; red and green lit, blue dark. */
const subpixTex = (cells: number) => canvasTex(1024, 1024, (g) => {
  g.fillStyle = '#05060A'; g.fillRect(0, 0, 1024, 1024);
  const c = 1024 / cells, sw = c / 3;
  for (let y = 0; y < cells; y++) for (let x = 0; x < cells; x++) {
    const x0 = x * c, y0 = y * c;
    const cols = ['#FF2A1A', '#3BFF2E', '#0B1440'];
    cols.forEach((col, k) => {
      const gx = x0 + k * sw + sw * 0.14, gw = sw * 0.72, gy = y0 + c * 0.08, gh = c * 0.84;
      if (k < 2) { g.shadowColor = col; g.shadowBlur = sw * 0.6; } else g.shadowBlur = 0;
      g.fillStyle = col; g.beginPath(); g.roundRect(gx, gy, gw, gh, gw * 0.35); g.fill();
    });
  }
  g.shadowBlur = 0;
});

const Phone: React.FC<{w: number; h: number; t: number}> = ({w, h, t}) => {
  const {body, screen, tex} = useMemo(() => {
    const b = new THREE.ExtrudeGeometry(roundRect(w, h, 0.55), {depth: t, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 6, curveSegments: 24});
    b.translate(0, 0, -t);
    const s = new THREE.ShapeGeometry(roundRect(w - 0.28, h - 0.28, 0.42), 24);
    const uv = s.attributes.uv, p = s.attributes.position;
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / (w - 0.28) + 0.5, p.getY(i) / (h - 0.28) + 0.5);
    return {body: b, screen: s, tex: screenTex()};
  }, [w, h, t]);
  const frame = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#1B1D22', metalness: 0.6, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.1}), []);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.12, depthWrite: false, envMapIntensity: 2.5}), []);
  return (
    <group>
      <mesh geometry={body} material={frame} castShadow receiveShadow />
      <mesh geometry={screen} position={[0, 0, 0.065]}><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
      <mesh geometry={screen} position={[0, 0, 0.075]} material={glass} />
    </group>
  );
};

const Loupe: React.FC<{R: number; cells: number}> = ({R, cells}) => {
  const tex = useMemo(() => subpixTex(cells), [cells]);
  const rim = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#2A2C31', metalness: 0.9, roughness: 0.25, clearcoat: 1}), []);
  const shell = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#FFFFFF', roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 3}), []);
  const handle = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#141519', roughness: 0.4, clearcoat: 0.8}), []);
  return (
    <group>
      <mesh><circleGeometry args={[R, 96]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
      <mesh material={shell} position={[0, 0, 0.02]} scale={[1, 1, 0.18]}><sphereGeometry args={[R, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
      <mesh material={rim} castShadow><torusGeometry args={[R + 0.06, 0.11, 24, 128]} /></mesh>
      <Rod a={v3([R * 0.72, -R * 0.72, 0])} b={v3([R * 1.75, -R * 1.75, 0])} r={0.12} mat={handle} />
    </group>
  );
};

/** One pixel: three rounded bars. */
const Pixel: React.FC<{at: number[]; s: number; lit: [boolean, boolean, boolean]}> = ({at, s, lit}) => {
  const geo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(roundRect(s * 0.22, s * 0.84, s * 0.08), {depth: s * 0.12, bevelEnabled: true, bevelSize: s * 0.02, bevelThickness: s * 0.02, bevelSegments: 3, curveSegments: 12});
    return g;
  }, [s]);
  const mats = useMemo(() => [
    lit[0] ? basic('#FF2A1A') : new THREE.MeshPhysicalMaterial({color: '#2A0806', roughness: 0.3, clearcoat: 1}),
    lit[1] ? basic('#3BFF2E') : new THREE.MeshPhysicalMaterial({color: '#062A08', roughness: 0.3, clearcoat: 1}),
    lit[2] ? basic('#2A4BFF') : new THREE.MeshPhysicalMaterial({color: '#0A1030', roughness: 0.25, clearcoat: 1, envMapIntensity: 1.5}),
  ], [lit]);
  return (
    <group position={[at[0], at[1], at[2]]}>
      {[-1, 0, 1].map((k, i) => <mesh key={k} geometry={geo} material={mats[i]} position={[k * s * 0.31, 0, 0]} castShadow />)}
    </group>
  );
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const yellow = useMemo(() => glowTex('#FFD21F'), []);
  if (view === 'A') {
    const FL = -1.2;
    const lp = (p.loupe as number[]) ?? [1.55, 0.3, 0.5];
    const lr = (p.loupeRot as number[]) ?? [-0.55, -0.15, 0.1];
    return (
      <Stage p={p} orbit={(p.orbit as number[]) ?? [9.2, 90, 40, 30]} look={(p.look as number[]) ?? [-0.6, -0.6, 0.2]}>
        <group position={[0, FL + 0.2, 0]} rotation={[-Math.PI / 2, 0, (p.phoneRot as number) ?? 0.22]}>
          <Phone w={6.4} h={3.1} t={0.2} />
        </group>
        <sprite position={[0, FL + 0.5, 0]} scale={[7, 4, 1]}><spriteMaterial map={yellow} toneMapped={false} depthWrite={false} opacity={0.18} /></sprite>
        <group position={[lp[0], lp[1], lp[2]]} rotation={[lr[0], lr[1], lr[2]]}>
          <Loupe R={(p.loupeR as number) ?? 1.15} cells={(p.cells as number) ?? 5} />
        </group>
        <ShadowFloor y={FL} opacity={0.35} />
      </Stage>
    );
  }
  const S = 1.0, nx = 7, ny = 5;
  const halo = (p.halo as number) ?? 0.5;
  return (
    <Stage p={p} orbit={[7.5, 90, 18, 32]} look={(p.look as number[]) ?? [0.2, 0, 0]}>
      <group rotation={[-0.25, -0.55, 0]}>
        <mesh position={[0, 0, -0.03]} receiveShadow>
          <boxGeometry args={[nx * S * 1.05 + 1, ny * S * 1.05 + 1, 0.06]} />
          <meshPhysicalMaterial color={'#07080B'} roughness={0.35} clearcoat={1} />
        </mesh>
        {Array.from({length: nx * ny}, (_, i) => {
          const x = (i % nx) - (nx - 1) / 2, y = Math.floor(i / nx) - (ny - 1) / 2;
          return <Pixel key={i} at={[x * S * 1.05, y * S * 1.05, 0]} s={S} lit={[true, true, false]} />;
        })}
        {Array.from({length: nx * ny}, (_, i) => {
          const x = (i % nx) - (nx - 1) / 2, y = Math.floor(i / nx) - (ny - 1) / 2;
          return <sprite key={'g' + i} position={[x * S * 1.05, y * S * 1.05, 0.25]} scale={[1.6, 1.6, 1]}><spriteMaterial map={yellow} toneMapped={false} depthWrite={false} opacity={halo * 0.35} /></sprite>;
        })}
      </group>
      <ShadowFloor y={-3.2} opacity={0.15} />
    </Stage>
  );
};
export const ThumbScreenYellow = batchable(Thumb);
