"""Fit the trend's knife-cut times: 14 runs (1,1,2,2,4,...,64,64 cuts = 127 vertical + 127 horizontal), each a
periodic chop separated by a short pause. Short runs take the detected transients; long runs are fitted by the kit
(core/reel/beats.fit_run: grid search on high-band flux, then per-hit snap). Writes cuts.json and the shot's copy.
   python fit_cuts.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "core"))
from reel import beats  # noqa: E402

HERE = Path(__file__).parent
SIZES = [1, 1, 2, 2, 4, 4, 8, 8, 16, 16, 32, 32, 64, 64]


def main():
    import json
    tt, d = beats.hf_flux(HERE / "build/trend/trend.wav")
    ev = json.loads((HERE / "build/trend/onsets.json").read_text())["onsets"]
    groups, prev = [], -1.0
    for v in ev:                            # first transient of each triple (its clicks are 33 + 66 ms apart)
        if v - prev > 0.08:
            groups.append(v)
        prev = v
    early = [g for g in groups if g < 9.2][:30]
    assert len(early) == 30, len(early)

    cuts, runs, k = list(early), [], 0
    for n in SIZES[:8]:
        runs.append({"n": n, "start": early[k], "period": round(float(np.mean(np.diff(early[k:k + n]))) if n > 1 else 0, 4)})
        k += n
    # long runs: rough start and period read off the onset listing, then the kit's grid fit
    guess = [(9.318, 0.110), (11.278, 0.100), (13.078, 0.070), (15.538, 0.064), (17.80, 0.050), (21.23, 0.047)]
    for n, (s0, p0) in zip(SIZES[8:], guess):
        hits, info = beats.fit_run(tt, d, n, s0, p0)
        runs.append(info)
        cuts += hits
    cuts = [round(c, 4) for c in cuts]
    assert len(cuts) == 254
    beats.write_cuts(HERE / "cuts.json", cuts, "trend knife onsets (timing only)",
                     copies=[HERE.parents[2] / "three/src/shots/data/slice_einstein_cuts.json"], runs=runs)
    for r in runs:
        print(r)
    print("first", cuts[:3], "last", cuts[-3:])


if __name__ == "__main__":
    main()
