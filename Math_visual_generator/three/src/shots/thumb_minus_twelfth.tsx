/** minus_twelfth thumbnail stills.
 * view "A": the video's road of numbers, sunlit cream stone tiles 1, 2, 3 … running off to the horizon; a glossy red
 *           tile reading −1/12 stands up beside the road.
 * view "B": the 1913 letter (an illustration, as in the video): aged paper, "1 + 2 + 3 + 4 + ··· =" in black ink and
 *           −1/12 in red, a fountain pen across the corner. */
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {ShotProps} from '../lib';
import {ShadowFloor, Stage, batchable, canvasTex} from './thumb_common';

const FONT = "'Century Gothic', 'Segoe UI', sans-serif";
const INKF = "'Ink Free', 'Segoe Script', cursive";
const rng = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

const numTex: Record<number, THREE.Texture> = {};
const tileTex = (n: number) => numTex[n] ?? (numTex[n] = canvasTex(512, 512, (g) => {
  const r = rng(n * 97 + 5);
  g.fillStyle = '#EFE6D4'; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 260; k++) { g.fillStyle = `rgba(150,120,80,${r() * 0.08})`; g.beginPath(); g.arc(r() * 512, r() * 512, 2 + r() * 26, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(120,96,64,0.35)'; g.lineWidth = 10; g.strokeRect(5, 5, 502, 502);
  // numerals drawn tall: the low camera squashes them, this undoes most of it
  g.save(); g.translate(256, 262); g.scale(1, 1.55);
  g.font = `700 ${n < 10 ? 300 : 230}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#26221C'; g.fillText(String(n), 0, 0); g.restore();
}));

const signTex = () => canvasTex(1024, 512, (g) => {
  g.fillStyle = '#E3231A'; g.fillRect(0, 0, 1024, 512);
  g.font = `700 300px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#FFFFFF';
  g.fillText('\u22121/12', 512, 270);
});

/** Sunlit grass ground that fades out with distance, so the far road melts into the painted sky (horizon haze). */
const groundTex = () => canvasTex(1024, 1024, (g) => {
  const r = rng(7);
  const gr = g.createRadialGradient(512, 512, 0, 512, 512, 512);
  gr.addColorStop(0, 'rgba(92,170,60,1)'); gr.addColorStop(0.4, 'rgba(104,180,70,1)'); gr.addColorStop(0.75, 'rgba(150,200,150,0.6)'); gr.addColorStop(1, 'rgba(190,228,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024);
  for (let k = 0; k < 1500; k++) { g.fillStyle = `rgba(30,70,20,${r() * 0.18})`; g.fillRect(r() * 1024, r() * 1024, 3, 3); }
});

const letterTex = () => canvasTex(1400, 1800, (g) => {
  const r = rng(13);
  const gr = g.createLinearGradient(0, 0, 1400, 1800); gr.addColorStop(0, '#F4ECD8'); gr.addColorStop(1, '#E6D7B8');
  g.fillStyle = gr; g.fillRect(0, 0, 1400, 1800);
  for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(130,100,60,${r() * 0.05})`; g.beginPath(); g.arc(r() * 1400, r() * 1800, 2 + r() * 30, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(120,96,60,0.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 900); g.lineTo(1400, 905); g.stroke();
  const ink = (txt: string, x: number, y: number, size: number, col = '#101018', w = 6) => {
    g.font = `${size}px ${INKF}`; g.fillStyle = col; g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round';
    g.strokeText(txt, x, y); g.fillText(txt, x, y);
  };
  ['Madras, 1913', '', 'Dear Sir,', 'I have found results on', 'series that diverge...'].forEach((s, i) => ink(s, 120, 180 + i * 105, 72));
  ink('1 + 2 + 3 + 4 + \u00B7\u00B7\u00B7 =', 80, 900, 132, '#101018', 9);
  ink('\u22121/12', 560, 1150, 260, '#B80E08', 14);
  ['under my theory.', '', 'Yours truly,'].forEach((s, i) => ink(s, 120, 1400 + i * 105, 72));
});

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const M = useMemo(() => ({
    side: new THREE.MeshStandardMaterial({color: '#D9CDB4', roughness: 0.8}),
    red: new THREE.MeshPhysicalMaterial({color: '#E3231A', roughness: 0.28, clearcoat: 1}),
    black: new THREE.MeshPhysicalMaterial({color: '#111114', roughness: 0.18, clearcoat: 1}),
    gold: new THREE.MeshPhysicalMaterial({color: '#E8B64A', metalness: 1, roughness: 0.22}),
  }), []);
  // every hook above the view switch: one batch can render A and B frames
  const curl = useMemo(() => {
    const g = new THREE.PlaneGeometry(2.1, 2.7, 40, 50), pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = pos.getY(i); pos.setZ(i, 0.06 * Math.pow((x + 1.05) / 2.1, 3) + 0.04 * Math.pow((y + 1.35) / 2.7, 4)); }
    g.computeVertexNormals(); return g;
  }, []);
  const ltx = useMemo(letterTex, []);
  const sign = useMemo(signTex, []);
  const ground = useMemo(groundTex, []);
  if (view === 'A') {
    const N = (p.tiles as number) ?? 70, gap = 1.12, fade = (p.fade as number) ?? 38;
    return (
      <Stage p={p} orbit={[11, 62, 14, 34]} look={[0, 0.3, -6]} far={80}>
        <mesh rotation-x={-Math.PI / 2} position={[0, -0.181, (p.groundZ as number) ?? -14]} receiveShadow>
          <planeGeometry args={[110, 110]} /><meshStandardMaterial map={ground} transparent roughness={0.95} depthWrite={false} />
        </mesh>
        {Array.from({length: N}, (_, i) => {
          const z = -i * gap, o = Math.exp(-(i * gap) / fade);
          return (
            <mesh key={i} position={[0, -0.09, z]} castShadow receiveShadow
                  material={[M.side, M.side, new THREE.MeshStandardMaterial({map: tileTex(i + 1), roughness: 0.75, transparent: o < 0.98, opacity: o}), M.side, M.side, M.side]}>
              <boxGeometry args={[1.0, 0.18, 1.0]} />
            </mesh>
          );
        })}
        <group position={(p.signAt as [number, number, number]) ?? [2.3, 0.4, -2.8]} rotation={[0, (p.signRot as number) ?? 0.51, 0.03]}>
          <mesh castShadow material={[M.red, M.red, M.red, M.red, new THREE.MeshPhysicalMaterial({map: sign, roughness: 0.28, clearcoat: 1}), M.red]}>
            <boxGeometry args={[2.3, 1.15, 0.22]} />
          </mesh>
        </group>
        </Stage>
    );
  }
  return (
    <Stage p={p} orbit={[5.2, 90, 58, 30]} look={[0.1, 0, 0.1]}>
      <mesh geometry={curl} rotation={[-Math.PI / 2, 0, (p.tilt as number) ?? 0.08]} position={[0, 0.01, 0]} castShadow receiveShadow>
        <meshStandardMaterial map={ltx} roughness={0.85} side={THREE.DoubleSide} />
      </mesh>
      {/* fountain pen across the lower right corner */}
      <group position={[1.15, 0.09, 0.95]} rotation={[0, (p.penRot as number) ?? 0.75, Math.PI / 2]}>
        <mesh material={M.black} castShadow><cylinderGeometry args={[0.075, 0.07, 1.5, 40]} /></mesh>
        <mesh material={M.gold} position={[0, 0.3, 0]}><cylinderGeometry args={[0.079, 0.079, 0.06, 40]} /></mesh>
        <mesh material={M.black} position={[0, -0.82, 0]} castShadow><cylinderGeometry args={[0.07, 0.05, 0.16, 40]} /></mesh>
        <mesh material={M.gold} position={[0, -1.0, 0]} castShadow><coneGeometry args={[0.05, 0.22, 40]} /></mesh>
      </group>
      <ShadowFloor y={0} opacity={0.32} />
    </Stage>
  );
};
export const ThumbMinusTwelfth = batchable(Thumb);
