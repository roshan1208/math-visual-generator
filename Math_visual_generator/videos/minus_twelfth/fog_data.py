"""Fog (smoothed-sum) data for minus_twelfth, same formulas as verify.py.

total(shape, N) = sum n * eta(n/N);  curve = C * N^2;  gap = total - curve -> -1/12 for every smooth fog.
Run: python videos/minus_twelfth/fog_data.py  -> three/src/shots/data/minus_twelfth_fog.json
scene.py imports FOGS / total / curve from here, so the 2D graph and the 3D road show the same numbers.
"""
import json
import math
from pathlib import Path

FOGS = {  # name: (eta, C = integral of x * eta(x) dx); the narration's three fogs in order
    "exp": (lambda x: math.exp(-x), 1.0),  # fades evenly
    "gauss": (lambda x: math.exp(-x * x), 0.5),  # lingers, then drops
    "sech": (lambda x: 1 / math.cosh(x), 2 * 0.915965594177219),  # fades slowly (2 x Catalan)
}
N_GRID = [round(3 * (400 / 3) ** (k / 31), 4) for k in range(32)]  # how thin the fog is: N = 3 ... 400, log spaced
TILES = 160  # tiles the 3D road draws to the horizon


def total(shape: str, N: float) -> float:
    eta, _ = FOGS[shape]
    return math.fsum(n * eta(n / N) for n in range(1, int(60 * N) + 2))


def curve(shape: str, N: float) -> float:
    return FOGS[shape][1] * N * N


def main():
    out = {"tiles": TILES, "N": N_GRID, "fogs": {}}
    for shape, (eta, C) in FOGS.items():
        tots = [total(shape, N) for N in N_GRID]
        gaps = [t - curve(shape, N) for t, N in zip(tots, N_GRID)]
        assert abs(gaps[-1] + 1 / 12) < 1e-3, (shape, gaps[-1])
        out["fogs"][shape] = {
            "C": C,
            "total": [round(t, 4) for t in tots],
            "curve": [round(curve(shape, N), 4) for N in N_GRID],
            "gap": [round(g, 5) for g in gaps],
            # per-tile weight eta(n/N): rows = N_GRID, cols = tile 1..TILES (the numeral's brightness on the road)
            "weights": [[round(eta(n / N), 4) for n in range(1, TILES + 1)] for N in N_GRID],
        }
        print(f"{shape:6s} C={C:.4f}  gap at N=3: {gaps[0]:+.5f}  N=400: {gaps[-1]:+.5f}  (-1/12 = {-1/12:+.5f})")
    dst = Path(__file__).resolve().parents[2] / "three/src/shots/data/minus_twelfth_fog.json"
    dst.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {dst} ({dst.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
