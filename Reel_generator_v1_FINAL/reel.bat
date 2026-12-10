@echo off
rem Reel_generator — single entry point.
rem   reel                      -> process every pending folder in videos\
rem   reel "your video idea"    -> make one video for this idea
python "%~dp0reel.py" %*
