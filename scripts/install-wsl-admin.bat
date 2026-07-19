@echo off
:: 右键 → 以管理员身份运行
cd /d E:\code\dder
set DDER_NONINTERACTIVE=1
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install-wsl-elevated.ps1"
echo.
echo 日志: %TEMP%\dder-wsl-install.log
type %TEMP%\dder-wsl-install.log
pause
