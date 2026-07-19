# Forgejo 一键启动（需已安装 Docker Desktop）
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

$dockerBin = "C:\Program Files\Docker\Docker\resources\bin"
if (Test-Path $dockerBin) {
    $env:PATH = "$dockerBin;$env:PATH"
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "[!] 未检测到 docker。请先安装 Docker Desktop：" -ForegroundColor Yellow
    Write-Host "    winget install Docker.DockerDesktop"
    Write-Host "    安装后重启，再运行本脚本。"
    exit 1
}

if (-not (Test-Path (Join-Path $here ".env"))) {
    Copy-Item (Join-Path $here ".env.example") (Join-Path $here ".env")
    Write-Host "已创建 .env，可按需编辑 FORGEJO_DOMAIN"
}

Set-Location $here
docker compose up -d
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "Forgejo 启动中 → http://localhost:3000" -ForegroundColor Green
Write-Host ""
Write-Host "首次初始化：" -ForegroundColor Cyan
Write-Host "  1. 浏览器打开 http://localhost:3000 完成安装向导"
Write-Host "  2. 创建组织 family-growth、仓库 dder"
Write-Host "  3. 标签：person:婵咪 person:媛咪 domain:school type:mistake"
Write-Host "  4. 生成 Access Token → 写入 WSL ~/.hermes/.env："
Write-Host "       FORGEJO_URL=http://host.docker.internal:3000"
Write-Host "       FORGEJO_REPO=family-growth/dder"
Write-Host "       FORGEJO_TOKEN=gitea_xxx"
Write-Host ""
Write-Host "详细步骤：docs/forgejo-setup.md"
