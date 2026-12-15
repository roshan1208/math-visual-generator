"""Reel kit (from slice_einstein): beats (cut timing), onsets, synth (our own sound), render, mux, checks.
A reel script imports it with:  sys.path.insert(0, str(<Math_visual_generator>/core)); from reel import synth, beats, checks
Workflow: REELS_PLANS.md (plan) -> cuts.json (beats) -> picture (render.py peek/overview/draft/hd) -> audio.py (synth)
-> mux.py draft|hd -> verify.py (checks + the reel's maths).
"""
