$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "This optional report includes basic Windows, CPU, RAM, GPU, disk-capacity,"
Write-Host "PowerShell, and runtime-presence information."
Write-Host "It does NOT collect process lists, game activity, file contents, usernames,"
Write-Host "network addresses, credentials, browser data, or device identifiers."
Write-Host "Nothing is uploaded or transmitted. You choose whether to share the report."
Write-Host ""
$consent = Read-Host "Do you consent to collect this limited summary and save it locally? (yes/no)"
if ($consent -notmatch '^(?i)y(es)?$') {
    Write-Host "Cancelled. No diagnostic report was created."
    exit 0
}

function Get-CimSummary {
    param([string]$ClassName, [string[]]$Properties)
    try {
        $items = @(Get-CimInstance -ClassName $ClassName -ErrorAction Stop)
        return @($items | ForEach-Object {
            $row = [ordered]@{}
            foreach ($property in $Properties) {
                $value = $_.$property
                if ($null -ne $value) { $row[$property] = $value }
            }
            [pscustomobject]$row
        })
    } catch {
        return @{ unavailable = $true; category = $ClassName }
    }
}

$os = Get-CimSummary -ClassName "Win32_OperatingSystem" -Properties @("Caption","Version","BuildNumber","OSArchitecture")
$computer = Get-CimSummary -ClassName "Win32_ComputerSystem" -Properties @("Manufacturer","Model","TotalPhysicalMemory")
$processors = Get-CimSummary -ClassName "Win32_Processor" -Properties @("Name","NumberOfCores","NumberOfLogicalProcessors","MaxClockSpeed")
$gpus = Get-CimSummary -ClassName "Win32_VideoController" -Properties @("Name","DriverVersion","AdapterRAM")
$disksRaw = Get-CimSummary -ClassName "Win32_LogicalDisk" -Properties @("DeviceID","DriveType","Size","FreeSpace")
$disks = @($disksRaw | Where-Object { $_.DriveType -eq 3 } | ForEach-Object {
    [ordered]@{
        drive = $_.DeviceID
        size_gib = if ($_.Size) { [math]::Round(([double]$_.Size / 1GB), 1) } else { $null }
        free_gib = if ($_.FreeSpace) { [math]::Round(([double]$_.FreeSpace / 1GB), 1) } else { $null }
    }
})

$runtimePresence = [ordered]@{}
foreach ($name in @("python","py","dotnet","node","git")) {
    $runtimePresence[$name] = [bool](Get-Command $name -ErrorAction SilentlyContinue)
}

$report = [ordered]@{
    schema_version = "0.1"
    generated_utc = [DateTime]::UtcNow.ToString("o")
    collector = "Lovense Multi-Game Companion diagnostics POC"
    collection_scope = "Basic OS/hardware/disk-capacity/runtime-presence summary only"
    transmitted = $false
    elevated_privileges_requested = $false
    operating_system = $os
    computer = @($computer | ForEach-Object {
        $x = [ordered]@{}
        foreach ($k in $_.Keys) {
            if ($k -eq "TotalPhysicalMemory") {
                $x["memory_gib"] = [math]::Round(([double]$_.TotalPhysicalMemory / 1GB), 1)
            } else { $x[$k] = $_.$k }
        }
        [pscustomobject]$x
    })
    processors = $processors
    graphics = @($gpus | ForEach-Object {
        $x = [ordered]@{ name = $_.Name; driver_version = $_.DriverVersion }
        if ($_.AdapterRAM) { $x["adapter_ram_gib_reported"] = [math]::Round(([double]$_.AdapterRAM / 1GB), 2) }
        [pscustomobject]$x
    })
    fixed_disks = $disks
    powershell_version = $PSVersionTable.PSVersion.ToString()
    runtime_presence = $runtimePresence
}

$desktop = [Environment]::GetFolderPath("Desktop")
if ([string]::IsNullOrWhiteSpace($desktop) -or -not (Test-Path $desktop)) {
    $desktop = Join-Path $env:USERPROFILE "Documents"
}
$outDir = Join-Path $desktop "LovenseCompanion-Diagnostics"
New-Item -ItemType Directory -Path $outDir -Force | Out-Null
$stamp = [DateTime]::UtcNow.ToString("yyyyMMdd-HHmmss")
$outFile = Join-Path $outDir ("diagnostics-" + $stamp + ".json")
$json = $report | ConvertTo-Json -Depth 8
Set-Content -LiteralPath $outFile -Value $json -Encoding UTF8

Write-Host ""
Write-Host "Report created locally:"
Write-Host $outFile
Write-Host ""
Write-Host "Review it before sharing. It is not automatically sent anywhere."
exit 0
