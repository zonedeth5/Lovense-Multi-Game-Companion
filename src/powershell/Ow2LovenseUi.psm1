#requires -Version 5.1
<#
.SYNOPSIS
  Creates the offline/manual Windows Forms shell for the OW2/Lovense POC.
.DESCRIPTION
  The form binds only to the synthetic UI-state controller. It has no game,
  provider, network, bridge, device, process, or dispatch integration.
#>
Set-StrictMode -Version 2

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$script:UiStatePath = Join-Path $PSScriptRoot 'Ow2LovenseUiState.psm1'
Import-Module -Name $script:UiStatePath

function New-Ow2LovensePocForm {
    [CmdletBinding()]
    param(
        [psobject]$UiState
    )

    if ($null -eq $UiState) {
        $UiState = New-Ow2LovenseUiState
    }

    $form = New-Object System.Windows.Forms.Form
    $form.Text = 'Overwatch 2 / Lovense — Offline POC'
    $form.StartPosition = [System.Windows.Forms.FormStartPosition]::CenterScreen
    $form.ClientSize = New-Object System.Drawing.Size(820, 560)
    $form.MinimumSize = New-Object System.Drawing.Size(820, 560)

    $statusLabel = New-Object System.Windows.Forms.Label
    $statusLabel.Name = 'SimulationStatus'
    $statusLabel.Text = 'SIMULATION ONLY'
    $statusLabel.AutoSize = $true
    $statusLabel.Font = New-Object System.Drawing.Font('Segoe UI', 14, [System.Drawing.FontStyle]::Bold)
    $statusLabel.Location = New-Object System.Drawing.Point(20, 16)

    $profileLabel = New-Object System.Windows.Forms.Label
    $profileLabel.Text = 'Manual game profile'
    $profileLabel.AutoSize = $true
    $profileLabel.Location = New-Object System.Drawing.Point(20, 62)

    $profileSelector = New-Object System.Windows.Forms.ComboBox
    $profileSelector.Name = 'ProfileSelector'
    $profileSelector.DropDownStyle = [System.Windows.Forms.ComboBoxStyle]::DropDownList
    $profileSelector.Location = New-Object System.Drawing.Point(20, 84)
    $profileSelector.Size = New-Object System.Drawing.Size(260, 28)
    [void]$profileSelector.Items.Add('OVERWATCH_2')
    $profileSelector.SelectedIndex = -1

    $eventLabel = New-Object System.Windows.Forms.Label
    $eventLabel.Text = 'Synthetic events'
    $eventLabel.AutoSize = $true
    $eventLabel.Location = New-Object System.Drawing.Point(20, 132)

    $eventList = New-Object System.Windows.Forms.ListBox
    $eventList.Name = 'SyntheticEventList'
    $eventList.Location = New-Object System.Drawing.Point(20, 154)
    $eventList.Size = New-Object System.Drawing.Size(360, 180)

    $addEventButton = New-Object System.Windows.Forms.Button
    $addEventButton.Name = 'AddSyntheticEvent'
    $addEventButton.Text = 'Add synthetic event'
    $addEventButton.Location = New-Object System.Drawing.Point(20, 344)
    $addEventButton.Size = New-Object System.Drawing.Size(180, 32)
    $addEventButton.Enabled = $false

    $toyLabel = New-Object System.Windows.Forms.Label
    $toyLabel.Text = 'Mock toy inventory — synthetic IDs only'
    $toyLabel.AutoSize = $true
    $toyLabel.Location = New-Object System.Drawing.Point(420, 62)

    $toySelector = New-Object System.Windows.Forms.ComboBox
    $toySelector.Name = 'MockToySelector'
    $toySelector.DropDownStyle = [System.Windows.Forms.ComboBoxStyle]::DropDownList
    $toySelector.Location = New-Object System.Drawing.Point(420, 84)
    $toySelector.Size = New-Object System.Drawing.Size(360, 28)
    foreach ($toy in @($UiState.MockToys)) {
        [void]$toySelector.Items.Add(('{0} — {1}' -f $toy.Id, $toy.State))
    }
    $toySelector.SelectedIndex = -1

    $previewButton = New-Object System.Windows.Forms.Button
    $previewButton.Name = 'ExplicitPreviewButton'
    $previewButton.Text = 'Preview only'
    $previewButton.Location = New-Object System.Drawing.Point(420, 154)
    $previewButton.Size = New-Object System.Drawing.Size(180, 36)
    $previewButton.Enabled = $false

    $previewLabel = New-Object System.Windows.Forms.Label
    $previewLabel.Text = 'Read-only preview output'
    $previewLabel.AutoSize = $true
    $previewLabel.Location = New-Object System.Drawing.Point(420, 210)

    $previewOutput = New-Object System.Windows.Forms.TextBox
    $previewOutput.Name = 'PreviewOutput'
    $previewOutput.Location = New-Object System.Drawing.Point(420, 234)
    $previewOutput.Size = New-Object System.Drawing.Size(360, 220)
    $previewOutput.Multiline = $true
    $previewOutput.ReadOnly = $true
    $previewOutput.ScrollBars = [System.Windows.Forms.ScrollBars]::Vertical

    $footnote = New-Object System.Windows.Forms.Label
    $footnote.Text = 'All events and toys are synthetic. No command is transmitted.'
    $footnote.AutoSize = $true
    $footnote.Location = New-Object System.Drawing.Point(20, 500)

    foreach ($control in @(
        $statusLabel, $profileLabel, $profileSelector, $eventLabel, $eventList,
        $addEventButton, $toyLabel, $toySelector, $previewButton,
        $previewLabel, $previewOutput, $footnote
    )) {
        [void]$form.Controls.Add($control)
    }

    $refreshPreviewAvailability = {
        $previewButton.Enabled = (
            $UiState.Profile -eq 'OVERWATCH_2' -and
            -not [string]::IsNullOrWhiteSpace([string]$UiState.SelectedToyId)
        )
    }.GetNewClosure()

    $profileSelector.add_SelectedIndexChanged({
        if ($profileSelector.SelectedIndex -ge 0) {
            try {
                [void](Invoke-Ow2LovenseUiAction -UiState $UiState -Action 'SELECT_PROFILE' -Profile ([string]$profileSelector.SelectedItem))
                $addEventButton.Enabled = $true
                & $refreshPreviewAvailability
            }
            catch {
                $previewOutput.Text = ('Profile selection rejected: {0}' -f $_.Exception.Message)
            }
        }
    }.GetNewClosure())

    $addEventButton.add_Click({
        try {
            $fixture = @{
                EventId = 'UI-FORM-SYNTH-001'
                EventType = 'SUPPORT_RESPONSE'
                ObservedAt = '2026-12-19T09:00:00Z'
                EvidenceClass = 'SIMULATION'
            }
            [void](Invoke-Ow2LovenseUiAction -UiState $UiState -Action 'INGEST_EVENT' -Event $fixture)
            [void]$eventList.Items.Add(('{0} | {1} | SIMULATION' -f $fixture.EventId, $fixture.EventType))
            $addEventButton.Enabled = $false
            & $refreshPreviewAvailability
        }
        catch {
            $previewOutput.Text = ('Event rejected: {0}' -f $_.Exception.Message)
        }
    }.GetNewClosure())

    $toySelector.add_SelectedIndexChanged({
        if ($toySelector.SelectedIndex -ge 0) {
            $selectedToy = [string]$toySelector.SelectedItem
            $toyId = ($selectedToy -split ' — ', 2)[0]
            try {
                [void](Invoke-Ow2LovenseUiAction -UiState $UiState -Action 'SELECT_TARGET' -ToyId $toyId)
                & $refreshPreviewAvailability
            }
            catch {
                $previewOutput.Text = ('Target rejected: {0}' -f $_.Exception.Message)
                $toySelector.SelectedIndex = -1
                & $refreshPreviewAvailability
            }
        }
    }.GetNewClosure())

    $previewButton.add_Click({
        try {
            [void](Invoke-Ow2LovenseUiAction -UiState $UiState -Action 'PREVIEW_CLICK' -PreviewAction 'VIBRATE')
            $previewOutput.Text = ConvertTo-Json -InputObject $UiState.PreviewOutput -Depth 5
        }
        catch {
            $previewOutput.Text = ('Preview rejected: {0}' -f $_.Exception.Message)
        }
    }.GetNewClosure())

    return [pscustomobject]@{
        Form = $form
        UiState = $UiState
        StatusLabel = $statusLabel
        ProfileSelector = $profileSelector
        EventList = $eventList
        AddEventButton = $addEventButton
        MockToySelector = $toySelector
        PreviewButton = $previewButton
        PreviewOutput = $previewOutput
    }
}

Export-ModuleMember -Function @('New-Ow2LovensePocForm')
