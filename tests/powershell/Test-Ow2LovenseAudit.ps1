$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2

$script:Assertions = 0
function Assert-True {
    param([bool]$Condition, [string]$Message)
    $script:Assertions++
    if (-not $Condition) { throw "ASSERT TRUE FAILED: $Message" }
}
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

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseCore.psm1') -Force
$auditPath = Join-Path $repoRoot 'src\powershell\Ow2LovenseAudit.psm1'
if (-not (Test-Path -LiteralPath $auditPath -PathType Leaf)) {
    throw 'RED EXPECTED: Ow2LovenseAudit.psm1 is not implemented yet.'
}
Import-Module $auditPath -Force

$session = New-Ow2LovenseSession
$session = Set-Ow2LovenseProfile -Session $session -Profile 'OVERWATCH_2'
$session = Add-Ow2SyntheticEvent -Session $session -Event @{
    EventId = 'SYNTH-AUDIT-001'
    EventType = 'THREAT'
    ObservedAt = '2026-12-19T05:00:00Z'
    EvidenceClass = 'SIMULATION'
}
$session = Set-Ow2MockToyTarget -Session $session -ToyId 'MOCK-TOY-001'
$preview = New-Ow2CommandPreview -Session $session -Action 'VIBRATE'

$record = New-Ow2SessionAuditRecord -Session $session -RecordedAt '2026-12-19T05:01:00Z'
Assert-Equal 'OW2_LOVENSE_SESSION_AUDIT' $record.RecordType 'record type'
Assert-Equal '1.0.0' $record.SchemaVersion 'schema version'
Assert-Equal 'SIMULATION' $record.EvidenceClass 'audit evidence class'
Assert-Equal '2026-12-19T05:01:00Z' $record.RecordedAt 'explicit record timestamp'
Assert-Equal 'OVERWATCH_2' $record.Session.Profile 'profile captured'
Assert-Equal 1 $record.Session.EventCount 'event count'
Assert-Equal 'SYNTH-AUDIT-001' $record.Session.Events[0].EventId 'event identity captured'
Assert-Equal 'MOCK-TOY-001' $record.Session.SelectedToyId 'selected mock target captured'
Assert-Equal $preview.PreviewId $record.Session.LastPreview.PreviewId 'preview captured'
Assert-Equal $false $record.Session.LastPreview.Dispatch 'audit does not enable dispatch'
Assert-Equal 0 $record.Session.DispatchCount 'dispatch count preserved'

$json = ConvertTo-Ow2LovenseAuditJson -AuditRecord $record
$roundTrip = ConvertFrom-Json -InputObject $json
Assert-Equal $record.RecordType $roundTrip.RecordType 'JSON record type round-trip'
Assert-Equal $record.Session.Events[0].EventId $roundTrip.Session.Events[0].EventId 'JSON event round-trip'
Assert-Equal $false $roundTrip.Session.LastPreview.Dispatch 'JSON dispatch remains false'

Assert-Throws {
    New-Ow2SessionAuditRecord -Session $session -RecordedAt ''
} 'empty timestamp rejected'
Assert-Throws {
    New-Ow2SessionAuditRecord -Session ([pscustomobject]@{ State = 'IDLE' }) -RecordedAt '2026-12-19T05:01:00Z'
} 'incomplete session rejected'
Assert-Throws {
    ConvertTo-Ow2LovenseAuditJson -AuditRecord ([pscustomobject]@{ RecordType = 'OTHER' })
} 'unknown audit record rejected'

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
