#requires -Version 5.1
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$ModuleManifest = Join-Path $PSScriptRoot '..\implementation\MediaToolchain.psd1'
$ModulePath = Join-Path $PSScriptRoot '..\implementation\MediaToolchain.psm1'

if (-not (Test-Path -LiteralPath $ModuleManifest -PathType Leaf)) {
    throw "Module manifest missing: $ModuleManifest"
}
if (-not (Test-Path -LiteralPath $ModulePath -PathType Leaf)) {
    throw "Module source missing: $ModulePath"
}

$tokens = $null
$parseErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
    $ModulePath, [ref]$tokens, [ref]$parseErrors
) | Out-Null
if ($parseErrors.Count -gt 0) {
    $parseErrors | ForEach-Object { Write-Error $_.Message }
    throw "Module parser reported $($parseErrors.Count) error(s)."
}

$testTokens = $null
$testErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
    $PSCommandPath, [ref]$testTokens, [ref]$testErrors
) | Out-Null
if ($testErrors.Count -gt 0) {
    $testErrors | ForEach-Object { Write-Error $_.Message }
    throw "Test harness parser reported $($testErrors.Count) error(s)."
}

Import-Module $ModuleManifest -Force
$expected = @('Get-MediaToolchainStatus', 'Get-MediaEncoderInventory', 'Install-MediaToolchain')
$actual = @(Get-Command -Module MediaToolchain | Select-Object -ExpandProperty Name | Sort-Object)
$expectedSorted = @($expected | Sort-Object)
if (Compare-Object -ReferenceObject $expectedSorted -DifferenceObject $actual) {
    throw "Export mismatch. Expected: $($expectedSorted -join ', '); actual: $($actual -join ', ')"
}

$invalidProfileRejected = $false
try { Install-MediaToolchain -Profile 'NotAProfile' -CheckOnly }
catch { $invalidProfileRejected = $true }
if (-not $invalidProfileRejected) { throw 'Invalid profile was not rejected.' }

Write-Output 'PASS: module and harness parse under the current PowerShell host.'
Write-Output 'PASS: module imports and exports the expected public commands.'
Write-Output 'PASS: invalid profile is rejected.'
Write-Output 'NOT_RUN: package installation, codec smoke tests, and Python profile compatibility.'
