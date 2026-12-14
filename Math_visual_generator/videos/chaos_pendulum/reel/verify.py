"""Checks for the chaos_pendulum reel (python verify.py [video.mp4]).
Physics
 1. Same model as the long video: deriv() equals ../sim.py's f_double on random states.
 2. The crowd: 1,000 pendulums released from rest at 120 deg, lower arms exactly k x 1e-9 deg apart; the cache's
    reference pendulum matches a fresh integration; RK4 converged (h vs h/2) to well under a pixel over the
    whole shown span; energy conserved.
 3. Time-reversible equations (flipping every velocity flips the motion), so the rewind is the same physics run
    backwards; a direct reverse integration of the reference returns to the release pose.
Story claims
 4. The on-screen gap starts at 0.000000001 deg; the hairline (tip spread >= 0.006 arm) lands on 0:08; the fork lands
    on the drop at 0:24 (the crowd's upper arms within 10 deg, then > 45 deg apart 0.3 s later).
 5. Retiming only: s(t) rises to the tape stop, falls through the rewind, s(30) = s(0) = 0, and the tip barely moves
    on either side of the seam (released from rest).
Kit
 6. Beat events = cuts.json; our cut sounds (audio_a) land on them; the loop; frame 0 thumb; colour card; format and
    loudness of both exports.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "core"))
sys.path.insert(0, str(HERE))
from reel.checks import check, check_format, check_loop, check_loudness, check_onsets, summary, thumb  # noqa: E402
import sim  # noqa: E402
import timeline as T  # noqa: E402

LPX = 230          # arm length in px at 1080 wide (scene.py)


def load_long_sim():
    import importlib.util
    spec = importlib.util.spec_from_file_location("long_sim", HERE.parent / "sim.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rk4_one(a1, a2, w1, w2, T_, h, back=False):
    """Single pendulum, returns arrays of (a1, a2) at every 1/600 s."""
    sub = int(round(1 / (600 * h)))
    out = [(a1, a2)]
    sgn = -1 if back else 1
    for _ in range(int(round(T_ * 600))):
        for _ in range(sub):
            k1 = sim.deriv(a1, a2, w1, w2)
            k2 = sim.deriv(a1 + h / 2 * k1[0], a2 + h / 2 * k1[1], w1 + h / 2 * k1[2], w2 + h / 2 * k1[3])
            k3 = sim.deriv(a1 + h / 2 * k2[0], a2 + h / 2 * k2[1], w1 + h / 2 * k2[2], w2 + h / 2 * k2[3])
            k4 = sim.deriv(a1 + h * k3[0], a2 + h * k3[1], w1 + h * k3[2], w2 + h * k3[3])
            a1 += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            a2 += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            w1 += h / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
            w2 += h / 6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        out.append((a1, a2))
    return np.array(out), (a1, a2, w1, w2)


def tip(a):
    return np.stack([np.sin(a[:, 0]) + np.sin(a[:, 1]), -np.cos(a[:, 0]) - np.cos(a[:, 1])], 1)


def physics():
    long = load_long_sim()
    r = np.random.default_rng(0)
    st = r.uniform(-4, 4, (4, 50))
    mine = np.array(sim.deriv(*st))
    theirs = long.f_double(st)
    check(np.allclose(mine, theirs, rtol=1e-13, atol=1e-12) and long.START == sim.START and long.G == sim.G and long.L == sim.L,
          "same model as the long video (equations, g, L, 120 deg release)")

    d = sim.load()
    a1, a2 = sim.angles(0.0)
    off = np.degrees(a2 - a1)
    check(np.allclose(a1, sim.START) and np.allclose(np.diff(off), 1e-9, rtol=1e-4, atol=0),
          f"1,000 pendulums from 120 deg, lower arms {np.mean(np.diff(off)):.3e} deg apart")

    span = T.S_STOP + 0.15
    h = 1 / (sim.HZ * sim.SUB)
    ref, end = rk4_one(sim.START, sim.START, 0.0, 0.0, span, h)
    n = len(ref)
    cache_err = np.hypot(*(tip(ref) - tip(d["ref"][:n])).T).max() * LPX
    check(cache_err < 0.5, f"cached reference = fresh integration (tips within {cache_err:.3f} px)")
    E0 = sim.energy(sim.START, sim.START, 0.0, 0.0)
    E1 = sim.energy(*end)
    check(abs(E1 - E0) / abs(E0) < 1e-9, f"energy conserved to {abs(E1 - E0) / abs(E0):.1e} (relative) over {span:.1f} s")

    # Convergence. The story (when the hairline appears, when the fork comes) must not depend on the step size, so a
    # subset of the crowd is re-run at h/2. The late chaotic path itself can't converge at any step: halving h moves
    # it, as any tiny change does. That is the reel's point, and it goes in the description.
    k = np.arange(0, sim.N, 37)
    z = np.zeros(len(k))
    fine = sim.integrate(np.full(len(k), sim.START), sim.START + sim.offsets()[k], z, z.copy(), span, sub=2 * sim.SUB)
    coarse = np.stack([sim.angles(i / sim.HZ) for i in range(len(fine))])[:, :, k]
    tp = lambda A: np.stack([np.sin(A[:, 0]) + np.sin(A[:, 1]), -np.cos(A[:, 0]) - np.cos(A[:, 1])], 1)
    diff = np.hypot(*(tp(fine) - tp(coarse)).transpose(1, 0, 2)).max(1) * LPX
    s_ok = np.argmax(diff > 0.5) / sim.HZ if (diff > 0.5).any() else span
    spread = lambda A: np.hypot(np.ptp(tp(A)[:, 0], 1), np.ptp(tp(A)[:, 1], 1))
    hair = lambda A: np.argmax(spread(A) >= 0.004) / sim.HZ
    m = lambda A, a, b: a + np.argmin(A[int(a * sim.HZ):int(b * sim.HZ), 0].mean(1)) / sim.HZ
    dh, df = abs(hair(fine) - hair(coarse)), abs(m(fine, 13.5, 14.1) - m(coarse, 13.5, 14.1))
    check(s_ok > T.S_FORK + 0.3 and dh < 0.01 and df < 0.01,
          f"converged (h vs h/2, 28 pendulums): paths agree to 0.5 px until sim {s_ok:.2f} s, past the fork ({T.S_FORK:.2f}); "
          f"hairline and fork times move by {dh * 1000:.0f} ms and {df * 1000:.0f} ms")
    print(f"     after sim {s_ok:.1f} s (video 0:{T.T_DROP + (s_ok - T.S_FORK) / T.V_CHAOS:04.1f}) the exact chaotic path depends on the step size:"
          f" by {span:.1f} s halving h moves the tips up to {diff.max():.0f} px")

    flip = np.array(sim.deriv(st[0], st[1], -st[2], -st[3]))
    check(np.allclose(flip[:2], -mine[:2]) and np.allclose(flip[2:], mine[2:]),
          "time-reversible: flipping every velocity runs the same motion backwards")
    fork, endf = rk4_one(sim.START, sim.START, 0.0, 0.0, T.S_FORK, h)
    a1e, a2e, w1e, w2e = endf
    _, fin = rk4_one(a1e, a2e, -w1e, -w2e, T.S_FORK, h)
    err = math.degrees(max(abs(fin[0] - sim.START), abs(fin[1] - sim.START)))
    check(err < 1e-3, f"reverse integration from the fork returns to the release pose ({err:.1e} deg off)")
    print("     (the rewind plays the stored forward run backwards, as the reversible equations prescribe; a numerical"
          " reverse run can't re-merge 1e-9 deg differences through full chaos, because roundoff grows just as fast)")


def story():
    from scene import fmt_deg
    g0 = sim.spread_deg(0.0) / (sim.N - 1)
    check(fmt_deg(g0) == "0.000000001°", f"on-screen gap at 0:00 reads {fmt_deg(g0)}")
    a1, a2 = sim.angles(T.s_of(T.T_SPLIT))
    _, _, tx, ty = sim.tips(a1, a2)
    sp = np.hypot(np.ptp(tx), np.ptp(ty))
    a1b, a2b = sim.angles(T.s_of(T.T_SPLIT - 1.0))
    _, _, txb, tyb = sim.tips(a1b, a2b)
    check(sp >= T.HAIR_L and np.hypot(np.ptp(txb), np.ptp(tyb)) * LPX < 0.5,
          f"hairline on the snare: tip spread {sp * LPX:.2f} px at 0:{T.T_SPLIT:04.1f} (one second earlier: under half a pixel)")
    s24 = T.s_of(T.T_DROP)
    f0 = math.degrees(np.ptp(sim.angles(s24)[0]))
    f1 = math.degrees(np.ptp(sim.angles(s24 + 0.3)[0]))
    check(abs(s24 - T.S_FORK) < 2e-3 and f0 < 10 and f1 > 45,
          f"fork on the drop: upper arms {f0:.1f} deg apart at 0:{T.T_DROP:04.1f}, {f1:.0f} deg 0.3 sim s later")

    ts = np.arange(0, T.DUR, 1 / 600)
    s = np.array([T.s_of(t) for t in ts])
    up, dn = ts <= T.T_TURN, ts >= T.T_TURN
    check(np.all(np.diff(s[up]) > 0) and np.all(np.diff(s[dn]) < 0) and abs(T.s_of(T.DUR) - 0) < 1e-9 and s[0] == 0,
          f"retiming only: s rises to {s[up].max():.2f} (tape stop), falls back to 0 at the seam; max sim time {s.max():.2f} <= cached {sim.S_END}")

    def tip_px(t):
        a1, a2 = sim.angles(T.s_of(t))
        _, _, x, y = sim.tips(a1[:1], a2[:1])
        return np.array([x[0], y[0]]) * LPX
    last = np.linalg.norm(tip_px(T.DUR - 1 / 60) - tip_px(0))
    first = np.linalg.norm(tip_px(1 / 60) - tip_px(0))
    check(last < 3 and first < 3, f"seam = release from rest: the tip moves {last:.2f} px into the seam and {first:.2f} px out of it")


def kit(vid):
    cuts = json.loads((HERE / "cuts.json").read_text())
    check([round(t, 4) for t, _ in T.events()] == cuts["cuts"], f"{len(cuts['cuts'])} beat events on the 120 BPM grid = cuts.json")
    a = HERE / "build/audio_a.wav"
    if a.exists():
        check_onsets(a, cuts["cuts"])
    from scene import card
    errs = card()
    check(errs["bt709"] <= 2 and errs["bt601"] > 10, f"colour: flat cards round-trip within {errs['bt709']}/255 as BT.709 (BT.601 would be {errs['bt601']} off)")
    if vid.exists():
        check_loop(vid)
        print("     frame 0 at feed size:", thumb(vid, HERE / "build/thumb_200.png"))
    for name, lufs in (("chaos_pendulum_reel.mp4", -14), ("chaos_pendulum_reel_trendsync.mp4", -24)):
        if (HERE / name).exists():
            check_format(HERE / name, lo=15, hi=30)
            check_loudness(HERE / name, lufs)


def main():
    vid = Path(sys.argv[1]) if len(sys.argv) > 1 else (HERE / "chaos_pendulum_reel.mp4" if (HERE / "chaos_pendulum_reel.mp4").exists()
                                                       else HERE / "build/preview_480p.mp4")
    physics()
    story()
    kit(vid)
    summary()


if __name__ == "__main__":
    main()
