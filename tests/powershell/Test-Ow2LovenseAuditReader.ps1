$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2

$script:Assertions = 0
function Assert-Equal {
    param([object]$Expected, [object]$Actual, [string]$Message)
    $script:Assertions++
    if ($Expected -ne $Actual) {
        throw "ASSERT EQUAL FAILED: $Message; expected=[$Expected], actual=[$Actual]"
    }
}
function Assert-Throws {
    param([scriptblock]$Action, [string]$Message)
    $script:Assertions++
    $threw = $false
    try { & $Action } catch { $threw = $true }
    if (-not $threw) { throw "ASSERT THROWS FAILED: $Message" }
}
function Copy-JsonObject {
    param([string]$Json)
    return (ConvertFrom-Json -InputObject $Json)
}
function Convert-TestObjectToJson {
    param([object]$Object)
    return (ConvertTo-Json -InputObject $Object -Depth 12 -Compress)
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseCore.psm1') -Force
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseAudit.psm1') -Force
$readerPath = Join-Path $repoRoot 'src\powershell\Ow2LovenseAuditReader.psm1'
if (-not (Test-Path -LiteralPath $readerPath -PathType Leaf)) {
    throw 'RED EXPECTED: Ow2LovenseAuditReader.psm1 is not implemented yet.'
}
Import-Module $readerPath -Force

$session = New-Ow2LovenseSession
$session = Set-Ow2LovenseProfile -Session $session -Profile 'OVERWATCH_2'
$session = Add-Ow2SyntheticEvent -Session $session -Event @{
    EventId = 'SYNTH-READER-001'
    EventType = 'THREAT'
    ObservedAt = '2026-12-19T06:00:00Z'
    EvidenceClass = 'SIMULATION'
}
$session = Set-Ow2MockToyTarget -Session $session -ToyId 'MOCK-TOY-001'
[void](New-Ow2CommandPreview -Session $session -Action 'VIBRATE')
$record = New-Ow2SessionAuditRecord -Session $session -RecordedAt '2026-12-19T06:01:00Z'
$validJson = ConvertTo-Ow2LovenseAuditJson -AuditRecord $record

$loaded = Read-Ow2LovenseAuditRecord -Json $validJson
Assert-Equal 'OW2_LOVENSE_SESSION_AUDIT' $loaded.RecordType 'valid record type'
Assert-Equal '1.0.0' $loaded.SchemaVersion 'valid schema version'
Assert-Equal 1 $loaded.Session.EventCount 'valid event count'
Assert-Equal 'SYNTH-READER-001' $loaded.Session.Events[0].EventId 'valid event identity'
Assert-Equal $false $loaded.Session.LastPreview.Dispatch 'dispatch remains disabled'

Assert-Throws { Read-Ow2LovenseAuditRecord -Json '{' } 'malformed JSON rejected'

$x = Copy-JsonObject $validJson
$x.SchemaVersion = '9.9.9'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'unknown schema rejected'

$x = Copy-JsonObject $validJson
$x.EvidenceClass = 'EMPIRICAL'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'non-simulation record rejected'

$x = Copy-JsonObject $validJson
$x.Session.EventCount = 2
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'event count mismatch rejected'

$x = Copy-JsonObject $validJson
$x.Session.Events = @($x.Session.Events[0], $x.Session.Events[0])
$x.Session.EventCount = 2
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'duplicate event identity rejected'

$x = Copy-JsonObject $validJson
$x.Session.Events[0].EvidenceClass = 'OBSERVED'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'non-simulation event rejected'

$x = Copy-JsonObject $validJson
$x.Session.MockToys[0].EvidenceClass = 'OBSERVED'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'non-simulation mock toy rejected'

$x = Copy-JsonObject $validJson
$x.Session.LastPreview.Dispatch = $true
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'dispatch-enabled preview rejected'

$x = Copy-JsonObject $validJson
$x.Session.LastPreview.PreviewOnly = $false
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'non-preview command rejected'

$x = Copy-JsonObject $validJson
$x.Session.LastPreview.Transport = 'HTTPS'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'preview transport rejected'

$x = Copy-JsonObject $validJson
$x.Session.DispatchCount = 1
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'nonzero dispatch count rejected'

$x = Copy-JsonObject $validJson
$x.Session.SelectedToyId = 'UNKNOWN-TOY'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'unknown selected toy rejected'

$x = Copy-JsonObject $validJson
$x.Session.MockToys[0].State = 'DISCONNECTED'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'disconnected selected toy rejected'

$x = Copy-JsonObject $validJson
$x.Session.LastPreview.ToyId = 'MOCK-TOY-002'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'preview target mismatch rejected'

$x = Copy-JsonObject $validJson
$x.Session.MockToys = @($x.Session.MockToys[0], $x.Session.MockToys[0])
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'duplicate mock toy identity rejected'

$x = Copy-JsonObject $validJson
$x.Session.Transport = 'HTTP'
Assert-Throws { Read-Ow2LovenseAuditRecord -Json (Convert-TestObjectToJson $x) } 'session transport rejected'

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
