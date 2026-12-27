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


# ---- pizza_size reel (2026-12-22): a trattoria bed and kitchen sounds ----
def mandolin(freq, dur=1.0, rate=12.0, bright=1.0, seed=0):
    """A mandolin tremolo on one note (a doubled course, two strings a few cents apart): fast picked re-strikes at
    `rate` per second, each a bright steel pluck; swells in and rings out at the end."""
    r = np.random.default_rng(seed)
    n = int(SR * (dur + 0.4))
    t = np.arange(n) / SR
    out = np.zeros(n)
    m = int(SR * 0.35)
    tt = np.arange(m) / SR
    for k in range(int(dur * rate)):
        o = int(SR * (k / rate + 0.004 * r.random()))
        f = freq * (1 + (0.0025 if k % 2 else -0.0025))
        x = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.1 * np.exp(-tt * (9 + 4 * h / bright)) for h in range(1, 9))
        x *= np.minimum(1, tt / 0.0015) * (0.75 + 0.25 * r.random()) * (1.0 if k % 2 == 0 else 0.8)
        out[o:o + m] += x[: n - o]
    sw = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - dur) / 0.12)
    return 0.35 * out * sw


def accordion(notes, t0, t1, dur, gain=0.05, cutoff=2200):
    """An accordion chord between t0 and t1 (MIDI notes) in a buffer dur long: two reeds per note detuned a few cents
    (the musette beat), a reedy pulse wave through a soft low-pass, and a bellows swell on each 2 s bar."""
    tt = np.arange(int(SR * dur)) / SR
    m = (tt >= t0) & (tt < t1)
    x = np.zeros(len(tt))
    for nn in notes:
        for d in (-0.08, 0.08):
            ph = (hz(nn + d) * tt[m]) % 1.0
            x[m] += (ph < 0.3).astype(float) - 0.3
    a = np.clip((tt - t0) / 0.15, 0, 1) * np.clip((t1 - tt) / 0.25, 0, 1)
    bellows = 0.8 + 0.2 * np.sin(np.pi * ((tt - t0) % 2.0) / 2.0)
    return lp(x * a * bellows, cutoff) * gain / max(1, len(notes)) * 3


def cutter(secs=0.6, seed=0):
    """A pizza-cutter wheel rolling through crust: a steel whir (bearing hum + a ringing blade) over a crunchy roll."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    k = t / secs
    sh = np.sin(np.pi * np.clip(k, 0, 1)) ** 0.5
    crunch = bp(r.normal(0, 1, n), 900, 5200) * (0.5 + 0.5 * (r.random(n) < 0.05))
    whir = np.sin(2 * np.pi * np.cumsum(1900 + 500 * k) / SR) * 0.18 + np.sin(2 * np.pi * np.cumsum(95 + 40 * k) / SR) * 0.25
    return np.tanh(1.4 * (0.6 * crunch + whir) * sh) * 0.7


def oven_clunk(seed=0):
    """A pizza-oven door dropping open: a heavy steel clunk, a short ring, a breath of fire."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t / 0.02)) / SR) * env(n, 0.001, 0.12)
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((520, 0.25, 9), (1310, 0.12, 14), (2270, 0.06, 20)))
    clank = bp(r.normal(0, 1, n), 1500, 7000) * env(n, 0.0005, 0.02)
    fire = lp(r.normal(0, 1, n), 700, 2) * np.sin(np.pi * np.clip(t / 0.85, 0, 1)) * 0.5
    return np.tanh(1.3 * (body + ring + 0.6 * clank + fire)) / np.tanh(1.3)


def tile_tap(seed=0, pitch=1.0):
    """A pizza square landing: a soft doughy pat with a little crisp crust tick (pitch rises through a pour)."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    pat = np.sin(2 * np.pi * np.cumsum(160 * pitch + 220 * pitch * np.exp(-t / 0.008)) / SR) * env(n, 0.001, 0.025)
    crisp = bp(r.normal(0, 1, n), 2500 * pitch, 9000, 2) * env(n, 0.0005, 0.006)
    return 0.8 * pat + 0.5 * crisp


# ---- benford reel (mint funk): coin press, tuned coin clinks, coin showers, slap bass, claps ----
def press_chunk(seed=0, power=1.0):
    """A coin press striking: a heavy low thump, a bright steel clank on top and a short hydraulic hiss after."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.7)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum(52 + 140 * np.exp(-t / 0.02)) / SR) * env(n, 0.001, 0.12)
    clank = sum(a * np.sin(2 * np.pi * f * t + r.random() * 6.28) * np.exp(-t * d)
                for f, a, d in ((1180, 0.28, 22), (2730, 0.18, 30), (4410, 0.1, 45), (6290, 0.05, 60)))
    click = bp(r.normal(0, 1, n), 1800, 9000) * env(n, 0.0003, 0.004)
    hiss = bp(r.normal(0, 1, n), 3500, 11000) * np.clip((t - 0.08) / 0.03, 0, 1) * np.exp(-np.maximum(0, t - 0.08) / 0.09) * 0.16
    return np.tanh(1.4 * (thump + clank + 0.7 * click + hiss) * power) / np.tanh(1.4)


def coin_clink(seed=0, f0=3200.0, power=1.0):
    """A coin landing on coins: a hard tick and the inharmonic ring of a small metal disc (pitch per tube)."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    f = f0 * (0.97 + 0.06 * r.random())
    ring = sum(a * np.sin(2 * np.pi * f * m * t + r.random() * 6.28) * np.exp(-t * d)
               for m, a, d in ((1.0, 0.5, 16), (1.59, 0.3, 22), (2.14, 0.2, 30), (2.65, 0.12, 40)))
    click = bp(r.normal(0, 1, n), 3000, 11000) * env(n, 0.0002, 0.002)
    return (0.7 * click + ring) * power


def coin_shower(t0, t1, total, rate, seed=0, gain=1.0, pitch=1.0):
    """Coins pouring, as a stereo buffer `total` s long: clinks between t0 and t1 at rate(u) per second (u = 0..1),
    random pitch, level and pan, over a metallic hiss that follows the rate (a jackpot tray, a coin chute)."""
    from reel.synth import place
    buf = buffer(total)
    r = np.random.default_rng(seed)
    t = t0
    while True:
        u = (t - t0) / (t1 - t0)
        t += r.exponential(1.0 / max(rate(min(max(u, 0.0), 1.0)), 1e-3))
        if t >= t1:
            break
        x = coin_clink(int(r.integers(1 << 30)), pitch * (2300 + 2600 * r.random()), 0.15 + 0.85 * r.random() ** 2)
        place(buf, x, t, gain * 0.22, pan=float(r.uniform(-0.85, 0.85)))
    tt = np.arange(len(buf)) / SR
    m = (tt >= t0) & (tt < t1)
    shape = np.zeros(len(tt))
    shape[m] = np.array([rate((x - t0) / (t1 - t0)) for x in tt[m][::480]]).repeat(480)[: m.sum()]
    shape = lp(shape / max(shape.max(), 1e-9), 8)
    hiss = bp(r.normal(0, 1, len(tt)), 4000, 12000) * shape * 0.06 * gain
    buf += np.stack([hiss, np.roll(hiss, 300)], 1)
    return buf


def slap(freq, dur=0.35, bright=1.0):
    """Slap bass: a plucked low string with a bright percussive pop on the attack."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * h * t) / h ** 1.1 * np.exp(-t * (5 + 4 * h / bright)) for h in range(1, 10))
    pop = bp(np.random.default_rng(int(freq)).normal(0, 1, n), 1200, 5000) * env(n, 0.0003, 0.006) * 0.6
    return np.tanh(1.8 * (x * np.minimum(1, t / 0.002) + pop)) / np.tanh(1.8)


