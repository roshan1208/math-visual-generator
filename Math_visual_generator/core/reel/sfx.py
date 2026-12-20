"""Designed sounds that reels kept re-writing in their audio.py (moved here verbatim from black_hole/reel/audio.py,
whose own copy is left untouched). Each returns a mono array (drone: a stereo buffer). Use them by name in a
shots.json "sound" score (core/reel/score.py) or import them in a custom audio.py.
"""
import numpy as np

from reel.synth import SR, bp, buffer, env, hp, hz, kick, lp, sub_drop, tick


def glass(seed, f0=2400.0, bright=1.0):
    """A small glassy click: a tick plus two short inharmonic partials."""
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((f0, 0.35, 14), (f0 * 2.76, 0.18, 22)))
    x = 0.6 * tick(seed, bright)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    return x + ring


def hit0():
    """Frame 0: a deep, wide impact (low thump + noise bloom)."""
    n = int(SR * 2.0)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-t / 0.05)) / SR) * env(n, 0.002, 0.9)
    bloom = lp(np.random.default_rng(3).normal(0, 1, n), 900) * env(n, 0.005, 0.6) * 0.5
    return body + bloom


def tape_stop():
    """A dry pitch-falling blip, like a record stopping (the "no" beat)."""
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    f = 520 * np.exp(-t / 0.08) + 60
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.18) * 0.8


def drop_hit():
    """The payoff drop: kick + sub drop + a bright crash."""
    n = int(SR * 3.5)
    x = np.zeros(n)
    x[:int(SR * 0.45)] += kick(77, 1.4)
    sd = sub_drop(3.5)
    x[:len(sd)] += 0.95 * sd
    crash = hp(np.random.default_rng(78).normal(0, 1, n), 4200) * env(n, 0.001, 1.1) * 0.35
    return x + crash


def drone(t0, t1, root=38, bend=None, total=None):
    """A slow, dark drone (detuned saws through a low-pass) from t0 to t1, as a stereo buffer `total` s long;
    bend = (a, b, semitones) glides the pitch down and back."""
    buf = buffer(total)
    tt = np.arange(len(buf)) / SR
    semis = np.zeros_like(tt)
    if bend:
        a, b, s = bend
        x = np.clip((tt - a) / (b - a), 0, 1)
        semis = s * np.sin(np.pi * x)
    f = hz(root) * 2 ** (semis / 12)
    ph = np.cumsum(f) / SR
    saw = sum(((ph * m + o) % 1.0) * 2 - 1 for m, o in ((1.0, 0.0), (1.004, 0.3), (0.996, 0.6), (2.0, 0.1)))
    sig = lp(saw * 0.25, 380)
    gate = np.clip((tt - t0) / 0.6, 0, 1) * np.clip((t1 - tt) / 0.3, 0, 1)
    buf += (sig * gate * 0.18)[:, None]
    return buf


# ---- added 2026-12-16 for bayes_test/reel_positive (opt-in; nothing above changed) ----

def heartbeat(power=1.0, seed=0):
    """Lub-dub: two soft, low chest thumps 0.17 s apart (the second quieter), no click on top."""
    n = int(SR * 0.7)
    x = np.zeros(n)
    for dt, a, f0 in ((0.0, 1.0, 58), (0.17, 0.62, 66)):
        m = int(SR * 0.4)
        t = np.arange(m) / SR
        thump = np.sin(2 * np.pi * np.cumsum(f0 + 40 * np.exp(-t / 0.02)) / SR) * env(m, 0.004, 0.09)
        i = int(SR * dt)
        x[i:i + m] += a * thump[:n - i]
    return lp(np.tanh(1.8 * x * power) / np.tanh(1.8), 260)


def timer_tick(seed, bright=1.0):
    """A kitchen-timer tick: a dry plastic click with a tiny resonant body."""
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    click = tick(seed, 1.3 * bright)
    body = np.sin(2 * np.pi * 2350 * bright * t) * np.exp(-t * 90) * 0.35
    return np.pad(click, (0, n - len(click))) + body


