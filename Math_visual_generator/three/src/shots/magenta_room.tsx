/** magenta: the room (0 -> cones), v2. Frame 0 is already moving: close on the white point where the beam meets the
 * glass, the colours already leaving it; the camera arcs out around the glass to the lit room (the rainbow on the wall
 * by ~3 s), past the window where the beam comes through a curtain gap. "magenta": the highlighter photo appears and
 * shrinks into the running FIND card (top left); the search travels the band word by word (HERE swatch, NO), past violet
 * into the dark; "invents": a magenta phantom glows past the end (flash hit); "bend into a ring": the band curls up
 * and relaxes (the open loop). Sort: the waves (≈ 100 red waves across a hair), bent apart by the glass; red ≈ 700 nm,
 * violet ≈ 400 nm; a real rainbow photo pinned above the band ("Every rainbow in the sky"); a magenta flower print in
 * the dark past violet with a "?". Ends inside the identity's wipe (the Manim scene opens on the retina). */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Cam, ShotProps, cue, useT} from '../lib';
import {BAND, Beam, Chip, Env, Fact, LABEL, WallPool, ENTRY, EXIT, Fan, Flash, Note, Print, Prism, RingBand, Room, RoomDust, SERIF, SRC, SceneBgColor,
  Spill, Spot, Tag, usePhotos, WIN, Wave, Wipe, WALL_Z, bandPt, camAt, fNm, lerp, mixCam, pal, projectN, RigN, shake, shakeCam, smooth, smoother, wlHex, wlRGB} from './magenta_common';

const WAVES = [680, 615, 578, 530, 475, 425];
const fOf = (nm: number) => (700 - nm) / 300;
/** Orbit-space blend (look, log distance, azimuth, elevation, fov): moves arc around the subject instead of cutting
 * straight lines through it. */
type Orb = {look: THREE.Vector3; d: number; az: number; el: number; fov: number};
const orb = (o: Orb): Cam => camAt(o.look, o.d, o.az, o.el, o.fov);
const mixOrb = (a: Orb, b: Orb, k: number): Orb => ({look: a.look.clone().lerp(b.look, k), d: Math.exp(lerp(Math.log(a.d), Math.log(b.d), k)),
  az: lerp(a.az, b.az, k), el: lerp(a.el, b.el, k), fov: lerp(a.fov, b.fov, k)});
const SKY_PRINT = new THREE.Vector3(-2.75, 2.12, WALL_Z + 0.03);
const FLOWER_PRINT = new THREE.Vector3(1.35, 0.95, WALL_Z + 0.03);