def clap(seed=0):
    """A hand clap: three quick noise bursts and a short tail."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for dt in (0.0, 0.011, 0.023):
        x += np.where(t >= dt, np.exp(-np.maximum(0, t - dt) / 0.004), 0)
    x += 0.5 * np.exp(-t / 0.06)
    return bp(r.normal(0, 1, n), 900, 6000) * x


# ---- jump_space reel (2026-12-26): a spacewalk heard from inside the suit ----
def regolith_crunch(seed=0, power=1.0):
    """A boot pushing off (or landing on) dry regolith, heard through the suit: no air outside, so it is the body's
    thump plus a muffled gritty crunch (low-passed grains), short and dry."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / 0.012)) / SR) * env(n, 0.002, 0.09) * power
    grains = np.zeros(n)
    for _ in range(int(40 * power) + 10):
        i = int(min(n - 400, abs(r.normal(0, 0.035)) * SR))
        grains[i:i + 400] += r.normal(0, 1, 400) * np.exp(-np.arange(400) / 60) * r.uniform(0.3, 1.0)
    return thump + 0.35 * lp(bp(grains, 250, 2400), 1400) * power


def suit_breath(secs=1.4, seed=0):
    """One slow breath inside a helmet: a soft filtered inhale that swells and falls, close and intimate."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    shape = np.sin(np.pi * k) ** 1.6 * (0.7 + 0.3 * np.sin(2 * np.pi * k * 2.2 + seed))
    return bp(r.normal(0, 1, n), 500, 2600) * shape * 0.5


# ---- australia_moon voices (add this reel's new voices directly below this line) ----

def didge(secs, f0=73.42, seed=0, pulse=2.0, depth=1.0):
    """A synthesized didgeridoo drone: a lip-buzz pulse train (jittered, with a soft vocal growl) through three resonant
    formants whose centre sweeps slowly and pulses 'wah' on the beat (circular breathing). Mono, secs long."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    jit = 1 + 0.004 * np.sin(2 * np.pi * 5.3 * t + r.uniform(0, 6)) + 0.002 * r.normal(0, 1, n).cumsum() / np.sqrt(np.arange(1, n + 1))
    ph = np.cumsum(f0 * jit) / SR
    buzz = sum(np.sin(2 * np.pi * h * ph) / h ** 0.9 for h in range(1, 28))
    buzz += 0.25 * np.sin(2 * np.pi * 0.5 * ph) * (1 + np.sin(2 * np.pi * 0.11 * t))        # the growl an octave down
    wah = 0.5 + 0.5 * np.sin(2 * np.pi * t * pulse / 2) ** 2
    out = np.zeros(n)
    blk = 2400
    for i in range(0, n, blk):
        j = min(n, i + blk)
        w = wah[i:j].mean() * depth
        for lo, hi, g in ((180 + 220 * w, 420 + 380 * w, 1.0), (900 + 500 * w, 1400 + 700 * w, 0.45), (2100, 2900, 0.12)):
            seg = buzz[max(0, i - 1200):j]
            out[i:j] += g * bp(seg, lo, hi)[-(j - i):]
    return out * env(n, 0.25, 0.4) * 0.35


def clapstick(seed=0, pitch=1.0, power=1.0):
    """Two hardwood clapsticks struck together: a bright click and two short woody resonances."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * 1880 * pitch * t) * np.exp(-t / 0.018) + 0.6 * np.sin(2 * np.pi * 2930 * pitch * t) * np.exp(-t / 0.011)
            + 0.25 * np.sin(2 * np.pi * 4650 * pitch * t) * np.exp(-t / 0.006))
    click = hp(r.normal(0, 1, n), 2500) * np.exp(-t / 0.0025)
    return (tone + 0.5 * click) * np.minimum(1, t / 0.0004) * power


def kalimba(freq, dur=1.4, bright=1.0):
    """A thumb-piano tine: a warm fundamental, the tine's inharmonic overtones (x5.4, x13.3) dying fast, a little buzz."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.6) + 0.18 * bright * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 22)
         + 0.06 * bright * np.sin(2 * np.pi * freq * 13.3 * t) * np.exp(-t * 45) + 0.05 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 5))
    return x * np.minimum(1, t / 0.0015)


def moon_thud(seed=0, power=1.0):
    """A huge soft mass settling: a sub thump that bends down, a dull felt knock and a short low rumble tail."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.6)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-t / 0.05)) / SR) * env(n, 0.003, 0.5)
    knock = lp(r.normal(0, 1, n), 420) * np.exp(-t / 0.05) * 1.8
    tail = lp(r.normal(0, 1, n), 160) * np.exp(-t / 0.45) * 0.8
    return (sub + knock + tail) * power


# ---- betelgeuse_suns voices (add this reel's new voices directly below this line) ----
def bg_cello(freq, dur=0.6, bright=1.0):
    """A bowed low string: a band-limited saw with a slow bow attack, a little vibrato and bow hiss, body formants."""
    n = int(SR * (dur + 0.35))
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t / 0.25)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    saw = sum(np.sin(m * ph) / m for m in range(1, 14) if m * freq < 5000)
    shape = np.minimum(1, t / 0.07) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.12))
    bow = bp(np.random.default_rng(int(freq)).normal(0, 1, n), 1500, 4000) * 0.04
    body = lp(saw, 700 + 900 * bright) + 0.35 * bp(saw, 250, 600)
    return (body + bow) * shape * 0.32


def bg_choir(notes, t0, t1, dur, gain=0.05):
    """A slow formant choir pad ("ahh": formants ~800 / 1150 / 2900 Hz) of detuned saws, between t0 and t1."""
    n = int(SR * dur)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for nn in notes:
        for det in (-0.006, 0.0, 0.0055):
            ph = 2 * np.pi * np.cumsum(np.full(n, hz(nn) * (1 + det)) * (1 + 0.003 * np.sin(2 * np.pi * (4.6 + det * 100) * tt))) / SR
            x += sum(np.sin(m * ph) / m for m in range(1, 24) if m * hz(nn) < 7000)
    v = bp(x, 650, 950) + 0.7 * bp(x, 1000, 1300) + 0.25 * bp(x, 2600, 3200)
    a = np.clip((tt - t0) / 1.2, 0, 1) * np.clip((t1 + 1.4 - tt) / 1.4, 0, 1) * (tt < t1 + 1.4)
    return v * a * gain / (len(notes) * 3) * 6


def bg_timpani(freq, power=1.0):
    """A struck kettle drum: a membrane's inharmonic modes (1, 1.5, 1.99, 2.44) with a slight pitch glide and a felt thud."""
    n = int(SR * 2.6)
    t = np.arange(n) / SR
    glide = 1 + 0.04 * np.exp(-t / 0.05)
    x = sum(a * np.sin(2 * np.pi * np.cumsum(freq * m * glide) / SR) * np.exp(-t * d) for m, a, d in ((1, 1, 1.6), (1.5, 0.5, 2.6), (1.99, 0.3, 3.4), (2.44, 0.18, 4.5)))
    thud = lp(np.random.default_rng(int(freq * 7)).normal(0, 1, n), 300) * np.exp(-t / 0.03) * 2.0
    return (x * np.minimum(1, t / 0.003) + thud) * 0.6 * power


