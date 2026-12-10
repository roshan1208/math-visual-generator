@echo off
rem Gita_generator - single entry point.
rem   gita                        -> process every pending folder in videos\r
rem   gita "gita 2.47 karma"      -> make one video for this idea
set PYTHONIOENCODING=utf-8
python "%~dp0gita.py" %*