def murmur(secs, seed=0):
    """A crowd murmur: many overlapping voices = speech-band noise with a slow syllable-rate wobble, fading in and
    out over secs (place it under a crowd shot)."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for _ in range(14):                                  # 14 'voices', each a formant band with its own rhythm
        lo = r.uniform(250, 700)
        band = bp(r.normal(0, 1, n), lo, lo * r.uniform(1.8, 2.6))
        rate, ph = r.uniform(2.5, 5.0), r.uniform(0, 6.28)
        x += band * (0.55 + 0.45 * np.sin(2 * np.pi * rate * t + ph) ** 2)
    fade = np.sin(np.pi * np.clip(t / secs, 0, 1)) ** 0.7
    return lp(x, 1600) * fade / 14 ** 0.5


# ---- game-show voices (monty_hall v2 reel, 2026-12-16) ----

def door_slam(seed, pitch=1.0, power=1.0):
    """A heavy wooden door flung open against its stop: low body thump, a woody knock, a latch rattle.
    pitch scales every frequency (the cascade climbs from 1.0 to ~1.7)."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    f = (62 + 90 * np.exp(-t / 0.025)) * pitch
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.13)
    knock = bp(r.normal(0, 1, n), 180 * pitch, 1400 * pitch) * env(n, 0.0005, 0.045)
    wood = sum(a * np.sin(2 * np.pi * fr * pitch * t) * np.exp(-t * d) for fr, a, d in ((210, 0.5, 30), (395, 0.3, 42), (730, 0.15, 60)))
    rattle = np.zeros(n)
    for k in range(3):
        o = int(SR * (0.05 + 0.03 * k + 0.01 * r.random()))
        c = tick(seed * 7 + k, 1.4 * pitch) * (0.5 / (k + 1))
        rattle[o:o + len(c)] += c
    return np.tanh(1.5 * power * (body + 0.9 * knock + 0.5 * wood + rattle)) / np.tanh(1.5)


def crowd_ooh(secs=2.4, seed=0):
    """A studio audience's rising "ooooh": ~28 voices, glide up then sag, filtered to an O vowel."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.arange(n) / n
    x = np.zeros(n)
    for v in range(28):
        f0 = 150 + 190 * r.random()
        glide = 1 + 0.18 * np.sin(np.pi * np.minimum(1, k * 1.6)) - 0.08 * k
        vib = 1 + 0.012 * np.sin(2 * np.pi * (4.5 + r.random()) * np.arange(n) / SR + r.random() * 6)
        ph = np.cumsum(f0 * glide * vib) / SR + r.random()
        start = int(SR * 0.12 * r.random())
        saw = np.zeros(n)
        saw[start:] = (((ph[start:]) % 1.0) * 2 - 1)
        x += saw
    o = bp(x, 330, 560, 2) + 0.55 * bp(x, 680, 980, 2) + 0.06 * bp(r.normal(0, 1, n) * 4, 500, 3000)
    shape = np.minimum(1, k / 0.15) * np.exp(-np.maximum(0, k - 0.35) * 2.6)
    return o * shape * 0.05


def applause(secs=3.5, seed=0, density=60):
    """Studio applause + a few whoops-free cheers: dense random hand claps (filtered noise bursts), swelling then easing."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(density * secs)
    clap_n = int(SR * 0.03)
    for _ in range(m * 6):
        o = int(r.random() * (n - clap_n))
        lo = 700 + 1600 * r.random()
        c = bp(r.normal(0, 1, clap_n), lo, lo * 3.2, 2) * env(clap_n, 0.0005, 0.006 + 0.006 * r.random())
        x[o:o + clap_n] += c * (0.4 + 0.6 * r.random())
    k = np.arange(n) / n
    return x * np.minimum(1, k / 0.08) * np.exp(-np.maximum(0, k - 0.3) * 1.8) * 0.5


def brass(notes, dur=2.5, attack=0.03, bright=1.0, seed=0):
    """A brass section chord (MIDI notes): detuned saws through a filter that blats open on the attack, slight vibrato."""
    r = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for nn in notes:
        for d in (-0.06, 0.0, 0.07):
            f = hz(nn + d) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + r.random() * 6) * np.minimum(1, t / 0.4))
            ph = np.cumsum(f) / SR + r.random()
            x += ((ph % 1.0) * 2 - 1) / len(notes)
    # filter sweep: bright blat on the attack, settling darker; done as a crossfade of two low-passes
    open_ = np.exp(-t / 0.18)
    x = lp(x, 1400 * bright) * (1 - open_) + lp(x, 4200 * bright) * open_
    a = np.minimum(1, t / attack)
    rel = np.exp(-np.maximum(0, t - dur * 0.55) / (dur * 0.25))
    return np.tanh(1.3 * x * a * rel) * 0.6


