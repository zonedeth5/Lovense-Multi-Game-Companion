#requires -Version 5.1
<#
.SYNOPSIS
  Reads and validates an offline OW2/Lovense audit JSON string.
.DESCRIPTION
  Pure in-memory parser/validator. It does not read or write files, use a
  network, inspect a game, contact a bridge/device, or dispatch commands.
#>
Set-StrictMode -Version 2

function Test-Ow2AuditReaderProperties {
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

function Test-Ow2AuditReaderNonEmptyText {
    param([object]$Value)
    return (($Value -is [string]) -and -not [string]::IsNullOrWhiteSpace($Value))
}

function Read-Ow2LovenseAuditRecord {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Json
    )

    try {
        $record = ConvertFrom-Json -InputObject $Json -ErrorAction Stop
    }
    catch {
        throw 'Invalid audit record: JSON parsing failed.'
    }

    if ($null -eq $record -or
        -not (Test-Ow2AuditReaderProperties -InputObject $record -Names @('RecordType','SchemaVersion','RecordedAt','EvidenceClass','Session'))) {
        throw 'Invalid audit record: required top-level fields are missing.'
    }
    if ($record.RecordType -cne 'OW2_LOVENSE_SESSION_AUDIT' -or
        $record.SchemaVersion -cne '1.0.0' -or
        $record.EvidenceClass -cne 'SIMULATION') {
        throw 'Invalid audit record: unsupported type, schema, or evidence class.'
    }
    if (-not (Test-Ow2AuditReaderNonEmptyText $record.RecordedAt)) {
        throw 'Invalid audit record: RecordedAt must be non-empty text.'
    }

    $session = $record.Session
    $sessionFields = @(
        'State','Profile','EventCount','Events','MockToys','SelectedToyId',
        'LastPreview','PreviewCount','DispatchCount','Transport','EvidenceClass'
    )
    if ($null -eq $session -or
        -not (Test-Ow2AuditReaderProperties -InputObject $session -Names $sessionFields)) {
        throw 'Invalid audit record: session fields are incomplete.'
    }
    if ($session.EvidenceClass -cne 'SIMULATION' -or $session.Transport -cne 'NONE') {
        throw 'Invalid audit record: session evidence or transport boundary is invalid.'
    }
    if (-not (Test-Ow2AuditReaderNonEmptyText $session.State)) {
        throw 'Invalid audit record: session state must be non-empty text.'
    }
    if ($null -ne $session.Profile -and $session.Profile -cne 'OVERWATCH_2') {
        throw 'Invalid audit record: unsupported profile.'
    }
    if ($session.EventCount -isnot [int] -or
        $session.PreviewCount -isnot [int] -or
        $session.DispatchCount -isnot [int] -or
        $session.EventCount -lt 0 -or
        $session.PreviewCount -lt 0 -or
        $session.DispatchCount -ne 0) {
        throw 'Invalid audit record: counters are invalid or dispatch was recorded.'
    }

    $events = @($session.Events)
    if ($session.EventCount -ne $events.Count) {
        throw 'Invalid audit record: EventCount does not match Events.'
    }
    $eventIds = @()
    foreach ($event in $events) {
        if ($null -eq $event -or
            -not (Test-Ow2AuditReaderProperties -InputObject $event -Names @('EventId','EventType','ObservedAt','EvidenceClass'))) {
            throw 'Invalid audit record: event fields are incomplete.'
        }
        if (-not (Test-Ow2AuditReaderNonEmptyText $event.EventId) -or
            -not (Test-Ow2AuditReaderNonEmptyText $event.EventType) -or
            -not (Test-Ow2AuditReaderNonEmptyText $event.ObservedAt) -or
            $event.EvidenceClass -cne 'SIMULATION') {
            throw 'Invalid audit record: event content or evidence class is invalid.'
        }
        foreach ($existingId in $eventIds) {
            if ($existingId -ceq $event.EventId) {
                throw 'Invalid audit record: duplicate EventId.'
            }
        }
        $eventIds += [string]$event.EventId
    }

    $toys = @($session.MockToys)
    $toyIds = @()
    foreach ($toy in $toys) {
        if ($null -eq $toy -or
            -not (Test-Ow2AuditReaderProperties -InputObject $toy -Names @('Id','Name','State','EvidenceClass'))) {
            throw 'Invalid audit record: mock toy fields are incomplete.'
        }
        if (-not (Test-Ow2AuditReaderNonEmptyText $toy.Id) -or
            -not (Test-Ow2AuditReaderNonEmptyText $toy.Name) -or
            -not (Test-Ow2AuditReaderNonEmptyText $toy.State) -or
            $toy.EvidenceClass -cne 'SIMULATION') {
            throw 'Invalid audit record: mock toy content or evidence class is invalid.'
        }
        foreach ($existingId in $toyIds) {
            if ($existingId -ceq $toy.Id) {
                throw 'Invalid audit record: duplicate mock toy ID.'
            }
        }
        $toyIds += [string]$toy.Id
    }

    $selectedToyId = $session.SelectedToyId
    $selectedToy = $null
    if ($null -ne $selectedToyId -and -not [string]::IsNullOrWhiteSpace([string]$selectedToyId)) {
        foreach ($toy in $toys) {
            if ($toy.Id -ceq $selectedToyId) {
                $selectedToy = $toy
                break
            }
        }
        if ($null -eq $selectedToy -or $selectedToy.State -cne 'CONNECTED') {
            throw 'Invalid audit record: selected mock toy is unknown or disconnected.'
        }
    }

    $preview = $session.LastPreview
    if ($null -eq $preview) {
        if ($session.PreviewCount -ne 0) {
            throw 'Invalid audit record: preview count exists without a last preview.'
        }
    }
    else {
        $previewFields = @(
            'PreviewId','ToyId','Action','Intensity','DurationSec',
            'PreviewOnly','Dispatch','Transport','EvidenceClass'
        )
        if (-not (Test-Ow2AuditReaderProperties -InputObject $preview -Names $previewFields)) {
            throw 'Invalid audit record: preview fields are incomplete.'
        }
        if ($session.PreviewCount -lt 1 -or
            -not (Test-Ow2AuditReaderNonEmptyText $preview.PreviewId) -or
            -not (Test-Ow2AuditReaderNonEmptyText $preview.Action) -or
            $null -eq $selectedToy -or
            $preview.ToyId -cne $selectedToyId -or
            $preview.Intensity -isnot [int] -or
            $preview.Intensity -lt 1 -or $preview.Intensity -gt 5 -or
            $preview.DurationSec -isnot [int] -or
            $preview.DurationSec -lt 2 -or $preview.DurationSec -gt 3 -or
            $preview.PreviewOnly -isnot [bool] -or
            $preview.PreviewOnly -ne $true -or
            $preview.Dispatch -isnot [bool] -or
            $preview.Dispatch -ne $false -or
            $preview.Transport -cne 'NONE' -or
            $preview.EvidenceClass -cne 'SIMULATION') {
            throw 'Invalid audit record: preview violates offline safety invariants.'
        }
    }

    return $record
}

Export-ModuleMember -Function @('Read-Ow2LovenseAuditRecord')
