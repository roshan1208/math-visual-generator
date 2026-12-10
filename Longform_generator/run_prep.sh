#!/bin/bash
cd /c/Users/RY38682/Documents/Personal/Learning/shorts-factory/Longform_generator
export LF_TIMELINE_ONLY=1 PYTHONUNBUFFERED=1
python -u long.py "The Pale Blue Dot: why NASA almost never took the most famous photograph of Earth, and what it actually shows" --render > run_p_pbd.log 2>&1 &
python -u long.py "Pioneer 10's last signal and the Pioneer anomaly: the mystery force that puzzled physicists for thirty years" --render > run_p_pioneer.log 2>&1
wait
python -u long.py "The Voyager Golden Record: what humanity chose to tell aliens in 1977, how it was made, and what was left out" --render > run_p_golden.log 2>&1 &
python -u long.py "New Horizons and Pluto: the spacecraft that went silent ten days before the flyby after a nine-year journey" --render > run_p_nh.log 2>&1
wait
