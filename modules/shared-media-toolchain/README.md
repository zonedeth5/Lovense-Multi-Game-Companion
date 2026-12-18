# Shared Media Toolchain

Reusable Windows PowerShell 5.1 module for checking and installing common command-line and Python dependencies used by local media encoding/decoding workflows.

## Import

~~~powershell
Import-Module .\modules\shared-media-toolchain\implementation\MediaToolchain.psd1 -Force
~~~

## Check capabilities

~~~powershell
Get-MediaToolchainStatus
Get-MediaToolchainStatus -PythonExecutable 'C:\Path\To\python.exe'
Get-MediaEncoderInventory -Name 'h264'
~~~

## Install profiles

~~~powershell
# FFmpeg/FFprobe/FFplay only, installing only if missing.
Install-MediaToolchain -Profile Core

# Optional Python decoding packages in the selected interpreter.
Install-MediaToolchain -Profile PythonDecode -PythonExecutable 'C:\Path\To\python.exe'

# Explicitly opt in to OpenCV or Decord.
Install-MediaToolchain -Profile ComputerVision -PythonExecutable 'C:\Path\To\python.exe'
Install-MediaToolchain -Profile Decord -PythonExecutable 'C:\Path\To\python.exe'

# Preview without installing.
Install-MediaToolchain -Profile All -PythonExecutable 'C:\Path\To\python.exe' -WhatIf

# Check only; no winget or pip install is called.
Install-MediaToolchain -Profile All -PythonExecutable 'C:\Path\To\python.exe' -CheckOnly
~~~

## Report

Provide a new path. The module uses create-new semantics and refuses to overwrite an existing report:

~~~powershell
Install-MediaToolchain -Profile Core -ReportPath '.\reports\media-toolchain-20261218.json'
~~~

## Design rules

- Core installs only the FFmpeg command-line toolchain.
- FFmpeg uses exact WinGet package ID Gyan.FFmpeg from the winget source.
- Python distributions are installed only when explicitly selected.
- Existing components are not upgraded.
- Python, GPU drivers, CUDA, and vendor SDKs are not installed.
- No downloaded bootstrap scripts are executed and no persistent PATH changes are made.
- Decord is optional and may not have a compatible wheel for every Python/platform combination.
- Encoder inventory is not proof of hardware acceleration or successful workload encoding.

See MODULE_FOUNDATION.md and docs/USER_GUIDE.md.
