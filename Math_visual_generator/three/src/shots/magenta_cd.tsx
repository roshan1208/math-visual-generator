/** magenta: the try-it (tryit section). An old CD under a desk lamp in the dark, tilting. Its colours are computed,
 * not painted: each point reflects the wavelengths the grating equation allows for the real track pitch (1.6 µm),
 * orders 1-3, where the tracks' mirror condition holds. A search ring follows one first-order band red -> violet
 * with the FIND THIS / HERE card (no match); then it jumps to where the 2nd and 3rd orders overlap (purple), and the
 * cone triangle shows the same long + short mix. Ends inside the identity's wipe (to the Manim "turn"). */
import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {Chip, ConeTri, Env, Fact, Flash, MAG, Note, SceneBgColor, Spot, Tag, Target, Wipe, camAt, lerp, mixCam, pal, projectN, RigN, smooth, smoother, wlRGB} from './magenta_common';

const D = 1600;                      // track pitch, nm
const R0 = 0.075, R1 = 0.6;          // hole and rim radii (1 unit = 100 mm)
const LAMP = new THREE.Vector3(-0.55, 1.35, -0.85);
const SIG = 0.07;                    // lamp size: how far from the mirror condition colours still show

const tiltAt = (t: number, t0: number) => 0.1 + 0.16 * smooth((t - t0) / 2.2) * Math.sin(0.35 * Math.max(0, t - t0) + 0.2);
const discQ = (tilt: number, spin: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, spin, 0.05));

/** What a point on the disc (local polar r, a) sends to the camera: per order m, the wavelength and the weight. */
const probe = (r: number, a: number, q: THREE.Quaternion, cam: THREE.Vector3) => {
  const n = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
  const rd = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)).applyQuaternion(q);
  const P = rd.clone().multiplyScalar(r);
  const td = n.clone().cross(rd);
  const L = LAMP.clone().sub(P).normalize(), V = cam.clone().sub(P).normalize();
  const sr = L.dot(rd) + V.dot(rd), st = L.dot(td) + V.dot(td);
  const w = Math.exp(-((st / SIG) ** 2));
  return {P, sr, w, lam: (m: number) => D * Math.abs(sr) / m};
};

const cdMat = () => new THREE.ShaderMaterial({
  uniforms: {uLamp: {value: LAMP.clone()}, uCam: {value: new THREE.Vector3()}, uRot: {value: new THREE.Matrix3()}, uSig: {value: SIG}},
  vertexShader: `varying vec3 vW; varying vec3 vL; void main(){ vL = position; vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec3 uLamp; uniform vec3 uCam; uniform float uSig; varying vec3 vW; varying vec3 vL;
    uniform mat3 uRot;
    vec3 spec(float l){
      vec3 c = vec3(0.0);
      if (l >= 380.0 && l < 440.0) c = vec3(-(l - 440.0) / 60.0, 0.0, 1.0);
      else if (l < 490.0) c = vec3(0.0, (l - 440.0) / 50.0, 1.0);
      else if (l < 510.0) c = vec3(0.0, 1.0, -(l - 510.0) / 20.0);
      else if (l < 580.0) c = vec3((l - 510.0) / 70.0, 1.0, 0.0);
      else if (l < 645.0) c = vec3(1.0, -(l - 645.0) / 65.0, 0.0);
      else if (l <= 720.0) c = vec3(1.0, 0.0, 0.0);
      float f = l < 420.0 ? 0.3 + 0.7 * (l - 380.0) / 40.0 : (l > 680.0 ? 0.3 + 0.7 * (720.0 - l) / 40.0 : 1.0);
      if (l < 380.0 || l > 720.0) f = 0.0;
      return pow(c * f, vec3(1.6));
    }
    void main(){
      vec3 n = normalize(uRot * vec3(0.0, 1.0, 0.0));
      vec3 rd = normalize(uRot * normalize(vec3(vL.x, 0.0, -vL.y)));
      vec3 td = cross(n, rd);
      vec3 L = normalize(uLamp - vW), V = normalize(uCam - vW);
      float sr = dot(L, rd) + dot(V, rd), st = dot(L, td) + dot(V, td);
      float w = exp(-pow(st / uSig, 2.0));
      vec3 col = vec3(0.0);
      for (int m = 1; m <= 3; m++) col += spec(${D}.0 * abs(sr) / float(m)) * w * 1.25;
      col += vec3(1.0) * w * exp(-pow(sr / 0.05, 2.0)) * 2.0;                       // the lamp's own glint
      float r = length(vL.xy);
      float base = 0.05 + 0.05 * pow(max(dot(reflect(-V, n), vec3(0.0, 1.0, 0.0)), 0.0), 4.0);
      col += vec3(0.62, 0.64, 0.75) * base;
      col *= smoothstep(0.16, 0.18, r) * 0.85 + 0.15;              // the clear hub ring is dimmer
      gl_FragColor = vec4(col, 1.0); }`,
  toneMapped: false,
});