def tv_on(seed=0):
    """A TV switching on: a soft thump, a burst of static fizz settling fast, and the faint high whine of the panel."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum(55 + 60 * np.exp(-t / 0.03)) / SR) * env(n, 0.001, 0.18)
    fizz = hp(r.normal(0, 1, n), 2500) * (np.exp(-t / 0.12) * 0.55 + 0.04 * np.exp(-t / 0.9))
    whine = np.sin(2 * np.pi * 7800 * t) * 0.025 * np.minimum(1, t / 0.05) * np.exp(-t / 0.8)
    return thump + fizz + whine


def crt_thunk(seed=0):
    """A screen's picture being swapped: a dull low thunk with a short electrical crackle."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / 0.02)) / SR) * env(n, 0.001, 0.25)
    crackle = bp(r.normal(0, 1, n) * (r.random(n) < 0.04), 1500, 6000) * np.exp(-t / 0.08) * 2.5
    return lp(body, 600) + crackle


def ratchet(seed=0, clicks=7, span=0.32, pitch=1.0):
    """A tape measure's blade running in: a quick run of small metal clicks, slowing at the end."""
    r = np.random.default_rng(seed)
    n = int(SR * (span + 0.15))
    x = np.zeros(n)
    for i in range(clicks):
        o = int(SR * span * (i / clicks) ** 1.4)
        c = tick(seed * 31 + i, 1.6) * (0.5 + 0.5 * r.random())
        ring = np.sin(2 * np.pi * 3100 * pitch * np.arange(len(c)) / SR) * np.exp(-np.arange(len(c)) / (SR * 0.01)) * 0.4
        c = c + ring
        x[o:o + len(c)] += c[: n - o]
    return x


def hum(secs, seed=0):
    """Mains hum of a room at night: 60 Hz and its harmonics, very low, with a slight shimmer."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((60, 0.5, 0), (120, 0.35, 1.1), (180, 0.18, 2.3), (240, 0.08, 0.4)))
    return x * (1 + 0.15 * np.sin(2 * np.pi * 0.3 * t)) * np.minimum(1, t / 0.5)


# ---- added 2026-12-18 for reels/orange_stack (opt-in; nothing above changed) ----
def marble(seed, pitch=1.0, power=1.0):
    """A glass marble clack: a hard click with three short glassy partials."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.14)
    t = np.arange(n) / SR
    f = (2700 + 900 * r.random()) * pitch
    ring = sum(a * np.sin(2 * np.pi * f * m * t + r.random() * 6.28) * np.exp(-t * d)
               for m, a, d in ((1.0, 0.5, 55), (2.31, 0.26, 85), (3.93, 0.12, 130)))
    click = bp(r.normal(0, 1, n), 2500, 9500) * env(n, 0.0002, 0.0025)
    return (0.8 * click + ring) * power


def patter(t0, t1, total, rate, seed=0, gain=1.0, pitch=1.0):
    """Marbles pouring, as a stereo buffer `total` s long: clacks between t0 and t1 at rate(u) per second
    (u = 0..1 across the pour), each a random pitch, level and pan, over the hiss of the far ones."""
    from reel.synth import place
    buf = buffer(total)
    r = np.random.default_rng(seed)
    t = t0
    while True:
        u = (t - t0) / (t1 - t0)
        t += r.exponential(1.0 / max(rate(min(max(u, 0.0), 1.0)), 1e-3))
        if t >= t1:
            break
        x = marble(int(r.integers(1 << 30)), pitch * (0.75 + 0.55 * r.random()), 0.2 + 0.8 * r.random() ** 2)
        place(buf, x, t, gain * 0.3, pan=float(r.uniform(-0.8, 0.8)))
    tt = np.arange(len(buf)) / SR
    m = (tt >= t0) & (tt < t1)
    shape = np.zeros(len(tt))
    shape[m] = np.array([rate((x - t0) / (t1 - t0)) for x in tt[m][::480]]).repeat(480)[: m.sum()]
    shape = lp(shape / max(shape.max(), 1e-9), 8)
    hiss = bp(r.normal(0, 1, len(tt)), 2500, 8000) * shape * 0.05 * gain
    buf += np.stack([hiss, np.roll(hiss, 240)], 1)
    return buf


