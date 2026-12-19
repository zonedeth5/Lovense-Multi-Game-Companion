# Shared Encoding Dependency Module

PowerShell 5.1 module for detecting and optionally installing native tools and Python adapters used by video/audio encoding workflows.

## Scope

**Required native tools**
- `ffmpeg.exe` — decode, encode, mux, demux and media filtering.
- `ffprobe.exe` — inspect container, stream and codec metadata.

The module uses Windows Package Manager (`winget`) and verifies the configured package before installation (`Gyan.FFmpeg.Shared`). It does not download arbitrary executables or execute installer scripts from URLs.

**Optional Python adapters** (never installed by default)
- `av` → PyAV
- `decord` → Decord
- `imageio` → ImageIO
- `imageio_ffmpeg` → imageio-ffmpeg
- `cv2` → opencv-python-headless

GPU frameworks, CUDA, drivers, codecs with separate licensing terms, and acquisition tools are outside this module's automatic installation scope.

## Import

From the repository root:

```powershell
Import-Module .\modules\shared\encoding\EncodingDependencies.psd1 -Force
```

## Check only (default; no installation)

```powershell
$result = Initialize-EncodingDependencies
$result | Format-List Status, RequiredToolsReady
$result.After | Format-List
```

## Check and install missing native tools

Installation is opt-in. This can modify the machine's installed software.

```powershell
$result = Initialize-EncodingDependencies -InstallMissing
$result | Format-List Status, RequiredToolsReady
```

The module checks for FFmpeg and FFprobe, verifies that winget can resolve the exact configured package ID, installs only when `-InstallMissing` is supplied, refreshes the current process PATH, and checks again.

No elevation is requested. If the package requires elevation or winget is unavailable, installation is reported as incomplete.

## Check and install selected Python adapters

Python packages are optional and must be named explicitly. Use the exact Python executable for the workflow.

```powershell
$python = 'C:\Path\To\python.exe'

$result = Initialize-EncodingDependencies `
    -InstallMissing `
    -PythonExecutable $python `
    -PythonPackages @('av', 'imageio')

$result.After.PythonPackages | Format-Table
```

Only allowlisted Python package names are accepted. Existing packages are not upgraded. pip is invoked through the selected Python runtime.

## JSON report (additive only)

```powershell
$result = Initialize-EncodingDependencies `
    -InstallMissing `
    -ReportPath '.\artifacts\encoding-dependencies-2026-12-18.json'
```

The report path must not already exist. Existing reports are never overwritten.

## Output and evidence semantics

- `READY` means both executables were discovered after the check/install phase.
- `DEPENDENCIES_MISSING` means one or both required executables remain undiscovered.
- Package-manager exit status is recorded separately from post-install executable discovery.
- `READY` does not prove a particular codec is supported, that a media file decodes cleanly, or that GPU acceleration works. Those require separate capability and decode tests.

## Safety boundaries

- Default behavior is read-only.
- No automatic Python package installation unless packages are explicitly listed and `-InstallMissing` is supplied.
- No package upgrades, arbitrary URLs, shell scripts, administrator elevation, CUDA/driver installation, or PATH persistence.
- No device activation or interaction with game processes.
- Existing report files are never overwritten.

## Current verification status

Static review only. The module has not yet been executed under Windows PowerShell 5.1, and package installation has not been attempted. Runtime and package compatibility remain unverified.
