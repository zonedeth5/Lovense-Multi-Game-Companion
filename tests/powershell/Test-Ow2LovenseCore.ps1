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
$corePath = Join-Path $repoRoot 'src\powershell\Ow2LovenseCore.psm1'
if (-not (Test-Path -LiteralPath $corePath -PathType Leaf)) {
    throw 'RED EXPECTED: Ow2LovenseCore.psm1 is not implemented yet.'
}
Import-Module $corePath -Force

# A new session is inert.
$session = New-Ow2LovenseSession
Assert-Equal 'IDLE' $session.State 'initial state'
Assert-Equal $null $session.Profile 'no profile on startup'
Assert-Equal $null $session.SelectedToyId 'no selected target on startup'
Assert-Equal $null $session.LastPreview 'no preview on startup'
Assert-Equal 0 $session.DispatchCount 'no dispatch on startup'
Assert-Equal 'NONE' $session.Transport 'no transport in the POC'

# Manual profile selection changes profile state only.
$session = Set-Ow2LovenseProfile -Session $session -Profile 'OVERWATCH_2'
Assert-Equal 'OVERWATCH_2' $session.Profile 'manual Overwatch profile'
Assert-Equal $null $session.LastPreview 'profile selection does not preview'
Assert-Equal 0 $session.DispatchCount 'profile selection does not dispatch'

# Synthetic event ingestion is inert with respect to command preview/dispatch.
$event = @{
    EventId = 'SYNTH-EVENT-001'
    EventType = 'THREAT'
    ObservedAt = '2026-12-18T00:00:00Z'
    EvidenceClass = 'SIMULATION'
}
$session = Add-Ow2SyntheticEvent -Session $session -Event $event
Assert-Equal 1 (@($session.Events).Count) 'synthetic event recorded'
Assert-Equal 'SIMULATION' $session.Events[0].EvidenceClass 'event evidence class'
Assert-Equal $null $session.LastPreview 'event ingestion does not preview'
Assert-Equal 0 $session.DispatchCount 'event ingestion does not dispatch'

# Mock target selection is explicit and also inert.
$session = Set-Ow2MockToyTarget -Session $session -ToyId 'MOCK-TOY-001'
Assert-Equal 'MOCK-TOY-001' $session.SelectedToyId 'explicit mock target'
Assert-Equal $null $session.LastPreview 'target selection does not preview'
Assert-Equal 0 $session.DispatchCount 'target selection does not dispatch'

# Preview is an explicit user action, defaults to intensity 3 and 2 seconds,
# and can never dispatch or access a transport.
$preview = New-Ow2CommandPreview -Session $session -Action 'VIBRATE'
Assert-Equal 'MOCK-TOY-001' $preview.ToyId 'preview target'
Assert-Equal 3 $preview.Intensity 'default intensity'
Assert-Equal 2 $preview.DurationSec 'default duration'
Assert-Equal $true $preview.PreviewOnly 'preview-only marker'
Assert-Equal $false $preview.Dispatch 'dispatch disabled'
Assert-Equal 'NONE' $preview.Transport 'transport absent'
Assert-Equal 0 $session.DispatchCount 'preview never dispatches'
Assert-Equal 1 $session.PreviewCount 'preview counter increments once'
Assert-Equal $preview.PreviewId $session.LastPreview.PreviewId 'last preview retained in session'
Assert-Equal 'SIMULATION' $preview.EvidenceClass 'preview evidence class'

# Valid range boundaries.
$low = New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -Intensity 1 -DurationSec 2
$high = New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -Intensity 5 -DurationSec 3
Assert-Equal 1 $low.Intensity 'minimum intensity accepted'
Assert-Equal 5 $high.Intensity 'maximum intensity accepted'
Assert-Equal 2 $low.DurationSec 'minimum finite duration accepted'
Assert-Equal 3 $high.DurationSec 'maximum finite duration accepted'

# Invalid policy inputs fail closed.
Assert-Throws { New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -Intensity 0 } 'intensity below minimum rejected'
Assert-Throws { New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -Intensity 6 } 'intensity above maximum rejected'
Assert-Throws { New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -DurationSec 1 } 'duration below minimum rejected'
Assert-Throws { New-Ow2CommandPreview -Session $session -Action 'VIBRATE' -DurationSec 4 } 'duration above maximum rejected'
Assert-Throws { New-Ow2CommandPreview -Session $session -Action 'ROTATE' } 'unsupported action rejected'

$noTarget = New-Ow2LovenseSession
Assert-Throws { New-Ow2CommandPreview -Session $noTarget -Action 'VIBRATE' } 'missing target rejected'

Assert-Throws { Set-Ow2MockToyTarget -Session (New-Ow2LovenseSession) -ToyId 'REAL-DEVICE-ID' } 'unknown target rejected at selection'
Assert-Throws { Set-Ow2MockToyTarget -Session (New-Ow2LovenseSession) -ToyId 'MOCK-TOY-002' } 'disconnected mock target rejected'
Assert-Throws { Set-Ow2LovenseProfile -Session (New-Ow2LovenseSession) -Profile 'FORTNITE' } 'unsupported profile rejected'

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
