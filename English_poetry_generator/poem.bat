@echo off
rem English_poetry_generator - single entry point.
rem   poem                          -> process every pending folder in videos\r
rem   poem "dickinson hope poem"    -> make one video for this idea
set PYTHONIOENCODING=utf-8
python "%~dp0poem.py" %*
