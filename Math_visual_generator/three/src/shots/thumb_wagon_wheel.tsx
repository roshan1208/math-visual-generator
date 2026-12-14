/** wagon_wheel thumbnail stills (core/thumb3d.py), studio-built, no overlays (arrows/text are added in Python).
 *
 * view "A": low side close-up of a five-spoke alloy wheel in the arch of a glossy red car (generic body, no badge),
 *           on a streaked road: the car is moving, the spokes are pin-sharp (what the camera shows).
 * view "B": a generic five-blade helicopter seen from below/side against the sky, blades sharp and still.
 * The sky/backdrop is painted in Python behind the transparent render. pass "depth" as in thumb_square_drill.
 */
import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {DEG, Rig, ShotProps, orbitCam, rng} from '../lib';

const depthMat = new THREE.ShaderMaterial({
  vertexShader: 'varying float vD; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vD = -mv.z; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform float far; varying float vD; void main(){ float d = clamp(vD / far, 0.0, 1.0); gl_FragColor = vec4(d, d, d, 1.0); }',
  uniforms: {far: {value: 30}},
});

const Studio: React.FC<{env: number; depth: boolean; panels: [string, number[]][]}> = ({env, depth, panels}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const room = new RoomEnvironment();
    for (const [col, pos] of panels) {   // coloured sky/studio panels: what glossy paint and chrome reflect
      const m = new THREE.Mesh(new THREE.PlaneGeometry(40, 14), new THREE.MeshBasicMaterial({color: new THREE.Color(col).multiplyScalar(2.0), side: THREE.DoubleSide}));
      m.position.set(pos[0], pos[1], pos[2]); m.lookAt(0, 0, 0); room.add(m);
    }
    scene.environment = pm.fromScene(room, 0.02).texture;
    scene.environmentIntensity = env;
    scene.fog = null;
    scene.background = depth ? new THREE.Color('#FFFFFF') : null;
    scene.overrideMaterial = depth ? depthMat : null;
  }, [gl, scene, env, depth]);
  return null;
};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; return t;
};

// ---------------- the wheel ----------------
const R_TYRE = 0.335, R_RIM = 0.245, TW = 0.235;
const lathe = (pts: number[][], seg = 128) => {
  const g = new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg); g.rotateX(Math.PI / 2); return g;   // axis -> z
};

