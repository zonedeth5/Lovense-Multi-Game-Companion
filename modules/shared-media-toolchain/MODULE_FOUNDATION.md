# Shared Media Toolchain — Protected Module Foundation

**Version:** 0.1  
**Status:** USER-DIRECTED MODULE BASELINE  
**Source foundation:** STATE_CONSTITUTION.md v1.3; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md v1.1  
**Template source:** docs/governance/MODULE_WORKSPACE_TEMPLATE.md and MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md at base commit 9d893736dc15b193301957382b76405426d65304.

## 1. Scope

Reusable local dependency discovery and installation for media encoding/decoding workflows. The module is shared infrastructure and must not be nested under one game module.

## 2. Safety and least privilege

- No automatic elevation.
- No remote PowerShell bootstrap script download or execution.
- FFmpeg installation uses an exact package identifier from the WinGet source.
- Python distributions install only into the explicitly selected/discovered interpreter using its pip.
- No persistent PATH, registry, service, scheduled task, or policy changes.
- Check-only and WhatIf are supported.
- Existing packages are not upgraded or replaced.
- JSON reports use create-new semantics.
- No device, game, account, bridge, or live-service access.

## 3. Package profiles

- Core: FFmpeg CLI toolchain (FFmpeg, FFprobe, FFplay).
- PythonDecode: PyAV, ImageIO, imageio-ffmpeg.
- ComputerVision: OpenCV headless.
- Decord: explicit opt-in because wheel/runtime compatibility varies.
- All: Core plus all optional Python packages.

## 4. Compatibility and licensing

FFmpeg builds differ in codec/library configuration and licensing. This module installs a local developer tool; it does not bundle FFmpeg into the companion product. Before redistributing binaries or linking FFmpeg libraries into a shipped product, perform a separate license/build-configuration review. Optional Python package compatibility is interpreter/platform dependent.

## 5. Acceptance boundary

A successful check proves only that a command or Python import is discoverable. Successful installation proves only that the package manager/pip reported success and post-install checks passed. Codec availability, hardware acceleration, performance, timestamp correctness, and successful media processing require workload-specific tests.

## 6. Change control

This foundation is protected. Amend only through a user-approved successor version with rationale, impact analysis, migration notes, and preserved v0.1 history.
