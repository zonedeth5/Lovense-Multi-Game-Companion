# Threat Model

## Assets

Local media executables/libraries, Python environments, package-manager configuration, and user media/derived outputs (outside this module's direct scope).

## Threats and controls

| Threat | Control |
|---|---|
| Fuzzy/typosquatted package selection | Exact WinGet package ID and explicit source |
| Arbitrary remote script execution | No downloaded bootstrap scripts |
| Privilege escalation | No automatic elevation |
| Unintended package replacement | Install missing only; no automatic upgrade |
| PATH corruption | Refresh current process only; do not persist PATH |
| Existing report destruction | FileMode.CreateNew |
| Wrong Python environment | Explicit interpreter path; use its pip |
| Overstated capability | Separate package presence from codec/hardware/workload tests |

## Residual risks

Package publisher/source trust and licensing remain external dependencies. WinGet/pip resolve current versions unless pinned. Optional wheels may be incompatible. FFmpeg builds differ. Installation may require user intervention or a new shell.
