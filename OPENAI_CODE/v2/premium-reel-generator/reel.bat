@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "FFMPEG_BIN="
for /r "%CD%\tools\ffmpeg" %%F in (ffmpeg.exe) do if not defined FFMPEG_BIN set "FFMPEG_BIN=%%~dpF"
if defined FFMPEG_BIN set "PATH=%FFMPEG_BIN%;%PATH%"

if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" reel.py %*
) else (
  python reel.py %*
)
exit /b %ERRORLEVEL%
