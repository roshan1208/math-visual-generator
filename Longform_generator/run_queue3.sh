#!/bin/bash
cd /c/Users/RY38682/Documents/Personal/Learning/shorts-factory/Longform_generator
until [ -f run_r_pioneer.log ] && grep -qE "^done:|Traceback" run_r_pioneer.log; do sleep 30; done
PYTHONUNBUFFERED=1 python -u long.py "The Voyager Golden Record: what humanity chose to tell aliens in 1977, how it was made, and what was left out" --render > run_r_golden.log 2>&1
PYTHONUNBUFFERED=1 python -u long.py "New Horizons and Pluto: the spacecraft that went silent ten days before the flyby after a nine-year journey" --render > run_r_nh.log 2>&1
