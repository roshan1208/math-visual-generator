/** square_drill thumbnail stills (core/thumb3d.py): one static frame per call, studio-lit, no overlays.
 *
 * view "A": low 3/4 hero — the fluted Reuleaux bit lifting out of the square hole it just cut, chips in the air,
 *           the hole floor still warm. Cobalt studio sweep behind the steel.
 * view "B": high top-down-ish view into the square hole, the bit a soft shape near the lens (top-left).
 * view "B_zoom": straight-down macro of one corner, the uncut sliver glowing (the loupe inset for B).
 * theta: the bit's turn (rad); thumb3d.py averages several thetas for real spin blur.
 * pass "depth": view distance as grey (white = far) for the depth-of-field blur done in Python.
 */
import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cam, DEG, Rig, ShotProps, orbitCam, rng} from '../lib';
import {Bit, DEPTH, SWEPT, Workshop, centre, pal, topCam, useMats} from './square_drill_common';

const depthMat = new THREE.ShaderMaterial({
  vertexShader: 'varying float vD; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vD = -mv.z; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform float far; varying float vD; void main(){ float d = clamp(vD / far, 0.0, 1.0); gl_FragColor = vec4(d, d, d, 1.0); }',
  uniforms: {far: {value: 12}},
});

const Studio: React.FC<{env: number; depth: boolean; tint?: string}> = ({env, depth, tint}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const room = new RoomEnvironment();
    if (tint) {   // a big coloured studio panel overhead/behind, so metal picks up the backdrop colour in reflections
      const m = new THREE.Mesh(new THREE.PlaneGeometry(30, 12), new THREE.MeshBasicMaterial({color: new THREE.Color(tint).multiplyScalar(2.2), side: THREE.DoubleSide}));
      m.position.set(0, 9, -8); m.lookAt(0, 0, 0); room.add(m);
    }
    scene.environment = pm.fromScene(room, 0.02).texture;
    scene.environmentIntensity = env;
    scene.fog = null;
    if (depth) { scene.background = new THREE.Color('#FFFFFF'); scene.overrideMaterial = depthMat; return; }
    scene.background = null;   // transparent: the studio backdrop is painted in Python behind the render
    scene.overrideMaterial = null;
  }, [gl, scene, env, depth]);
  return null;
};

/** Static chips: a few resting on the block, a few in the air around the hole (seeded). */
const Chips: React.FC<{n: number; air: number; seed: number}> = ({n, air, seed}) => {
  const mesh = useMemo(() => {
    const r = rng(seed);
    const geo = new THREE.TorusGeometry(0.022, 0.006, 6, 14, 4.2);
    const mat = new THREE.MeshStandardMaterial({metalness: 0.6, roughness: 0.35, emissive: new THREE.Color('#7A4A20'), emissiveIntensity: 0.9});
    const m = new THREE.InstancedMesh(geo, mat, n); m.castShadow = false; m.frustumCulled = false;  // airborne chips' crisp shadows read as scribbles
    const cols = ['#D9A86C', '#C08A55', '#E8C9A0', '#B9B2AA', '#D49A5E'].map((c) => new THREE.Color(c));
    const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const inAir = i < air;
      const a = r() * Math.PI * 2, d = inAir ? 0.55 + r() * 0.7 : 0.62 + Math.pow(r(), 0.7) * 1.0;
      p.set(Math.cos(a) * d, inAir ? 0.08 + r() * 0.55 : 0.006, Math.sin(a) * d);
      if (!inAir && Math.max(Math.abs(p.x), Math.abs(p.z)) < 0.56) p.multiplyScalar(0.6 / Math.max(Math.abs(p.x), Math.abs(p.z)));
      e.set(inAir ? r() * 6 : Math.PI / 2 + (r() - 0.5) * 0.6, r() * 6, inAir ? r() * 6 : 0); q.setFromEuler(e);
      s.setScalar(0.8 + r() * 0.9); M.compose(p, q, s); m.setMatrixAt(i, M); m.setColorAt(i, cols[Math.floor(r() * cols.length)]);
    }
    return m;
  }, [n, air, seed]);
  return <primitive object={mesh} />;
};

/** The exact uncut corner (+x, +y): the swept outline's points near the corner, closed through the corner. */
const Uncut: React.FC<{color: string}> = ({color}) => {
  const g = useMemo(() => {
    const S = SWEPT(); const near = S.map(([x, y]) => x > 0.3 && y > 0.3);
    let i0 = near.findIndex((v, i) => v && !near[(i - 1 + S.length) % S.length]);
    const pts: number[][] = []; for (let k = 0; k < S.length && near[(i0 + k) % S.length]; k++) pts.push(S[(i0 + k) % S.length]);
    const sh = new THREE.Shape(); pts.forEach(([x, y], i) => (i ? sh.lineTo(x, y) : sh.moveTo(x, y))); sh.lineTo(0.5, 0.5); sh.closePath();
    const geo = new THREE.ShapeGeometry(sh); geo.rotateX(-Math.PI / 2); return geo;
  }, []);
  return <mesh geometry={g} position={[0, 0.004, 0]} renderOrder={41}>
    <meshBasicMaterial color={color} transparent opacity={0.92} depthTest={false} side={THREE.DoubleSide} />
  </mesh>;
};