def bg_timp_roll(secs, freq, seed=0):
    """A timpani roll that swells from soft to loud over secs (single strokes ~18 a second, alternating mallets)."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(SR * (secs + 2.6)))
    tt = 0.0
    while tt < secs:
        g = 0.12 + 0.88 * (tt / secs) ** 1.6
        h = bg_timpani(freq * (1 + r.uniform(-0.004, 0.004)), g * r.uniform(0.8, 1.0)) * 0.45
        i = int(tt * SR)
        out[i:i + len(h)] += h[:len(out) - i]
        tt += 1 / 18 + r.uniform(-0.006, 0.006)
    return out


def bg_swallow(seed=0, pitch=1.0, power=1.0):
    """A planet going under the surface: a deep falling boom under a hissing, crackling sizzle (lower pitch = bigger)."""
    r = np.random.default_rng(seed)
    n = int(SR * 2.4)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(pitch * (34 + 70 * np.exp(-t / 0.18))) / SR) * np.exp(-t / 0.9) * np.minimum(1, t / 0.01)
    hiss = bp(r.normal(0, 1, n), 900 * pitch, 7000) * np.exp(-t / 0.5) * np.minimum(1, t / 0.02) * 0.35
    crack = np.zeros(n)
    for _ in range(int(60 * power)):
        i = int(min(n - 300, abs(r.normal(0, 0.35)) * SR))
        crack[i:i + 300] += r.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * r.uniform(0.2, 1.0)
    return (boom * 0.9 + hiss + hp(crack, 2000) * 0.25) * power


def bg_red_flare(seed=0):
    """A soft glowing swell for the star brightening: filtered noise rising and falling with a low shimmer."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.6)
    t = np.arange(n) / SR
    shape = np.sin(np.pi * np.clip(t / 1.6, 0, 1)) ** 2 * np.minimum(1, t / 0.004 + 0.4)
    return (bp(r.normal(0, 1, n), 300, 2400) * 0.35 + np.sin(2 * np.pi * 110 * t) * 0.2) * shape



# ---- penny_double voices (add this reel's new voices directly below this line) ----
def shower(t1, total, r0, r1=None, seed=0, pitch=1.0):
    """coin_shower as a mono cut sound: clinks for t1 s at a rate going r0 -> r1 per second (no lambda in the score)."""
    r1 = r0 if r1 is None else r1
    return coin_shower(0.0, t1, total, lambda u: r0 + (r1 - r0) * u, seed, 1.0, pitch).mean(1)


def piano(midi, dur=0.5, vel=0.8, seed=0):
    """An upright saloon piano note (stride/ragtime): slightly detuned string pair, hammer knock, bright attack that
    mellows, a faint honky-tonk beat. `midi` is a MIDI note number."""
    r = np.random.default_rng(seed)
    f = hz(midi)
    n = int(SR * (dur + 0.35))
    t = np.arange(n) / SR
    det = 1 + 0.0035 * (0.6 + 0.4 * r.random())
    x = np.zeros(n)
    for h in range(1, 10):
        a = vel ** (0.6 + 0.25 * h) / h ** 1.1
        dec = 2.2 + 1.3 * h * (f / 440) ** 0.4
        inh = h * (1 + 0.0004 * h * h)
        x += a * (np.sin(2 * np.pi * f * inh * t) + 0.8 * np.sin(2 * np.pi * f * inh * det * t + r.random())) * np.exp(-t * dec)
    rel = np.clip((dur - t) / 0.12 + 1, 0, 1) ** 2
    knock = bp(r.normal(0, 1, n), 800, 4000) * env(n, 0.0005, 0.012) * 0.6 * vel
    return (x * rel * np.minimum(1, t / 0.002) + knock) * 0.35


def piano_chord(notes, dur=0.4, vel=0.7, seed=0):
    """A struck chord, the notes a few ms apart (a real hand never hits them at once)."""
    parts = [piano(m, dur, vel * (0.85 + 0.15 * (i == 0)), seed + 7 * i) for i, m in enumerate(notes)]
    n = max(len(p) for p in parts) + int(SR * 0.004 * len(notes))
    out = np.zeros(n)
    for i, p in enumerate(parts):
        o = int(SR * 0.004 * i)
        out[o:o + len(p)] += p
    return out / max(1.0, len(notes) ** 0.5)


def page_flip(seed=0):
    """A wall-calendar page flipped over: a papery whip (band-passed noise swelling then snapping) and a soft slap."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.22)
    k = np.linspace(0, 1, n)
    swish = bp(r.normal(0, 1, n), 1800, 9000) * (np.sin(np.pi * k) ** 2) * 0.35
    snap = np.zeros(n)
    i = 0                                               # the snap starts the sound: the cut lands on it
    m = int(SR * 0.03)
    snap[i:i + m] = bp(r.normal(0, 1, m), 2500, 10000) * np.exp(-np.arange(m) / (SR * 0.004))
    return swish + 0.8 * snap


def coin_drop(seed=0):
    """One coin dropped flat on a wooden table: a woody knock, the ring, then a short wobble-rattle settling."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    knock = np.sin(2 * np.pi * np.cumsum(180 + 400 * np.exp(-t / 0.004)) / SR) * env(n, 0.0005, 0.03)
    out = 0.6 * knock
    ring = coin_clink(seed, 3500, 0.9)
    out[:len(ring)] += ring
    for j in range(9):                                  # the wobble: faster, quieter taps
        tj = 0.12 + 0.5 * (1 - 0.82 ** j)
        c = coin_clink(seed + 100 + j, 3300 + 200 * r.random(), 0.35 * 0.8 ** j)
        a = int(tj * SR)
        out[a:a + len(c)] += c[: max(0, n - a)]
    return out


