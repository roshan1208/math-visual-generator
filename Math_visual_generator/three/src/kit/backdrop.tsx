/** Backdrop templates: the texture loader + scene.background setter that antipodes, einstein_tile, lagrange_points,
 * screen_yellow, square_drill and why_three each re-wrote (only the file name differed). */
import React from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

/** Load three/public/<file> once; Remotion waits for it. srgb: true for photos/painted backdrops, false for data maps. */
export const useStaticTex = (file: string, srgb = true) => {
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender(`tex ${file}`));
  React.useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; setTex(t); }, undefined, (e) => cancelRender(e));
  }, [file, srgb]);
  React.useEffect(() => { if (tex) continueRender(h); }, [tex, h]);
  return tex;
};

/** The backdrop as the 3D scene's own background (not a DOM image under a transparent canvas: additive materials
 * write alpha = 1 and punch holes through a DOM backdrop). fogFar > 0 adds exp² haze in `fog` colour (einstein_tile's). */
export const SceneBg: React.FC<{tex: THREE.Texture; fog?: string; fogFar?: number}> = ({tex, fog, fogFar = 0}) => {
  const {scene} = useThree();
  scene.background = tex;
  if (fog && fogFar > 0) {
    if (!(scene.fog instanceof THREE.FogExp2)) scene.fog = new THREE.FogExp2(fog, 1.6 / fogFar);
    (scene.fog as THREE.FogExp2).density = 1.6 / fogFar;
  }
  return null;
};
