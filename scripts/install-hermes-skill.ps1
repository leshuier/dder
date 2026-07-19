# 安装 dder-wiki Skill 到 Nous Hermes Agent
# 用法: .\scripts\install-hermes-skill.ps1

$ErrorActionPreference = "Stop"
$DderRoot = Split-Path -Parent $PSScriptRoot
$SkillSrc = Join-Path $DderRoot "skills\dder-wiki"

Write-Host "dder root: $DderRoot"
Write-Host "skill:     $SkillSrc"

# 检测 WSL
$wslList = wsl -l -q 2>$null
if ($LASTEXITCODE -ne 0 -or -not $wslList) {
    Write-Host ""
    Write-Host "未检测到 WSL。请先安装 WSL2 + Ubuntu，见 docs/windows-setup.md"
    Write-Host ""
    Write-Host "手动复制 skill 到 Hermes（Linux/macOS）："
    Write-Host "  ln -s $SkillSrc ~/.hermes/skills/dder-wiki"
    exit 1
}

$wslDder = "/mnt/e/code/dder"
if ($DderRoot -notmatch "^[Ee]:\\") {
    $drive = $DderRoot.Substring(0, 1).ToLower()
    $rest = $DderRoot.Substring(2) -replace '\\', '/'
    $wslDder = "/mnt/$drive$rest"
}

$cmd = @"
mkdir -p ~/.hermes/skills && \
ln -sfn '$wslDder/skills/dder-wiki' ~/.hermes/skills/dder-wiki && \
ls -la ~/.hermes/skills/dder-wiki/SKILL.md && \
echo 'OK: dder-wiki skill linked'
"@

Write-Host "在 WSL 中执行..."
wsl bash -lc $cmd

Write-Host ""
Write-Host "下一步（WSL 内）："
Write-Host "  hermes gateway setup   # 飞书"
Write-Host "  cd $wslDder && hermes"
