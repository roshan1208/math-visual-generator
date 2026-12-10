export type MediaRef = {
  src: string;                 // path relative to the public dir
  kind: 'video' | 'photo';
  start?: number;              // seconds into the source clip
  rate?: number;               // playback rate (slow-mo when a clip is shorter than its shot)
  focus?: [number, number];    // 0..1 point of interest (zoom origin / annotation anchor)
  credit?: string;
};

export type Transition = 'cut' | 'fade' | 'zoom' | 'whip' | 'flash' | 'wipe' | 'dip' | 'blur' | 'slide' | 'glitch' | 'burn' | 'iris';

export type Scene = {
  id: string;
  type: string;
  from: number;                // absolute start frame (logical cut point)
  dur: number;                 // frames
  transition?: Transition;     // how this scene enters
  bg?: 'ink' | 'paper' | 'light' | 'grid' | 'space' | 'media';
  bgMedia?: MediaRef;
  props: Record<string, any>;
};

export type Counter = {
  label: string; value: number; rate: number; unit?: string; decimals?: number;
  from: number; to: number; pos?: 'tl' | 'tr' | 'bl' | 'br';
};

export type Timeline = {
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  scenes: Scene[];
  chapters?: {title: string; from: number}[];
  counters?: Counter[];
  grain?: number;
  look?: import('./theme').Look;
  captions?: {from: number; to: number; words: {w: string; f: number}[]}[];   // burned-in captions (vertical cuts)
};
