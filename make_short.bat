@echo off
rem One-command entry point.
rem   make_short                       -> process every pending folder in videos\
rem   make_short "your video idea"     -> make one video for this idea
if "%~1"=="" (
    python run.py --mode live --queue
) else (
    python run.py --mode live --idea %1
)
