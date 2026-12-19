[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$InputPath,
    [Parameter(Mandatory=$true)][string]$OutputPath,
    [string]$ManifestPath,
    [ValidateRange(0,64)][int]$DHashMaxDistance = 4,
    [string]$Python = "py",
    [switch]$Telemetry
)
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "audit_dataset.py"
if (-not (Test-Path -LiteralPath $script -PathType Leaf)) {
    throw "Missing audit script beside this wrapper: $script"
}
if (-not (Test-Path -LiteralPath $InputPath)) {
    throw "Input does not exist: $InputPath"
}
$pythonArgs = @()
if ($Python -eq "py") { $pythonArgs = @("-3") }
$argsList = $pythonArgs + @(
    $script, "--input", (Resolve-Path -LiteralPath $InputPath).Path,
    "--output-dir", $OutputPath, "--dhash-max-distance", "$DHashMaxDistance"
)
if ($Telemetry) { $argsList += "--telemetry" }
if ($ManifestPath) {
    $argsList += @("--manifest", (Resolve-Path -LiteralPath $ManifestPath).Path)
}
& $Python @argsList
if ($LASTEXITCODE -ne 0) {
    throw "Dataset audit failed with exit code $LASTEXITCODE"
}
