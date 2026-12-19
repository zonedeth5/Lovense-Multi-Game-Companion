# TASK-OW2-PS1-POC-001 — Implementation Checklist

**Scope:** Offline/mock Windows PowerShell 5.1 Overwatch/Lovense desktop POC.  
**Live status:** DISABLED; no live game, provider, network, bridge, device, or actuation.

- [x] PS1-POC-001 Task registered in queue and pointer registry.
- [x] PS1-POC-002 Successor branch created from current community-development.
- [x] PS1-POC-003 Legacy combined audit script copied unchanged and preserved.
- [x] PS1-POC-004 Design and implementation plan recorded.
- [x] PS1-POC-005 Offline core tests authored first.
- [x] PS1-POC-006 Windows PowerShell 5.1 RED observed on missing core module (Actions runs 50430576634 and 50430665210).
- [x] PS1-POC-007 Pure offline core module authored.
- [x] PS1-POC-008 Windows PowerShell 5.1 GREEN test run and raw-log inspection (Actions 50430754847; 39 assertions).
- [ ] PS1-POC-009 Expand synthetic fixture schema and malformed/duplicate/unknown cases.
- [x] PS1-POC-010 Build Windows Forms UI with manual profile selection and explicit preview button (UI-state and form interaction tests GREEN; 2026-12-19).
- [ ] PS1-POC-011 Add one-click relative-path launcher.
- [ ] PS1-POC-012 Static scan all runtime files for network/game/device/dispatch calls.
- [ ] PS1-POC-013 Add user instructions and POC limitations.
- [ ] PS1-POC-014 Exact fetchback, final recursive checklist audit, and handoff.

## Evidence ledger

| Item | Status | Evidence |
|---|---|---|
| Legacy script preservation | FETCHBACK_VERIFIED | blob e2e8de17729175f25626ed4c2b0908ccc8fd1b24 |
| Design | FETCHBACK_VERIFIED | blob 659d35fd761bc8ddbe8323f01c025e8aef6adefb |
| Plan | FETCHBACK_VERIFIED | blob 729a750874647ba9814e145d1f6b370b2fa6029b |
| Test-first RED | VERIFIED | Actions 50430576634 and 50430665210; PowerShell 5.1 |
| Core source | FETCHBACK_VERIFIED; TEST_PENDING | blob 0bc91b1691ca8019b0348fad8baa8e4e91f29555 |
| Expanded test file | FETCHBACK_VERIFIED; RUN_PENDING | blob 4441c5542569f5926b0365ea0be3774868e0250a |
| Workflow | FETCHBACK_VERIFIED | blob d4a7143b8eea669acbac81461219a5141fb7d941 |
| GUI | NOT_STARTED | NOT_RUN |
| Live endpoint/device | NOT_AUTHORIZED / NOT_RUN | no access |


## GREEN evidence addendum

- Run 50430754847 completed SUCCESS; job 155603344129; PowerShell 5.1.0.26100.34029; `PASS: 39 assertions`.
- Exact core/test/workflow blobs: `0bc91b1691ca8019b0348fad8baa8e4e91f29555` / `4441c5542569f5926b0365ea0be3774868e0250a` / `d4a7143b8eea669acbac81461219a5141fb7d941`.
- This closes only Task 1's offline model tests. UI, fixture expansion, launcher, real endpoint, live game, bridge, and device remain open or prohibited.


## Add-on feature — offline session audit export — 2026-12-19

- [x] AUDIT-001 Define feature contract in a separate module without changing the core.
- [x] AUDIT-002 Write PowerShell 5.1 tests first; expected RED observed on Actions run 50451726947.
- [x] AUDIT-003 Implement `src/powershell/Ow2LovenseAudit.psm1` (blob 63cf0106a086763f341127a7f07ee4c158c41875).
- [x] AUDIT-004 Add the feature test to the existing Windows PowerShell 5.1 workflow.
- [x] AUDIT-005 GREEN observed on Actions run 50451750934: core 39 assertions + audit feature 17 assertions.
- [x] AUDIT-006 Fetch back module, test, and workflow; record exact blob SHAs.
- [x] AUDIT-007 Add the offline Windows Forms consumer; no transport or dispatch integration.


## Add-on feature — offline audit JSON reader/validator — 2026-12-19

- [x] AUDIT-READER-001 Define the JSON consumer contract separately from the exporter.
- [x] AUDIT-READER-002 Write reader tests first; expected RED observed on Actions run 50452835481.
- [x] AUDIT-READER-003 Implement `src/powershell/Ow2LovenseAuditReader.psm1` (blob 35d8e9ea42898280e61c33317b9a92aac4b49948).
- [x] AUDIT-READER-004 Add reader test to the Windows PowerShell 5.1 workflow (blob 2243f381f50a3861440df50be1a7950e7b8fe608).
- [x] AUDIT-READER-005 GREEN observed on Actions run 50452905630: core 39 + exporter 17 + reader 21 assertions.
- [x] AUDIT-READER-006 Fetch back module, tests, workflow; run bounded prohibited-API signature scan.
- [ ] AUDIT-READER-007 Connect reader to a Windows Forms UI; UI remains unimplemented and untested.


