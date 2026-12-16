<#
.SYNOPSIS
  Build / test / package the Lovense Multi-Game Companion prototype. Needs only a JDK 21+.
.EXAMPLE
  .\build.ps1            # compile + run tests + build jar
  .\build.ps1 -Package   # also build a self-contained app folder with LMGC.exe (jpackage, no WiX needed)
  .\build.ps1 -Run       # build and launch
#>
param([switch]$Package, [switch]$Run, [switch]$SkipTests)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$out = Join-Path $PSScriptRoot 'build'
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory -Force "$out\classes", "$out\test-classes", "$out\dist" | Out-Null

$coreSrc = @(Get-ChildItem ..\src\main\java -Recurse -Filter *.java | ForEach-Object FullName)
$protoSrc = @(Get-ChildItem src -Recurse -Filter *.java | ForEach-Object FullName)
$src = $coreSrc + $protoSrc
& javac --release 21 -Xlint:all,-serial -Werror -encoding UTF-8 -d "$out\classes" @src
if ($LASTEXITCODE) { throw 'compile failed' }

if (-not $SkipTests) {
    $tests = @(Get-ChildItem test -Recurse -Filter *.java | ForEach-Object FullName)
    & javac --release 21 -encoding UTF-8 -cp "$out\classes" -d "$out\test-classes" @tests
    if ($LASTEXITCODE) { throw 'test compile failed' }
    & java '-Djava.awt.headless=true' -cp "$out\classes;$out\test-classes" lmgc.AllTests
    if ($LASTEXITCODE) { throw 'tests failed' }
}

& jar --create --file "$out\dist\lmgc.jar" --main-class lmgc.App -C "$out\classes" .
if ($LASTEXITCODE) { throw 'jar failed' }
Write-Host "Built $out\dist\lmgc.jar"

if ($Package) {
    & jpackage --type app-image --name LMGC --input "$out\dist" --main-jar lmgc.jar --main-class lmgc.App `
        --dest "$out\app" --java-options '-Dsun.java2d.uiScale=1' --app-version 0.1.0 `
        --description 'Lovense Multi-Game Companion prototype'
    if ($LASTEXITCODE) { throw 'jpackage failed' }
    Copy-Item -Recurse -Force (Join-Path $PSScriptRoot 'integrations') (Join-Path "$out\app\LMGC" 'integrations')
    Copy-Item -Recurse -Force (Join-Path $PSScriptRoot 'dl') (Join-Path "$out\app\LMGC" 'dl')
    Write-Host "Packaged $out\app\LMGC\LMGC.exe"
}

if ($Run) { & java '-Dsun.java2d.uiScale=1' -jar "$out\dist\lmgc.jar" }
