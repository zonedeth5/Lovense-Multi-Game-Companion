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
function Assert-True {
    param([bool]$Actual, [string]$Message)
    $script:Assertions++
    if (-not $Actual) { throw "ASSERT TRUE FAILED: $Message" }
}

if ([Threading.Thread]::CurrentThread.ApartmentState -ne 'STA') {
    throw 'Windows Forms UI tests require an STA PowerShell thread.'
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseCore.psm1') -Force
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseUiState.psm1') -Force
Import-Module (Join-Path $repoRoot 'src\powershell\Ow2LovenseUiState.psm1') -Force
$uiPath = Join-Path $repoRoot 'src\powershell\Ow2LovenseUi.psm1'
if (-not (Test-Path -LiteralPath $uiPath -PathType Leaf)) {
    throw 'RED EXPECTED: Ow2LovenseUi.psm1 is not implemented yet.'
}
Import-Module $uiPath -Force

$state = New-Ow2LovenseUiState
$view = New-Ow2LovensePocForm -UiState $state
try {
    Assert-Equal 'SIMULATION ONLY' $view.StatusLabel.Text 'persistent simulation banner is visible'
    Assert-Equal -1 $view.ProfileSelector.SelectedIndex 'profile is never selected automatically'
    Assert-Equal -1 $view.MockToySelector.SelectedIndex 'mock target is never selected automatically'
    Assert-Equal $true $view.PreviewOutput.ReadOnly 'preview output is read-only'
    Assert-Equal $false $view.PreviewButton.Enabled 'preview is disabled before manual prerequisites'
    Assert-Equal 0 $state.PreviewCount 'form construction creates no preview'
    Assert-Equal 0 $state.DispatchCount 'form construction does not dispatch'

    $view.Form.Show()
    [void]([Windows.Forms.Application]::DoEvents())
    Assert-Equal 0 $state.PreviewCount 'form startup creates no preview'

    $view.ProfileSelector.SelectedIndex = 0
    [void]([Windows.Forms.Application]::DoEvents())
    Assert-Equal 'OVERWATCH_2' $state.Profile 'manual profile selection updates controller state'
    Assert-Equal 0 $state.PreviewCount 'profile selection creates no preview'
    Assert-Equal $true $view.AddEventButton.Enabled 'event input becomes available after profile selection'

    $view.AddEventButton.PerformClick()
    [void]([Windows.Forms.Application]::DoEvents())
    Assert-Equal 1 @($state.Events).Count 'synthetic event button adds one fixture'
    Assert-Equal 0 $state.PreviewCount 'event ingestion creates no preview'
    Assert-Equal $false $view.AddEventButton.Enabled 'synthetic fixture button cannot duplicate the same event'

    $view.MockToySelector.SelectedIndex = 0
    [void]([Windows.Forms.Application]::DoEvents())
    Assert-Equal 'MOCK-TOY-001' $state.SelectedToyId 'explicit target selection updates state'
    Assert-Equal $true $view.PreviewButton.Enabled 'preview becomes available after explicit target'
    Assert-Equal 0 $state.PreviewCount 'target selection creates no preview'
    Assert-Equal 0 $state.DispatchCount 'target selection does not dispatch'

    $view.PreviewButton.PerformClick()
    [void]([Windows.Forms.Application]::DoEvents())
    Assert-Equal 1 $state.PreviewCount 'only explicit preview button click creates preview'
    Assert-Equal 0 $state.DispatchCount 'preview button never dispatches'
    Assert-Equal $true $state.PreviewOutput.PreviewOnly 'preview output remains preview-only'
    Assert-Equal $false $state.PreviewOutput.Dispatch 'preview output cannot dispatch'
    Assert-Equal 'NONE' $state.PreviewOutput.Transport 'preview output has no transport'
    Assert-True ($view.PreviewOutput.Text.Contains('SIMULATION')) 'preview panel labels synthetic output'
    Assert-Equal 'SIMULATION ONLY' $view.StatusLabel.Text 'simulation banner remains visible after preview'
}
finally {
    if ($null -ne $view.Form) {
        $view.Form.Close()
        $view.Form.Dispose()
    }
}

Write-Output ("PASS: {0} assertions" -f $script:Assertions)
