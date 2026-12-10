@echo off
rem Poetry_generator - single entry point.
rem   poetry                     -> process every pending folder in videos\
rem   poetry "kabir dohe on ego" -> make one video for this idea
set PYTHONIOENCODING=utf-8
python "%~dp0poetry.py" %*
