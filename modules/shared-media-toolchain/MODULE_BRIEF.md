# Module Brief — Shared Media Toolchain

**ID:** SHARED-MEDIA-TOOLCHAIN  
**Status:** INITIALIZED / IMPLEMENTATION CANDIDATE / NOT LOCALLY TESTED  
**Parent:** Lovense Multi-Game Companion research and tooling workspace  
**Branch:** feature/shared-media-toolchain

## Objective

Provide one reusable PowerShell 5.1-compatible module that checks and installs common command-line and optional Python dependencies used by encoding, decoding, probing, frame extraction, and media analysis. This is shared infrastructure, not an Overwatch- or Fortnite-specific module.

## User outcome

A workflow imports the module, inspects installed capabilities, installs only missing components for a selected profile, and saves a machine-readable dependency report.

## Capability inventory

- FFmpeg, FFprobe, and FFplay discovery.
- FFmpeg encoder inventory.
- Python runtime discovery or explicit interpreter selection.
- Optional PyAV, ImageIO, imageio-ffmpeg, OpenCV headless, and Decord profiles.
- Check-only and WhatIf support.
- Exclusive-create JSON reports to prevent accidental overwrite.

## Non-goals

No Python/GPU driver/CUDA installation; no automatic codec or hardware selection; no media acquisition; no private source access; no live-game, account, Lovense bridge, or device operations.

## Acceptance

1. Windows PowerShell 5.1 parser accepts module and harness.
2. Import exposes the three documented public functions.
3. Check-only and WhatIf perform no installation.
4. Default Core profile installs only FFmpeg CLI if missing.
5. Optional Python packages install only for selected profiles.
6. Exact package IDs are checked before installation.
7. Report creation refuses overwrite.
8. Dependency presence remains separate from workload/codec validation.
