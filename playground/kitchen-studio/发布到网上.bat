@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo  ╔══════════════════════════════════════════════╗
echo  ║   婵咪厨房 · 一键发布（Netlify 免费托管）    ║
echo  ╚══════════════════════════════════════════════╝
echo.
echo  即将打开 Netlify 发布页面和本游戏文件夹。
echo.
echo  【只需 3 步，约 30 秒】
echo    1. 把打开的 kitchen-studio 文件夹
echo       拖到浏览器里的虚线框中
echo    2. 等上传完成（约 10 秒）
echo    3. 复制页面上的 https://xxxxx.netlify.app 链接发给朋友
echo.
echo  · 永久有效，不用一直开着电脑
echo  · HTTPS 安全链接，朋友点开即玩
echo  · 无需注册也能发布（可选注册以便以后更新）
echo.
start "" "https://app.netlify.com/drop"
explorer "%~dp0"
echo.
echo  若拖文件夹不方便，可拖上一级目录里的：
echo  kitchen-studio-分享版.zip
echo.
pause