def rumble(secs=1.8, seed=0):
    """A low ground rumble that swells and settles (things shifting into place)."""
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = lp(np.random.default_rng(seed).normal(0, 1, n), 110, 4) * 6
    return np.tanh(x * np.sin(np.pi * k ** 0.6) ** 1.2)


def zipper(secs=1.5, n=90, p0=0.7, p1=1.6, seed=0):
    """A fast run of marble clicks rising in pitch (rows snapping into place, bottom to top)."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(SR * (secs + 0.2)))
    for i in range(n):
        u = i / n
        x = marble(seed * 977 + i, p0 + (p1 - p0) * u, 0.5 + 0.5 * r.random())
        o = int(SR * secs * u ** 0.9)
        out[o:o + len(x)] += x[: len(out) - o]
    return out


def glug(seed=0, f0=180.0):
    """One bubble in a thick liquid: a short rising sine blip."""
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    f = f0 * (1 + 2.2 * t / 0.12) * (0.8 + 0.4 * np.random.default_rng(seed).random())
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.035)


def molten(secs, seed=0):
    """A heavy molten pour: a dark roar with bubbling glugs, swelling as it goes."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = lp(r.normal(0, 1, n), 520, 2) * 0.5 * (0.4 + 0.6 * k) * np.minimum(1, k * 8)
    for _ in range(int(secs * 14)):
        o = int(r.random() * (n - SR * 0.12))
        g = glug(int(r.integers(1 << 30)), 140 + 160 * r.random())
        x[o:o + len(g)] += g * (0.25 + 0.35 * r.random())
    return x


def sizzle(secs=1.2, seed=0):
    """Something very hot melting: a bright hiss with crackles, fading."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = hp(r.normal(0, 1, n), 4500) * 0.12 * env(n, 0.05, secs * 0.45)
    cr = (r.random(n) < 120 / SR) * r.normal(0, 1, n) * 0.7
    return x + hp(cr, 2000) * env(n, 0.02, secs * 0.5)


def organ(notes, dur, attack=0.08, gain=1.0):
    """A full brass-organ chord (drawbar partials, gentle chorus) held for dur s with no fade-out to silence."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for nn in notes:
        f = hz(nn)
        for h, a in ((1, 1.0), (2, 0.6), (3, 0.35), (4, 0.25), (6, 0.12), (8, 0.08)):
            x += a * (np.sin(2 * np.pi * f * h * t) + 0.5 * np.sin(2 * np.pi * f * h * 1.003 * t + 1.0))
    x = lp(x, 2600) * np.minimum(1, t / attack) * (1 - 0.25 * np.minimum(1, t / dur))
    return x * gain / (len(notes) * 3)


def drain_roar(secs, seed=0, f0=2600.0, f1=380.0):
    """A sea draining away: a wide rushing roar whose brightness falls from f0 to f1 Hz while it swells and settles,
    over a low surge. Mono; place it with a pan or duplicate it for width."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    noise = r.normal(0, 1, n)
    out = np.zeros(n)
    # four overlapping bands, each a step lower, faded in turn: the roar sinks as the water does
    for i in range(4):
        c = f0 * (f1 / f0) ** (i / 3)
        w = np.exp(-((k - i / 3) ** 2) / 0.09)
        out += bp(noise, c * 0.55, c * 1.6) * w
    surge = lp(r.normal(0, 1, n), 90, 3) * 4
    shape = np.sin(np.pi * np.minimum(1, k * 1.15) ** 0.55) ** 1.3
    return np.tanh((out * 0.6 + surge * 0.5) * shape)


def gulp(seed=0, f0=95.0, secs=0.6):
    """A huge deep gulp (a mass of water closing into a ball): a falling low sine with a bubbly throat and a thump."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = f0 * (1.9 - 0.9 * np.minimum(1, t / (secs * 0.5)))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.006, secs * 0.35)
    r = np.random.default_rng(seed)
    throat = bp(r.normal(0, 1, n), 180, 900) * env(n, 0.002, 0.09) * 0.35
    out = body + throat
    for j in range(5):
        o = int(SR * (0.02 + 0.05 * j))
        g = glug(seed * 31 + j, 110 + 50 * r.random())
        out[o:o + len(g)] += g * 0.3
    return out