def cash_register(seed=0):
    """A mechanical cash register: key clunk, the drawer bell (ka-), the drawer sliding out and its bang (-ching)."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.6)
    t = np.arange(n) / SR
    out = np.zeros(n)
    clunk = (np.sin(2 * np.pi * np.cumsum(90 + 200 * np.exp(-t / 0.006)) / SR) * env(n, 0.0005, 0.04)
             + bp(r.normal(0, 1, n), 600, 3000) * env(n, 0.0005, 0.015) * 0.5)
    out += 0.7 * clunk
    a = int(SR * 0.06)
    ding = sum(w * np.sin(2 * np.pi * f * t[: n - a]) * np.exp(-t[: n - a] * d) for f, w, d in ((2093, 0.6, 2.2), (2637, 0.35, 2.6), (4186, 0.18, 4.0), (5588, 0.08, 6)))
    out[a:] += ding * 0.9
    b = int(SR * 0.11)
    m = int(SR * 0.18)
    out[b:b + m] += bp(r.normal(0, 1, m), 700, 5000) * np.linspace(0.1, 0.5, m) * 0.5       # drawer slide
    c = b + m
    k = n - c
    out[c:] += (bp(r.normal(0, 1, k), 300, 6000) * np.exp(-np.arange(k) / (SR * 0.03)) * 0.8
                + np.sin(2 * np.pi * 120 * np.arange(k) / SR) * np.exp(-np.arange(k) / (SR * 0.05)) * 0.6)
    return out


def cymbal_swell(secs=2.5, seed=0):
    """A soft-mallet cymbal roll swelling into the downbeat, then ringing off (bright shimmering noise)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    shape = np.minimum(k / 0.08, 1) * np.exp(-k * 2.4) + 0.15 * np.exp(-k * 6)
    shim = hp(r.normal(0, 1, n), 5000) * 0.5 + bp(r.normal(0, 1, n), 3000, 9000) * 0.5
    return shim * shape * 0.5


def crack(seed=0):
    """Plaster and timber giving way: a sharp split, a splintering crackle and a low thud."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.8)
    t = np.arange(n) / SR
    split = bp(r.normal(0, 1, n), 1500, 9000) * env(n, 0.0003, 0.02)
    crackle = np.zeros(n)
    for _ in range(40):
        i = int(min(n - 600, abs(r.normal(0, 0.12)) * SR))
        crackle[i:i + 600] += r.normal(0, 1, 600) * np.exp(-np.arange(600) / 70) * r.uniform(0.2, 1.0)
    thud = np.sin(2 * np.pi * np.cumsum(55 + 80 * np.exp(-t / 0.02)) / SR) * env(n, 0.002, 0.18)
    return split + 0.4 * bp(crackle, 600, 7000) + 0.8 * thud


# ---- all_gold voices (add this reel's new voices directly below this line) ----
def stomp(seed=0, power=1.0):
    """A crowd's foot stomp on stadium decking: ~40 feet a few ms apart, a low boomy body and a woody slap."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for _ in range(40):
        d = int(abs(r.normal(0, 0.009)) * SR)
        f = 55 + 25 * r.random()
        body = np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t / 0.01)) / SR) * np.exp(-t / 0.07)
        x[d:] += body[:n - d] * r.uniform(0.5, 1.0) / 40
    slap = bp(r.normal(0, 1, n), 180, 1600) * np.exp(-t / 0.03)
    return (2.2 * x + 0.35 * slap) * power


def arena_clap(seed=0, n_hands=60):
    """A stadium of hands clapping once together: many short noise bursts spread over ~30 ms."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    x = np.zeros(n)
    noise = r.normal(0, 1, n)
    for _ in range(n_hands):
        d = abs(r.normal(0, 0.012))
        x += np.where(t >= d, np.exp(-np.maximum(0, t - d) / r.uniform(0.004, 0.009)), 0) * r.uniform(0.4, 1.0)
    return bp(noise, 700, 5200) * x / np.sqrt(n_hands) * 1.4


def bar_clink(seed=0, pitch=1.0, power=1.0):
    """A heavy gold bar set down on gold: a dull thump (gold is soft) and a short low inharmonic ring."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    f = 1150 * pitch * (0.97 + 0.06 * r.random())
    ring = sum(a * np.sin(2 * np.pi * f * m * t + r.random() * 6.28) * np.exp(-t * d)
               for m, a, d in ((1.0, 0.55, 9), (1.71, 0.3, 13), (2.43, 0.18, 18), (3.62, 0.08, 26)))
    thump = np.sin(2 * np.pi * np.cumsum(120 + 140 * np.exp(-t / 0.006)) / SR) * np.exp(-t / 0.035)
    click = bp(r.normal(0, 1, n), 2000, 9000) * env(n, 0.0002, 0.003)
    return (0.6 * thump + ring + 0.5 * click) * power


def bar_glint(seed=0):
    """A light glint across polished metal: a soft high shimmer that swells and sparkles away."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    shape = np.sin(np.pi * np.clip(t / 1.2, 0, 1)) ** 2 * np.exp(-t / 0.6)
    tones = sum(np.sin(2 * np.pi * f * t + r.random() * 6.28) * a for f, a in ((3520, 0.3), (4186, 0.22), (5274, 0.16), (6272, 0.1)))
    return (tones + 0.4 * hp(r.normal(0, 1, n), 7000)) * shape * 0.5


def pour_hiss(secs, seed=0, density=1.0):
    """Gold bars pouring onto a pile far away: a metallic hiss with a granular patter that thickens with density."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = bp(r.normal(0, 1, n), 2500, 9000) * (0.25 + 0.75 * density) * np.sin(np.pi * np.clip(k * 1.2, 0, 1)) ** 0.5
    grains = np.zeros(n)
    m = int(secs * 60 * density)
    g = int(SR * 0.04)
    gt = np.arange(g) / SR
    for _ in range(m):
        i = int(r.random() * (n - g))
        f = r.uniform(1800, 4200)
        grains[i:i + g] += np.sin(2 * np.pi * f * gt) * np.exp(-gt / 0.008) * r.uniform(0.2, 1.0)
    fade = np.minimum(1, (1 - k) * secs / 0.15)
    return (0.35 * x + 0.5 * grains) * fade


