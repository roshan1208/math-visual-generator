/** SpecShot: renders a shots.json (core/SPEC.md) with no per-video code: one hero + timed template layers.
 * core/reel/render.py inlines the spec and its look preset into props.spec / props.look_preset (reel.json "spec").
 * Layers draw in list order over the hero. Every time/position field takes a number or an expression (kit/expr.ts). */
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ShotProps} from '../lib';
import {winL} from './curve';
import {ev, Num, Vars} from './expr';
import {HEROES, HeroCtx, HeroParams} from './heroes';
import {Arrow, CornerNote, PinLabel, TextBlock, TextStyle} from './text';
import {FrameSpec, SignatureFrame} from './frame';

export type Layer = {template: string; params: Record<string, unknown>; in?: Num; out?: Num; fade?: number; custom?: string; note?: string};
export type Spec = {
  kind: 'reel' | 'shot'; dur: number; design?: [number, number]; bg?: string;
  events: [number, string][]; ranges?: Record<string, [number, number]>; vars?: Record<string, number>;
  shots: Layer[];
  frame?: FrameSpec;                                   // <reel>/frame.json, inlined by core/spec.py load()
};
export type Look = {text: Record<string, TextStyle>; arrow?: {color: string; width?: number; head?: number}; note?: {color: string; font?: string}};

const P = (x: unknown, vars: Vars) => ev(x as Num, vars);

export const SpecShot: React.FC<ShotProps> = (props) => {
  const spec = props.spec as Spec, look = props.look_preset as Look;
  const [W, H] = spec.design ?? [1080, 1920];
  const t = useCurrentFrame() / props.fps, k = props.width / W;
  const vars: Vars = {dur: spec.dur, W, H, ...spec.vars};
  for (const [at, name] of spec.events) vars[name] = at;
  for (const [name, [a, b]] of Object.entries(spec.ranges ?? {})) { vars[`${name}0`] = a; vars[`${name}1`] = b; }

  const heroLayer = spec.shots.find((s) => s.template.startsWith('hero:'));
  const hero = heroLayer ? HEROES[heroLayer.template.slice(5)] : undefined;
  if (heroLayer && !hero) throw new Error(`unknown hero ${heroLayer.template}`);
  const ctx: HeroCtx = {p: props, t, k, vars, hp: (heroLayer?.params ?? {}) as HeroParams, W, H};
  if (hero?.vars) Object.assign(vars, hero.vars(ctx));

  return (
    <AbsoluteFill style={{background: spec.bg ?? '#000'}}>
      {spec.shots.map((s, i) => {
        if (s.template.startsWith('hero:')) return hero ? <hero.Comp key={i} {...ctx} /> : null;
        const o = winL(t, P(s.in ?? -1, vars), P(s.out ?? 'dur + 1', vars), s.fade ?? 0.25);
        const q = s.params;
        switch (s.template) {
          case 'text': {
            const style = {...look.text[q.style as string], ...(q.style_over as Partial<TextStyle> | undefined)};
            return <TextBlock key={i} o={o} k={k} x={P(q.x, vars)} y={P(q.y, vars)} w={P(q.w ?? 860, vars)}
              align={(q.align as 'left' | 'center' | 'right') ?? 'center'} style={style} text={q.text as string} />;
          }
          case 'arrow': {
            const [f, to] = [q.from as Num[], q.to as Num[]];
            return <Arrow key={i} o={o} k={k} from={[P(f[0], vars), P(f[1], vars)]} to={[P(to[0], vars), P(to[1], vars)]}
              color={(q.color as string) ?? look.arrow?.color} width={look.arrow?.width} head={look.arrow?.head} W={W} H={H} />;
          }
          case 'note':
            return <CornerNote key={i} o={o} k={k} lines={q.lines as string[]} color={(q.color as string) ?? look.note?.color ?? '#9aa'}
              font={look.note?.font} />;
          case 'pin': {
            const at = q.screen as Num[];
            return <PinLabel key={i} o={o} k={k} p={{x: P(at[0], vars) * k, y: P(at[1], vars) * k}} text={q.text as string}
              sub={q.sub as string | undefined} color={(q.color as string) ?? look.text.subline?.color} side={q.side as 'l' | 'r'} />;
          }
          default:
            throw new Error(`unknown template ${s.template} (layer ${i})`);
        }
      })}
      {spec.frame && <SignatureFrame f={spec.frame} t={t} k={k} dur={spec.dur} />}
    </AbsoluteFill>
  );
};
