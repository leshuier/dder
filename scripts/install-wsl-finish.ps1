# WSL 安装 — 重启后执行此脚本完成 Ubuntu 安装
# 用法: 以管理员 PowerShell 运行 .\scripts\install-wsl-finish.ps1

$ErrorActionPreference = "Continue"
Write-Host "=== WSL 安装收尾 ===" -ForegroundColor Cyan

Write-Host "`n[1/4] 更新 WSL 内核..."
wsl --update

Write-Host "`n[2/4] 设置 WSL2 为默认..."
wsl --set-default-version 2

Write-Host "`n[3/4] 安装 Ubuntu..."
wsl --install -d Ubuntu --no-launch

Write-Host "`n[4/4] 检查发行版..."
Start-Sleep -Seconds 3
wsl -l -v

Write-Host ""
Write-Host "若列表中有 Ubuntu，请运行:  wsl -d Ubuntu" -ForegroundColor Green
Write-Host "首次进入会要求创建 Linux 用户名和密码。"
Write-Host ""
Write-Host "Ubuntu 就绪后，在 WSL 内执行 Hermes 安装："
Write-Host "  curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash"
Write-Host "  hermes onboard"
Write-Host ""
Write-Host "或运行:  .\scripts\wsl-bootstrap.ps1"
