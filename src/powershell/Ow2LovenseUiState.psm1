#requires -Version 5.1
<#
.SYNOPSIS
  Offline UI-state controller for the Overwatch/Lovense PowerShell POC.
.DESCRIPTION
  Exposes only manual UI transitions over the synthetic core model.
  Startup, refresh, profile selection, event ingestion, and target selection
  never create previews. There is no transport or dispatch action.
#>
Set-StrictMode -Version 2

$script:CorePath = Join-Path $PSScriptRoot 'Ow2LovenseCore.psm1'
Import-Module -Name $script:CorePath -Force

function Sync-Ow2LovenseUiState {
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)][psobject]$UiState)

    $UiState.Profile = $UiState.Session.Profile
    $UiState.Events = @($UiState.Session.Events)
    $UiState.MockToys = @($UiState.Session.MockToys)
    $UiState.SelectedToyId = $UiState.Session.SelectedToyId
    $UiState.PreviewCount = [int]$UiState.Session.PreviewCount
    $UiState.DispatchCount = [int]$UiState.Session.DispatchCount
    $UiState.Transport = [string]$UiState.Session.Transport
    return $UiState
}

function New-Ow2LovenseUiState {
    [CmdletBinding()]
    param()

    $session = New-Ow2LovenseSession
    return [pscustomobject]@{
        StatusBanner = 'SIMULATION ONLY'
        Session = $session
        Profile = $null
        Events = @()
        MockToys = @($session.MockToys)
        SelectedToyId = $null
        PreviewOutput = $null
        PreviewCount = 0
        DispatchCount = 0
        Transport = 'NONE'
    }
}

function Invoke-Ow2LovenseUiAction {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$UiState,

        [Parameter(Mandatory = $true)]
        [ValidateSet('STARTUP','REFRESH','SELECT_PROFILE','INGEST_EVENT','SELECT_TARGET','PREVIEW_CLICK')]
        [string]$Action,

        [string]$Profile,
        [object]$Event,
        [string]$ToyId,
        [string]$PreviewAction,
        [ValidateRange(1, 5)]
        [int]$Intensity = 3,
        [ValidateRange(2, 3)]
        [int]$DurationSec = 2
    )

    if ($null -eq $UiState.Session) {
        throw 'UI state must contain an offline session.'
    }

    switch ($Action) {
        'STARTUP' { }
        'REFRESH' { }
        'SELECT_PROFILE' {
            if ([string]::IsNullOrWhiteSpace($Profile)) {
                throw 'Manual profile selection requires a profile.'
            }
            [void](Set-Ow2LovenseProfile -Session $UiState.Session -Profile $Profile)
        }
        'INGEST_EVENT' {
            if ($null -eq $Event) {
                throw 'Synthetic event ingestion requires an event.'
            }
            [void](Add-Ow2SyntheticEvent -Session $UiState.Session -Event $Event)
        }
        'SELECT_TARGET' {
            if ([string]::IsNullOrWhiteSpace($ToyId)) {
                throw 'Explicit mock target selection requires a toy ID.'
            }
            [void](Set-Ow2MockToyTarget -Session $UiState.Session -ToyId $ToyId)
        }
        'PREVIEW_CLICK' {
            if ([string]::IsNullOrWhiteSpace($PreviewAction)) {
                throw 'An explicit preview action is required.'
            }
            $previewParams = @{
                Session = $UiState.Session
                Action = $PreviewAction
                Intensity = $Intensity
                DurationSec = $DurationSec
            }
            $UiState.PreviewOutput = New-Ow2CommandPreview @previewParams
        }
    }

    [void](Sync-Ow2LovenseUiState -UiState $UiState)
    return $UiState
}

Export-ModuleMember -Function @(
    'New-Ow2LovenseUiState',
    'Invoke-Ow2LovenseUiAction'
)