## Add-on feature — offline/manual Windows Forms UI — 2026-12-19

- [x] UI-001 Write UI-state controller tests first; RED run 50469100002 failed for the expected missing state module.
- [x] UI-002 Implement `src/powershell/Ow2LovenseUiState.psm1` (blob c0025d85b68874767dee7b5c829f7698d818b0c9); UI-state tests GREEN with 36 assertions.
- [x] UI-003 Write actual Windows Forms interaction tests first; RED run 50469250819 failed for the expected missing form module.
- [x] UI-004 Implement `src/powershell/Ow2LovenseUi.psm1` (blob 7fe29b8de7e685fc9866821ee04c12b0321e99e6); actual form controls and event handlers exercised in STA tests.
- [x] UI-005 Keep profile and mock target unselected at startup; keep Add Event and Preview disabled until their prerequisites; keep preview output read-only and SIMULATION ONLY banner persistent.
- [x] UI-006 Correct PowerShell event-handler closure capture using `.GetNewClosure()`; final CI run passed.
- [x] UI-007 Add both UI test scripts to Windows PowerShell 5.1 workflow (blob 6ce242c9d67dcda0a2133613f43093f5aaef5eea).
- [x] UI-008 GREEN: Actions run 50469463008 / job 155726946749; core 39 + exporter 17 + reader 21 + UI-state 36 + UI-form 25 = 138 assertions PASS.
- [ ] UI-009 Add a one-click relative-path launcher; no elevation or persistent execution-policy change.
- [ ] UI-010 Full-runtime static scan, user instructions, final recursive audit, and handoff.

## Evidence ledger — UI slice

| Item | Status | Evidence |
|---|---|---|
| UI-state controller | FETCHBACK_VERIFIED; GREEN | blob c0025d85b68874767dee7b5c829f7698d818b0c9 |
| UI-state tests | FETCHBACK_VERIFIED; 36 assertions | blob f421204721da4a53316af64e0bc8c4b2b2ba8cae |
| Windows Forms UI | FETCHBACK_VERIFIED; GREEN | blob 7fe29b8de7e685fc9866821ee04c12b0321e99e6 |
| Windows Forms interaction tests | FETCHBACK_VERIFIED; 25 assertions | blob be484943e823f4653c45a7b2f507ab4dec429e68 |
| Workflow | FETCHBACK_VERIFIED; 138 total assertions | blob 6ce242c9d67dcda0a2133613f43093f5aaef5eea; run 50469463008 |
| Local Windows execution | NOT_RUN | No local computer session used |
| Launcher / user instructions | NOT_STARTED | NOT_RUN |
| Live game / provider / network / bridge / device | NOT_AUTHORIZED / NOT_RUN | no access or actuation |


## Stage 9 recursive acceptance audit — 2026-12-19

- **Audit report:** `poc/ow2-lovense-ps1/STAGE9_RECURSIVE_ACCEPTANCE_AUDIT_2026-12-19.md`; report commit `bc4244a002cac2ec6c08935e97d8374c59bae6ba`.
- **Disposition:** PARENT POC NOT COMPLETE. The hosted UI slice is GREEN, but the complete POC acceptance is not met.
- **Superseding current status:** UI-state controller and Windows Forms UI are implemented and passed the 138-assertion hosted CI run. The old evidence-table row saying GUI NOT_STARTED is stale historical text; it is not deleted. See the later UI evidence addendum and Stage 9 report.
- **Audit-reader integration:** OPEN. The form currently renders the UI-state preview; it does not call `New-Ow2SessionAuditRecord`, `ConvertTo-Ow2LovenseAuditJson`, or `Read-Ow2LovenseAuditRecord`. AUDIT-READER-007 remains unchecked.
- **Still open:** PS1-POC-009 fixture expansion; PS1-POC-011 launcher; PS1-POC-012 complete runtime-reachable static scan; PS1-POC-013 user instructions; PS1-POC-014 final exact fetchback/acceptance package. UI-009 launcher and UI-010 final scan/instructions remain open.
- **Verification:** prior Actions run `50469463008` remains the exact 138-assertion GREEN evidence; this audit did not rerun tests, compile, launch locally, or inspect live integrations.
- **Next bounded action:** add relative-path, no-elevation PowerShell 5.1 launcher and launcher-path tests only. Keep all live paths disabled.
