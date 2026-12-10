#!/bin/bash
cd /c/Users/RY38682/Documents/Personal/Learning/shorts-factory/Longform_generator
until grep -qE "^done:|Traceback" run_r_hubble.log; do sleep 30; done
PYTHONUNBUFFERED=1 python -u long.py "The Pale Blue Dot: why NASA almost never took the most famous photograph of Earth, and what it actually shows" --render > run_r_pbd.log 2>&1
PYTHONUNBUFFERED=1 python -u long.py "Pioneer 10's last signal and the Pioneer anomaly: the mystery force that puzzled physicists for thirty years" --render > run_r_pioneer.log 2>&1
