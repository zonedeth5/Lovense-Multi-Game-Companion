#requires -Version 5.1
<#
.SYNOPSIS
  Pure offline session and command-preview model for the Overwatch/Lovense POC.
.DESCRIPTION
  This module contains no network, game-process, bridge, device, or dispatch code.
  All toy records are synthetic fixtures. A preview is descriptive data only.
#>
Set-StrictMode -Version 2

$script:AllowedProfiles = @('OVERWATCH_2')
$script:AllowedEventTypes = @('THREAT', 'SUPPORT_RESPONSE', 'ELIMINATION', 'OUTCOME')
$script:AllowedActions = @('VIBRATE')

function New-Ow2LovenseSession {
    [CmdletBinding()]
    param()

    return [pscustomobject]@{
        State = 'IDLE'
        Profile = $null
        Events = @()
        MockToys = @(
            [pscustomobject]@{
                Id = 'MOCK-TOY-001'
                Name = 'Synthetic Lush 3'
                State = 'CONNECTED'
                EvidenceClass = 'SIMULATION'
            },
            [pscustomobject]@{
                Id = 'MOCK-TOY-002'
                Name = 'Synthetic Toy B'
                State = 'DISCONNECTED'
                EvidenceClass = 'SIMULATION'
            }
        )
        SelectedToyId = $null
        LastPreview = $null
        PreviewCount = 0
        DispatchCount = 0
        Transport = 'NONE'
        EvidenceClass = 'SIMULATION'
    }
}

function Set-Ow2LovenseProfile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$Session,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Profile
    )

    if ($script:AllowedProfiles -notcontains $Profile) {
        throw "Unsupported profile: $Profile"
    }

    [void]($Session.Profile = $Profile)
    [void]($Session.State = 'PROFILE_SELECTED')
    return $Session
}

function Add-Ow2SyntheticEvent {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$Session,

        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [object]$Event
    )

    if ($Session.Profile -ne 'OVERWATCH_2') {
        throw 'Select the Overwatch 2 profile before adding a synthetic event.'
    }

    $eventId = [string]$Event.EventId
    $eventType = [string]$Event.EventType
    $evidenceClass = [string]$Event.EvidenceClass
    $observedAt = [string]$Event.ObservedAt

    if ([string]::IsNullOrWhiteSpace($eventId)) {
        throw 'Synthetic event requires a non-empty EventId.'
    }
    if ($script:AllowedEventTypes -notcontains $eventType) {
        throw "Unsupported synthetic event type: $eventType"
    }
    if ($evidenceClass -ne 'SIMULATION') {
        throw 'Only SIMULATION evidence is accepted by this offline POC.'
    }
    if ([string]::IsNullOrWhiteSpace($observedAt)) {
        throw 'Synthetic event requires an explicit ObservedAt value.'
    }
    if (@($Session.Events | Where-Object { $_.EventId -ceq $eventId }).Count -gt 0) {
        throw "Duplicate synthetic EventId: $eventId"
    }

    $normalized = [pscustomobject]@{
        EventId = $eventId
        EventType = $eventType
        ObservedAt = $observedAt
        EvidenceClass = 'SIMULATION'
    }

    [void]($Session.Events = @($Session.Events) + $normalized)
    [void]($Session.State = 'EVENTS_READY')
    return $Session
}

function Set-Ow2MockToyTarget {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$Session,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ToyId
    )

    $toy = @($Session.MockToys | Where-Object { $_.Id -ceq $ToyId } | Select-Object -First 1)
    if ($toy.Count -ne 1) {
        throw 'Target must be one of the known synthetic toy IDs.'
    }
    if ($toy[0].State -ne 'CONNECTED') {
        throw 'Only a connected synthetic mock target may be selected.'
    }

    [void]($Session.SelectedToyId = $toy[0].Id)
    [void]($Session.State = 'TARGET_SELECTED')
    return $Session
}

function New-Ow2CommandPreview {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$Session,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Action,

        [ValidateRange(1, 5)]
        [int]$Intensity = 3,

        [ValidateRange(2, 3)]
        [int]$DurationSec = 2
    )

    if ($Session.Profile -ne 'OVERWATCH_2') {
        throw 'Select the Overwatch 2 profile before creating a preview.'
    }
    if ($script:AllowedActions -notcontains $Action) {
        throw "Unsupported preview action: $Action"
    }
    if ([string]::IsNullOrWhiteSpace([string]$Session.SelectedToyId)) {
        throw 'An explicit synthetic toy target is required.'
    }

    $toy = @($Session.MockToys | Where-Object { $_.Id -ceq $Session.SelectedToyId } | Select-Object -First 1)
    if ($toy.Count -ne 1 -or $toy[0].State -ne 'CONNECTED') {
        throw 'Selected target is not an available connected synthetic toy.'
    }
    if ($Intensity -lt 1 -or $Intensity -gt 5) {
        throw 'Intensity must be between 1 and 5.'
    }
    if ($DurationSec -lt 2 -or $DurationSec -gt 3) {
        throw 'Preview duration must be between 2 and 3 seconds.'
    }

    $previewNumber = [int]$Session.PreviewCount + 1
    $preview = [pscustomobject]@{
        PreviewId = ('SIM-PREVIEW-{0:D4}' -f $previewNumber)
        ToyId = $Session.SelectedToyId
        Action = $Action
        Intensity = $Intensity
        DurationSec = $DurationSec
        PreviewOnly = $true
        Dispatch = $false
        Transport = 'NONE'
        EvidenceClass = 'SIMULATION'
    }

    [void]($Session.PreviewCount = $previewNumber)
    [void]($Session.LastPreview = $preview)
    [void]($Session.State = 'PREVIEW_READY')
    return $preview
}

Export-ModuleMember -Function @(
    'New-Ow2LovenseSession',
    'Set-Ow2LovenseProfile',
    'Add-Ow2SyntheticEvent',
    'Set-Ow2MockToyTarget',
    'New-Ow2CommandPreview'
)
