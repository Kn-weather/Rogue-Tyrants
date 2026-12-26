@echo off
rem build.cmd — one-command builder wrapper (Windows).
rem The real logic lives in build.py; run this from anywhere.
rem Usage:  build.cmd            (build index.html from src\ + version.txt)
rem         build.cmd --check    (build with verbose verification)
rem         build.cmd --verify index.html   (byte-compare; never writes)
python "%~dp0build.py" %*
