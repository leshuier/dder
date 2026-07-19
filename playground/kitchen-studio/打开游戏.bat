@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 婵咪媛咪工作室 · 厨房篇
echo.

where npx >nul 2>&1
if %errorlevel%==0 (
  echo 正在启动 http://localhost:8765
  echo 浏览器会自动打开；关闭本窗口即停止服务器
  echo.
  start "" "http://localhost:8765/index.html"
  npx --yes serve -l 8765 .
  goto :eof
)

where python >nul 2>&1
if %errorlevel%==0 (
  echo 正在启动 http://localhost:8765
  start "" "http://localhost:8765/index.html"
  python -m http.server 8765
  goto :eof
)

echo 直接用浏览器打开 index.html（Three.js 已内置，无需联网）
start "" "%~dp0index.html"
