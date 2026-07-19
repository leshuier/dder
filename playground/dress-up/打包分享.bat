@echo off
setlocal
set "DIR=%~dp0"
set "ZIP=%DIR%婵咪媛咪工作室-发给朋友.zip"

powershell -NoProfile -Command ^
  "Compress-Archive -Path @('%DIR%index.html','%DIR%打开游戏.bat','%DIR%给朋友.txt') -DestinationPath '%ZIP%' -Force"

echo.
echo 已打好包: %ZIP%
echo.
echo 用微信 / QQ 把这个 zip 发给朋友即可。
echo 对方解压后双击「打开游戏.bat」或 index.html 就能玩。
echo.
explorer /select,"%ZIP%"
pause
