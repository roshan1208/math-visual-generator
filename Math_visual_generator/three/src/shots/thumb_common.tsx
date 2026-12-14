/** Shared kit for thumbnail stills (core/thumb3d.py): transparent studio render, coloured reflection panels,
 * a depth pass for Python depth of field, batch mode (frame i = props.jobs[i]), a shadow-casting key light. */
import React, {useMemo} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {DEG, Rig, ShotProps, orbitCam} from '../lib';

export const depthMat = new THREE.ShaderMaterial({
  vertexShader: 'varying float vD; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vD = -mv.z; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform float far; varying float vD; void main(){ float d = clamp(vD / far, 0.0, 1.0); gl_FragColor = vec4(d, d, d, 1.0); }',
  uniforms: {far: {value: 30}},
});

/** Frame i renders with props.jobs[i] merged over the base props. */
export const batchable = (C: React.FC<ShotProps>): React.FC<ShotProps> => (p) => {
  const f = useCurrentFrame();
  const jobs = p.jobs as Record<string, unknown>[] | undefined;
  return <C {...(jobs ? {...p, ...jobs[Math.min(f, jobs.length - 1)]} as ShotProps : p)} />;
};

export type Panel = [string, number[], number?];   // colour, position, size scale
const Studio: React.FC<{env: number; depth: boolean; panels: Panel[]; far: number}> = ({env, depth, panels, far}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const room = new RoomEnvironment();
    for (const [col, pos, k = 1] of panels) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(40 * k, 14 * k), new THREE.MeshBasicMaterial({color: new THREE.Color(col).multiplyScalar(2.0), side: THREE.DoubleSide}));
      m.position.set(pos[0], pos[1], pos[2]); m.lookAt(0, 0, 0); room.add(m);
    }
    scene.environment = pm.fromScene(room, 0.02).texture;
    scene.environmentIntensity = env;
    scene.fog = null;
    scene.background = depth ? new THREE.Color('#FFFFFF') : null;
    depthMat.uniforms.far.value = far;
    scene.overrideMaterial = depth ? depthMat : null;
  }, [gl, scene, env, depth, far]);
  return null;
};

/** Standard stage: camera from props.orbit [dist, az°, el°, fov] around props.look, key light with shadows at
 * props.key, a coloured rim light, hemisphere fill, reflection panels; children are the scene. */
export const Stage: React.FC<{p: ShotProps; orbit: number[]; look: number[]; far?: number; children: React.ReactNode}> = ({p, orbit, look, far = 30, children}) => {
  const c = (p.orbit as number[]) ?? orbit, lk = (p.look as number[]) ?? look;
  const cam = orbitCam(new THREE.Vector3(lk[0], lk[1], lk[2]), c[0], c[1] * DEG, c[2] * DEG, c[3]);
  const key = useMemo(() => {
    const l = new THREE.DirectionalLight('#FFF4E6', 3); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0003; l.shadow.normalBias = 0.02;
    return l;
  }, []);
  const kp = (p.key as number[]) ?? [3, 7, 5], ks = (p.keyS as number) ?? 4;
  key.position.set(kp[0], kp[1], kp[2]); key.intensity = (p.keyI as number) ?? 3;
  const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -ks; sc.right = ks; sc.top = ks; sc.bottom = -ks; sc.near = 0.1; sc.far = 60; sc.updateProjectionMatrix();
  key.shadow.radius = (p.soft as number) ?? 1;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={p.width} height={p.height} shadows
                   gl={{antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: (p.exposure as number) ?? 1.0}}>
        <Studio env={(p.env as number) ?? 0.8} depth={p.pass === 'depth'} panels={(p.panels as Panel[]) ?? []} far={far} />
        <Rig cam={cam} />
        <primitive object={key} />
        <primitive object={key.target} />
        <directionalLight position={(p.rim as [number, number, number]) ?? [-4, 3, -4]} intensity={(p.rimI as number) ?? 1.5} color={(p.rimC as string) ?? '#FFFFFF'} />
        <hemisphereLight args={[(p.sky as string) ?? '#FFFFFF', (p.ground as string) ?? '#3A3530', (p.hemi as number) ?? 0.5]} />
        {children}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** An invisible floor that only shows shadows (so the Python backdrop shows through). */
export const ShadowFloor: React.FC<{y?: number; opacity?: number; size?: number}> = ({y = 0, opacity = 0.35, size = 60}) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, y, 0]} receiveShadow>
    <planeGeometry args={[size, size]} />
    <shadowMaterial transparent opacity={opacity} />
  </mesh>
);

export const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
};

/** A texture from three/public, holding the render until it has loaded. */
export const useTex = (file: string) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(file));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; setTex(t); requestAnimationFrame(() => requestAnimationFrame(() => continueRender(h))); }, undefined, (e) => cancelRender(e));
  }, [file, h]);
  return tex;
};

export const v3 = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]);
/** A rod (cylinder) between two points. */
export const Rod: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material; cast?: boolean}> = ({a, b, r, mat, cast = true}) => {
  const d = b.clone().sub(a), len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return <mesh material={mat} position={a.clone().add(b).multiplyScalar(0.5)} quaternion={q} castShadow={cast}>
    <cylinderGeometry args={[r, r, len, 24]} />
  </mesh>;
};

/** The Earth for thumbnails: three/public/thumb_earth_day.jpg is gtr_earth.jpg with its near-black oceans lifted
 * to a daylight blue (baked once in Python; doing it in the browser raced the frame capture). */
export const useEarth = () => useTex('thumb_earth_day.jpg');

/** A flat label (canvas text on a plane), facing +z. */
export const Label: React.FC<{lines: string[]; pos: number[]; w: number; bg?: string; fg?: string; accent?: string}> = ({lines, pos, w, bg = '#FFFFFF', fg = '#16161A', accent}) => {
  const tex = useMemo(() => canvasTex(512, 128 * lines.length, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 512, 128 * lines.length);
    lines.forEach((t, i) => { g.fillStyle = i === 0 && accent ? accent : fg; g.font = `bold ${i === 0 ? 92 : 64}px Segoe UI`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 256, 64 + i * 128); });
  }), [lines.join('|'), bg, fg, accent]);
  return <mesh position={[pos[0], pos[1], pos[2]]} castShadow><planeGeometry args={[w, (w * lines.length) / 4]} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>;
};
