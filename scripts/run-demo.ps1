$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
Set-Location (Split-Path $PSScriptRoot -Parent)

function Invoke-Docker {
    & docker @args
    if ($LASTEXITCODE -ne 0) {
        throw "Docker: код $LASTEXITCODE"
    }
}

Invoke-Docker compose config --quiet
Invoke-Docker compose stop superset
Invoke-Docker compose up -d --wait --wait-timeout 600 trino
Invoke-Docker compose run --rm --no-deps runner
Invoke-Docker compose up -d --no-deps --build --wait --wait-timeout 600 superset
Invoke-Docker ps --filter 'label=com.docker.compose.project=oti-practice-1' --format 'table {{.Names}}\t{{.Status}}'
Get-Content -Encoding UTF8 .\evidence\summary.txt
Write-Output 'Superset: http://localhost:8088'
