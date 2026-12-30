@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
echo ==========================================
echo   继续教育看板 -^> 云端一键更新
echo ==========================================
py -3.13 "%~dp0sync.py"
echo.
pause
