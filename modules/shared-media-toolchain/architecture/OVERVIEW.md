# Architecture Overview

## Boundary

Consumer workflow → Get-MediaToolchainStatus → dependency snapshot  
Consumer workflow → Install-MediaToolchain(Profile) → exact package manager/pip calls → post-install snapshot  
Consumer workflow → Get-MediaEncoderInventory → FFmpeg encoder listing

## Responsibilities

- PowerShell module: orchestration, detection, profile mapping, status, reports.
- WinGet: installs FFmpeg CLI package from configured community source.
- Selected Python interpreter: owns pip and optional Python package installation.
- FFmpeg: common media demux/decode/encode/transcode CLI.
- FFprobe: stream/container inspection.
- FFplay: optional local playback utility.

## Invariants

- Default profile is Core and does not require Python.
- Optional Python distributions are opt-in.
- Existing components are detected before installation and are not upgraded.
- No persistent PATH mutation, privilege elevation, or arbitrary remote script execution.
- Installation status is not workload validation.