const Wheel: React.FC<{spin: number}> = ({spin}) => {
  const G = useMemo(() => {
    const h = TW / 2;
    // tyre: sidewall bulge + tread, profile (radius, z)
    const tyre = lathe([[R_RIM - 0.004, h * 0.92], [R_RIM + 0.02, h * 0.98], [R_TYRE - 0.03, h * 1.02], [R_TYRE - 0.008, h * 0.9], [R_TYRE, h * 0.6],
                        [R_TYRE, -h * 0.6], [R_TYRE - 0.008, -h * 0.9], [R_TYRE - 0.03, -h * 1.02], [R_RIM + 0.02, -h * 0.98], [R_RIM - 0.004, -h * 0.92]]);
    // rim barrel + lip
    const barrel = lathe([[R_RIM + 0.012, h * 0.95], [R_RIM, h * 0.9], [R_RIM - 0.01, h * 0.75], [R_RIM - 0.012, -h * 0.9]]);
    // a spoke: tapered, slightly dished (outer end further out than the hub)
    const spokeShape = new THREE.Shape();
    const r0 = 0.062, r1 = R_RIM - 0.006;
    // one arm of a twin spoke: thin, splaying out toward the rim
    spokeShape.moveTo(-0.004, r0); spokeShape.lineTo(0.016, r0); spokeShape.quadraticCurveTo(0.03, (r0 + r1) / 2, 0.062, r1);
    spokeShape.lineTo(0.03, r1); spokeShape.quadraticCurveTo(0.006, (r0 + r1) / 2, -0.004, r0); spokeShape.closePath();
    const spoke = new THREE.ExtrudeGeometry(spokeShape, {depth: 0.035, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 4, curveSegments: 16});
    spoke.translate(0, 0, 0.055);
    const hub = lathe([[0, 0.105], [0.045, 0.102], [0.068, 0.09], [0.07, 0.05]], 64);
    const disc = new THREE.RingGeometry(0.07, 0.2, 96);
    return {tyre, barrel, spoke, hub, disc};
  }, []);
  const M = useMemo(() => {
    const rub = canvasTex(1024, 64, (g) => {   // rubber: dark with faint radial texture
      g.fillStyle = '#1b1b1d'; g.fillRect(0, 0, 1024, 64); const r = rng(3);
      for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${0.015 + r() * 0.03})`; g.fillRect(r() * 1024, r() * 64, 1 + r() * 3, 1); }
    });
    return {
      rubber: new THREE.MeshPhysicalMaterial({map: rub, color: '#2a2a2d', roughness: 0.82, metalness: 0, clearcoat: 0.1, clearcoatRoughness: 0.6}),
      alloy: new THREE.MeshPhysicalMaterial({color: '#D8DCE2', metalness: 1, roughness: 0.16, clearcoat: 0.6, clearcoatRoughness: 0.08}),
      alloyDark: new THREE.MeshPhysicalMaterial({color: '#6C7178', metalness: 1, roughness: 0.3}),
      hub: new THREE.MeshPhysicalMaterial({color: '#1E1F22', metalness: 0.6, roughness: 0.25, clearcoat: 1}),
      disc: new THREE.MeshStandardMaterial({color: '#5C5D60', metalness: 0.9, roughness: 0.45, side: THREE.DoubleSide}),
      caliper: new THREE.MeshPhysicalMaterial({color: '#2A2C30', metalness: 0.4, roughness: 0.35, clearcoat: 0.8}),
      nut: new THREE.MeshStandardMaterial({color: '#B9BEC6', metalness: 1, roughness: 0.2}),
    };
  }, []);
  return (
    <group>
      {/* brake disc + caliper sit still; everything else turns */}
      <mesh geometry={G.disc} material={M.disc} position={[0, 0, -0.03]} />
      <mesh material={M.caliper} position={[-0.13, 0.11, 0.0]} rotation={[0, 0, 0.7]}><boxGeometry args={[0.07, 0.16, 0.07]} /></mesh>
      <group rotation={[0, 0, spin]}>
        <mesh geometry={G.tyre} material={M.rubber} castShadow />
        <mesh geometry={G.barrel} material={M.alloyDark} />
        {[0, 1, 2, 3, 4].map((k) => <group key={k} rotation={[0, 0, (k * 2 * Math.PI) / 5]}>
          <mesh geometry={G.spoke} material={M.alloy} castShadow />
          <mesh geometry={G.spoke} material={M.alloy} scale={[-1, 1, 1]} castShadow />
        </group>)}
        <mesh material={M.alloy} position={[0, 0, TW / 2 * 0.95]}><torusGeometry args={[R_RIM + 0.004, 0.009, 12, 128]} /></mesh>
        <mesh geometry={G.hub} material={M.alloy} />
        <mesh material={M.hub} position={[0, 0, 0.107]}><cylinderGeometry args={[0.03, 0.03, 0.006, 48]} /></mesh>
        {[0, 1, 2, 3, 4].map((k) => { const a = ((k + 0.5) * 2 * Math.PI) / 5;
          return <mesh key={k} material={M.nut} position={[Math.cos(a) * 0.05, Math.sin(a) * 0.05, 0.1]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.009, 0.009, 0.02, 6]} /></mesh>; })}
      </group>
    </group>
  );
};

// ---------------- the car side around the wheel ----------------
const CarSide: React.FC<{paint: string}> = ({paint}) => {
  const G = useMemo(() => {
    // body side with the wheel-arch notch cut into its lower edge (y = 0.16)
    const R = 0.405, cy = 0.335, a0 = Math.asin((0.16 - cy) / R);          // a0 < 0: where the arch meets the sill
    const s = new THREE.Shape();
    s.moveTo(-2.4, 0.16); s.lineTo(-R * Math.cos(a0), 0.16);
    s.absarc(0, cy, R, Math.PI - a0, a0, true);                             // over the top of the wheel
    s.lineTo(2.4, 0.16); s.lineTo(2.4, 1.05); s.lineTo(-2.4, 1.05); s.closePath();
    const panel = new THREE.ExtrudeGeometry(s, {depth: 0.08, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 6, curveSegments: 96});
    panel.translate(0, 0, -0.08);
    const lip = new THREE.TorusGeometry(0.405, 0.022, 16, 128, Math.PI * 1.05); lip.rotateZ(-0.025 * Math.PI);
    return {panel, lip};
  }, []);
  const M = useMemo(() => ({
    paint: new THREE.MeshPhysicalMaterial({color: paint, metalness: 0.5, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.02}),
    trim: new THREE.MeshPhysicalMaterial({color: '#101114', metalness: 0.2, roughness: 0.5, clearcoat: 0.6}),
    well: new THREE.MeshStandardMaterial({color: '#070708', roughness: 1}),
  }), [paint]);
  return (
    <group>
      <mesh geometry={G.panel} material={M.paint} position={[0, 0, -0.01]} castShadow receiveShadow />
      <mesh geometry={G.lip} material={M.paint} position={[0, 0.335, 0.02]} />
      {/* side skirt and the dark wheel well behind the wheel */}
      <mesh material={M.trim} position={[-1.6, 0.19, 0.02]}><boxGeometry args={[1.6, 0.06, 0.06]} /></mesh>
      <mesh material={M.trim} position={[1.6, 0.19, 0.02]}><boxGeometry args={[1.6, 0.06, 0.06]} /></mesh>
      <mesh material={M.well} position={[0, 0.36, -0.2]}><circleGeometry args={[0.42, 64]} /></mesh>
      {/* underbody (the dark gap above the road), a shoulder crease that catches the light, a door shut line */}
      <mesh material={M.well} position={[0, 0.08, -0.6]}><boxGeometry args={[4.8, 0.16, 1.1]} /></mesh>
      <mesh material={M.paint} position={[0, 0.86, 0.035]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.018, 0.018, 4.8, 24]} /></mesh>
      <mesh material={M.trim} position={[-0.98, 0.6, 0.026]}><boxGeometry args={[0.006, 0.88, 0.01]} /></mesh>
    </group>
  );
};

const Road: React.FC = () => {
  const tex = useMemo(() => {
    // asphalt already smeared sideways: the car is moving (a single photo's motion blur)
    const t = canvasTex(2048, 512, (g) => {
      g.fillStyle = '#3A3B3E'; g.fillRect(0, 0, 2048, 512); const r = rng(8);
      for (let i = 0; i < 2600; i++) { const v = 40 + r() * 70; g.fillStyle = `rgba(${v},${v},${v + 4},${0.25 + r() * 0.4})`; g.fillRect(r() * 2048, r() * 512, 60 + r() * 260, 1 + r() * 2.5); }
      g.fillStyle = 'rgba(235,235,225,0.85)'; g.fillRect(0, 380, 2048, 14);   // a lane line, also smeared
    });
    t.repeat.set(3, 3); return t;
  }, []);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
    <planeGeometry args={[40, 12]} />
    <meshStandardMaterial map={tex} roughness={0.9} metalness={0} />
  </mesh>;
};

// ---------------- the helicopter (generic, no markings) ----------------
const Heli: React.FC<{rotor: number; body: string}> = ({rotor, body}) => {
  const M = useMemo(() => ({
    body: new THREE.MeshPhysicalMaterial({color: body, metalness: 0.35, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05}),
    glass: new THREE.MeshPhysicalMaterial({color: '#20303C', metalness: 0.2, roughness: 0.05, clearcoat: 1, transmission: 0, opacity: 1}),
    dark: new THREE.MeshStandardMaterial({color: '#1A1B1E', metalness: 0.6, roughness: 0.4}),
    blade: new THREE.MeshStandardMaterial({color: '#202226', metalness: 0.3, roughness: 0.45}),
  }), [body]);
  const blade = useMemo(() => { const g = new THREE.BoxGeometry(4.6, 0.025, 0.28); g.translate(2.35, 0, 0); return g; }, []);
  return (
    <group>
      <mesh material={M.body} scale={[1.9, 0.95, 0.9]} castShadow><sphereGeometry args={[1, 64, 48]} /></mesh>
      <mesh material={M.glass} position={[1.05, 0.12, 0]} scale={[0.95, 0.7, 0.78]}><sphereGeometry args={[1, 64, 48, 0, Math.PI * 2, 0, Math.PI * 0.62]} /></mesh>
      <mesh material={M.body} position={[-2.9, 0.3, 0]} rotation={[0, 0, Math.PI / 2 + 0.08]}><cylinderGeometry args={[0.14, 0.45, 3.2, 32]} /></mesh>
      <mesh material={M.body} position={[-4.45, 0.95, 0]} rotation={[0, 0, -0.35]}><boxGeometry args={[0.55, 1.05, 0.08]} /></mesh>
      <mesh material={M.body} position={[-4.2, 0.45, 0]}><boxGeometry args={[0.6, 0.06, 1.1]} /></mesh>
      {/* tail rotor: 2 blades, also still */}
      <group position={[-4.55, 1.05, 0.12]} rotation={[0, 0, rotor * 1.7]}>
        <mesh material={M.blade}><boxGeometry args={[1.2, 0.1, 0.03]} /></mesh>
        <mesh material={M.dark}><cylinderGeometry args={[0.06, 0.06, 0.12, 16]} /></mesh>
      </group>
      {/* skids */}
      {[-0.62, 0.62].map((z) => <group key={z}>
        <mesh material={M.dark} position={[0.1, -1.25, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.05, 0.05, 3.2, 16]} /></mesh>
        {[-0.7, 0.8].map((x) => <mesh key={x} material={M.dark} position={[x, -1.0, z * 0.85]} rotation={[z > 0 ? -0.25 : 0.25, 0, 0]}><cylinderGeometry args={[0.035, 0.035, 0.6, 12]} /></mesh>)}
      </group>)}
      {/* mast, head and five main blades */}
      <mesh material={M.dark} position={[0, 1.05, 0]}><cylinderGeometry args={[0.1, 0.14, 0.45, 24]} /></mesh>
      <group position={[0, 1.3, 0]} rotation={[0, rotor, 0]}>
        <mesh material={M.dark}><cylinderGeometry args={[0.24, 0.24, 0.12, 32]} /></mesh>
        {[0, 1, 2, 3, 4].map((k) => <mesh key={k} geometry={blade} material={M.blade} rotation={[0, (k * 2 * Math.PI) / 5, -0.025]} castShadow />)}
      </group>
    </group>
  );
};

export const ThumbWagonWheel: React.FC<ShotProps> = (p) => {
  const f = useCurrentFrame();
  const jobs = p.jobs as Record<string, unknown>[] | undefined;
  return <Thumb {...(jobs ? {...p, ...jobs[Math.min(f, jobs.length - 1)]} as ShotProps : p)} />;
};

const Thumb: React.FC<ShotProps> = (p) => {
  const view = (p.view as string) ?? 'A';
  const depthPass = p.pass === 'depth';
  const c = (p.orbit as number[]) ?? (view === 'A' ? [2.7, 86, 5, 28] : [11, 35, -22, 34]);
  const lk = (p.look as number[]) ?? (view === 'A' ? [-0.4, 0.42, 0] : [-1.6, 0.6, 0]);
  const cam = orbitCam(new THREE.Vector3(lk[0], lk[1], lk[2]), c[0], c[1] * DEG, c[2] * DEG, c[3]);
  const key = useMemo(() => {
    const l = new THREE.DirectionalLight('#FFF1DC', 3); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0003; l.shadow.normalBias = 0.02;
    const sc = l.shadow.camera as THREE.OrthographicCamera; sc.left = -4; sc.right = 4; sc.top = 4; sc.bottom = -4; sc.near = 0.5; sc.far = 40; return l;
  }, []);
  const kp = (p.key as number[]) ?? (view === 'A' ? [3, 6, 5] : [-6, 3, -8]);
  key.position.set(kp[0], kp[1], kp[2]); key.intensity = (p.keyI as number) ?? 3;
  const panels = (p.panels as [string, number[]][]) ?? [];
  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} shadows
                   gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: (p.exposure as number) ?? 1.0}}>
        <Studio env={(p.env as number) ?? 0.8} depth={depthPass} panels={panels} />
        <Rig cam={cam} />
        <primitive object={key} />
        <primitive object={key.target} />
        <directionalLight position={(p.rim as [number, number, number]) ?? [-4, 2, -3]} intensity={(p.rimI as number) ?? 2.5} color={(p.rimC as string) ?? '#FFC27A'} />
        <hemisphereLight args={[(p.sky as string) ?? '#BFE3FF', '#2A2622', (p.hemi as number) ?? 0.5]} />
        {view === 'A' && <>
          <group position={[0, R_TYRE, 0.02]}><Wheel spin={(p.spin as number) ?? 0.25} /></group>
          <CarSide paint={(p.paint as string) ?? '#C1121F'} />
          <Road />
        </>}
        {view === 'B' && <group rotation={[0, (p.yaw as number) ?? 0, (p.pitch as number) ?? 0.05]}><Heli rotor={(p.rotor as number) ?? 0.4} body={(p.body as string) ?? '#E9E6E1'} /></group>}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
