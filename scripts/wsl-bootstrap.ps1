# 一键引导：安装 WSL2 并为 Nous Hermes 做准备
# 需管理员 PowerShell 运行 wsl --install 部分

param(
    [switch]$InstallWsl
)

Write-Host "=== dder × Nous Hermes · WSL 引导 ===" -ForegroundColor Cyan
Write-Host ""

$wslOk = $false
try {
    $distros = wsl -l -q 2>$null
    if ($LASTEXITCODE -eq 0 -and $distros) {
        $wslOk = $true
        Write-Host "[OK] WSL 已安装，发行版: $($distros -join ', ')" -ForegroundColor Green
    }
} catch {}

if (-not $wslOk) {
    Write-Host "[!] 未检测到 WSL 发行版" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请以管理员身份运行："
    Write-Host "  wsl --install -d Ubuntu"
    Write-Host "或："
    Write-Host "  .\scripts\wsl-bootstrap.ps1 -InstallWsl"
    Write-Host ""
    if ($InstallWsl) {
        Write-Host "正在尝试 wsl --install -d Ubuntu（需管理员）..."
        wsl --install -d Ubuntu
    }
    exit 1
}

Write-Host ""
Write-Host "在 WSL (Ubuntu) 内依次执行：" -ForegroundColor Cyan
Write-Host @"

# 1. 安装 Nous Hermes Agent
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
hermes onboard

# 2. 链 dder-wiki skill（Windows 侧也可跑 install-hermes-skill.ps1）
mkdir -p ~/.hermes/skills
ln -sfn /mnt/e/code/dder/skills/dder-wiki ~/.hermes/skills/dder-wiki

# 3. 飞书 Gateway
hermes gateway setup

# 4. 在 dder 工作区对话
cd /mnt/e/code/dder
hermes

"@

Write-Host "Windows 侧链 skill：" -ForegroundColor Cyan
Write-Host "  cd E:\code\dder"
Write-Host "  .\scripts\install-hermes-skill.ps1"
Write-Host ""
Write-Host "文档: docs/windows-setup.md , docs/nous-hermes-setup.md"
