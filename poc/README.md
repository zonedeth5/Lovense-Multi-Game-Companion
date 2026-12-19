# Windows local diagnostics POC

## Run it

On Windows 10/11, download or clone this repository and double-click `Run-Diagnostics.cmd` inside this folder.

The launcher starts Windows PowerShell without loading profiles and applies an execution-policy bypass only to that PowerShell process so the checked-in script can run on common default Windows configurations. It does not change the machine's persistent execution policy and does not request administrator privileges. Review the source before running it.

## Consent and collection

The script asks before collecting. If you decline, it exits without creating a report.

If accepted, it collects only a small system compatibility summary:

- Windows edition/version/build/architecture;
- computer manufacturer/model and total physical memory;
- CPU model/core counts;
- GPU model and driver version;
- fixed-drive capacity/free space;
- PowerShell version and whether common development runtimes are available.

It deliberately does not collect:

- running processes, game state, game files, or memory;
- file contents, directory listings, documents, screenshots, or browser data;
- account names, network addresses, MAC addresses, device IDs, credentials, tokens, or environment-variable contents;
- network traffic or LAN device scans.

No data is uploaded or transmitted. The JSON report is saved under `Desktop\LovenseCompanion-Diagnostics` (or Documents if Desktop cannot be resolved). Review and redact it before manually sharing.

## Limitations

- Windows-only proof of concept.
- No remote access, remote shell, arbitrary command execution, unattended control, or device command capability.
- Does not inspect game processes or verify that a game is running.
- Hardware values are operating-system-reported and may be missing or imprecise.
- This script has not been executed on the maintainer's PC; test it locally and report the observed result.

## Next test

Run once and share only the reviewed JSON report if you are comfortable. It should help identify OS/hardware/runtime constraints before selecting the app framework and module implementation order.
