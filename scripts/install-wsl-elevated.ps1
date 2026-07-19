# 以管理员运行：右键 install-wsl-admin.bat → 以管理员身份运行
$Log = "$env:TEMP\dder-wsl-install.log"
Set-Content -Path $Log -Value ""
function Log($msg) {
    $line = "[$(Get-Date -Format 'HH:mm:ss')] $msg"
    Add-Content -Path $Log -Value $line
    Write-Host $line
}

Log "=== dder WSL install (elevated) ==="

foreach ($feat in @('Microsoft-Windows-Subsystem-Linux','VirtualMachinePlatform')) {
    $info = dism.exe /online /get-featureinfo /featurename:$feat 2>&1 | Out-String
    if ($info -match '已启用') { Log "$feat : enabled" }
    elseif ($info -match '已禁用') {
        Log "Enabling $feat ..."
        $r = dism.exe /online /enable-feature /featurename:$feat /all /norestart 2>&1 | Out-String
        Log $r.Trim()
    } else { Log "DISM $feat : $info" }
}

Log "winget install Microsoft.WSL ..."
$wingetOut = winget install --id Microsoft.WSL -e --accept-source-agreements --accept-package-agreements 2>&1 | Out-String
Log $wingetOut.Trim()
Log "winget exit: $LASTEXITCODE"

Log "wsl --update"
Log (wsl --update 2>&1 | Out-String).Trim()

Log "wsl --set-default-version 2"
Log (wsl --set-default-version 2 2>&1 | Out-String).Trim()

Log "wsl --install -d Ubuntu --no-launch"
Log (wsl --install -d Ubuntu --no-launch 2>&1 | Out-String).Trim()

Start-Sleep -Seconds 5
Log "wsl -l -v:"
Log (wsl -l -v 2>&1 | Out-String).Trim()

Log "DONE. Log: $Log"
if (-not $env:DDER_NONINTERACTIVE) {
    Write-Host "`n按 Enter 关闭此窗口..." -ForegroundColor Green
    Read-Host
}
