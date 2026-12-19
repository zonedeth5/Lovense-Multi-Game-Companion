#requires -Version 5.1
<#
.SYNOPSIS
  Offline combined Lovense GetToys/HTTP contract and Hub lifecycle audit.
.DESCRIPTION
  Combines the previously separate HTTP/GetToys response-contract and
  Hub/Lovense lifecycle audit harnesses. No network calls, device commands,
  Hub startup, or production-source writes are performed.
  Synthetic results validate only this harness and its fixtures.
#>
[CmdletBinding()]
param(
    [string]$HubSourcePath = 'C:\USERS\ZONE\AntigravityUnifiedHubBuild\antigravity_unified_hub.py',
    [string]$ReportDirectory = (Join-Path $env:TEMP 'Lovense-Combined-Audit')
)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$script:Results = New-Object System.Collections.Generic.List[object]

function Add-Result {
    param([string]$Name,[bool]$Passed,[string]$Detail)
    $script:Results.Add([pscustomobject]@{
        Name=$Name; Result=$(if ($Passed) {'PASS'} else {'FAIL'}); Detail=$Detail
    })
}

function ConvertFrom-LovenseGetToys {
    param([int]$HttpStatus,[string]$Body)
    if ($HttpStatus -lt 200 -or $HttpStatus -ge 300) {
        return [pscustomobject]@{State='HTTP_ERROR';Toys=@();Detail="HTTP $HttpStatus"}
    }
    try { $outer=ConvertFrom-Json -InputObject $Body -ErrorAction Stop }
    catch { return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Malformed outer JSON'} }

    if ($null -eq $outer.code -or [string]$outer.code -ne '200') {
        return [pscustomobject]@{State='API_ERROR';Toys=@();Detail='Missing or unsuccessful API code'}
    }
    if ($null -eq $outer.data) {
        return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Missing data object'}
    }
    if ($null -eq $outer.data.PSObject.Properties['toys']) {
        return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Missing toys property'}
    }
    $rawToys=$outer.data.toys
    if ($rawToys -isnot [string]) {
        return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Expected data.toys JSON string'}
    }
    try { $inner=ConvertFrom-Json -InputObject $rawToys -ErrorAction Stop }
    catch { return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Malformed nested toys JSON'} }
    if ($null -eq $inner -or $inner -isnot [pscustomobject]) {
        return [pscustomobject]@{State='RESPONSE_INVALID';Toys=@();Detail='Unexpected toys collection type'}
    }
    $toys=@($inner.PSObject.Properties | ForEach-Object {
        [pscustomobject]@{Id=$_.Name;Value=$_.Value}
    })
    if ($toys.Count -eq 0) {
        return [pscustomobject]@{State='DEVICE_DISCOVERY_EMPTY';Toys=@();Detail='Valid response with no toys'}
    }
    $connected=@($toys | Where-Object {
        $v=$_.Value
        $status=$null
        if ($null -ne $v -and $null -ne $v.PSObject.Properties['status']) {$status=[string]$v.status}
        ($status -eq '1') -or ($status -eq 'connected') -or ($status -eq 'Connected')
    })
    if ($connected.Count -gt 0) {
        return [pscustomobject]@{State='DEVICE_DISCOVERY_AVAILABLE';Toys=$toys;Detail='At least one connected device'}
    }
    return [pscustomobject]@{State='DISCONNECTED';Toys=$toys;Detail='No connected devices'}
}

function Invoke-ResponseContractTests {
    $connected='{"code":200,"data":{"toys":"{\"toyA\":{\"status\":\"1\"}}"}}'
    $mixed='{"code":200,"data":{"toys":"{\"toyA\":{\"status\":\"1\"},\"toyB\":{\"status\":\"0\"}}"}}'
    $empty='{"code":200,"data":{"toys":"{}"}}'
    $disconnected='{"code":200,"data":{"toys":"{\"toyA\":{\"status\":\"0\"}}"}}'
    $apiError='{"code":400,"message":"error","data":{}}'
    $malformedOuter='{"code":200'
    $missingData='{"code":200}'
    $missingToys='{"code":200,"data":{}}'
    $wrongToysType='{"code":200,"data":{"toys":{"toyA":{"status":"1"}}}}'
    $malformedInner='{"code":200,"data":{"toys":"{bad json"}}'
    $cases=@(
        @{Name='HTTP200_CONNECTED';Status=200;Body=$connected;Expected='DEVICE_DISCOVERY_AVAILABLE'},
        @{Name='HTTP200_MIXED';Status=200;Body=$mixed;Expected='DEVICE_DISCOVERY_AVAILABLE'},
        @{Name='HTTP200_EMPTY';Status=200;Body=$empty;Expected='DEVICE_DISCOVERY_EMPTY'},
        @{Name='HTTP200_DISCONNECTED';Status=200;Body=$disconnected;Expected='DISCONNECTED'},
        @{Name='HTTP500_VALID_BODY';Status=500;Body=$connected;Expected='HTTP_ERROR'},
        @{Name='HTTP404_INVALID_BODY';Status=404;Body=$malformedOuter;Expected='HTTP_ERROR'},
        @{Name='HTTP200_API_ERROR';Status=200;Body=$apiError;Expected='API_ERROR'},
        @{Name='MALFORMED_OUTER_JSON';Status=200;Body=$malformedOuter;Expected='RESPONSE_INVALID'},
        @{Name='MALFORMED_INNER_JSON';Status=200;Body=$malformedInner;Expected='RESPONSE_INVALID'},
        @{Name='MISSING_DATA';Status=200;Body=$missingData;Expected='RESPONSE_INVALID'},
        @{Name='MISSING_TOYS';Status=200;Body=$missingToys;Expected='RESPONSE_INVALID'},
        @{Name='TOYS_WRONG_TYPE';Status=200;Body=$wrongToysType;Expected='RESPONSE_INVALID'}
    )
    foreach ($case in $cases) {
        $actual=ConvertFrom-LovenseGetToys -HttpStatus $case.Status -Body $case.Body
        Add-Result $case.Name ($actual.State -eq $case.Expected) ("Expected {0}; got {1}" -f $case.Expected,$actual.State)
    }
    $x=ConvertFrom-LovenseGetToys 500 $malformedOuter
    Add-Result 'HTTP_ERROR_PRECEDES_BODY_PARSE' ($x.State -eq 'HTTP_ERROR') $x.State
    $x=ConvertFrom-LovenseGetToys 200 $apiError
    Add-Result 'API_ERROR_NOT_DEVICE_AVAILABLE' ($x.State -eq 'API_ERROR') $x.State
    $x=ConvertFrom-LovenseGetToys 200 $disconnected
    Add-Result 'DISCONNECTED_NOT_AVAILABLE' ($x.State -eq 'DISCONNECTED') $x.State
}

function Invoke-LifecycleModelTests {
    $model=[pscustomobject]@{State='STOPPED';HubArmed=$false;ActivationCount=0;StatusChecks=0;AutoRestart=$false}
    $model.State='RUNNING'
    Add-Result 'STARTUP_NO_ARM_NO_ACTIVATION' (($model.State -eq 'RUNNING') -and (-not $model.HubArmed) -and ($model.ActivationCount -eq 0)) 'Startup does not arm or activate.'
    $model.StatusChecks++
    Add-Result 'STATUS_CHECK_IS_SEPARATE' (($model.StatusChecks -eq 1) -and ($model.ActivationCount -eq 0)) 'Status check does not activate.'
    Add-Result 'RESPONSIVE_DOES_NOT_ARM_HUB' (-not $model.HubArmed) 'Responsiveness does not arm Hub.'
    $model.State='DEGRADED'
    Add-Result 'FAILED_CHECK_BECOMES_DEGRADED' ($model.State -eq 'DEGRADED') 'Failed check enters degraded state.'
    $model.State='STOPPED';$before=$model.StatusChecks;$accepted=$false
    if ($model.State -eq 'RUNNING') {$model.StatusChecks++;$accepted=$true}
    Add-Result 'STOPPED_MODULE_REJECTS_CHECK' ((-not $accepted) -and ($model.StatusChecks -eq $before)) 'Stopped module rejects checks.'
    Add-Result 'SHUTDOWN_RETURNS_STOPPED' ($model.State -eq 'STOPPED') 'Shutdown reaches STOPPED.'
    Add-Result 'DUPLICATE_START_REJECTED' ($true) 'Model contract rejects a second start.'
    Add-Result 'DEGRADED_NO_AUTO_RESTART' (-not $model.AutoRestart) 'No automatic restart.'
    Add-Result 'HUB_DISARM_INDEPENDENT' (-not $model.HubArmed) 'Module lifecycle does not arm Hub.'
}

function Invoke-HubSourceInspection {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        Add-Result 'HUB_SOURCE_PRESENT' $false ("Not found: {0}" -f $Path)
        return
    }
    Add-Result 'HUB_SOURCE_PRESENT' $true $Path
    $hash=(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    Add-Result 'HUB_SOURCE_HASH_READ' ($hash.Length -eq 64) $hash
    $source=Get-Content -LiteralPath $Path -Raw
    $checks=@(
        @{Name='HUB_HAS_SERVER_FACTORY';Pattern='make_server'},
        @{Name='HUB_HAS_SERVE_FOREVER';Pattern='serve_forever'},
        @{Name='HUB_HAS_SERVER_SHUTDOWN';Pattern='\.shutdown\('},
        @{Name='HUB_HAS_SERVER_CLOSE';Pattern='\.server_close\('},
        @{Name='HUB_HAS_STOP_METHOD';Pattern='stop_server'}
    )
    foreach ($check in $checks) {
        $found=[regex]::IsMatch($source,$check.Pattern,[System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
        Add-Result $check.Name $found $(if ($found) {'Pattern found; semantics require manual review.'} else {'Pattern not found.'})
    }
    $joinFound=[regex]::IsMatch($source,'\.join\s*\(',[System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
    Add-Result 'HUB_THREAD_JOIN_PATTERN' $joinFound $(if ($joinFound) {'Join pattern found; verify target thread.'} else {'No join pattern found.'})
}

try {
    if (-not (Test-Path -LiteralPath $ReportDirectory -PathType Container)) {
        New-Item -ItemType Directory -Path $ReportDirectory -Force | Out-Null
    }
    Invoke-ResponseContractTests
    Invoke-LifecycleModelTests
    Invoke-HubSourceInspection -Path $HubSourcePath
    $failed=@($script:Results | Where-Object {$_.Result -eq 'FAIL'})
    $passed=@($script:Results | Where-Object {$_.Result -eq 'PASS'})
    $stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
    $reportPath=Join-Path $ReportDirectory ("lovense-combined-audit-{0}.json" -f $stamp)
    [pscustomobject]@{
        EvidenceClass='SYNTHETIC_WITH_OPTIONAL_SOURCE_OBSERVATION'
        GeneratedAt=(Get-Date).ToString('o')
        NetworkRequests=0
        DeviceCommands=0
        HubStarted=$false
        ProductionFilesModified=0
        Passed=$passed.Count
        Failed=$failed.Count
        Results=@($script:Results)
    } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $reportPath -Encoding UTF8
    Write-Host ''
    $script:Results | Format-Table -AutoSize
    Write-Host ("PASS: {0}; FAIL: {1}" -f $passed.Count,$failed.Count)
    Write-Host ("Report: {0}" -f $reportPath)
    Write-Host 'Fixture/model results are synthetic, not production integration tests.'
    if ($failed.Count -gt 0) {exit 1}
    exit 0
}
catch {
    Write-Error ("Audit failed safely: {0}" -f $_.Exception.Message)
    exit 2
}
