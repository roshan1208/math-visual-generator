/** slice_einstein textures: the vertical starry stage and the sharp photo crop (see videos/slice_einstein/prep_assets.py). */
import React from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';

const load = (file: string, mip: boolean) => new Promise<THREE.Texture>((ok, bad) =>
  new THREE.TextureLoader().load(staticFile(file), (t) => {
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = mip;
    t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
    ok(t);
  }, undefined, bad));

export const useSeTex = () => {
  const [tex, setTex] = React.useState<{bg: THREE.Texture; photo: THREE.Texture} | null>(null);
  const [h] = React.useState(() => delayRender('slice_einstein textures'));
  React.useEffect(() => {
    Promise.all([load('se_bg.png', false), load('se_photo.jpg', true)])
      .then(([bg, photo]) => { setTex({bg, photo}); continueRender(h); })
      .catch((e) => cancelRender(e));
  }, [h]);
  return {bg: tex?.bg ?? null, photo: tex?.photo ?? null};
};