def drip(seed=0, f=1400.0):
    """One water droplet: a tiny click into a bubble that chirps upward in pitch."""
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    ff = f * (0.85 + 0.3 * r.random()) * (1 + 1.4 * (t / 0.16) ** 0.7)
    tone = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 32)
    click = hp(r.normal(0, 1, n), 4000) * env(n, 0.0002, 0.0015) * 0.4
    return tone + click


def glass_tone(freq, dur=2.8, attack=0.05):
    """A clean glass-harmonica tone: near-pure partials with a soft attack, a slow shimmer and a long ring."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    trem = 1 + 0.06 * np.sin(2 * np.pi * 5.2 * t)
    x = sum(a * np.sin(2 * np.pi * freq * m * t) for m, a in ((1, 1.0), (2, 0.28), (3, 0.09), (4.02, 0.04)))
    e = np.minimum(1, t / attack) * np.exp(-t * (2.2 / dur))
    return x * e * trem * 0.5


def steelpan(freq, dur=1.6, bright=1.0):
    """A steel-pan note: a sharp mallet tick into the pan's slightly stretched partials (1, 2, 3.01, 4.03), the
    upper ones dying fast so the note blooms then mellows."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * freq * m * t + m) * np.exp(-t * d)
            for m, a, d in ((1, 1.0, 2.2), (2, 0.55 * bright, 4.5), (3.01, 0.22 * bright, 8.0), (4.03, 0.12 * bright, 12.0)))
    x *= np.minimum(1, t / 0.002) * (1 + 0.04 * np.sin(2 * np.pi * 6.5 * t))
    mallet = hp(np.random.default_rng(int(freq)).normal(0, 1, n), 3000) * env(n, 0.0003, 0.004) * 0.25
    return (x + mallet) * 0.45


def plunge(size=1.0, seed=0):
    """A body hitting deep water: a low thud (deeper for bigger bodies), the splash's white-noise crown, and the
    air pocket's rumble closing; size 0.3 (Mercury) .. 3 (Jupiter, Saturn)."""
    secs = 1.2 + 0.5 * size
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f0 = 70 / size ** 0.35
    thud = np.sin(2 * np.pi * np.cumsum(f0 + 110 * np.exp(-t / 0.04)) / SR) * env(n, 0.002, 0.18 + 0.12 * size)
    crown = bp(r.normal(0, 1, n), 900, 7000) * env(n, 0.008, 0.16 + 0.12 * size) * 0.55
    spray = hp(r.normal(0, 1, n), 5000) * env(n, 0.03, 0.35 + 0.2 * size) * 0.18
    cav = lp(r.normal(0, 1, n), 240, 3) * env(n, 0.05, 0.3 + 0.2 * size) * 1.2
    slap = hp(r.normal(0, 1, n), 3500) * env(n, 0.0002, 0.004) * 0.9      # the surface slap: a sharp onset on the hit
    return thud * 1.1 + crown + spray + cav + slap


def bubbles(secs=1.5, rate=18, seed=0, f0=240.0):
    """A train of rising bubbles (glugs) thinning out as they climb away."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n)
    m = int(secs * rate)
    for j in range(m):
        o = int(SR * secs * (j / m) ** 1.6 * 0.9)
        g = glug(int(r.integers(1 << 30)), f0 * (0.7 + 0.9 * r.random()))
        x[o:o + len(g)] += g[:max(0, n - o)] * (0.5 - 0.35 * j / m)
    return x


def held_breath(secs=1.4, seed=0):
    """A held breath: a soft rising inhale (breathy noise) that stops dead."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = bp(r.normal(0, 1, n), 600, 2600) * (k ** 1.6) * 0.25
    x[-int(SR * 0.02):] *= np.linspace(1, 0, int(SR * 0.02))
    return x


