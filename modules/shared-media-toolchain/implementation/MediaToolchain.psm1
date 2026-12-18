#requires -Version 5.1
<#
.SYNOPSIS
  Reusable, fail-closed dependency manager for local media encoding/decoding.
.DESCRIPTION
  Checks FFmpeg/FFprobe/FFplay and optional Python media packages. Installs only
  missing components. Does not execute downloaded bootstrap scripts, elevate,
  install Python, or persistently modify PATH.
#>
Set-StrictMode -Version Latest

$script:DefaultWingetPackageId = 'Gyan.FFmpeg'
$script:PythonPackageMap = [ordered]@{
    'av'                     = 'av'
    'imageio'                = 'imageio'
    'imageio-ffmpeg'         = 'imageio_ffmpeg'
    'opencv-python-headless' = 'cv2'
    'decord'                 = 'decord'
}
$script:Profiles = [ordered]@{
    Core           = @()
    PythonDecode   = @('av', 'imageio', 'imageio-ffmpeg')
    ComputerVision = @('opencv-python-headless')
    Decord         = @('decord')
    All            = @('av', 'imageio', 'imageio-ffmpeg', 'opencv-python-headless', 'decord')
}

function Get-MediaApplicationPath {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Name)
    $command = Get-Command -Name ($Name + '.exe') -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($null -ne $command) { return $command.Source }
    return $null
}

function Resolve-MediaPython {
    [CmdletBinding()]
    param([string]$PythonExecutable)
    if (-not [string]::IsNullOrWhiteSpace($PythonExecutable)) {
        if (-not (Test-Path -LiteralPath $PythonExecutable -PathType Leaf)) {
            throw "Python executable does not exist: $PythonExecutable"
        }
        return (Resolve-Path -LiteralPath $PythonExecutable).Path
    }
    $python = Get-Command -Name 'python.exe' -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($null -ne $python) { return $python.Source }
    return $null
}

function Test-MediaPythonImport {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$PythonExecutable,
        [Parameter(Mandatory)][string]$ImportName
    )
    & $PythonExecutable -c "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec(sys.argv[1]) else 1)" $ImportName *> $null
    return ($LASTEXITCODE -eq 0)
}

