#requires -Version 5.1
<#
.SYNOPSIS
  Detects and optionally installs the shared encoding dependencies used by
  local video, audio, and media-processing workflows.

.DESCRIPTION
  FFmpeg and FFprobe are the required native tools. Optional Python adapters
  are installed only when explicitly requested in -PythonPackages.
  The default invocation is read-only. Installation requires -InstallMissing.
  Windows Package Manager (winget) is used for FFmpeg; pip is used only for
  explicitly requested, allowlisted Python packages.
#>

Set-StrictMode -Version 2.0

$script:EncodingWingetPackageId = 'Gyan.FFmpeg.Shared'

$script:PythonPackageMap = @{
    av             = 'av'
    decord         = 'decord'
    imageio        = 'imageio'
    imageio_ffmpeg = 'imageio-ffmpeg'
    cv2            = 'opencv-python-headless'
}

function Get-EncodingExecutablePath {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('ffmpeg', 'ffprobe')]
        [string] $Name
    )

    $command = Get-Command -Name ($Name + '.exe') -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1

    if ($command -and (Test-Path -LiteralPath $command.Source -PathType Leaf)) {
        return $command.Source
    }

    $candidatePaths = @()
    if ($env:LOCALAPPDATA) {
        $candidatePaths += (Join-Path $env:LOCALAPPDATA ('Microsoft\WinGet\Links\' + $Name + '.exe'))
    }
    $candidatePaths += (Join-Path $env:ProgramFiles ('FFmpeg\bin\' + $Name + '.exe'))
    $candidatePaths += ('C:\ffmpeg\bin\' + $Name + '.exe')

    foreach ($candidate in $candidatePaths) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) {
            return $candidate
        }
    }

    return $null
}

function Get-EncodingExecutableStatus {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('ffmpeg', 'ffprobe')]
        [string] $Name
    )

    $path = Get-EncodingExecutablePath -Name $Name
    if (!$path) {
        return [pscustomobject]@{
            Available  = $false
            Path       = $null
            ExitCode   = $null
            Version    = $null
            Error      = 'Executable not found.'
        }
    }

    $versionOutput = @(& $path -version 2>&1)
    $exitCode = $LASTEXITCODE
    $versionLine = $null
    if ($versionOutput.Count -gt 0) {
        $versionLine = [string]$versionOutput[0]
    }

    [pscustomobject]@{
        Available = ($exitCode -eq 0)
        Path      = $path
        ExitCode  = $exitCode
        Version   = $versionLine
        Error     = if ($exitCode -eq 0) { $null } else { ($versionOutput | Out-String).Trim() }
    }
}

function Get-EncodingPythonModuleStatus {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string] $PythonExecutable,

        [Parameter(Mandatory = $true)]
        [string[]] $ModuleNames
    )

    if (!(Test-Path -LiteralPath $PythonExecutable -PathType Leaf)) {
        throw "Python executable not found: $PythonExecutable"
    }

    foreach ($moduleName in $ModuleNames) {
        if (!$script:PythonPackageMap.ContainsKey($moduleName)) {
            throw "Python module '$moduleName' is not in the supported optional-package allowlist."
        }

        $code = "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec('$moduleName') else 1)"
        & $PythonExecutable -c $code 2>$null
        $available = ($LASTEXITCODE -eq 0)

        [pscustomobject]@{
            Module       = $moduleName
            Package      = $script:PythonPackageMap[$moduleName]
            Available    = $available
            Python       = $PythonExecutable
        }
    }
}

function Get-EncodingDependencyStatus {
    [CmdletBinding()]
    param(
        [string] $PythonExecutable,
        [string[]] $PythonPackages = @()
    )

    $ffmpegStatus = Get-EncodingExecutableStatus -Name ffmpeg
    $ffprobeStatus = Get-EncodingExecutableStatus -Name ffprobe

    $pythonStatus = @()
    if ($PythonPackages.Count -gt 0) {
        if ([string]::IsNullOrWhiteSpace($PythonExecutable)) {
            throw 'Specify -PythonExecutable when requesting Python package checks.'
        }
        $pythonStatus = @(Get-EncodingPythonModuleStatus -PythonExecutable $PythonExecutable -ModuleNames $PythonPackages)
    }

    [pscustomobject]@{
        CheckedAtUtc = [DateTime]::UtcNow.ToString('o')
        FFmpeg = $ffmpegStatus
        FFprobe = $ffprobeStatus
        PythonPackages = @($pythonStatus)
        WingetAvailable = [bool](Get-Command winget.exe -CommandType Application -ErrorAction SilentlyContinue)
    }
}

function Update-EncodingProcessPath {
    [CmdletBinding()]
    param()

    $originalPath = $env:Path
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $allPaths = @($originalPath, $machinePath, $userPath) -join ';'
    $seen = @{}
    $mergedPaths = @()
    foreach ($entry in ($allPaths -split ';')) {
        $normalized = $entry.Trim()
        if ($normalized -and !$seen.ContainsKey($normalized.ToLowerInvariant())) {
            $seen[$normalized.ToLowerInvariant()] = $true
            $mergedPaths += $normalized
        }
    }
    $env:Path = $mergedPaths -join ';'
}