def bloop(f0=330.0, secs=0.45):
    """Something buoyant breaking the surface: a round, bright sine that glides up an octave and a fifth."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = f0 * (1 + 2.0 * (1 - np.exp(-t / 0.08)))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(n, 0.004, 0.16) * 0.7


# ---- the signature frame's sound logo (REEL_CARD "Signature frame", 2026-12-20): the SAME in every reel ----
def logo_sting():
    """Frame 0: a short bright zap up into a struck gold bell (the bolt-N), over a soft low thump. ~1.4 s."""
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    zap = np.sin(2 * np.pi * np.cumsum(900 + 2600 * np.minimum(1, t / 0.07)) / SR) * env(n, 0.001, 0.05) * 0.35
    bellp = sum(a * np.sin(2 * np.pi * hz(88) * m * t) * np.exp(-t * d) for m, a, d in ((1, 0.6, 3.2), (2.0, 0.25, 5), (2.76, 0.18, 7), (5.4, 0.06, 10)))
    bellp = np.concatenate([np.zeros(int(SR * 0.05)), bellp[:n - int(SR * 0.05)]])
    thump = np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-t / 0.04)) / SR) * env(n, 0.002, 0.25) * 0.8
    return zap + 0.55 * bellp + thump


def logo_chime():
    """The payoff: three bell strikes rising to an open A (A5, E6, A6), no third, so it sits over any key's landing."""
    n = int(SR * 3.2)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, (m, g) in enumerate(((81, 0.55), (88, 0.5), (93, 0.6))):
        s = int(SR * 0.07 * i)
        tt = t[:n - s]
        b = sum(a * np.sin(2 * np.pi * hz(m) * k * tt) * np.exp(-tt * d) for k, a, d in ((1, 1, 1.3), (2.0, 0.4, 2.2), (2.76, 0.22, 3.2), (5.4, 0.07, 6)))
        out[s:] += g * b * np.minimum(1, tt / 0.002)
    return out * 0.6


# ---- iss_falling: mission control ----
def quindar(high=True, secs=0.25):
    """NASA's Quindar tone (2525 Hz opens a transmission, 2475 Hz closes it): a pure beep with soft edges."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    f = 2525.0 if high else 2475.0
    e = np.minimum(1, t / 0.006) * np.minimum(1, (secs - t) / 0.01)
    return np.sin(2 * np.pi * f * t) * e * 0.35


def fan_hum(secs, seed=0):
    """A spacecraft cabin: steady broadband fan noise with a soft 120 Hz electrical hum."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    fan = lp(r.normal(0, 1, n), 1800) * 0.18 + bp(r.normal(0, 1, n), 300, 700) * 0.12
    return fan + 0.05 * np.sin(2 * np.pi * 120 * t) + 0.02 * np.sin(2 * np.pi * 240 * t)


def lift_whine(secs, f0=110.0, f1=330.0, curve=None):
    """An electric lift motor: a whine with harmonics gliding f0 -> f1 (curve: array 0..1 per sample, default linear)."""
    n = int(SR * secs)
    k = np.linspace(0, 1, n) if curve is None else curve
    f = f0 * (f1 / f0) ** k
    ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * ph * h) / h ** 1.4 for h in (1, 2, 3, 5))
    e = np.minimum(1, np.arange(n) / (SR * 0.4)) * np.minimum(1, (n - np.arange(n)) / (SR * 0.25))
    return lp(x, 2400) * e * 0.18


def doppler(secs=2.0, seed=0, f_hi=1400.0, f_lo=420.0):
    """A pass-by: a tone + air band that swells to the middle and drops in pitch as it goes past."""
    n = int(SR * secs)
    k = np.linspace(-1, 1, n)
    f = f_lo + (f_hi - f_lo) * (1 - np.tanh(k * 3.2)) / 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    r = np.random.default_rng(seed)
    noise = bp(r.normal(0, 1, n), 600, 5000)
    sw = 1 / (1 + (k * 4.0) ** 2)
    return (0.35 * tone + 0.6 * noise) * sw


def apple_thud(seed=0):
    """An apple landing on grass: a dull low knock and a short grass rustle."""
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    knock = np.sin(2 * np.pi * np.cumsum(140 + 120 * np.exp(-t / 0.01)) / SR) * env(n, 0.001, 0.06)
    rustle = bp(np.random.default_rng(seed).normal(0, 1, n), 1500, 7000) * env(n, 0.002, 0.08) * 0.35
    return knock + rustle
