@echo off
chcp 65001 >nul
title Pink Demon Live2D Studio - Web Launcher
cd /d "%~dp0"
echo ============================================
echo   Pink Demon WebGL2 Studio - Starting...
echo ============================================
where python >nul 2>nul
if %errorlevel%==0 (
    echo Starting local web server at http://127.0.0.1:8765/index.html
    start "" "http://127.0.0.1:8765/index.html"
    python -m http.server 8765 --bind 127.0.0.1
    goto :eof
)
echo Python not found, opening index.html directly in browser...
start "" "%~dp0index.html"
