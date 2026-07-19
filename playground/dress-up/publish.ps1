$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$tar = Join-Path (Split-Path $dir -Parent) 'dress-up-site.tar.gz'
$out = Join-Path $dir '公网链接.txt'

Write-Host '正在打包并发布到公网...' -ForegroundColor Yellow

Push-Location $dir
try {
  tar -czf $tar --exclude='dress-up-site.tar.gz' --exclude='dress-up-share.zip' --exclude='_samples' .
} finally {
  Pop-Location
}

$resp = curl.exe -sS -X POST 'https://api.zerodeploy.dev/drop' `
  -H 'Content-Type: application/gzip' `
  --data-binary "@$tar"

$data = ($resp | ConvertFrom-Json).data
$url = $data.url
$exp = $data.expires_at
$claim = $data.claim_token

@"
公网链接: $url

无需密码，直接发给朋友打开即可。
有效期至: $exp （约 72 小时）

过期后：双击「一键发布.bat」重新生成新链接。
永久保留（可选）: https://dashboard.zerodeploy.dev/drop-claim?token=$claim
"@ | Set-Content -Path $out -Encoding UTF8

Write-Host ''
Write-Host '发布成功！' -ForegroundColor Green
Write-Host $url -ForegroundColor Cyan
Write-Host ''
Start-Process $url
