# 开机/登录后通过 WSL 启动 9Router + Hermes Gateway + Dashboard（调用原有 bash 脚本）
$ErrorActionPreference = 'Continue'
$LogDir = Join-Path $env:USERPROFILE '.hermes\logs'
$LogFile = Join-Path $LogDir 'windows-autostart.log'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

function Write-Log([string]$Msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Msg
    Add-Content -Path $LogFile -Value $line
}

Write-Log 'autostart begin'

# 等待 WSL 就绪（开机后 WSL 可能尚未启动）
$wslReady = $false
for ($i = 0; $i -lt 36; $i++) {
    wsl -e true 2>$null
    if ($LASTEXITCODE -eq 0) {
        $wslReady = $true
        break
    }
    Start-Sleep -Seconds 5
}
if (-not $wslReady) {
    Write-Log 'WSL not ready after 180s, abort'
    exit 1
}

Start-Sleep -Seconds 20
Write-Log 'starting 9router'
$out9 = wsl -e bash -lc 'bash /mnt/e/code/dder/scripts/start-9router-bg.sh' 2>&1
Write-Log ($out9 -join "`n")

Start-Sleep -Seconds 5
Write-Log 'starting hermes gateway'
$outG = wsl -e bash -lc 'bash /mnt/e/code/dder/scripts/start-hermes-gateway-bg.sh' 2>&1
Write-Log ($outG -join "`n")

Start-Sleep -Seconds 3
Write-Log 'starting hermes dashboard'
$outD = wsl -e bash -lc 'bash /mnt/e/code/dder/scripts/start-hermes-dashboard-bg.sh' 2>&1
Write-Log ($outD -join "`n")

Write-Log 'autostart done'
