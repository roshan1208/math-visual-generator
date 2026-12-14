/** magenta: the phone (screen section). Opens close on a magenta screen (a match cut from the ring's magenta gap),
 * pulls out to a phone standing in the dark room, then zooms right in until the screen's lights resolve: red on,
 * blue on, green off. The cone triangle (HUD) closes it: long + short, no middle. */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {Cam, ShotProps, cue, useT} from '../lib';
import {Chip, ConeTri, Env, Fact, LABEL, MAG, Room, RoomDust, SceneBgColor, Tag, WallBand, camAt, pal, RigN, smooth, smoother} from './magenta_common';

const PW = 0.76, PHh = 1.58, PD = 0.075, SW = 0.70, SH = 1.50;
const PHONE = new THREE.Vector3(-1.2, 0.05, 1.2);
const NX = 120, NY = Math.round(NX * SH / SW);

let _scr: THREE.Texture | null = null;
const screenTex = () => {
  if (_scr) return _scr;
  const c = document.createElement('canvas'); c.width = 560; c.height = 1200;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 0, 1200); gr.addColorStop(0, '#ff1aff'); gr.addColorStop(1, '#e600e6');
  g.fillStyle = gr; g.fillRect(0, 0, 560, 1200);
  g.fillStyle = 'rgba(255,255,255,0.92)'; g.beginPath(); g.roundRect(150, 1010, 260, 74, 37); g.fill();
  g.fillStyle = '#7a0a7a'; g.font = "600 38px 'Gill Sans MT', Calibri, sans-serif"; g.textAlign = 'center'; g.fillText('#FF00FF', 280, 1060);
  g.fillStyle = 'rgba(255,255,255,0.85)'; g.font = "34px 'Gill Sans MT', Calibri, sans-serif"; g.fillText('9:41', 280, 60);
  _scr = new THREE.CanvasTexture(c); _scr.colorSpace = THREE.SRGBColorSpace; return _scr;
};