def gong_thunk(f0=49.0, secs=6.0):
    """A deep struck block of metal in a stadium: a heavy thump, then a long inharmonic bloom that swells a little."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    parts = ((1.0, 0.6, 0.55), (1.48, 0.42, 0.75), (2.03, 0.3, 1.0), (2.71, 0.22, 1.4), (3.4, 0.14, 1.9), (4.6, 0.08, 2.6))
    bloom = 1 - 0.5 * np.exp(-t / 0.25)
    ring = sum(a * np.sin(2 * np.pi * f0 * m * t * (1 + 0.004 * np.exp(-t / 0.4))) * np.exp(-t * d / 1.6) for m, a, d in parts) * bloom
    thump = np.sin(2 * np.pi * np.cumsum(f0 * 0.9 + 140 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.25)
    rng_ = np.random.default_rng(7)
    hit = bp(rng_.normal(0, 1, n), 200, 3000) * np.exp(-t / 0.03)
    return 0.7 * ring + 0.9 * thump + 0.3 * hit


def bowed_metal(freq, dur=4.0, seed=0):
    """A bowed metal bar: a slow-swelling stretched-partial tone with bow rosin noise riding on it."""
    r = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    vib = 1 + 0.002 * np.sin(2 * np.pi * 4.6 * t + r.random() * 6)
    tone = sum(a * np.sin(2 * np.pi * freq * m * np.cumsum(vib) / SR + r.random() * 6.28)
               for m, a in ((1.0, 0.6), (2.01, 0.28), (3.04, 0.16), (4.11, 0.09), (5.22, 0.05)))
    bow = bp(r.normal(0, 1, n), freq * 2, freq * 9) * 0.06
    shape = np.minimum(1, t / min(1.2, dur * 0.3)) * np.minimum(1, (dur - t) / 0.3)
    return (tone + bow) * shape * 0.4


def choir(notes, dur, attack=0.8, gain=0.05):
    """A wordless 'ah' choir: detuned saw voices per note, slow vibrato, shaped by three vowel formants."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    r = np.random.default_rng(11)
    src = np.zeros(n)
    for m in notes:
        for v in range(3):
            f = hz(m) * (1 + 0.004 * (v - 1)) * (1 + 0.003 * np.sin(2 * np.pi * (5.1 + 0.3 * v) * t + r.random() * 6))
            ph = np.cumsum(f) / SR
            src += 2 * (ph % 1.0) - 1
    voice = 1.0 * bp(src, 600, 850) + 0.55 * bp(src, 1050, 1350) + 0.25 * bp(src, 2400, 2800)
    shape = np.minimum(1, t / max(0.01, attack)) * np.minimum(1, (dur - t) / 0.4)
    return voice * shape * gain


# ---- bullet_drop voices (bd_ prefix; add this reel's new voices directly below this line) ----
def bd_tick(seed=0, bright=1.0):
    """A high-speed camera's slow-mo clock: a heavy mechanical tick, a woody knock and a short metallic tail."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    knock = np.sin(2 * np.pi * np.cumsum(420 * bright + 900 * np.exp(-t / 0.003)) / SR) * np.exp(-t / 0.018)
    ring = sum(a * np.sin(2 * np.pi * f * bright * t + r.random() * 6.28) * np.exp(-t * d) for f, a, d in ((2150, 0.25, 30), (3380, 0.14, 45)))
    click = bp(r.normal(0, 1, n), 2500, 9000) * env(n, 0.0002, 0.002)
    return 0.9 * knock + ring + 0.5 * click


def bd_wind(secs, seed=0):
    """Dawn wind over an open salt flat: soft band-passed noise with slow gusts."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t + 1.3) * np.sin(2 * np.pi * 0.07 * t + 0.4)
    x = bp(r.normal(0, 1, n), 180, 1400) * gust
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (secs - t) / 0.3) * 0.5


def bd_shot(seed=0):
    """A rifle shot heard through a slowed high-speed camera: a muffled deep thump with a pitched-down crack and a long roll."""
    r = np.random.default_rng(seed)
    n = int(SR * 3.5)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.5)
    crack = lp(r.normal(0, 1, n), 900) * np.exp(-t / 0.06) * 1.4
    roll = lp(r.normal(0, 1, n), 260) * np.exp(-t / 1.1) * np.minimum(1, t / 0.05) * 0.8
    return 1.2 * body + crack + roll


def bd_taiko(seed=0, power=1.0):
    """A taiko drum hit: a low membrane with a falling pitch, a stick slap, and a short hall bloom."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    f0 = 72 * (0.97 + 0.06 * r.random())
    skin = np.sin(2 * np.pi * np.cumsum(f0 + 55 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.28)
    over = np.sin(2 * np.pi * np.cumsum(f0 * 2.3 + 40 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.09) * 0.3
    slap = bp(r.normal(0, 1, n), 300, 2500) * np.exp(-t / 0.012) * 0.6
    return (skin + over + slap) * power


def bd_odaiko(seed=0):
    """The big o-daiko for the landing: a very low skin, a long boom and a hall swell."""
    r = np.random.default_rng(seed)
    n = int(SR * 4.0)
    t = np.arange(n) / SR
    skin = np.sin(2 * np.pi * np.cumsum(44 + 60 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.9)
    slap = bp(r.normal(0, 1, n), 200, 1800) * np.exp(-t / 0.02) * 0.7
    bloom = lp(r.normal(0, 1, n), 180) * np.exp(-t / 1.4) * np.minimum(1, t / 0.08) * 0.35
    return 1.3 * skin + slap + bloom


def bd_puff(seed=0, power=1.0, pitch=1.0):
    """A bullet hitting a salt crust: a dull thud and a burst of salt grains hissing out."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * np.cumsum(90 * pitch + 160 * np.exp(-t / 0.008)) / SR) * np.exp(-t / 0.07)
    grit = bp(r.normal(0, 1, n), 1500 * pitch, 8000) * np.exp(-t / 0.25) * np.minimum(1, t / 0.004)
    grains = np.zeros(n)
    g = int(SR * 0.02)
    gt = np.arange(g) / SR
    for _ in range(90):
        i = int(abs(r.normal(0, 0.18)) * SR)
        if i + g < n:
            grains[i:i + g] += np.sin(2 * np.pi * r.uniform(2500, 6000) * gt) * np.exp(-gt / 0.004) * r.uniform(0.1, 0.5)
    return (1.1 * thud + 0.45 * grit + 0.5 * grains) * power


def bd_shutter(seed=0):
    """A photo-finish camera's shutter: two quick mechanical clacks."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for d in (0.0, 0.07):
        i = int(d * SR)
        m = n - i
        x[i:] += bp(r.normal(0, 1, m), 1200, 7000) * np.exp(-t[:m] / 0.008) + np.sin(2 * np.pi * 650 * t[:m]) * np.exp(-t[:m] / 0.01) * 0.4
    return x


def bd_rush(secs, seed=0):
    """Air tearing past the trucking camera, slowed down: a low roar that builds and darkens toward the end."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    x = bp(r.normal(0, 1, n), 120, 900) * (0.4 + 0.6 * k) + lp(r.normal(0, 1, n), 160) * 0.5
    return x * np.minimum(1, k * secs / 0.6) * np.minimum(1, (1 - k) * secs / 0.08) * 0.6


def bd_sub(secs, seed=0):
    """A sub bed in D: a 36.7 Hz sine with a slow pulse on the half-bar, rising a little in level."""
    n = int(SR * secs)
    t = np.arange(n) / SR
    pulse = 0.65 + 0.35 * np.cos(2 * np.pi * t / 1.0) ** 2
    return np.sin(2 * np.pi * 36.71 * t) * pulse * (0.6 + 0.4 * t / secs) * np.minimum(1, t / 0.8) * np.minimum(1, (secs - t) / 0.05)


