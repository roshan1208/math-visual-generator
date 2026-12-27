"""penny_double reel (REELS_PLANS #64, standalone winner sibling of paper_fold): "$1 million now, or 1 cent doubled?"
Day n's pile is 2^(n-1) cents (day 1 = 1 cent). Each day's pile is drawn at its TRUE volume as neatly stacked US-size
cents (19.05 mm across, 1.52 mm thick, square-packed stacks), so the picture never exaggerates:
  days 1-8    one stack on the kitchen table (1 -> 128 coins, 19.5 cm)
  days 9-14   stacks of 128 standing side by side (2 -> 64 stacks)
  days 15-21  a block on the table (16x8 stacks -> 32x32 stacks, then taller: 1.56 m on day 21)
  days 22-27  the kitchen floor fills (level = volume / free floor area); day 27 fills it to 4 cm under the ceiling
  days 28-29  it can't fit: the house bursts (no number claimed for the overflow)
  day 30      the payoff: day 30's pile stacked in ONE column, 816 km tall: the camera rides it up to orbit
The briefcase holds $1,000,000; the counter shows each day's pile alone (not a running total, said once on screen).

Writes, from one timeline (motion, counter, header and sound can't drift apart):
  three/src/shots/data/penny_double_tl.json   days, piles, room, events
  shots.json, frame.json, reel.json
Run: python make_spec.py && python ../../core/spec.py . check && python ../../core/spec.py . timeline"""
import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
OUT = ROOT / 'three/src/shots/data/penny_double_tl.json'
DUR = 20.0

COIN_D = 0.01905          # m, US cent diameter (US Mint)
COIN_T = 0.00152          # m, US cent thickness (US Mint)
CELL = COIN_D * COIN_D * COIN_T      # m^3 per coin, square-packed stacks (the neat, honest packing)
# the kitchen (m): floor 4.2 x 3.4, ceiling 2.8; base cabinets along the back wall 0.62 deep, 0.9 high (coins can't enter)
# and wall cabinets on the back wall's left (x -2.05..-0.5, y 1.55..2.35, 0.34 deep). The table top (0.05 m^3) is ignored, as are the counter props (kettle, bowl, plant: < 0.01 m^3).
ROOM = dict(w=4.2, d=3.4, h=2.8, cab_d=0.62, cab_h=0.9, table_h=0.75, up_x0=-2.05, up_x1=-0.5, up_y0=1.55, up_y1=2.35, up_d=0.34)
STACK = 128               # coins per stack from day 9 (a 19.5 cm stack)

# reel time of each day (s); the half-beat grid at 120 BPM. Fast through the laughable days, slower where the lead flips.
DAY_T = {1: 0.0, 2: 1.0}
for n in range(3, 15):
    DAY_T[n] = 1.0 + 0.5 * (n - 2)              # d14 = 7.0
for n in range(15, 20):
    DAY_T[n] = 7.0 + 0.25 * (n - 14)            # d19 = 8.25
DAY_T.update({20: 8.5, 21: 9.5, 22: 10.0, 23: 10.5, 24: 11.0, 25: 11.5, 26: 12.0, 27: 12.5, 28: 13.5, 29: 14.25, 30: 15.0})
EV = {'bet': 0.0, 'payoff': 15.0, 'why': 17.5}
CHIPS_HIDE = (2.5, 6.5)                         # chips hide only while the small print shows (<= 3 text items)
NOTE = (3.0, 6.0)                               # small print, once: each day's pile alone, not a running total


def cents(n):
    return 2 ** (n - 1)


def money(c):
    return f'${c // 100:,}.{c % 100:02d}'


def free_area(y):
    """free floor area (m^2) at height y: base cabinets below their top, wall cabinets between their bottom and top"""
    a = ROOM['w'] * ROOM['d']
    if y < ROOM['cab_h']:
        a -= ROOM['w'] * ROOM['cab_d']
    if ROOM['up_y0'] <= y < ROOM['up_y1']:
        a -= (ROOM['up_x1'] - ROOM['up_x0']) * ROOM['up_d']
    return a


