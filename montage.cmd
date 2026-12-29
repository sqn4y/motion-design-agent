@echo off
cd /d "%~dp0"
set "PATH=%CD%\.tools\node;%CD%\.tools\ffmpeg\bin;%CD%\.venv\Scripts;%CD%\node_modules\.bin;%PATH%"
set "HYPERFRAMES_FFMPEG_PATH=%CD%\.tools\ffmpeg\bin\ffmpeg.exe"
set "HYPERFRAMES_FFPROBE_PATH=%CD%\.tools\ffmpeg\bin\ffprobe.exe"
set "PUPPETEER_EXECUTABLE_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe"
cmd.exe /K
