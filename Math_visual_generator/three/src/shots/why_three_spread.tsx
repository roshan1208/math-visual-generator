/** why_three "spread": why the pull weakens with distance, and why a 4th direction makes it worse.
 * A lamp lights a wall up close: one small bright patch. The wall moves twice as far: the same light (the same 16 rays)
 * now covers a 2×2 patch, each square a quarter as bright (per-area brightness falls as (d1/d)², exactly).
 * On "Gravity" the lamp becomes the Sun and the rays become lines of pull (arrows point back at the Sun).
 * On "fourth direction" the room to spread into gains a direction: one cube up close, a 2×2×2 block of 8 at twice the
 * distance, each an eighth as strong. The 4th direction can't be drawn; it is pictured as depth (honest note). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {DEG, Glow, Rig, ShotProps, Tags, orbitCam, ramp, useT, win} from '../lib';
import {DeepStars, Dial, MONOF, Note, SceneBg, Sun, pal, smooth, useBg, useDeepStars} from './why_three_common';

const D1 = 2.0, D2 = 4.0, H1 = 0.55;          // wall distances; half-side of the near patch
const C = 2 * H1;                              // one patch / cube side
const WALL = 1.5;                             // half-size of the wall panel

/** Soft additive light pyramid (apex at the lamp, base = the lit patch), brighter toward the lamp. */
const usePyramid = (color: string) => React.useMemo(() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(4 * 3 * 3), 3));
  const k = new Float32Array(4 * 3);
  for (let f = 0; f < 4; f++) k.set([0, 1, 1], f * 3);
  g.setAttribute('k', new THREE.BufferAttribute(k, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: {uC: {value: new THREE.Color(color)}, uO: {value: 1}},
    vertexShader: `attribute float k; varying float vK; void main(){ vK = k; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 uC; uniform float uO; varying float vK;
      void main(){ float a = 0.20 * pow(1.0 - vK, 1.6) + 0.045; gl_FragColor = vec4(uC * a * uO, 1.0); }`,
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending,
    blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false;
  return mesh;
}, [color]);

const setPyramid = (mesh: THREE.Mesh, apex: THREE.Vector3, d: number, h: number, o: number) => {
  const P = mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
  const cs = [[h, h], [h, -h], [-h, -h], [-h, h]];
  for (let f = 0; f < 4; f++) {
    const a = cs[f], b = cs[(f + 1) % 4];
    P.setXYZ(f * 3, apex.x, apex.y, apex.z);
    P.setXYZ(f * 3 + 1, d, a[0], a[1]);
    P.setXYZ(f * 3 + 2, d, b[0], b[1]);
  }
  P.needsUpdate = true;
  (mesh.material as THREE.ShaderMaterial).uniforms.uO.value = o;
};

/** Many line segments rewritten each frame (rays, pyramid edges, outlines). */
const useSegs = (color: string, n: number, opacity = 1) => React.useMemo(() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 2 * 3), 3));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 2 * 3), 3));
  const m = new THREE.LineBasicMaterial({vertexColors: true, transparent: true, opacity, depthWrite: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor});
  const l = new THREE.LineSegments(g, m); l.frustumCulled = false;
  return {l, base: new THREE.Color(color), n};
}, [color, n, opacity]);

type Seg = [THREE.Vector3, THREE.Vector3, number, number];   // from, to, brightness at from, at to
const setSegs = (s: {l: THREE.LineSegments; base: THREE.Color; n: number}, segs: Seg[], col?: THREE.Color) => {
  const g = s.l.geometry, P = g.getAttribute('position') as THREE.BufferAttribute, Cc = g.getAttribute('color') as THREE.BufferAttribute;
  const c = col ?? s.base, m = Math.min(segs.length, s.n);
  for (let i = 0; i < m; i++) {
    const [a, b, ba, bb] = segs[i];
    P.setXYZ(2 * i, a.x, a.y, a.z); P.setXYZ(2 * i + 1, b.x, b.y, b.z);
    Cc.setXYZ(2 * i, c.r * ba, c.g * ba, c.b * ba); Cc.setXYZ(2 * i + 1, c.r * bb, c.g * bb, c.b * bb);
  }
  P.needsUpdate = true; Cc.needsUpdate = true; g.setDrawRange(0, 2 * m);
};