/** Batch mode (core/thumb3d.py Stills.batch): frame i renders with props.jobs[i] merged over the base props. */
export const ThumbSquareDrill: React.FC<ShotProps> = (p) => {
  const f = useCurrentFrame();
  const jobs = p.jobs as Record<string, unknown>[] | undefined;
  return <Thumb {...(jobs ? {...p, ...jobs[Math.min(f, jobs.length - 1)]} as ShotProps : p)} />;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const P = pal(p.palette);
  const M = useMats(P);
  const view = (p.view as string) ?? 'A';
  const theta = (p.theta as number) ?? 0.35;
  const depthPass = p.pass === 'depth';
  const camOv = p.cam as {pos: number[]; look: number[]; fov: number} | undefined;
  const lift = (p.lift as number) ?? 0.42;
  const hot = (p.hot as number) ?? 0;

  const [gx, gy] = centre(theta);
  let cam: Cam;
  let bitPos = new THREE.Vector3(gx, lift, -gy);
  if (view === 'B_zoom') {
    const k = (p.corner as number[]) ?? [0.455, 0.455];
    cam = topCam(k[0], k[1], 0, (p.px as number) ?? 2600, 10, p.height);
  } else if (view === 'B') {
    const c = (p.orbit as number[]) ?? [3.4, -70, 62, 30], lk = (p.look as number[]) ?? [0, -0.1, 0];
    cam = orbitCam(new THREE.Vector3(lk[0], lk[1], lk[2]), c[0], c[1] * DEG, c[2] * DEG, c[3]);
    const bp = (p.bitAt as number[]) ?? [0.25, 2.1, 0.95];
    bitPos = new THREE.Vector3(bp[0], bp[1], bp[2]);
  } else {
    const c = (p.orbit as number[]) ?? [3.6, -60, 36, 30];
    const lk = (p.look as number[]) ?? [0, 0.2, 0];
    cam = orbitCam(new THREE.Vector3(lk[0], lk[1], lk[2]), c[0], c[1] * DEG, c[2] * DEG, c[3]);
  }
  if (camOv) cam = {pos: new THREE.Vector3(...camOv.pos), look: new THREE.Vector3(...camOv.look), fov: camOv.fov};

  for (const m of [M.block, M.floor, M.bit, M.shank]) m.transparent = false;
  M.bench.visible = p.bench !== 'none';
  if (p.bench && p.bench !== 'none') M.bench.color.set(p.bench as string);
  M.bench.roughness = 0.95; M.bench.metalness = 0;
  M.shank.color.set('#D2CCC6'); M.shank.roughness = 0.2;
  M.block.color.set((p.steel as string) ?? '#9A948E'); M.block.roughness = 0.33;
  M.floor.color.set((p.floor as string) ?? '#C2BAB2');

  const key = useMemo(() => {
    const l = new THREE.DirectionalLight('#FFF4E8', 3.2); l.position.set(-2.5, 6.5, 3.0); l.castShadow = true;
    l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0003; l.shadow.normalBias = 0.015;
    const c = l.shadow.camera as THREE.OrthographicCamera; c.left = -3; c.right = 3; c.top = 3; c.bottom = -3; c.near = 0.5; c.far = 20;
    return l;
  }, []);

  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} shadows
                   gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: (p.exposure as number) ?? 0.95}}>
        <Studio env={(p.env as number) ?? 0.55} depth={depthPass} tint={p.tint as string | undefined} />
        <Rig cam={cam} />
        <primitive object={key} />
        <primitive object={key.target} />
        <directionalLight position={[3.5, 1.6, -3.0]} intensity={view === 'A' ? 4.0 : 1.6} color={P.AMBER} />
        <directionalLight position={[4.0, 2.5, 3.5]} intensity={1.2} color={view === 'A' ? '#9CC0FF' : '#FFFFFF'} />
        <hemisphereLight args={[view === 'A' ? '#BFD4FF' : '#FFFFFF', '#3A3530', 0.6]} />
        <Workshop M={M} P={P} depth={DEPTH} hot={hot} plateO={0} />
        {view === 'B_zoom' && !depthPass && <Uncut color={P.AMBER} />}
        {view === 'B_zoom' && !depthPass && [[0, 0.5, 1, 0], [0.5, 0, 0, 1], [0, -0.5, 1, 0], [-0.5, 0, 0, 1]].map(([x, y, sx, sy], i) => (
          // the perfect square the bit is meant to cut: a thin dashed-free guide line on the block top
          <mesh key={i} position={[x, 0.003, -y]} renderOrder={40}>
            <boxGeometry args={[sx ? 1.0 + 0.006 : 0.006, 0.002, sy ? 1.0 + 0.006 : 0.006]} />
            <meshBasicMaterial color={'#FFFFFF'} transparent opacity={0.85} depthTest={false} />
          </mesh>))}
        {view !== 'B_zoom' && <Bit M={M} P={P} pos={bitPos} theta={theta} />}
        {view !== 'B_zoom' && <Chips n={(p.chips as number) ?? (view === 'A' ? 70 : 55)} air={view === 'A' ? 22 : 0} seed={7} />}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
