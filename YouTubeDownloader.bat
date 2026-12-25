@echo off
setlocal
cd /d %~dp0
title CODYGUYIND YT DOWNLOADER 8K

rem --- find Python (python, then py launcher) ---
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  echo Python nahi mila. python.org se install karo, "Add to PATH" tick karo.
  echo Phir is file ko dobara chalao.
  pause
  exit /b 1
)

rem --- pre-install yt-dlp if the module is missing (app also retries itself,
rem     and falls back to standalone yt-dlp.exe if pip fails) ---
%PY% -c "import yt_dlp" >nul 2>nul
if errorlevel 1 (
  echo yt-dlp install ho raha hai, ek minute ruko...
  %PY% -m pip install --user -U yt-dlp
  if errorlevel 1 (
    echo pip se install fail hua - app khud yt-dlp.exe download karke chalega.
    echo Details ke liye yt-dlp-install.log dekho.
  )
)

rem --- ffmpeg is needed to merge 1080p+ video+audio and to make MP3 ---
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo NOTE: ffmpeg nahi mila. 1080p+ merge aur MP3 ke liye ffmpeg chahiye.
  echo Install:  winget install Gyan.FFmpeg   ^(phir app restart karo^)
  echo Ya ffmpeg.org se download karke PATH me add karo.
)

rem --- launch (pythonw = no console window; fall back to python) ---
where pythonw >nul 2>nul && start "" pythonw YouTubeDownloader.py && exit /b 0
%PY% YouTubeDownloader.py
if errorlevel 1 pause