const squareSegs = (x: number, cy: number, cz: number, h: number, b: number): Seg[] => {
  const p = [[h, h], [h, -h], [-h, -h], [-h, h]].map(([y, z]) => new THREE.Vector3(x, cy + y, cz + z));
  return p.map((a, i) => [a, p[(i + 1) % 4], b, b] as Seg);
};
const cubeSegs = (x0: number, cy: number, cz: number, s: number, depth: number, b: number): Seg[] => {
  const h = s / 2, out: Seg[] = [];
  const f = (x: number) => [[h, h], [h, -h], [-h, -h], [-h, h]].map(([y, z]) => new THREE.Vector3(x, cy + y, cz + z));
  const A = f(x0), B = f(x0 + depth);
  for (let i = 0; i < 4; i++) { out.push([A[i], A[(i + 1) % 4], b, b], [B[i], B[(i + 1) % 4], b, b], [A[i], B[i], b, b]); }
  return out;
};

export const WhyThreeSpread: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const u = p.width / 1920;
  const bg = useBg();
  const stars = useDeepStars(2600, 30, 160, 11);
  // the k-th time `word` is spoken in this shot at or after time `from` (robust to repeated words)
  const at = (word: string, from = -1e9, k = 1) => {
    const n = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
    const hits = p.words.filter((w) => n(w.w) === n(word) && w.t >= from - 1e-6);
    if (!hits[k - 1]) throw new Error(`spread: "${word}" #${k} after ${from.toFixed(2)} not spoken`);
    return hits[k - 1].t;
  };

  // ---- timing ----
  const tLamp = at('lamp'), tWall = at('wall'), tClose = at('close'), tBright = at('bright', tClose);
  const tMove = at('Move'), tFar = at('far', tMove), tFour = at('four', tMove), tQ1 = at('quarter', tFour);
  const tGrav = at('Gravity'), tQ2 = at('quarter', tGrav), tFourth = at('fourth', tGrav), tEight = at('eight', tFourth);
  const tEighth = at('eighth', tEight);

  // ---- state ----
  const lampOn = smooth((t - tLamp + 0.15) / 0.5);
  const wallIn = smooth((t - tWall + 0.2) / 0.6);
  const beam = smooth((t - tClose + 0.1) / 0.6) * lampOn;
  const mv = smooth((t - tMove + 0.1) / Math.max(1.2, tFar - tMove + 0.9));
  const d = D1 + (D2 - D1) * mv;
  const h = H1 * d / D1;                                      // the same pyramid, cut further out
  const bPatch = (D1 / d) ** 2;                               // per-area brightness, exact
  const split = smooth((t - tFour + 0.15) / 0.5);              // the far patch shows its four squares
  const sun = smooth((t - tGrav + 0.1) / 0.8);
  const dim4 = smooth((t - tFourth + 0.1) / 0.9);              // the 4th direction pictured as depth
  const ext = smooth((t - tFourth - 0.4) / 1.6);               // the second layer of cubes grows out
  const wallO = wallIn * (1 - dim4);
  const ghost = smooth((t - tMove - 0.2) / 0.6);               // the up-close patch stays as an outline

  // ---- camera: 3/4 view from the lamp's side of the wall, slowly orbiting, widening as the scene grows ----
  const wide = smooth((t - tMove + 0.3) / 2.2), wider = smooth((t - tFourth) / 2.5);
  const look = new THREE.Vector3(1.3 + 1.2 * wide + 0.9 * wider, -0.05 + 0.15 * wider, 0.1);
  const dist = 6.6 + 3.0 * wide + 1.6 * wider - 0.25 * ramp(t, 0, p.dur);
  const az = (118 + 16 * ramp(t, 0, p.dur) + 6 * wider) * DEG;
  const el = (20 + 6 * wide + 3 * wider) * DEG;
  const cam = orbitCam(look, dist, az, el, 38);

  // ---- light pyramid, edges, rays ----
  const apex = new THREE.Vector3(0, 0, 0);
  const pyr = usePyramid('#FFC266');
  setPyramid(pyr, apex, d, h, beam * (1 - 0.35 * dim4));
  const edges = useSegs('#FFD08A', 4, 1);
  setSegs(edges, [[h, h], [h, -h], [-h, -h], [-h, h]].map(([y, z]) => [apex, new THREE.Vector3(d, y, z), 0.9 * beam, 0.25 * beam] as Seg));
  // 16 rays: the same light, spread over the bigger patch; after "Gravity" they become lines of pull
  const rays = useSegs('#FFE3B0', 16 + 16 * 2, 1);
  const rSeg: Seg[] = [], heads: THREE.Vector3[] = [];
  const g4 = [-0.75, -0.25, 0.25, 0.75];
  const grow = smooth((t - tClose) / 0.9);
  for (const a of g4) for (const b of g4) {
    const end = new THREE.Vector3(d, a * h, b * h);
    const tip = apex.clone().lerp(end, grow);
    rSeg.push([apex, tip, 0.05 * beam, (0.55 + 0.25 * sun) * beam]);
    heads.push(end);
  }
  // arrowheads (after "Gravity"): pull points back at the Sun
  const arrowO = sun * beam;
  for (const e of heads) {
    const dir = e.clone().normalize().multiplyScalar(-0.22), side = new THREE.Vector3(0, 0.08, 0), side2 = new THREE.Vector3(0, 0, 0.08);
    const tip = e.clone().add(dir.clone().multiplyScalar(0.15)), back = e.clone().add(dir);
    rSeg.push([tip, back.clone().add(side), arrowO, arrowO * 0.6], [tip, back.clone().sub(side2), arrowO, arrowO * 0.6]);
  }
  setSegs(rays, rSeg, new THREE.Color(sun > 0.5 ? '#FFD08A' : '#FFE3B0'));

  // ---- patches (on the wall) and outlines ----
  const amber = new THREE.Color(P.AMBER), rose = new THREE.Color(P.ROSE);
  const lines = useSegs(P.INK, 64, 1);
  const lSeg: Seg[] = [];
  const ghostO = ghost * (1 - 0.3 * dim4);
  lSeg.push(...squareSegs(D1, 0, 0, H1, 0.45 * ghostO));
  if (split > 0.01 && dim4 < 0.99) for (const cy of [-H1, H1]) for (const cz of [-H1, H1]) lSeg.push(...squareSegs(d - 0.012, cy, cz, H1 * 0.985, 0.55 * split * (1 - dim4)));
  setSegs(lines, lSeg);

  // ---- cubes (the 4th direction pictured as depth) ----
  const cubes = useSegs(P.ROSE, 12 * 9, 1);
  const cSeg: Seg[] = [];
  if (dim4 > 0.01) {
    cSeg.push(...cubeSegs(D1, 0, 0, C, C * smooth((t - tFourth + 0.1) / 1.0), 0.9 * dim4));
    for (const cy of [-H1, H1]) for (const cz of [-H1, H1]) {
      cSeg.push(...cubeSegs(D2, cy, cz, C * 0.97, C * 0.97 * smooth((t - tFourth) / 1.0), 0.75 * dim4));
      if (ext > 0.01) cSeg.push(...cubeSegs(D2 + C, cy, cz, C * 0.97, C * 0.97 * ext, 0.75 * dim4 * Math.min(1, ext * 3)));
    }
  }
  setSegs(cubes, cSeg);

  // ---- labels ----
  const P_far = new THREE.Vector3(d, h + 0.15, -h);
  const tagsOn = (a: number, b: number) => win(t, a, b, 0.4);
  const tags = [
    {at: new THREE.Vector3(0, -0.5, 0), text: sun > 0.5 ? 'SUN' : 'LAMP', o: lampOn * (sun > 0.5 ? smooth((t - tGrav - 0.3) / 0.5) : 1 - smooth((t - tGrav + 0.4) / 0.4)) * win(t, tLamp, tFourth + 2.0, 0.4), color: P.AMBER},
    {at: new THREE.Vector3(D1, -H1 - 0.3, H1), text: 'SMALL, BRIGHT', o: tagsOn(tBright - 0.1, tMove + 0.2), color: P.AMBER},
    {at: new THREE.Vector3(D1, H1 + 0.3, -H1), text: 'UP CLOSE', o: ghost * win(t, tMove, p.dur + 5, 0.4) * (1 - smooth((t - tFourth) / 0.6)), color: P.INK},
    {at: new THREE.Vector3(D1, -H1 - 0.3, H1), text: '1 CUBE UP CLOSE', o: smooth((t - tFourth - 0.3) / 0.5), color: P.ROSE},
    {at: P_far, text: '×4 AREA', o: tagsOn(tFour, tFourth - 0.2), color: P.INK},
    {at: new THREE.Vector3(D2 + 0.3, -1.95, 0.7), text: '¼ AS BRIGHT', o: tagsOn(tQ1, tGrav + 0.6), color: P.AMBER},
    {at: new THREE.Vector3(D2 + 0.3, -1.95, 0.7), text: 'PULL ¼', o: tagsOn(tQ2 - 0.1, tFourth - 0.2), color: P.AMBER},
    {at: new THREE.Vector3(D2 + C, H1 * 2 + 0.6, -H1 * 2), text: '×8 ROOM', o: tagsOn(tEight - 0.1, p.dur + 5), color: P.ROSE},
    {at: new THREE.Vector3(D2 + C, H1 * 2 + 1.15, -H1 * 2), text: 'PULL ⅛', o: tagsOn(tEighth - 0.1, p.dur + 5), color: P.ROSE},
  ];

  const wallX = d + 0.02;
  return (
    <AbsoluteFill>
      {bg && <ThreeCanvas width={p.width} height={p.height} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <SceneBg tex={bg} />
        <Rig cam={cam} />
        <DeepStars pts={stars} u={u * 1.3} />
        <ambientLight intensity={0.25} />
        <directionalLight position={[-4, 3, 3]} intensity={0.9} color={'#9FB7FF'} />
        {/* lamp -> Sun */}
        {lampOn > 0.01 && sun < 0.99 && (
          <group>
            <mesh><sphereGeometry args={[0.1, 32, 24]} /><meshBasicMaterial color={'#FFF1D6'} transparent opacity={lampOn * (1 - sun)} toneMapped={false} /></mesh>
            <Glow pos={apex} scale={0.9} color={P.AMBER} opacity={0.8 * lampOn * (1 - sun)} />
            <Glow pos={apex} scale={2.6} color={P.AMBER} opacity={0.25 * lampOn * (1 - sun)} />
          </group>
        )}
        {sun > 0.01 && <Sun amber={P.AMBER} r={0.26 * (0.4 + 0.6 * sun)} o={sun} t={t} light={0} />}
        <primitive object={pyr} />
        <primitive object={edges.l} />
        <primitive object={rays.l} />
        {/* the wall: a dark matte panel, its lit patch exactly as bright per area as (d1/d)² */}
        {wallO > 0.01 && (
          <group position={[wallX, 0, 0]}>
            <mesh rotation={[0, -Math.PI / 2, 0]} position={[0.03, 0, 0]}>
              <planeGeometry args={[WALL * 2, WALL * 2]} />
              <meshStandardMaterial color={'#33405E'} emissive={'#121A2C'} roughness={0.9} metalness={0} transparent opacity={0.85 * wallO} side={THREE.DoubleSide} />
            </mesh>
            <mesh rotation={[0, -Math.PI / 2, 0]} position={[-0.005, 0, 0]}>
              <planeGeometry args={[2 * h, 2 * h]} />
              <meshBasicMaterial color={amber.clone().multiplyScalar(1.15 * bPatch * beam)} transparent opacity={wallO} toneMapped={false} />
            </mesh>
            <Glow pos={new THREE.Vector3(-0.05, 0, 0)} scale={2 * h * 2.2} color={P.AMBER} opacity={0.32 * bPatch * beam * wallO} />
          </group>
        )}
        {/* the 4D picture: rose glass cubes, brightness per cube 1 (near) vs ⅛ (far) */}
        {dim4 > 0.01 && (
          <group>
            <mesh position={[D1 + C * smooth((t - tFourth + 0.1) / 1.0) / 2, 0, 0]} scale={[Math.max(0.001, smooth((t - tFourth + 0.1) / 1.0)), 1, 1]}>
              <boxGeometry args={[C, C, C]} />
              <meshBasicMaterial color={rose} transparent opacity={0.5 * dim4} depthWrite={false} toneMapped={false} />
            </mesh>
            {[-H1, H1].map((cy) => [-H1, H1].map((cz) => [0, 1].map((layer) => {
              const gr = layer === 0 ? smooth((t - tFourth) / 1.0) : ext;
              if (gr < 0.01) return null;
              return (
                <mesh key={`${cy}${cz}${layer}`} position={[D2 + layer * C + (C * 0.97 * gr) / 2, cy, cz]} scale={[gr, 1, 1]}>
                  <boxGeometry args={[C * 0.97, C * 0.97, C * 0.97]} />
                  <meshBasicMaterial color={rose} transparent opacity={0.5 / 8 * dim4} depthWrite={false} toneMapped={false} />
                </mesh>
              );
            })))}
          </group>
        )}
        <primitive object={lines.l} />
        <primitive object={cubes.l} />
      </ThreeCanvas>}
      <Dial x={170 * u} y={175 * u} size={250 * u} value={3} P={P} lit={0.9} />
      <Tags cam={cam} width={p.width} height={p.height} ink={P.INK} size={26 * u} tags={tags} />
      <Note P={P} u={u} o={win(t, tFourth + 0.4, p.dur + 5, 0.5)} lines={['4TH DIRECTION PICTURED AS DEPTH:', 'A PICTURE, NOT A PROJECTION']} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 40 * u, textAlign: 'center', fontFamily: MONOF, fontSize: 22 * u, letterSpacing: 4 * u,
                   color: P.DIM, opacity: win(t, tMove + 0.2, tFourth - 0.3, 0.5)}}>
        SAME LIGHT · TWICE AS FAR
      </div>
    </AbsoluteFill>
  );
};
