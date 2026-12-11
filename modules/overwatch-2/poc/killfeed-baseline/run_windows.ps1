$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Here

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python launcher 'py' was not found. Install Python 3.10+ and retry."
}

if (-not (Test-Path ".venv")) {
    py -3 -m venv .venv
}
$Python = Join-Path $Here ".venv\Scripts\python.exe"
& $Python -m pip install --upgrade pip
& $Python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed with exit code $LASTEXITCODE" }

& $Python .\run_killfeed_baseline.py
if ($LASTEXITCODE -ne 0) { throw "POC runner failed with exit code $LASTEXITCODE" }

Write-Host "Results written to $Here\results"