def room_level(v):
    """coin level (m above the floor) holding volume v (m^3), integrating the free area up from the floor"""
    edges = sorted({0.0, ROOM['cab_h'], ROOM['up_y0'], ROOM['up_y1'], 50.0})
    for a, b in zip(edges, edges[1:]):
        cap = free_area((a + b) / 2) * (b - a)
        if v <= cap:
            return a + v / free_area((a + b) / 2)
        v -= cap
    raise ValueError('too much')


def pile(n):
    """day n's pile layout (all counts exact: cols_x * cols_z * per_stack == 2^(n-1) where it is a stack layout)"""
    c = cents(n)
    if n <= 8:
        return dict(kind='stack', nx=1, nz=1, per=c)
    if n <= 14:
        s = c // STACK                                # 2 .. 64 stacks
        nx = 2 ** ((s.bit_length()) // 2)             # 2x1, 2x2, 4x2, 4x4, 8x4, 8x8
        return dict(kind='stacks', nx=nx, nz=s // nx, per=STACK)
    if n <= 18:
        s = c // STACK                                # 128 .. 1024 stacks: 16x8, 16x16, 32x16, 32x32
        nx = 2 ** ((s.bit_length()) // 2)
        return dict(kind='block', nx=nx, nz=s // nx, per=STACK)
    if n <= 21:
        return dict(kind='block', nx=32, nz=32, per=c // 1024)     # taller: 256, 512, 1024 coins
    v = c * CELL
    if n <= 27:
        return dict(kind='room', level=room_level(v), vol=v)
    if n <= 29:
        return dict(kind='burst', vol=v)
    return dict(kind='column', height=c * COIN_T)


def fmt_km(m):
    return f'{m / 1000:,.0f} km'


def main():
    days = []
    for n in range(1, 31):
        p = pile(n)
        days.append(dict(n=n, t=DAY_T[n], cents=cents(n), money=money(cents(n)), **p))
    tl = {'ev': EV, 'dur': DUR, 'coin': {'d': COIN_D, 't': COIN_T}, 'room': ROOM, 'days': days, 'note': NOTE,
          'chips_hide': CHIPS_HIDE, 'stack': STACK, 'top_km': fmt_km(cents(30) * COIN_T)}
    OUT.write_text(json.dumps(tl, indent=0))

    counter = [[DAY_T[n], money(cents(n)), f'DAY {n}'] for n in range(1, 31)]
    frame = {
        'header': [[0.0, '$1 MILLION NOW,\nOR 1¢ DOUBLED?'], [DAY_T[27], 'DAY 27:\n*1¢* STILL LOSES'], [DAY_T[28], 'DAY 28:\n*1¢* PULLS AHEAD'], [EV['payoff'], '*1¢ DOUBLED*\nWINS!']],
        'counter': {'label': 'DAY 1', 'in': -1, 'out': DUR + 1, 'keys': counter},
        'chips': {'items': ['$1,000,000', '1¢ DOUBLED'], 'in': 0.0, 'hide': [list(CHIPS_HIDE)], 'out': EV['why'] - 0.35, 'win': 1, 'win_at': EV['payoff']},
        'type': {'font': "'Gill Sans Ultra Bold Condensed', 'Gill Sans MT', sans-serif", 'weight': 400, 'color': '#FFF8EC',
                 'accent': '#F08A4B', 'spacing': 1, 'plate': 'rgba(22,58,48,0.55)', 'entrance': 'rise'},
        'mark': True,
    }
    (HERE / 'frame.json').write_text(json.dumps(frame, indent=1, ensure_ascii=False), encoding='utf-8')

    # ---- sound: stride piano in F (oom-pah left hand), a right-hand run per doubling, coins that get heavier ----
    cuts = {'bet': [['logo_sting()', 0.9], ['coin_drop(1)', 0.8], ['page_flip(1)', 0.35]], '*': []}
    for n in range(2, 31):
        k = f'd{n}'
        row = [['page_flip(%d)' % n, 0.3 if n < 22 else 0.22], ['tick(%d, 1.4)' % (70 + n), 0.18]]
        if n <= 8:
            row += [['coin_clink(%d, %d, %.2f)' % (n, 3600 - 120 * n, 0.5 + 0.06 * n), 0.55]]
        elif n <= 14:
            row += [['shower(0.35, 0.5, %d, None, %d, %.2f)' % (20 + 6 * n, n, 1.1 - 0.02 * n), 0.5]]
        elif n <= 21:
            row += [['shower(0.4, 0.6, %d, None, %d, %.2f)' % (60 + 10 * n, n, 1.0 - 0.02 * n), 0.55],
                    ['kick(%d, %.2f)' % (n, 0.3 + 0.02 * n), 0.3]]
        elif n <= 27:
            row += [['shower(0.5, 0.8, 260, None, %d, %.2f)' % (n, 0.75 - 0.03 * (n - 22)), 0.7],
                    ['rumble(0.8, %d)' % n, 0.35 + 0.05 * (n - 22)], ['kick(%d, %.2f)' % (n, 0.6 + 0.05 * (n - 22)), 0.45]]
        cuts[k] = row
    cuts['d20'] += [['piano_chord([53, 56, 59], 0.6, 0.5, 20)', 0.35]]                 # the laughable day: a sour little stab
    cuts['d27'] += [['held_breath(1.0, 27)', 0.45]]
    cuts['d28'] = [['page_flip(28)', 0.25], ['cash_register(28)', 0.95], ['shower(1.0, 1.2, 460, 60, 28, 0.6)', 0.9],
                   ['kick(28, 1.0)', 0.7], ['rumble(1.2, 28)', 0.6], ['crack(28)', 0.6]]
    cuts['d29'] = [['page_flip(29)', 0.25], ['shower(0.8, 1.0, 380, None, 29, 0.55)', 0.9], ['kick(29, 1.0)', 0.75], ['rumble(1.0, 29)', 0.7],
                   ['crack(29)', 0.5]]
    cuts['payoff'] = [['page_flip(30)', 0.25], ['logo_chime()', 0.85], ['piano_chord([41, 53, 57, 60, 65, 69, 72], 4.5, 1.0, 30)', 0.9],
                      ['sub_drop(3.0)', 0.55], ['whoosh(1.4, 31, True)', 0.6], ['kick(30, 1.0)', 0.6]]
    cuts['why'] = [['bell(hz(77), 3.0)', 0.18], ['coin_clink(40, 4200, 0.8)', 0.4]]
    # stride left hand: bass on beats 1 and 3, a chord on 2 and 4; F - F - C7 - F per bar; it stops for the held day 27 breath
    bed = []
    prog = [(41, [57, 60, 65]), (36, [55, 58, 64]), (41, [57, 60, 65]), (36, [55, 58, 64]),
            (46, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 58, 64]), (41, [57, 60, 65])]
    b = 0
    t = 0.0
    while t < EV['payoff'] - 0.01:
        if not (DAY_T[27] <= t < DAY_T[28]):
            bass, chord = prog[(b // 4) % len(prog)]
            if b % 2 == 0:
                bed.append({'sound': f'piano({bass if b % 4 == 0 else bass + 7}, 0.45, 0.8, {b})', 'at': round(t, 3), 'gain': 0.22})
            else:
                bed.append({'sound': f'piano_chord({chord}, 0.25, 0.6, {b})', 'at': round(t, 3), 'gain': 0.13})
        b += 1
        t += 0.5
    # right hand: a bright rising run on each doubling (more notes as the pile grows), F major pentatonic
    pent = [65, 67, 69, 72, 74, 77, 79, 81, 84, 86, 89]
    for n in range(2, 30):
        if n == 28:
            continue
        m = min(6, 2 + n // 6)
        for j in range(m):
            bed.append({'sound': f'piano({pent[min(len(pent) - 1, j + n // 5)]}, 0.3, 0.55, {300 + 10 * n + j})',
                        'at': round(DAY_T[n] + 0.045 * j, 3), 'gain': 0.07})
    bed += [
        {'sound': 'pad([41, 48, 53, 57], 0, payoff, payoff + 0.5, 800, 0.022)', 'at': 0, 'gain': 1.0},
        {'sound': 'riser(2.0, 9, 0.9)', 'at': EV['payoff'] - 2.0, 'gain': 0.5},
        {'sound': 'cymbal_swell(2.5, 7)', 'at': EV['payoff'] - 0.1, 'gain': 0.45},
        {'sound': 'pad([41, 53, 57, 60, 65, 69], payoff, LONG, LONG, 1800, 0.05)', 'at': 0, 'gain': 1.0},
        # the hold: a lazy stride vamp in F, softer, until the end (no fade)
        {'sound': 'piano([41, 36][i % 2] + 12 * (i % 4 == 3), 0.5, 0.55, 500 + i)', 'every': ['payoff + 1.0', 'DUR - 0.3', '1.0'], 'gain': 0.16},
        {'sound': 'piano_chord([57, 60, 65], 0.3, 0.45, 600 + i)', 'every': ['payoff + 1.5', 'DUR - 0.3', '1.0'], 'gain': 0.09},
        {'sound': 'glass_tone(hz([77, 81, 84, 89][i % 4]), 2.0, 0.08)', 'every': ['payoff + 0.75', 'DUR - 0.6', '1.25'], 'gain': 0.06},
    ]
    sound = {'tail': 0.6, 'cuts': cuts, 'bed': bed,
             'master': {'a_reverb': [1.0, 0.1], 'b_reverb': [1.6, 0.16], 'a_drive': 1.15, 'b_drive': 1.2}}

    events = sorted([[DAY_T[1], 'bet']] + [[DAY_T[n], f'd{n}'] for n in range(2, 30)] + [[EV['payoff'], 'payoff'], [EV['why'], 'why']])
    spec = {
        'name': 'penny_double_reel', 'kind': 'reel', 'look': 'retro_kitchen',
        'about': '$1 million now, or 1 cent doubled for 30 days? Each day\'s pile at its true volume in a sunlit kitchen: one stack, '
                 'stacks, a block, the kitchen filled to the ceiling on day 27 (still losing), the house bursts on day 28 ($1,342,177.28), '
                 'day 30 = $5,368,709.12 stacked 816 km to orbit. REELS_PLANS #64, standalone.',
        'dur': DUR, 'bpm': 120.0, 'design': [1080, 1920], 'bg': '#EFE3CF',
        'beat_source': 'own 120 BPM grid (no trend sound)',
        'events': events, 'payoff': 'payoff', 'ranges': {}, 'vars': {}, 'hero_props': {},
        'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
        'shots': [{'template': 'hero:penny_double_reel', 'custom': 'three/src/shots/penny_double_reel.tsx',
                   'note': 'retro kitchen, wall calendar, briefcase of $1M; each day\'s pile at true volume; day 30 stacked to orbit', 'params': {}}],
        'sound': sound,
    }
    (HERE / 'shots.json').write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding='utf-8')
    (HERE / 'reel.json').write_text(json.dumps({'name': 'penny_double_reel', 'engine': 'remotion', 'comp': 'spec-shot', 'dur': DUR,
                                                'spec': 'shots.json', 'props': {},
                                                'remotion_flags': {'concurrency': '2', 'scale': '2', 'gl': 'angle'},
                                                # same windows as verify.py's check_safe, so core/preflight.py's scan agrees
                                                'safe_scenery': [[220, 300], [560, 1300]],
                                                'safe_floor': [[7.25, 8.75], [10.0, 10.5], [16.25, 20.0]]}, indent=1))
    for d in days:
        extra = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if k not in ('n', 't', 'cents', 'money')}
        print(f"day {d['n']:2d} t {d['t']:5.2f}  {d['money']:>16s}  {extra}")


if __name__ == '__main__':
    main()
