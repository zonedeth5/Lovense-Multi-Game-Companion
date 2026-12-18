# Test Plan — Shared Media Toolchain

## Safety

Initial harness performs parser/import checks only. Do not run package installation during first validation.

## Required tests

1. Parse module and harness with Windows PowerShell 5.1 AST parser.
2. Import module and confirm the three documented public commands are exported.
3. Confirm invalid profile values are rejected.
4. Run Get-MediaToolchainStatus with no Python executable and with a supplied path.
5. Run Install-MediaToolchain -Profile Core -CheckOnly; confirm no WinGet process launches.
6. Run Install-MediaToolchain -Profile All -CheckOnly; confirm no pip process launches.
7. Run Install-MediaToolchain -Profile Core -WhatIf; confirm no package install occurs.
8. Test report create-new behavior: first write succeeds; second attempt to same path fails without altering first file.
9. In a disposable VM, verify exact WinGet package search/install, process PATH refresh, and FFmpeg/FFprobe/FFplay discovery.
10. On each selected Python runtime, verify optional imports and a small codec-specific encode/decode fixture.

## Acceptance

Tests 1–8 must pass before local implementation is considered synthetically checked. Tests 9–10 remain environment-specific and must be reported separately. No test has been executed in this repository turn.
