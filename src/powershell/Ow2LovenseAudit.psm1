#requires -Version 5.1
<#
.SYNOPSIS
  Builds a deterministic, offline audit snapshot from an OW2/Lovense POC session.
.DESCRIPTION
  This feature is read-only. It has no filesystem, network, game, bridge, device,
  or dispatch capability. Timestamps are supplied by the caller.
#>
Set-StrictMode -Version 2

function Test-Ow2AuditHasProperties {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)][psobject]$InputObject,
        [Parameter(Mandatory = $true)][string[]]$Names
    )

    foreach ($name in $Names) {
        if ($null -eq $InputObject.PSObject.Properties[$name]) {
            return $false
        }
    }
    return $true
}

function New-Ow2SessionAuditRecord {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$Session,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$RecordedAt
    )

    $required = @(
        'State', 'Profile', 'Events', 'MockToys', 'SelectedToyId',
        'LastPreview', 'PreviewCount', 'DispatchCount', 'Transport', 'EvidenceClass'
    )
    if (-not (Test-Ow2AuditHasProperties -InputObject $Session -Names $required)) {
        throw 'Session is missing one or more required audit fields.'
    }
    if ($Session.EvidenceClass -ne 'SIMULATION') {
        throw 'Only SIMULATION sessions may be exported by this offline audit feature.'
    }

    $events = @()
    foreach ($event in @($Session.Events)) {
        if (-not (Test-Ow2AuditHasProperties -InputObject $event -Names @('EventId','EventType','ObservedAt','EvidenceClass'))) {
            throw 'Session contains an event with an incomplete audit shape.'
        }
        $events += [pscustomobject]@{
            EventId = [string]$event.EventId
            EventType = [string]$event.EventType
            ObservedAt = [string]$event.ObservedAt
            EvidenceClass = [string]$event.EvidenceClass
        }
    }

    $toys = @()
    foreach ($toy in @($Session.MockToys)) {
        if (-not (Test-Ow2AuditHasProperties -InputObject $toy -Names @('Id','Name','State','EvidenceClass'))) {
            throw 'Session contains a mock toy with an incomplete audit shape.'
        }
        $toys += [pscustomobject]@{
            Id = [string]$toy.Id
            Name = [string]$toy.Name
            State = [string]$toy.State
            EvidenceClass = [string]$toy.EvidenceClass
        }
    }

    $lastPreview = $null
    if ($null -ne $Session.LastPreview) {
        $previewFields = @(
            'PreviewId','ToyId','Action','Intensity','DurationSec',
            'PreviewOnly','Dispatch','Transport','EvidenceClass'
        )
        if (-not (Test-Ow2AuditHasProperties -InputObject $Session.LastPreview -Names $previewFields)) {
            throw 'Session contains a preview with an incomplete audit shape.'
        }
        $lastPreview = [pscustomobject]@{
            PreviewId = [string]$Session.LastPreview.PreviewId
            ToyId = [string]$Session.LastPreview.ToyId
            Action = [string]$Session.LastPreview.Action
            Intensity = [int]$Session.LastPreview.Intensity
            DurationSec = [int]$Session.LastPreview.DurationSec
            PreviewOnly = [bool]$Session.LastPreview.PreviewOnly
            Dispatch = [bool]$Session.LastPreview.Dispatch
            Transport = [string]$Session.LastPreview.Transport
            EvidenceClass = [string]$Session.LastPreview.EvidenceClass
        }
    }

    return [pscustomobject]@{
        RecordType = 'OW2_LOVENSE_SESSION_AUDIT'
        SchemaVersion = '1.0.0'
        RecordedAt = $RecordedAt
        EvidenceClass = 'SIMULATION'
        Session = [pscustomobject]@{
            State = [string]$Session.State
            Profile = $Session.Profile
            EventCount = [int]$events.Count
            Events = @($events)
            MockToys = @($toys)
            SelectedToyId = $Session.SelectedToyId
            LastPreview = $lastPreview
            PreviewCount = [int]$Session.PreviewCount
            DispatchCount = [int]$Session.DispatchCount
            Transport = [string]$Session.Transport
            EvidenceClass = 'SIMULATION'
        }
    }
}

function ConvertTo-Ow2LovenseAuditJson {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [psobject]$AuditRecord
    )

    if (-not (Test-Ow2AuditHasProperties -InputObject $AuditRecord -Names @('RecordType','SchemaVersion','RecordedAt','EvidenceClass','Session'))) {
        throw 'Audit record is missing required top-level fields.'
    }
    if ($AuditRecord.RecordType -cne 'OW2_LOVENSE_SESSION_AUDIT' -or
        $AuditRecord.SchemaVersion -cne '1.0.0' -or
        $AuditRecord.EvidenceClass -cne 'SIMULATION') {
        throw 'Unsupported audit record type, schema version, or evidence class.'
    }

    return ConvertTo-Json -InputObject $AuditRecord -Depth 8 -Compress
}

Export-ModuleMember -Function @(
    'New-Ow2SessionAuditRecord',
    'ConvertTo-Ow2LovenseAuditJson'
)