export const MagentaRoom: React.FC<ShotProps> = (p) => {
  const t = useT(p);
  const ph_ = usePhotos(['mg_rainbow.jpg', 'mg_flower.jpg']);
  const P = pal(p.palette);
  const W = p.width, H = p.height, u = W / 1920, T = p.dur;
  const c = (w: string, k = 1, s?: string) => cue(p, w, k, s);

  const tGlass = c('glass', 1, 'hook'), tEvery = c('Every', 1, 'hook'), tRainbow = c('rainbow', 1, 'hook');
  const tFind = c('find', 1, 'hook'), tMagH = c('magenta', 1, 'hook'), tHigh = c('highlighter', 1, 'hook'), tCall = c('Point', 1, 'hook');
  const sw = ['Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet'].map((w) => c(w, 1, 'search'));
  const tPast = c('past', 1, 'search'), tWall = c('wall', 1, 'search');
  const tNobody = c('Nobody', 1, 'claim'), tMagNot = c('Magenta', 1, 'claim'), tInvents = c('invents', 1, 'claim');
  const tBend = c('bend', 1, 'claim'), tRing = c('ring', 1, 'claim');
  const tMix = c('mix', 1, 'sort'), tBends = c('bends', 1, 'sort'), tLong = c('long', 1, 'sort'), tShort = c('short', 2, 'sort');
  const tOne = c('One', 1, 'sort'), tAll = c('all', 1, 'sort'), tFlower = c('flower', 1, 'sort'), tTake = c('Take', 1, 'sort');
  const tSky = c('Every', 1, 'sort'), tRain = c('Raindrops', 1, 'sort'), tDid = c('did', 1, 'sort'), tLength = c('length', 1, 'sort');
  const wipe0 = T - 0.45;

  // ---------------- camera
  const ecuO: Orb = {look: ENTRY.clone().add(new THREE.Vector3(-0.12, 0.02, -0.05)), d: 0.95, az: 34, el: 13, fov: 30};
  const wideO: Orb = {look: new THREE.Vector3(-0.3, 0.1, -1.5), d: 8.3, az: 80, el: 12, fov: 34};
  const wide = orb(wideO);
  const bandIn = camAt(bandPt(0.45, 0.05), 6.6, 84, 8, 32);
  const skyCam = camAt(new THREE.Vector3(-3.0, 1.3, WALL_Z), 6.2, 88, 4, 34);
  const toBand = camAt(bandPt(0.06), 5.6, 86, 4, 32);
  const fKeys: [number, number][] = [[sw[0] - 0.5, 0.06], [sw[1] - 0.25, 0.2], [sw[2] - 0.25, 0.34], [sw[3] - 0.25, 0.5],
    [sw[4] - 0.25, 0.68], [sw[5] - 0.25, 0.88], [tPast - 0.1, 1.2], [tWall + 0.6, 1.3]];
  let fScan = fKeys[0][1];
  for (let i = 1; i < fKeys.length; i++) fScan = lerp(fScan, fKeys[i][1], smoother((t - fKeys[i][0]) / 0.75));
  const pan = camAt(bandPt(Math.min(fScan, 1.25)), 4.6, 90, 3, 32);
  const sortCam = camAt(ENTRY.clone().lerp(WIN, 0.5).add(new THREE.Vector3(0, 0.1, 0)), 4.6, 102, 8, 34);
  const bendCam = camAt(new THREE.Vector3(0.9, 0.15, -1.2), 4.4, 96, 14, 32);
  const longCam = camAt(bandPt(0.22), 6.2, 84, 6, 32);
  const darkCam = camAt(bandPt(0.85, 0.1), 6.4, 92, 5, 30);

  // frame 0 already moving: a slow creep on the glass, then the arc out to the room (around the prism, never through it)
  const creep = mixOrb(ecuO, {...ecuO, d: 1.15, az: 40}, smooth(t / 1.4));
  const kOut = smoother((t - 0.9) / 2.6);
  const out = mixOrb(creep, wideO, kOut);
  let cam: Cam = orb({...out, el: out.el + 22 * Math.sin(Math.PI * kOut), d: out.d * (1 + 0.5 * Math.sin(Math.PI * kOut))});   // rise over the glass
  cam = mixCam(cam, bandIn, smoother((t - tEvery + 0.2) / 1.8));                                    // "every colour": onto the band
  cam = mixCam(cam, toBand, smoother((t - tFind + 0.3) / (tCall + 1.4 - tFind)));                // to the red end
  cam = mixCam(cam, pan, smoother((t - sw[0] + 0.8) / 0.8));                                      // travel along the band
  cam = mixCam(cam, wide, smoother((t - tNobody + 0.2) / 2.2));                                   // back to the room
  cam = mixCam(cam, sortCam, smoother((t - tMix + 1.2) / 2.4));                                   // to the glass
  cam = mixCam(cam, bendCam, smoother((t - tBends + 0.6) / 1.8));
  cam = mixCam(cam, longCam, smoother((t - tLong + 0.4) / 2.4));                                  // out to the wall
  cam = mixCam(cam, skyCam, smoother((t - tSky + 0.5) / 1.8));                                     // the real rainbow
  cam = mixCam(cam, darkCam, smoother((t - tFlower + 0.7) / 1.9));                      // into the dark past violet
  const drift = new THREE.Vector3(0.05 * Math.sin(t * 0.37), 0.03 * Math.sin(t * 0.29 + 1), 0);
  cam = {pos: cam.pos.clone().add(drift), look: cam.look, fov: cam.fov};
  cam = shakeCam(cam, shake(t, tInvents, 0.03));

  // ---------------- light
  const fanGrow = smooth((t - 0.15) / 3.0);   // the colours are already leaving the glass at frame 0; on the wall by ~3 s
  const tease = Math.sin(Math.PI * Math.min(1, Math.max(0, (t - tBend + 0.2) / 3.4)));            // curl up, relax
  const bendK = 0.32 * smooth(tease * 1.4);
  const comb = smooth((t - tOne + 0.1) / 0.5) * (1 - smooth((t - tAll) / 0.6));
  const wavesO = smooth((t - tMix + 0.3) / 0.8) * (1 - smooth((t - tFlower + 0.5) / 1.2));
  const beamO = 1 - 0.55 * wavesO;
  const phantom = smooth((t - tInvents + 0.15) / 0.5) * (1 - 0.6 * smooth((t - tInvents - 2.5) / 1.5)) * (1 - smooth((t - tMix) / 1.0))
    + smooth((t - tFlower) / 1.4) * 0.9;
  const phK = smoother((t - tFlower + 0.5) / 1.0);
  const ph = bandPt(1.13, 0.0).lerp(FLOWER_PRINT.clone().add(new THREE.Vector3(1.25, 0.05, -0.01)), phK);

  // HUD
  const chipO = smooth((t - tMagH + 0.1) / 0.4) * (1 - smooth((t - wipe0 - 0.35) / 0.1));
  const chipBig = smooth((t - tMagH + 0.1) / 0.4) * (1 - smooth((t - tCall - 0.2) / 1.3));
  const skyO = smooth((t - tSky + 0.1) / 0.6) * (1 - smooth((t - wipe0) / 0.3));
  const flowerO = smooth((t - tFlower + 0.3) / 0.6) * (1 - smooth((t - wipe0) / 0.3));
  const hairO = smooth((t - tMix) / 0.5) * (1 - smooth((t - tBends - 0.2) / 0.5));
  const rainTag = smooth((t - tRain) / 0.5) * (1 - smooth((t - tFlower + 0.4) / 0.5));
  const hereRGB = fScan > 1.02 ? null : wlRGB(fNm(Math.min(1, fScan))).map((v) => v * (fScan > 0.96 ? Math.max(0, 1 - (fScan - 0.96) / 0.06) : 1));
  const showHere = t > sw[0] - 0.6 && t < tFlower - 0.5;
  const verdict = t > tMagNot ? 1 : 0;
  const scanO = smooth((t - sw[0] + 0.7) / 0.5) * (1 - smooth((t - tNobody) / 0.6));
  const php = projectN(ph, cam, W, H);
  const noteO = smooth((t - tRainbow) / 1) * (1 - smooth((t - wipe0) / 0.3)) * (1 - smooth((t - tSky + 0.5) / 0.4));
  const tagLong = smooth((t - tLong) / 0.5) * (1 - smooth((t - tAll - 0.6) / 0.5));
  const tagShort = smooth((t - tShort) / 0.5) * (1 - smooth((t - tAll - 0.6) / 0.5));
  const tagNm = smooth((t - tAll + 0.2) / 0.5) * (1 - smooth((t - tSky + 0.3) / 0.5));
  const tagBend = smooth((t - tBends) / 0.5) * (1 - smooth((t - tLong) / 0.5));
  const dev = Math.min(fScan, 1);

  return (
    <AbsoluteFill style={{background: P.BG}}>
      <ThreeCanvas width={W} height={H} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <SceneBgColor color={P.BG} />
        <Env />
        <RigN cam={cam} />
        <Room P={P} />
        <pointLight position={[SRC.x - 2, SRC.y, SRC.z]} intensity={6} distance={30} color="#ffffff" />
        <pointLight position={[bandPt(0.5).x, 0.6, -3.2]} intensity={2.2 * fanGrow} distance={7} color="#ff9fd0" />
        <Prism P={P} />
        <Spill o={fanGrow * (bendK > 0.002 ? 0.6 : 1)} />
        <RoomDust t={t} c={cam.look.clone().lerp(cam.pos, 0.35)} size={7} />
        <Beam t={t} o={beamO} />
        <Fan grow={fanGrow} o={1} wall={bendK > 0.002 ? 0 : 1 - 0.65 * comb} />
        {bendK > 0.002 && <RingBand k={bendK} fill={0} o={1} />}
        {comb > 0.01 && Array.from({length: 13}, (_, i) => {
          const f = (i + 0.5) / 13;
          return <mesh key={i} position={bandPt(f)} renderOrder={8}>
            <planeGeometry args={[0.16, BAND.h * 1.05]} />
            <meshBasicMaterial color={wlHex(fNm(f))} transparent opacity={comb} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
          </mesh>;
        })}
        {scanO > 0.01 && fScan < 1.05 && <Spot pos={bandPt(dev, 0)} scale={0.95} color="#ffffff" o={0.45 * scanO} order={13} />}
        {/* the waves inside the beam, bent apart by the glass */}
        {WAVES.map((nm, i) => {
          const lw = 0.11 + 0.2 * (nm - 400) / 300, col = wlHex(nm), end = bandPt(fOf(nm));
          return <React.Fragment key={nm}>
            <Wave a={SRC.clone().lerp(ENTRY, 0.7)} b={ENTRY} lw={lw * 1.3} amp={0.06} t={t} color={col} o={0.85 * wavesO} roll={i * Math.PI / 6} />
            <Wave a={EXIT} b={end} lw={lw} amp={0.05} t={t} color={col} o={0.9 * wavesO * smooth((t - tBends + 0.4) / 0.8)} roll={0}
              grow={smooth((t - tBends + 0.4) / 1.6)} width={0.016} />
          </React.Fragment>;
        })}
        <Print tex={ph_?.["mg_rainbow.jpg"]} at={SKY_PRINT} h={1.25} aspect={1.5} o={skyO} rotZ={0.025} drop={smooth((t - tSky + 0.1) / 0.7)} />
        <Print tex={ph_?.["mg_flower.jpg"]} at={FLOWER_PRINT} h={1.1} aspect={1.328} o={flowerO} rotZ={-0.03} drop={smooth((t - tFlower + 0.3) / 0.7)} light={0.8} />
        <WallPool at={SKY_PRINT} w={4.2} h={2.6} color="#ffe6c8" o={0.12 * skyO} />
        <WallPool at={FLOWER_PRINT} w={3.2} h={2.4} color="#ffd0f0" o={0.12 * flowerO} />
        <WallPool at={ph} w={1.3} h={0.9} color="#FF3FD2" o={0.55 * phantom} />
        <Spot pos={ph} scale={0.6} color="#ffd6f4" o={0.25 * phantom} order={14} />
      </ThreeCanvas>
      <Flash t={t} t0={tInvents} x={php.x} y={php.y} color="#FF3FD2" W={W} H={H} />
      <Chip o={chipO} big={chipBig} W={W} P={P} here={showHere ? hereRGB : undefined} verdict={verdict} />
      <Fact text="≈ 100 red waves fit across one hair" x={960} y={150} o={hairO} size={30} W={W} P={P} />
      <Tag at={SKY_PRINT.clone().add(new THREE.Vector3(1.05, -0.5, 0))} cam={cam} W={W} H={H} text="raindrops: the same sort" o={rainTag} side="r" P={P} color="#ffe2b0" />
      <Tag at={bandPt(0.03, -0.35)} cam={cam} W={W} H={H} text="long waves" o={tagLong} side="d" P={P} color={wlHex(660)} />
      <Tag at={bandPt(0.97, -0.35)} cam={cam} W={W} H={H} text="short waves" o={tagShort} side="d" P={P} color={wlHex(440)} />
      <Tag at={bandPt(0.02, 0.4)} cam={cam} W={W} H={H} text="red ≈ 700 nm" o={tagNm} side="u" P={P} />
      <Tag at={bandPt(0.98, 0.4)} cam={cam} W={W} H={H} text="violet ≈ 400 nm" o={tagNm} side="u" P={P} />
      <Tag at={EXIT.clone().lerp(bandPt(0.92), 0.25)} cam={cam} W={W} H={H} text="short: bent more" o={tagBend} side="r" P={P} color={wlHex(440)} />
      {phantom > 0.02 && t > tFlower && <div style={{position: 'absolute', left: php.x, top: php.y, transform: 'translate(-50%,-50%)',
        fontFamily: SERIF, fontSize: 120 * u, color: '#ffe3f7', opacity: smooth((t - tFlower - 0.6) / 0.6) * (1 - smooth((t - wipe0) / 0.3)),
        textShadow: '0 0 30px #FF3FD2'}}>?</div>}
      <Note text="SPREAD EXAGGERATED" o={noteO} P={P} W={W} />
      <div style={{position: 'absolute', left: 0, top: 0, fontFamily: LABEL, opacity: 0}}>.</div>
      <Wipe a={(t - wipe0) / 0.9} W={W} H={H} P={P} />
    </AbsoluteFill>
  );
};
