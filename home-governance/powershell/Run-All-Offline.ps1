[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'
$items = @('a','b','c','d','e','f','g')
$results = @()
foreach ($suffix in $items) {
    $script = Join-Path $PSScriptRoot ("Run-OW2-PAIR-001-{0}.ps1" -f $suffix)
    Write-Host ''
    Write-Host "===== OW2-PAIR-001.$suffix ====="
    $process = Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoProfile','-File', $script) -NoNewWindow -Wait -PassThru
    $results += [pscustomobject]@{ Item = "OW2-PAIR-001.$suffix"; ExitCode = $process.ExitCode; Status = if ($process.ExitCode -eq 0) {'PASS'} elseif ($process.ExitCode -eq 2) {'BLOCKED'} else {'FAIL'} }
}
$results | Format-Table -AutoSize
$summaryDir = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../artifacts/offline-checks'))
$null = New-Item -ItemType Directory -Force -Path $summaryDir
$summaryPath = Join-Path $summaryDir ("batch-summary-{0}.json" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
$results | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $summaryPath -Encoding UTF8
Write-Host "Batch summary: $summaryPath"
if (@($results | Where-Object { $_.Status -eq 'FAIL' }).Count -gt 0) { exit 1 }
if (@($results | Where-Object { $_.Status -eq 'BLOCKED' }).Count -gt 0) { exit 2 }
exit 0
