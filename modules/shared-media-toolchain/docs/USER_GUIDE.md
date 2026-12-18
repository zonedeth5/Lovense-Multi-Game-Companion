# User Guide

## First check

~~~powershell
Import-Module .\modules\shared-media-toolchain\implementation\MediaToolchain.psd1 -Force
Get-MediaToolchainStatus | Format-List
~~~

## Install common encoder tools

~~~powershell
Install-MediaToolchain -Profile Core
~~~

Core checks for FFmpeg first. If missing, it verifies the exact Gyan.FFmpeg package in the WinGet source, installs it, refreshes PATH in the current PowerShell process, and checks FFmpeg/FFprobe. It does not install Python packages.

## Add Python adapters

~~~powershell
Install-MediaToolchain -Profile PythonDecode -PythonExecutable 'C:\Path\To\python.exe'
~~~

OpenCV and Decord are separate opt-in profiles. Decord may not have a compatible wheel for every Python version/platform.

## Encoder inventory

~~~powershell
Get-MediaEncoderInventory
Get-MediaEncoderInventory -Name 'nvenc'
Get-MediaEncoderInventory -Name 'libx264'
~~~

An encoder listing indicates that the FFmpeg build exposes the encoder. It does not prove a compatible GPU, driver, runtime, input format, or successful output.

## Safe preview and report

- Use CheckOnly to inspect without installing.
- Use WhatIf to preview installation actions.
- Use a new ReportPath for JSON; existing files are never overwritten.
- If a package installs but the current shell cannot resolve it, open a new PowerShell session and rerun the status check.