export const MagentaCd: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const P = pal(p.palette);
  const W = p.width, H = p.height, T = p.dur;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);
  const tTilt = c('Tilt', 1, 'tryit'), tLamp = c('lamp', 1, 'tryit'), tSplits = c('splits', 1, 'tryit');
  const tFollow = c('Follow', 1, 'tryit'), tRed = c('red', 1, 'tryit'), tVio = c('violet', 1, 'tryit'), tHunt = c('hunt', 1, 'tryit');
  const tIsnt = c('isn\'t', 1, 'tryit'), tIf = c('If', 1, 'tryit'), tPurple = c('purple', 1, 'tryit'), tOverlap = c('overlap', 1, 'tryit');
  const tMixing = c('mixing', 1, 'tryit'), tSame = c('same', 1, 'tryit');
  const wipe0 = T - 0.45;

  const mat = useMemo(cdMat, []);
  const tilt = tiltAt(t, tTilt - 0.3);
  const spin = 0.4 + 0.02 * t;
  const q = discQ(tilt, spin);

  // camera: the position glides slowly; the search zooms by lens only (look + fov), so every band stays exactly
  // where the physics puts it for this eye position
  const c0 = camAt(new THREE.Vector3(0, 0, 0), 1.9, 95, 52, 34);
  const c1 = camAt(new THREE.Vector3(0.05, 0, 0.05), 1.7, 97, 48, 34);
  let cam: Cam = mixCam(c0, c1, smoother((t - tTilt) / 6));
  cam = {pos: cam.pos.clone().add(new THREE.Vector3(0.04 * Math.sin(t * 0.3), 0, 0.03 * Math.cos(t * 0.23))), look: cam.look, fov: cam.fov};
  mat.uniforms.uCam.value.copy(cam.pos);
  mat.uniforms.uRot.value.setFromMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(q));

  // find where a wavelength shows on the disc (best mirror weight)
  // The search follows ONE band smoothly: the band lit at tFollow (its disc angle a0, measured once with that moment's
  // disc and eye), then a soft centroid (not an argmax) inside an angular window around it, so the ring never snaps
  // to another band and the camera never jitters between grid cells.
  const score = (pr: ReturnType<typeof probe>, nm: number, m: number) =>
    m === 0 ? Math.max(...[1, 2, 3].map((mm) => Math.exp(-(((pr.lam(mm) - nm) / 12) ** 2)))) : Math.exp(-(((pr.lam(m) - nm) / 12) ** 2));
  const tRef = tFollow;
  const qRef = discQ(tiltAt(tRef, tTilt - 0.3), 0.4 + 0.02 * tRef);
  const camRef = mixCam(c0, c1, smoother((tRef - tTilt) / 6)).pos;
  let a0 = 0, bestRef = -1;
  for (let i = 0; i < 180; i++) for (let j = 0; j < 30; j++) {
    const a = (i / 180) * Math.PI * 2, r = 0.2 + 0.38 * (j / 29);
    const pr = probe(r, a, qRef, camRef);
    const sc = pr.w * score(pr, 560, 0);
    if (sc > bestRef) { bestRef = sc; a0 = a; }
  }
  const find = (nm: number, m: number, nm2?: number, m2?: number) => {
    const pts: [number, THREE.Vector3][] = [];
    let mx = 0;
    for (let i = 0; i < 60; i++) for (let j = 0; j < 40; j++) {
      const a = a0 + (i / 59 - 0.5) * 1.3, r = 0.2 + 0.38 * (j / 39);
      const pr = probe(r, a, q, cam.pos);
      let sc = pr.w * score(pr, nm, m);
      if (nm2 && m2) sc *= score(pr, nm2, m2);
      pts.push([sc, pr.P]); mx = Math.max(mx, sc);
    }
    const P = new THREE.Vector3(); let wsum = 0;
    for (const [sc, pp] of pts) if (sc > 0.35 * mx) { const wt = sc ** 4; P.addScaledVector(pp, wt); wsum += wt; }
    return {P: wsum > 0 ? P.multiplyScalar(1 / wsum) : new THREE.Vector3()};
  };
  const follow = smoother((t - tRed + 0.3) / (tVio - tRed + 1.4));
  const nmNow = lerp(680, 415, follow);
  const onBand = find(nmNow, 0);
  const ov = find(645, 2, 430, 3);
  const jump = smoother((t - tIf + 0.2) / 1.2);
  const mk = onBand.P.clone().lerp(ov.P, jump);
  const zoomK = smoother((t - tFollow + 0.4) / 1.4) * (1 - smoother((t - tIf + 0.1) / 1.4));
  const arcMid = find(560, 0).P;
  cam = {pos: cam.pos, look: cam.look.clone().lerp(arcMid, zoomK), fov: lerp(cam.fov, 24, zoomK)};
  const ringO = smooth((t - tFollow) / 0.5) * (1 - smooth((t - wipe0) / 0.3));
  const hereNm = jump < 0.5 ? nmNow : -1;
  const here = hereNm > 0 ? wlRGB(hereNm) : [196, 70, 230];
  const targetO = smooth((t - tHunt + 0.6) / 0.5) * (1 - smooth((t - tMixing) / 0.6));
  const triO = smooth((t - tMixing + 0.4) / 0.5) * (1 - smooth((t - wipe0) / 0.3));
  const mp = projectN(mk, cam, W, H);
  const ringPx = 46 * W / 1920 * (1 + 0.06 * Math.sin(t * 5));

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color="#1c1840" />
        <Env />
        <RigN cam={cam} />
        <ambientLight intensity={0.6} color="#958ee0" />
        <pointLight position={LAMP} intensity={3} distance={6} color="#fff3e0" />
        {/* the desk */}
        <mesh position={[0, -0.22, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[12, 12]} /><meshStandardMaterial color="#3a3270" roughness={0.6} metalness={0.2} />
        </mesh>
        {/* the lamp: shade and bulb */}
        <group position={LAMP}>
          <mesh position={[0, 0.12, 0]}><coneGeometry args={[0.26, 0.3, 48, 1, true]} /><meshStandardMaterial color="#2c2850" side={THREE.DoubleSide} metalness={0.6} roughness={0.35} /></mesh>
          <mesh><sphereGeometry args={[0.06, 24, 16]} /><meshBasicMaterial color="#fff6e8" toneMapped={false} /></mesh>
        </group>
        <Spot pos={LAMP} scale={0.9} color="#fff1d6" o={0.6} />
        <Spot pos={LAMP} scale={2.6} color="#ffd9a0" o={0.12} />
        {/* the disc */}
        <group quaternion={q}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} material={mat}><ringGeometry args={[R0, R1, 256, 64]} /></mesh>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, 0]}>
            <ringGeometry args={[R0, 0.17, 96, 2]} /><meshPhysicalMaterial color="#cfd6ff" transmission={0.6} roughness={0.1} transparent opacity={0.35} />
          </mesh>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.006, 0]}>
            <ringGeometry args={[R0, R1 + 0.003, 256, 1]} /><meshStandardMaterial color="#0b0a18" roughness={0.4} />
          </mesh>
        </group>
      </ThreeCanvas>
      {ringO > 0.01 && <svg style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity: ringO}}>
        <circle cx={mp.x} cy={mp.y} r={ringPx} fill="none" stroke="#ffffff" strokeWidth={3 * W / 1920} opacity={0.9} />
        <circle cx={mp.x} cy={mp.y} r={ringPx + 10 * W / 1920} fill="none" stroke="#ffffff" strokeWidth={1.2 * W / 1920} opacity={0.4} />
      </svg>}
      <Chip o={1} W={W} P={P} state="found" found={1} here={targetO > 0.5 ? here : undefined} verdict={t > tIsnt - 0.2 && jump < 0.5 ? 1 : 0} />
      <Fact text="≈ 625 tracks per millimetre" x={1920 - 80} y={960 - 120} anchor="r" o={smooth((t - tSplits + 0.2) / 0.5) * (1 - smooth((t - tFollow + 0.3) / 0.5))} W={W} P={P} />
      <Tag at={mk} cam={cam} W={W} H={H} text="two bands overlap" o={smooth((t - tOverlap) / 0.4) * (1 - smooth((t - wipe0) / 0.3)) * (1 - triO)} side="d" P={P} color="#e2a8ff" />
      <ConeTri o={triO} lit={[0.9, 0.1, 0.9]} dot={[0.9, 0.1, 0.9]} floor={smooth((t - tSame) / 0.5)} label="purple" W={W} P={P} x={1920 - 70 - 392} />
      <Note text="COLOURS COMPUTED FOR A 1.6 µm TRACK PITCH" o={smooth((t - tSplits) / 0.6) * (1 - smooth((t - wipe0) / 0.3))} P={P} W={W} />
      <Flash t={t} t0={tPurple} x={mp.x} y={mp.y} color="#c45cff" W={W} H={H} power={0.4} />
      <Wipe a={(t - wipe0) / 0.9} W={W} H={H} P={P} />
      {tLamp < 0 && <div>{MAG}</div>}
    </AbsoluteFill>
  );
};
