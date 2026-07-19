# Backup Forgejo data volume (run from deploy/forgejo)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$stamp = Get-Date -Format "yyyy-MM-dd-HHmm"
$dest = Join-Path $here "backups\forgejo-$stamp"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

Write-Host "Stopping forgejo for consistent backup..."
docker compose -f (Join-Path $here "docker-compose.yml") stop forgejo

$vol = "forgejo_forgejo-data"
if (-not (docker volume inspect $vol 2>$null)) {
    $vol = "forgejo-data"
}
docker run --rm -v "${vol}:/data" -v "${dest}:/backup" alpine tar czf /backup/data.tar.gz -C /data .

docker compose -f (Join-Path $here "docker-compose.yml") start forgejo
Write-Host "Backup written to $dest\data.tar.gz"