def bd_koto(freq, dur=2.0):
    """A plucked koto-like string: a bright attack, a slight pitch bend down, a long decay."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = freq * (1 + 0.006 * np.exp(-t / 0.05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(a * np.sin(m * ph) * np.exp(-t * (1.6 + 1.4 * m)) for m, a in ((1, 0.6), (2, 0.3), (3, 0.18), (4, 0.08)))
    return tone * np.minimum(1, t / 0.003) * np.minimum(1, (dur - t) / 0.2) * 0.7


def bd_crack(seed=0):
    """A rifle shot at real speed: a hard supersonic crack, a chest thump and a short echo off the flat."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.6)
    t = np.arange(n) / SR
    crack = bp(r.normal(0, 1, n), 1200, 12000) * np.exp(-t / 0.006) * 1.6
    thump = np.sin(2 * np.pi * np.cumsum(55 + 140 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.18)
    echo = np.zeros(n)
    i = int(0.32 * SR)
    echo[i:] = lp(r.normal(0, 1, n - i), 1500) * np.exp(-t[:n - i] / 0.25) * 0.25
    return crack + 1.1 * thump + echo


def bd_rewind(secs=0.5, seed=0):
    """A tape-style rewind: a chirping noise sweep rising in pitch, with a reversed swell at the end."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    k = np.linspace(0, 1, n)
    f = 300 + 2600 * k ** 1.5
    chirp = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.15 * np.sin(2 * np.pi * 38 * k * secs))) / SR) * 0.35
    hiss = bp(r.normal(0, 1, n), 900, 6000) * (0.3 + 0.7 * k)
    return (chirp + hiss) * np.minimum(1, k * secs / 0.03) * (0.5 + 0.5 * k) * np.minimum(1, (1 - k) * secs / 0.02)


def bd_strobe(seed=0, pitch=1.0):
    """A strobe flash firing: a capacitor's tiny whine, a bright click and a glassy ping."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    click = bp(r.normal(0, 1, n), 3000, 11000) * np.exp(-t / 0.0015)
    ping = np.sin(2 * np.pi * 2400 * pitch * t) * np.exp(-t / 0.09) * 0.35 + np.sin(2 * np.pi * 3610 * pitch * t) * np.exp(-t / 0.05) * 0.18
    whine = np.sin(2 * np.pi * np.cumsum(5200 * pitch + 3000 * t) / SR) * np.exp(-t / 0.03) * 0.08
    return click + ping + whine


# ---- plane_treadmill voices (pt_ prefix; add this reel's new voices directly below this line) ----
def pt_engine(secs, rpm_t, rpm_v, seed=0, cyl=4, blades=2):
    """A light-plane piston engine + fixed-pitch prop at full power: firing pulses (cyl/2 per rev) and blade passes
    (blades per rev) with harmonics, exhaust crackle and prop swish; rpm follows the keys (rpm_t s, rpm_v rpm)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    rpm = np.interp(t, rpm_t, rpm_v) * (1 + 0.004 * np.sin(2 * np.pi * 0.7 * t))
    fire = rpm / 60 * cyl / 2
    ph = 2 * np.pi * np.cumsum(fire) / SR
    pulse = sum(a * np.sin(m * ph + r.random() * 6) for m, a in ((1, 1.0), (2, 0.55), (3, 0.35), (4, 0.22), (5, 0.14), (6, 0.1), (8, 0.05)))
    pulse *= 1 + 0.25 * np.sin(ph / 2)                                # uneven firing: a growl at half the firing rate
    crackle = bp(r.normal(0, 1, n), 300, 2400) * (0.5 + 0.5 * np.maximum(0, np.sin(ph)) ** 6)
    bpass = rpm / 60 * blades
    swish = bp(r.normal(0, 1, n), 500, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(bpass) / SR)) ** 2
    x = lp(pulse, 1800) * 0.55 + crackle * 0.22 + swish * 0.12
    return np.tanh(1.4 * x) * 0.7


def pt_belt(secs, sp_t, sp_v, seed=0, pitch=1.5):
    """Conveyor roller rumble: a low road rumble growing with belt speed plus a roller flutter at speed / pitch Hz
    (one idler every `pitch` m); sp_t/sp_v give the belt speed (m/s) against time (0 = silent)."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    v = np.interp(t, sp_t, sp_v)
    rum = lp(r.normal(0, 1, n), 140) * 2.2 + bp(r.normal(0, 1, n), 140, 700) * 0.5
    flut = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(v / pitch) / SR) ** 2
    whine = np.sin(2 * np.pi * np.cumsum(60 + 18 * v) / SR) * 0.08
    return (rum * flut + whine) * np.clip(v / 30, 0, 1) ** 0.8 * 0.6


