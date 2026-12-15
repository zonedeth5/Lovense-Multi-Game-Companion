# User-Verified Requirements Register

**Register version:** 1.0  
**Purpose:** Preserve requirements the user has explicitly confirmed, separately from agent proposals, assumptions, and unverified repository interpretations.  
**Update rule:** Append; do not silently rewrite prior confirmations. Corrections are appended with supersession links.

## Direct user confirmations

| ID | Date | Requirement | Confirmation evidence | Scope / status |
|---|---|---|---|---|
| UVR-2026-12-15-001 | 2026-12-15 | Use approach B: a versioned canonical nested provenance/label record contract shared by f3 dataset audit and f4 temporal grouping. | User reply: “Yes” to the explicit approach-B approval question. | OW2-PAIR-001.a; APPROVED_FOR_DESIGN. Implementation remains gated on approval of the complete design document. |
| UVR-2026-12-15-002 | 2026-12-15 | Maintain a separate list of user-verified requirements. | User instruction in this conversation. | Project home governance; ACTIVE. |
| UVR-2026-12-15-003 | 2026-12-15 | Write one-click PowerShell scripts for each item in the active focus-pair checklist; scripts should be batchable for a later user-run session. | User instruction in this conversation. | OW2-PAIR-001.a–.g; ACTIVE. The scripts must remain offline-only and must not imply they have been run on the user's machine. |
| UVR-2026-12-15-004 | 2026-12-15 | Create a home governance folder and put the YAML persistence footer in it. | User instruction in this conversation. | home-governance/; ACTIVE. The root footer remains canonical; folder copy is a full mirror. |
| UVR-2026-12-15-005 | 2026-12-15 | Output the YAML persistence footer every turn. | User instruction in this conversation. | Chat reports and repository state; ACTIVE. |
| UVR-2026-12-15-006 | 2026-12-15 | Continue autonomously with all work possible without further user input; build the app through offline simulations/toy implementations, expand feature coverage, and identify actionable bridge candidates. | User instruction: “Do everything possible you can do without the user input build the entire app on repeated simulation or build toy versions…” | Offline development and candidate exploration; does not override protected governance, policy, consent, live-operation, or device-safety gates. ACTIVE. |

## Existing user-approved repository requirements (source-backed; not newly confirmed in this chat)

| ID | Requirement | Source | Status |
|---|---|---|---|
| UVR-REPO-001 | Overwatch 2 is the first active game module; Fortnite Battle Royale Zero Build is second. | STATE_CONSTITUTION.md Sections 5 and 12. | USER_APPROVED_REPO_GOVERNANCE |
| UVR-REPO-002 | Use one bounded task slice per turn; claim before work; preserve claim/progress history additively. | docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md; docs/governance/OUTSTANDING_TASKS.md. | USER_APPROVED_REPO_GOVERNANCE |
| UVR-REPO-003 | Keep unknown/ambiguous evidence explicit; distinguish observation, simulation, empirical evidence, and external literature. | STATE_CONSTITUTION.md Section 7 and module instructions. | USER_APPROVED_REPO_GOVERNANCE |
| UVR-REPO-004 | No autonomous live-game/account testing, game-process inspection, anti-cheat interference, bridge/device operation, or device actuation. | STATE_CONSTITUTION.md Section 12 and Overwatch module instructions. | USER_APPROVED_REPO_GOVERNANCE |
| UVR-REPO-005 | Keep private data private; use synthetic fixtures for this contract task unless the user separately supplies and authorizes real data. | STATE_CONSTITUTION.md Sections 8 and 12; current focus-pair handoff. | USER_APPROVED_REPO_GOVERNANCE |

## Proposals and assumptions — not user-verified

- The user authorized broad autonomous offline/toy development; this does not authorize live game/provider/account access, device actuation, policy bypass, or promotion of synthetic evidence to empirical status.

- The detailed field names, enum values, and JSON Schema shape in PROVENANCE_LABEL_RECORD_CONTRACT_DESIGN_v0.1.0.md are agent-proposed design details pending user review.
- PowerShell entrypoint filenames are proposed local conventions. They are not implementation evidence; missing entrypoints intentionally report BLOCKED.
- No Windows execution, local machine validation, or batch run is claimed by this register.

## Change history

- 2026-12-15: Initial register created from direct user instructions and existing repository governance. Direct confirmations and repository-derived requirements are deliberately separated.
