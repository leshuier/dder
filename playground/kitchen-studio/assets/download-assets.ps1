# 从 manifest.json 下载全部素材（URL 必须来自 Pexels 照片页，不可手拼 ID）
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifest = Get-Content (Join-Path $base "manifest.json") -Raw | ConvertFrom-Json
$ua = "Mozilla/5.0"
$ok = 0; $fail = @()

function Save-Url($url, $out) {
  curl.exe -sL -A $ua $url -o $out | Out-Null
  if ((Test-Path $out) -and ((Get-Item $out).Length -gt 3000)) { return $true }
  Remove-Item $out -Force -ErrorAction SilentlyContinue
  return $false
}

foreach ($section in @("pantry", "dishes", "tools")) {
  $folder = if ($section -eq "dishes") { "dishes" } else { $section }
  $obj = $manifest.$section
  foreach ($prop in $obj.PSObject.Properties) {
    $name = $prop.Name
    $url = $prop.Value
    $file = if ($section -eq "dishes") { "$name.jpg" } else { "$name.jpg" }
    $out = Join-Path $base "$folder\$file"
    if (Save-Url $url $out) { $ok++ } else { $fail += "$folder/$file" }
  }
}

Write-Host "OK: $ok"
if ($fail.Count) { Write-Host "FAIL:"; $fail | ForEach-Object { Write-Host "  $_" } }