function Update-MediaProcessPath {
    [CmdletBinding()]
    param()
    # Refresh this process only; retain inherited entries and never persist PATH.
    $entries = @()
    foreach ($scope in @('Process', 'User', 'Machine')) {
        $value = [Environment]::GetEnvironmentVariable('Path', $scope)
        if (-not [string]::IsNullOrWhiteSpace($value)) {
            $entries += ($value -split ';' | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
        }
    }
    $seen = @{}
    $unique = foreach ($entry in $entries) {
        $key = $entry.Trim().TrimEnd('\').ToLowerInvariant()
        if (-not $seen.ContainsKey($key)) {
            $seen[$key] = $true
            $entry.Trim()
        }
    }
    $env:Path = ($unique -join ';')
}

function Get-MediaToolchainStatus {
    [CmdletBinding()]
    param([string]$PythonExecutable)

    $ffmpeg = Get-MediaApplicationPath -Name 'ffmpeg'
    $ffprobe = Get-MediaApplicationPath -Name 'ffprobe'
    $ffplay = Get-MediaApplicationPath -Name 'ffplay'
    $python = Resolve-MediaPython -PythonExecutable $PythonExecutable

    $ffmpegVersion = $null
    if ($ffmpeg) {
        $versionOutput = @(& $ffmpeg -version 2>&1)
        if ($versionOutput.Count -gt 0) { $ffmpegVersion = [string]$versionOutput[0] }
    }

    $pythonVersion = $null
    $pythonModules = [ordered]@{}
    if ($python) {
        $pythonVersion = ((& $python --version 2>&1 | Select-Object -First 1) -join '')
        foreach ($distribution in $script:PythonPackageMap.Keys) {
            $importName = $script:PythonPackageMap[$distribution]
            $pythonModules[$distribution] = [pscustomobject]@{
                import_name = $importName
                available = (Test-MediaPythonImport -PythonExecutable $python -ImportName $importName)
            }
        }
    }

    [pscustomobject]@{
        checked_utc = [DateTime]::UtcNow.ToString('o')
        ffmpeg = [pscustomobject]@{ available = [bool]$ffmpeg; path = $ffmpeg; version = $ffmpegVersion }
        ffprobe = [pscustomobject]@{ available = [bool]$ffprobe; path = $ffprobe }
        ffplay = [pscustomobject]@{ available = [bool]$ffplay; path = $ffplay }
        python = [pscustomobject]@{ available = [bool]$python; path = $python; version = $pythonVersion }
        python_modules = $pythonModules
    }
}

function Get-MediaEncoderInventory {
    [CmdletBinding()]
    param([string]$Name)

    $ffmpeg = Get-MediaApplicationPath -Name 'ffmpeg'
    if (-not $ffmpeg) {
        throw 'FFmpeg is not available on the current process PATH. Run Install-MediaToolchain first.'
    }
    $output = @(& $ffmpeg -hide_banner -encoders 2>&1)
    if ($LASTEXITCODE -ne 0) {
        throw "FFmpeg encoder inventory failed with exit code $LASTEXITCODE."
    }
    $lines = @($output | ForEach-Object { [string]$_ })
    if (-not [string]::IsNullOrWhiteSpace($Name)) {
        $lines = @($lines | Where-Object { $_ -match [regex]::Escape($Name) })
    }
    return $lines
}

function Write-MediaToolchainReport {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path, [Parameter(Mandatory)]$Report)

    $fullPath = [System.IO.Path]::GetFullPath($Path)
    $parent = [System.IO.Path]::GetDirectoryName($fullPath)
    if (-not (Test-Path -LiteralPath $parent -PathType Container)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    $stream = [System.IO.File]::Open(
        $fullPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write,
        [System.IO.FileShare]::None
    )
    try {
        $encoding = New-Object System.Text.UTF8Encoding($false)
        $writer = New-Object System.IO.StreamWriter($stream, $encoding)
        try { $writer.Write(($Report | ConvertTo-Json -Depth 8)) }
        finally { $writer.Dispose() }
    }
    finally { if ($null -ne $stream) { $stream.Dispose() } }
}

function Install-MediaToolchain {
    [CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
    param(
        [ValidateSet('Core', 'PythonDecode', 'ComputerVision', 'Decord', 'All')]
        [string]$Profile = 'Core',
        [string]$PythonExecutable,
        [ValidateNotNullOrEmpty()]
        [string]$WingetPackageId = $script:DefaultWingetPackageId,
        [switch]$CheckOnly,
        [string]$ReportPath
    )

    $actions = New-Object System.Collections.Generic.List[object]
    $selectedPackages = @($script:Profiles[$Profile])
    $status = Get-MediaToolchainStatus -PythonExecutable $PythonExecutable

    if (-not $CheckOnly -and (-not $status.ffmpeg.available -or -not $status.ffprobe.available -or -not $status.ffplay.available)) {
        $winget = Get-Command -Name 'winget.exe' -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($null -eq $winget) {
            throw 'FFmpeg is missing and winget.exe is unavailable. Install a supported package manager or install FFmpeg manually.'
        }

        & $winget.Source search --id $WingetPackageId --exact --source winget --accept-source-agreements *> $null
        if ($LASTEXITCODE -ne 0) {
            throw "Exact WinGet package ID '$WingetPackageId' could not be verified in the winget source. No install was attempted."
        }

        if ($PSCmdlet.ShouldProcess($WingetPackageId, 'Install FFmpeg through the WinGet source')) {
            & $winget.Source install --id $WingetPackageId --exact --source winget --accept-source-agreements --accept-package-agreements --disable-interactivity
            $installExit = $LASTEXITCODE
            $actions.Add([pscustomobject]@{
                component = 'ffmpeg_cli'; package_id = $WingetPackageId
                action = 'install'; exit_code = $installExit
            })
            if ($installExit -ne 0) {
                throw "WinGet installation failed for '$WingetPackageId' with exit code $installExit."
            }
            Update-MediaProcessPath
            $status = Get-MediaToolchainStatus -PythonExecutable $PythonExecutable
            if (-not ($status.ffmpeg.available -and $status.ffprobe.available)) {
                throw 'WinGet reported success, but FFmpeg/FFprobe are not resolved in this process. Open a new PowerShell session and rerun.'
            }
        }
    }

    if ($selectedPackages.Count -gt 0 -and -not $CheckOnly) {
        $python = Resolve-MediaPython -PythonExecutable $PythonExecutable
        if (-not $python) {
            throw "Profile '$Profile' requires Python packages, but no python.exe was found. Supply -PythonExecutable."
        }
        & $python -m pip --version *> $null
        if ($LASTEXITCODE -ne 0) {
            throw "Python '$python' has no working pip module. No Python package installation was attempted."
        }

        foreach ($distribution in $selectedPackages) {
            $importName = $script:PythonPackageMap[$distribution]
            if (Test-MediaPythonImport -PythonExecutable $python -ImportName $importName) {
                $actions.Add([pscustomobject]@{
                    component = $distribution; action = 'already_available'; exit_code = 0
                })
                continue
            }
            if ($PSCmdlet.ShouldProcess($distribution, "Install Python distribution into $python")) {
                & $python -m pip install --disable-pip-version-check --no-warn-script-location $distribution
                $pipExit = $LASTEXITCODE
                $actions.Add([pscustomobject]@{
                    component = $distribution; action = 'install'; exit_code = $pipExit
                })
                if ($pipExit -ne 0) {
                    throw "pip installation failed for '$distribution' with exit code $pipExit."
                }
                if (-not (Test-MediaPythonImport -PythonExecutable $python -ImportName $importName)) {
                    throw "Package '$distribution' installed but import '$importName' did not verify."
                }
            }
        }
    }

    $finalStatus = Get-MediaToolchainStatus -PythonExecutable $PythonExecutable
    $report = [pscustomobject]@{
        schema_version = '1.0'
        module = 'SHARED-MEDIA-TOOLCHAIN'
        created_utc = [DateTime]::UtcNow.ToString('o')
        profile = $Profile
        check_only = [bool]$CheckOnly
        winget_package_id = $WingetPackageId
        actions = @($actions)
        final_status = $finalStatus
        limitations = @(
            'Encoder inventory does not prove hardware availability or runtime performance.',
            'Optional Python packages are installed only when selected by the profile.',
            'Python, GPU drivers, CUDA, and vendor SDKs are not installed by this module.',
            'Package-manager success is not a workload-specific encode/decode test.'
        )
    }

    if (-not [string]::IsNullOrWhiteSpace($ReportPath)) {
        $report | Add-Member -NotePropertyName report_path -NotePropertyValue ([System.IO.Path]::GetFullPath($ReportPath))
        Write-MediaToolchainReport -Path $ReportPath -Report $report
    }
    return $report
}

Export-ModuleMember -Function Get-MediaToolchainStatus, Get-MediaEncoderInventory, Install-MediaToolchain