const subMat = () => new THREE.ShaderMaterial({
  uniforms: {uO: {value: 0}, uG: {value: 0}},
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float uO; uniform float uG; varying vec2 vUv;
    float box(vec2 p, vec2 h, float r){ vec2 d = abs(p) - h + r; return length(max(d, 0.0)) - r; }
    void main(){
      vec2 g = vUv * vec2(${NX}.0, ${NY}.0); vec2 cell = fract(g);
      float k = floor(cell.x * 3.0); vec2 q = vec2(fract(cell.x * 3.0) - 0.5, cell.y - 0.5);
      float d = box(q * vec2(1.0, 1.0), vec2(0.36, 0.44), 0.12);
      float m = 1.0 - smoothstep(-0.02, 0.02, d);
      float halo = exp(-max(d, 0.0) * 18.0) * 0.35;
      vec3 c = k < 0.5 ? vec3(1.0, 0.07, 0.10) : (k < 1.5 ? vec3(0.05, 0.9, 0.25) : vec3(0.18, 0.22, 1.0));
      float on = k < 0.5 ? 1.0 : (k < 1.5 ? 0.0 : 1.0);
      vec3 col = c * (m * (on * 1.6 + (1.0 - on) * (0.05 + 0.12 * uG)) + halo * on);
      col += vec3(0.05, 0.7, 0.2) * (1.0 - on) * uG * (smoothstep(0.03, 0.0, abs(d)) * 0.6);
      gl_FragColor = vec4(col * uO, 1.0); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
});

export const MagentaPhone: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tPhone = c('phone', 1, 'screen'), tMag = c('magenta', 1, 'screen'), tZoom = c('Zoom', 1, 'screen'), tIn = c('in', 1, 'screen');
  const tRed = c('red', 1, 'screen'), tBlue = c('blue', 1, 'screen'), tGreen = c('green', 1, 'screen'), tLong = c('Long', 1, 'screen');
  const tNo = c('No', 1, 'screen');

  const body = useMemo(() => new RoundedBoxGeometry(PW, PHh, PD, 6, 0.07), []);
  const sub = useMemo(subMat, []);
  const tilt = new THREE.Euler(-0.08, 0.32, 0);
  const q = new THREE.Quaternion().setFromEuler(tilt);
  const toWorld = (x: number, y: number, z = PD / 2 + 0.002) => new THREE.Vector3(x, y, z).applyQuaternion(q).add(PHONE);
  const normal = new THREE.Vector3(0, 0, 1).applyQuaternion(q);
  // the pixel we land on (a little right of centre, below the clock)
  const px = (Math.floor(NX * 0.58) + 0.5) / NX * SW - SW / 2, py = SH / 2 - (Math.floor(NY * 0.4) + 0.5) / NY * SH;
  const target = toWorld(px, py);

  // camera: distance along the screen normal, interpolated in log space so the zoom feels even
  const logD = (d: number) => Math.log(d);
  const dOut = smoother((t - 0.1) / (tPhone + 0.9));
  const dIn = smoother((t - tZoom + 0.1) / (tRed - tZoom + 0.5));
  const d = Math.exp(logD(0.62) + (logD(2.7) - logD(0.62)) * dOut + (logD(0.055) - logD(2.7)) * dIn);
  const focus = toWorld(0, 0).lerp(target, dIn);
  const side = new THREE.Vector3(1, 0, 0).applyQuaternion(q);
  const pos = focus.clone().addScaledVector(normal, d).addScaledVector(side, 0.12 * d * (1 - dIn)).add(new THREE.Vector3(0, 0.12 * d * (1 - dIn), 0));
  const cam: Cam = {pos, look: focus, fov: 30};

  const subO = smooth((0.45 - d) / 0.3);
  sub.uniforms.uO.value = subO; sub.uniforms.uG.value = smooth((t - tGreen + 0.1) / 0.4);
  const triO = smooth((t - tLong + 0.3) / 0.5);
  const cellW = SW / NX / 3;
  const stripe = (k: number) => toWorld(px + (k - 1) * cellW, py + 0.3 * SH / NY);

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color={P.BG} />
        <Env />
        <RigN cam={cam} />
        <Room P={P} />
        <WallBand o={0.6} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.4)} size={Math.max(0.3, Math.min(5, d * 2.2))} />
        <group position={PHONE} quaternion={q}>
          <mesh geometry={body}><meshPhysicalMaterial color="#17151f" metalness={0.75} roughness={0.28} clearcoat={0.6} /></mesh>
          <mesh position={[0, 0, PD / 2 + 0.001]}><planeGeometry args={[SW + 0.02, SH + 0.02]} /><meshBasicMaterial color="#020203" /></mesh>
          <mesh position={[0, 0, PD / 2 + 0.0015]} renderOrder={5}>
            <planeGeometry args={[SW, SH]} />
            <meshBasicMaterial map={screenTex()} toneMapped={false} transparent opacity={1 - 0.92 * subO} />
          </mesh>
          <mesh position={[0, 0, PD / 2 + 0.002]} renderOrder={6} material={sub}><planeGeometry args={[SW, SH]} /></mesh>
        </group>
        <pointLight position={toWorld(0, 0, 0.6)} intensity={1.6} distance={3} color={MAG} />
      </ThreeCanvas>
      <Tag at={stripe(0)} cam={cam} W={W} H={H} text="red: on" o={smooth((t - tRed) / 0.3) * subO} side="l" P={P} color="#ff5a5a" size={30} />
      <Tag at={stripe(2)} cam={cam} W={W} H={H} text="blue: on" o={smooth((t - tBlue) / 0.3) * subO} side="r" P={P} color="#8d9bff" size={30} />
      <Tag at={toWorld(px, py - 0.3 * SH / NY)} cam={cam} W={W} H={H} text="green: off" o={smooth((t - tGreen) / 0.3) * subO} side="d" P={P} color="#7cf0a0" size={30} />
      <ConeTri o={triO} lit={[1, 0.04, 1]} dot={[1, 0.08, 1]} floor={smooth((t - tNo) / 0.5)} label="magenta" W={W} P={P} x={1920 - 70 - 392} />
      <Fact text="#FF00FF = red 255 · green 0 · blue 255" x={960} y={150} o={smooth((t - tGreen - 0.2) / 0.5)} W={W} P={P} color="#ffc4ee" />
      <Chip o={1} W={W} P={P} state="found" found={1} />
      <div style={{position: 'absolute', left: 0, top: 0, fontFamily: LABEL, opacity: 0}}>.</div>
    </AbsoluteFill>
  );
};
