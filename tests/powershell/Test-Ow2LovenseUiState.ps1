#requires -Version 5.1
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

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseCore.psm1') -Force
$uiModulePath = Join-Path $repoRoot 'src\powershell\Ow2LovenseUiState.psm1'
if (-not (Test-Path -LiteralPath $uiModulePath -PathType Leaf)) {
    throw 'RED EXPECTED: Ow2LovenseUiState.psm1 is not implemented yet.'
}
Import-Module $uiModulePath -Force

$ui = New-Ow2LovenseUiState
Assert-Equal 'SIMULATION ONLY' $ui.StatusBanner 'startup banner is explicit'
Assert-Equal 'IDLE' $ui.Session.State 'startup session is idle'
Assert-Equal 0 $ui.PreviewCount 'startup creates no preview'
Assert-Equal 0 $ui.DispatchCount 'startup dispatch count is zero'
Assert-Equal $null $ui.PreviewOutput 'startup preview output is empty'

[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'STARTUP')
[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'REFRESH')
Assert-Equal 0 $ui.PreviewCount 'startup and refresh do not create previews'
Assert-Equal 0 $ui.DispatchCount 'startup and refresh do not dispatch'

[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'SELECT_PROFILE' -Profile 'OVERWATCH_2')
Assert-Equal 'OVERWATCH_2' $ui.Profile 'manual profile selection updates profile'
Assert-Equal 0 $ui.PreviewCount 'profile selection does not create a preview'
Assert-Equal 0 $ui.DispatchCount 'profile selection does not dispatch'

$event = @{
    EventId = 'UI-SYNTH-001'
    EventType = 'SUPPORT_RESPONSE'
    ObservedAt = '2026-12-19T09:00:00Z'
    EvidenceClass = 'SIMULATION'
}
[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'INGEST_EVENT' -Event $event)
Assert-Equal 1 @($ui.Events).Count 'synthetic event is visible in UI state'
Assert-Equal 'UI-SYNTH-001' $ui.Events[0].EventId 'synthetic event identity is preserved'
Assert-Equal 0 $ui.PreviewCount 'event ingestion does not create a preview'
Assert-Equal 0 $ui.DispatchCount 'event ingestion does not dispatch'

[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'SELECT_TARGET' -ToyId 'MOCK-TOY-001')
Assert-Equal 'MOCK-TOY-001' $ui.SelectedToyId 'explicit mock target selection is reflected'
Assert-Equal 0 $ui.PreviewCount 'target selection does not create a preview'
Assert-Equal 0 $ui.DispatchCount 'target selection does not dispatch'
Assert-Equal 'SIMULATION ONLY' $ui.StatusBanner 'simulation banner persists after state changes'

Assert-Throws {
    Invoke-Ow2LovenseUiAction -UiState $ui -Action 'SELECT_TARGET' -ToyId 'MOCK-TOY-002'
} 'disconnected mock target is rejected'
Assert-Equal 'MOCK-TOY-001' $ui.SelectedToyId 'rejected target selection preserves previous target'
Assert-Equal 0 $ui.PreviewCount 'rejected target selection does not create a preview'

Assert-Throws {
    Invoke-Ow2LovenseUiAction -UiState $ui -Action 'DISPATCH'
} 'dispatch is not an available UI action'
Assert-Equal 0 $ui.DispatchCount 'unsupported dispatch action leaves dispatch count zero'

$previewState = New-Ow2LovenseUiState
[void](Invoke-Ow2LovenseUiAction -UiState $previewState -Action 'SELECT_PROFILE' -Profile 'OVERWATCH_2')
Assert-Throws {
    Invoke-Ow2LovenseUiAction -UiState $previewState -Action 'PREVIEW_CLICK' -PreviewAction 'VIBRATE'
} 'preview requires an explicitly selected target'
Assert-Equal 0 $previewState.PreviewCount 'failed preview leaves count unchanged'

[void](Invoke-Ow2LovenseUiAction -UiState $ui -Action 'PREVIEW_CLICK' -PreviewAction 'VIBRATE')
Assert-Equal 1 $ui.PreviewCount 'explicit preview click creates exactly one preview'
Assert-Equal 0 $ui.DispatchCount 'explicit preview click still does not dispatch'
Assert-Equal $true $ui.PreviewOutput.PreviewOnly 'preview output is preview-only'
Assert-Equal $false $ui.PreviewOutput.Dispatch 'preview output cannot dispatch'
Assert-Equal 'NONE' $ui.PreviewOutput.Transport 'preview output has no transport'
Assert-Equal 'SIMULATION' $ui.PreviewOutput.EvidenceClass 'preview output remains synthetic'
Assert-Equal 'MOCK-TOY-001' $ui.PreviewOutput.ToyId 'preview output targets the selected mock toy'
Assert-Equal 'SIMULATION ONLY' $ui.StatusBanner 'simulation banner persists after preview'

Assert-Throws {
    Invoke-Ow2LovenseUiAction -UiState $ui -Action 'SELECT_PROFILE' -Profile 'FORTNITE'
} 'unsupported game profile is rejected'
Assert-Equal 'OVERWATCH_2' $ui.Profile 'rejected profile selection preserves current profile'
Assert-Equal 1 $ui.PreviewCount 'rejected profile selection does not create another preview'

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