def pt_snare_roll(secs, seed=0, rate=24.0, crescendo=True):
    """A press roll on a field snare: dense strokes, swelling to the downbeat if crescendo."""
    from reel.synth import snare
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    x = np.zeros(n + SR // 2)
    k = 0.0
    while k < secs:
        g = (0.25 + 0.75 * (k / secs) ** 1.6) if crescendo else 0.6
        s = snare(int(r.integers(1 << 30)), 0.12) * g * r.uniform(0.75, 1.0)
        i = int(k * SR); x[i:i + len(s)] += s[:len(x) - i]
        k += 1 / rate * r.uniform(0.9, 1.1)
    return x[:n]


def pt_tuba(freq, dur=0.4):
    """An oom-pah tuba note: round low brass, a soft blat on the attack."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t
    x = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph) + 0.08 * np.sin(4 * ph)
    blat = 1 + 0.6 * np.exp(-t / 0.04)
    return np.tanh(x * blat * 0.9) * np.minimum(1, t / 0.015) * np.minimum(1, (dur - t) / 0.06) * 0.55


def pt_crash(seed=0, secs=3.5):
    """A crash cymbal hit: bright noise burst with a long shimmering tail."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    x = hp(r.normal(0, 1, n), 3500) * (0.7 * np.exp(-t / 0.9) + 0.3 * np.exp(-t / 0.08))
    x += bp(r.normal(0, 1, n), 1800, 6000) * 0.4 * np.exp(-t / 0.4)
    return x * 0.45


# ---- moon_orbit_sun voices (mo_ prefix; add this reel's new voices directly below this line) ----
def mo_harp(freq, dur=1.6, bright=1.0):
    """A concert-harp string: a soft finger pluck, near-harmonic partials that die faster the higher they are, a little
    body warmth an octave down."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * freq * m * (1 + 0.0004 * m * m) * t) * np.exp(-t * (1.1 + 0.9 * m * m / bright))
            for m, a in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.11), (5, 0.05)))
    x += 0.08 * np.sin(np.pi * freq * t) * np.exp(-t * 2.0)
    return x * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.08) * 0.5


def mo_gliss(m0, m1, secs=0.5, seed=0, up=True, major=False):
    """A harp glissando: a finger run through E flat pentatonic (minor, or major for the answer) from midi m0 to m1 in
    secs, each string a little louder toward the top, ringing on."""
    r = np.random.default_rng(seed)
    pcs = (0, 2, 4, 7, 9) if major else (0, 3, 5, 7, 10)
    notes = [m for m in range(int(m0), int(m1) + 1) if (m - 3) % 12 in pcs]
    if not up:
        notes = notes[::-1]
    out = np.zeros(int(SR * (secs + 1.8)))
    for i, m in enumerate(notes):
        u = i / max(1, len(notes) - 1)
        h = mo_harp(hz(m), 1.8, 0.9 + 0.3 * u) * (0.55 + 0.45 * (u if up else 1 - u)) * r.uniform(0.85, 1.0)
        s = int(SR * secs * (u ** 1.15 if up else u) + r.uniform(0, 0.004) * SR)
        out[s:s + len(h)] += h[:len(out) - s]
    return out / max(1.0, len(notes) ** 0.5) * 1.6


def mo_rumble(secs, seed=0, a=0.35, b=1.0):
    """The Sun's plasma rumble: churning low noise and a 41 Hz hum, slowly swelling from level a to b over secs."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    churn = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t + r.uniform(0, 6)) * np.sin(2 * np.pi * 0.37 * t + r.uniform(0, 6))
    noise = lp(r.normal(0, 1, n), 140, 4) * 5 + 0.25 * bp(r.normal(0, 1, n), 200, 900)
    hum = 0.35 * np.sin(2 * np.pi * 41.2 * t) + 0.15 * np.sin(2 * np.pi * 82.4 * t + 0.6)
    lvl = a + (b - a) * np.clip(t / max(0.01, secs), 0, 1) ** 1.4
    return np.tanh((noise * churn + hum) * lvl) * env(n, 0.4, 0.5) * 0.8


def mo_strings(notes, t0, t1, dur, gain=0.05):
    """A sustained low string section (detuned bowed saws, slow vibrato, a dark body), held from t0 to t1."""
    n = int(SR * dur)
    tt = np.arange(n) / SR
    r = np.random.default_rng(17)
    x = np.zeros(n)
    for m in notes:
        for v in range(3):
            f = hz(m) * (1 + 0.003 * (v - 1)) * (1 + 0.0035 * np.sin(2 * np.pi * (4.8 + 0.4 * v) * tt + r.random() * 6))
            ph = 2 * np.pi * np.cumsum(f) / SR
            x += sum(np.sin(k * ph) / k for k in range(1, 16) if k * hz(m) < 4000)
    x = lp(x, 900) + 0.3 * bp(x, 250, 700)
    a = np.clip((tt - t0) / 1.0, 0, 1) * np.clip((t1 + 1.2 - tt) / 1.2, 0, 1) * (tt < t1 + 1.2)
    return x * a * gain / (len(notes) * 3) * 4


def mo_flare(seed=0, power=1.0):
    """A solar flare swelling past: bright filtered noise that blooms and fizzes out over a low glow."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.8)
    t = np.arange(n) / SR
    shape = np.minimum(1, t / 0.05) * np.exp(-t / 0.55)
    fizz = bp(r.normal(0, 1, n), 1800, 9000) * np.exp(-t / 0.3) * 0.35
    glow = lp(r.normal(0, 1, n), 500) * 2.5 + np.sin(2 * np.pi * 55 * t) * 0.3
    return (glow * shape + fizz * np.minimum(1, t / 0.01)) * power * 0.6


def mo_thud(seed=0, power=1.0):
    """The wall's surge landing: a deep soft push of air (sub thump bending down) with a dark plasma breath behind it."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(34 + 44 * np.exp(-t / 0.07)) / SR) * env(n, 0.006, 0.45)
    breath = lp(r.normal(0, 1, n), 300) * np.exp(-t / 0.35) * np.minimum(1, t / 0.03) * 1.4
    return (sub + breath) * power


def mo_swallow(seed=0, power=1.0):
    """Something going under the Sun's face: a deep boom sinking in pitch under a hissing plasma wash."""
    r = np.random.default_rng(seed)
    n = int(SR * 2.4)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t / 0.22)) / SR) * np.exp(-t / 0.8) * np.minimum(1, t / 0.008)
    wash = bp(r.normal(0, 1, n), 700, 6000) * np.exp(-t / 0.45) * np.minimum(1, t / 0.04) * 0.3
    return (boom + wash) * power


# ---- paper_tube (pt_): popcorn pops, paper rustle and roll, ukulele + whistle ----
def pt_pop(seed=0, power=1.0):
    """One popcorn kernel popping: a sharp hollow crack (a tuned resonant click) with a puff of air."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    f0 = 900 + 700 * r.random()
    body = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-t / 0.004))) / SR) * np.exp(-t / 0.012)
    crack = bp(r.normal(0, 1, n), 2500, 9000) * np.exp(-t / 0.003)
    puff = bp(r.normal(0, 1, n), 300, 1500) * np.exp(-t / 0.025) * 0.35
    return (0.7 * body + crack + puff) * np.minimum(1, t / 0.0004) * power


def pt_rustle(secs=0.5, seed=0, power=1.0):
    """Paper handled: crinkly band-passed noise bursts with a soft envelope."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    grain = r.normal(0, 1, n) * (r.random(n) < 0.08) * 6
    x = bp(grain + 0.4 * r.normal(0, 1, n), 1500, 8000)
    shape = np.sin(np.pi * np.clip(t / secs, 0, 1)) ** 0.7
    return x * shape * power * 0.35


def pt_roll(secs=1.0, seed=0, power=1.0):
    """A sheet curling into a tube: a rising papery swish that tightens in pitch, ending on a soft tap of the edges meeting."""
    r = np.random.default_rng(seed)
    n = int(SR * secs)
    t = np.arange(n) / SR
    u = np.clip(t / secs, 0, 1)
    x = r.normal(0, 1, n)
    lo = bp(x, 600, 2500) * (1 - u) + bp(x, 1800, 6000) * u
    shape = np.sin(np.pi * u) ** 0.8
    out = lo * shape * 0.4
    m = int(SR * 0.05)
    tt = np.arange(m) / SR
    tap = (bp(r.normal(0, 1, m), 1000, 5000) + np.sin(2 * np.pi * 420 * tt)) * np.exp(-tt / 0.01)
    out[-m:] += tap * 0.6
    return out * power


def pt_uke(freq, dur=0.6, bright=1.0):
    """A ukulele pluck: nylon-bright, quick decay, a little body resonance."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * h * t) / h ** 1.1 * np.exp(-t * (5 + 4.5 * h / bright)) for h in range(1, 9))
    body = bp(x, 180, 900) * 0.3
    return (x + body) * np.minimum(1, t / 0.002)


def pt_whistle(freq, dur=0.5, vib=5.5):
    """A whistled note: a near-pure tone with breath, a gentle vibrato that blooms after the attack."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    v = 1 + 0.012 * np.sin(2 * np.pi * vib * t) * np.minimum(1, t / 0.15)
    ph = 2 * np.pi * np.cumsum(freq * v) / SR
    breath = bp(np.random.default_rng(int(freq)).normal(0, 1, n), freq * 0.9, freq * 1.6) * 0.08
    shape = np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.08).clip(0, 1)
    return (np.sin(ph) + 0.06 * np.sin(2 * ph) + breath) * shape