function Install-EncodingNativeTools {
    [CmdletBinding()]
    param()

    $wingetCommand = Get-Command winget.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1

    if (!$wingetCommand) {
        return [pscustomobject]@{
            Attempted = $false
            Success   = $false
            Message   = 'winget.exe is unavailable; FFmpeg was not installed.'
            Output    = @()
        }
    }

    $showOutput = @(& $wingetCommand.Source show --id $script:EncodingWingetPackageId --exact --source winget --accept-source-agreements 2>&1)
    $showExitCode = $LASTEXITCODE

    if ($showExitCode -ne 0) {
        return [pscustomobject]@{
            Attempted = $false
            Success   = $false
            Message   = "winget could not verify package '$script:EncodingWingetPackageId'; installation was not attempted."
            Output    = $showOutput
        }
    }

    $installOutput = @(& $wingetCommand.Source install --id $script:EncodingWingetPackageId --exact --source winget --accept-package-agreements --accept-source-agreements --silent 2>&1)
    $installExitCode = $LASTEXITCODE

    Update-EncodingProcessPath

    [pscustomobject]@{
        Attempted = $true
        Success   = ($installExitCode -eq 0)
        ExitCode  = $installExitCode
        Message   = if ($installExitCode -eq 0) { 'winget reported successful installation.' } else { 'winget installation did not complete successfully.' }
        Output    = @($showOutput + $installOutput)
    }
}

function Install-EncodingPythonPackages {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string] $PythonExecutable,

        [Parameter(Mandatory = $true)]
        [string[]] $Packages
    )

    if (!(Test-Path -LiteralPath $PythonExecutable -PathType Leaf)) {
        throw "Python executable not found: $PythonExecutable"
    }

    $pipCheck = & $PythonExecutable -m pip --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        return [pscustomobject]@{
            Attempted = $false
            Success   = $false
            Message   = 'pip is unavailable for the selected Python runtime.'
            Output    = @($pipCheck)
        }
    }

    $packageNames = @()
    foreach ($moduleName in $Packages) {
        if (!$script:PythonPackageMap.ContainsKey($moduleName)) {
            throw "Python module '$moduleName' is not in the supported optional-package allowlist."
        }
        $packageNames += $script:PythonPackageMap[$moduleName]
    }

    $installOutput = @(& $PythonExecutable -m pip install --disable-pip-version-check --no-input @packageNames 2>&1)
    $installExitCode = $LASTEXITCODE

    [pscustomobject]@{
        Attempted = $true
        Success   = ($installExitCode -eq 0)
        ExitCode  = $installExitCode
        Message   = if ($installExitCode -eq 0) { 'pip reported successful installation.' } else { 'pip installation did not complete successfully.' }
        Output    = $installOutput
    }
}

function Initialize-EncodingDependencies {
    [CmdletBinding()]
    param(
        [switch] $InstallMissing,
        [string] $PythonExecutable,
        [string[]] $PythonPackages = @(),
        [string] $ReportPath
    )

    $before = Get-EncodingDependencyStatus -PythonExecutable $PythonExecutable -PythonPackages $PythonPackages
    $nativeInstall = $null
    $pythonInstall = $null

    if ($InstallMissing) {
        if (!$before.FFmpeg.Available -or !$before.FFprobe.Available) {
            $nativeInstall = Install-EncodingNativeTools
        }

        if ($PythonPackages.Count -gt 0) {
            $missingPython = @($before.PythonPackages | Where-Object { !$_.Available } | ForEach-Object { $_.Module })
            if ($missingPython.Count -gt 0) {
                $pythonInstall = Install-EncodingPythonPackages -PythonExecutable $PythonExecutable -Packages $missingPython
            }
        }
    }

    $after = Get-EncodingDependencyStatus -PythonExecutable $PythonExecutable -PythonPackages $PythonPackages

    $result = [pscustomobject]@{
        Module             = 'EncodingDependencies'
        CheckedAtUtc       = [DateTime]::UtcNow.ToString('o')
        InstallRequested   = [bool]$InstallMissing
        Before             = $before
        NativeInstall      = $nativeInstall
        PythonInstall      = $pythonInstall
        After              = $after
        RequiredToolsReady = ($after.FFmpeg.Available -and $after.FFprobe.Available)
        Status             = if ($after.FFmpeg.Available -and $after.FFprobe.Available) { 'READY' } else { 'DEPENDENCIES_MISSING' }
        Limitations        = @(
            'FFmpeg/FFprobe installation requires Windows Package Manager and a verified winget package listing.'
            'Optional Python packages are installed only when explicitly named in -PythonPackages and -InstallMissing is supplied.'
            'No administrator elevation, PATH persistence, driver installation, CUDA installation, or GPU compatibility guarantee is performed.'
            'A READY result confirms executable discovery only; it does not prove codec support or successful media decoding.'
        )
    }

    if ($ReportPath) {
        if (Test-Path -LiteralPath $ReportPath) {
            throw "Report already exists; refusing to overwrite: $ReportPath"
        }
        $parent = Split-Path -Parent $ReportPath
        if ($parent -and !(Test-Path -LiteralPath $parent -PathType Container)) {
            throw "Report directory does not exist: $parent"
        }
        $result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $ReportPath -Encoding UTF8
    }

    return $result
}

Export-ModuleMember -Function @(
    'Get-EncodingDependencyStatus',
    'Initialize-EncodingDependencies'
)
