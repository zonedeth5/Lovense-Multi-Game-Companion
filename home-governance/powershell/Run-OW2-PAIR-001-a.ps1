[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'Invoke-OfflineItem.ps1') -Item 'OW2-PAIR-001.a'
exit $LASTEXITCODE
