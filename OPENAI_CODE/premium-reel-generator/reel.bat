@echo off
setlocal
rem Premium Reel Generator - Windows entry point.
rem   reel.bat                         process queued jobs in videos\
rem   reel.bat "your video idea"       render one live reel
rem   reel.bat --doctor --dry-run      check the local renderer
where py >nul 2>nul
if %errorlevel%==0 (
  py -3.11 "%~dp0reel.py" %*
) else (
  python "%~dp0reel.py" %*
)
endlocal