# ---- galton_board voices (gb_; museum rain: ball bearings on brass pins, hand-pan, vibes) ----
def gb_ping(seed=0, f0=3000.0, power=1.0):
    """A chrome ball bearing striking a brass pin: a hard tick and a short, bright inharmonic ring."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    f = f0 * (0.985 + 0.03 * r.random())
    ring = sum(a * np.sin(2 * np.pi * f * m * t + r.random() * 6.28) * np.exp(-t * d)
               for m, a, d in ((1.0, 0.55, 38), (2.76, 0.22, 60), (5.4, 0.1, 90)))
    click = bp(r.normal(0, 1, n), 4000, 14000) * env(n, 0.0001, 0.0015)
    return (0.6 * click + ring) * power


def gb_clack(seed=0, power=1.0):
    """A ball landing on the pile: a dull steel-on-steel tick with a low rattle."""
    r = np.random.default_rng(seed)
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    f = 1500 + 900 * r.random()
    x = bp(r.normal(0, 1, n), 900, 6000) * env(n, 0.0002, 0.006) + 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 70)
    return x * power


def gb_rain(path, total):
    """The ball-bearing rain, from the reel's own baked paths: one pitched ping per real peg strike (the pin's column
    picks a note of the C# minor pentatonic, panned by x) and one clack per landing; each hit is scaled down where the
    strikes are dense, so the trickle is single pings and the flood a steady shimmer. Pre-roll strikes (t < 0) wrap to
    the loop's end. Stereo buffer `total` s long."""
    import json
    from pathlib import Path
    from reel.synth import place
    root = Path(__file__).resolve().parents[2]
    D = json.loads((root / path).read_text(encoding="utf-8"))
    g, dur, rows = D["geo"], D["dur"], D["rows"]
    pent = [61, 64, 66, 68, 71]
    hits = []                                         # (t, kind, x)
    for b in D["balls"]:
        t0, bits = b[0], b[2]
        px = 0.0
        for r_ in range(rows):
            hits.append((t0 + b[6 + r_], 0, px))
            px += (1 if (bits >> r_) & 1 else -1) * g["P"] / 2
        hits.append((b[19], 1, (b[1] - rows / 2) * g["P"]))
    ts = np.array([h[0] for h in hits])
    hist, edges = np.histogram(ts, bins=np.arange(-2.0, dur + 2.0, 0.1))
    rate = lambda t: hist[min(len(hist) - 1, max(0, int((t + 2.0) / 0.1)))] / 0.1
    bank = {}
    buf = buffer(total)
    r = np.random.default_rng(66)
    half = (rows + 1) * g["P"] / 2
    for t, kind, x in hits:
        if t < 0:
            t += dur
        dens = rate(t if t < dur else t - dur)
        if kind == 0:
            idx = int(round(x / (g["P"] / 2))) + rows
            key = (idx, int(r.integers(3)))
            if key not in bank:
                note = pent[idx % 5] + 12 * (idx // 5) + 12
                bank[key] = gb_ping(idx * 7 + key[1], hz(note), 1.0)
            # thin the cloud where it is dense (keeps the CPU sane; the hiss below carries the mass)
            if dens > 1500 and r.random() > 1500 / dens:
                continue
            gain = 0.22 / np.sqrt(1 + dens / 120)
            place(buf, bank[key], t, gain * (0.5 + 0.5 * r.random()), pan=float(np.clip(x / half, -0.9, 0.9)))
        else:
            if dens > 1500 and r.random() > 1500 / dens:
                continue
            place(buf, gb_clack(int(r.integers(1 << 20)), 1.0), t, 0.2 / np.sqrt(1 + dens / 150) * (0.4 + 0.6 * r.random()),
                  pan=float(np.clip(x / half, -0.8, 0.8)))
    tt = np.arange(len(buf)) / SR
    shape = np.array([rate(x if x < dur else x - dur) for x in tt[::480]]).repeat(480)[: len(tt)]
    shape = lp(shape / max(shape.max(), 1e-9), 6)
    hiss = bp(r.normal(0, 1, len(tt)), 3500, 12000) * shape * 0.035
    buf += np.stack([hiss, np.roll(hiss, 240)], 1)
    return buf


def gb_handpan(freq, dur=2.2, bright=1.0):
    """A hand-pan note: a soft thumb strike, the fundamental with its tuned octave and compound fifth, a slow beat
    between two close modes and a warm body bloom."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * freq * t) + 0.6 * np.sin(2 * np.pi * freq * 1.004 * t)) * np.exp(-t * 1.6) * 0.6
    x += 0.38 * bright * np.sin(2 * np.pi * 2 * freq * t + 0.5) * np.exp(-t * 2.8)
    x += 0.16 * bright * np.sin(2 * np.pi * 3 * freq * t + 1.1) * np.exp(-t * 4.5)
    x *= np.minimum(1, t / 0.006)
    thump = lp(np.random.default_rng(int(freq)).normal(0, 1, n), 500) * env(n, 0.002, 0.03) * 0.25
    return (x + thump) * 0.5


def gb_vibes(midi, dur=1.6):
    """A soft-mallet vibraphone note (bar partials 1 : 4 : 10) with the motor's 5.5 Hz tremolo."""
    freq = hz(midi)
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * freq * t) * np.exp(-t * 1.1) + 0.12 * np.sin(2 * np.pi * 4 * freq * t) * np.exp(-t * 6)
         + 0.03 * np.sin(2 * np.pi * 10 * freq * t) * np.exp(-t * 14))
    x *= (1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * t))) * np.minimum(1, t / 0.003)
    x *= np.minimum(1, (dur - t) / 0.1).clip(0, 1)
    return x * 0.45


def gb_vibes_chord(notes, dur=4.0):
    """The payoff chord: the notes rolled upward on vibes over a soft sustained bed, ringing for `dur` s."""
    n = int(SR * dur)
    out = np.zeros(n)
    for j, m in enumerate(notes):
        s = int(SR * 0.035 * j)
        v = gb_vibes(m, dur)[: n - s]
        out[s:s + len(v)] += v * (1.0 - 0.06 * j)
    t = np.arange(n) / SR
    bed = sum(np.sin(2 * np.pi * hz(m) * t) for m in notes) * 0.05 * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6).clip(0, 1)
    return out + bed


def gb_gate(seed=0):
    """The bin gate sliding open: a brass clunk, then the piles pouring out of the bins as a falling rush of clacks."""
    r = np.random.default_rng(seed)
    n = int(SR * 1.6)
    t = np.arange(n) / SR
    clunk = (np.sin(2 * np.pi * np.cumsum(140 + 260 * np.exp(-t / 0.01)) / SR) * np.exp(-t / 0.08)
             + bp(r.normal(0, 1, n), 600, 4000) * np.exp(-t / 0.02))
    rush = bp(r.normal(0, 1, n), 1500, 9000) * np.clip((t - 0.15) / 0.2, 0, 1) * np.exp(-np.clip(t - 0.35, 0, None) / 0.4) * 0.5
    grains = np.zeros(n)
    for _ in range(600):
        i = int(SR * (0.15 + 0.9 * r.random() ** 1.5))
        if i < n - 2000:
            grains[i:i + 2000] += gb_clack(int(r.integers(1 << 20)), r.uniform(0.1, 0.5))[:2000]
    return 0.7 * clunk + rush + 0.5 * grains
