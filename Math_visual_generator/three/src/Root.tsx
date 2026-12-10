import React from 'react';
import {Composition} from 'remotion';
import {SHOTS} from './shots';
import type {ShotProps} from './lib';

// One composition per shot component. Size, fps and length come from the props core/shot3d.py passes,
// so a shot always matches the Manim render it is spliced into.
export const Root: React.FC = () => (
  <>
    {Object.entries(SHOTS).map(([id, C]) => (
      <Composition key={id} id={id.replace(/_/g, "-")} component={C as any} durationInFrames={120} fps={60} width={1920} height={1080}
        defaultProps={{dur: 2, fps: 60, width: 1920, height: 1080, palette: {}, words: [], sections: {}} as ShotProps as any}
        calculateMetadata={({props}) => {
          const p = props as unknown as ShotProps;
          return {durationInFrames: Math.max(1, Math.round(p.dur * p.fps)), fps: p.fps, width: p.width, height: p.height};
        }} />
    ))}
  </>
);
