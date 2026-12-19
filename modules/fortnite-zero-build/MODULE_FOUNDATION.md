# Fortnite Zero Build Module Foundation

**Version:** 1.0 — protected module baseline  
**Derived from:** STATE_CONSTITUTION.md v1.3; MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md v1.0  
**Module:** MOD-FTN-ZB

## Inherited invariants
The project constitution controls authority, least privilege, bridge ownership, safety, privacy, offline isolation, evidence classification, change control, and joint live-test authorization. This module cannot weaken or redefine them.

## Module-specific scope
Fortnite Battle Royale Zero Build only. Standard-build and other modes are excluded. Do not import Overwatch-specific event semantics. Every source and event mapping requires its own provenance and policy disposition.

## Interface boundary
Provider-specific observations -> Zero Build semantic mapper -> normalized versioned event envelope -> shared bridge adapter. The module owns no device transport, authorization policy, or safety limits.

## Data minimization
Local processing by default. Prefer compact event features and metadata over continuous raw media. Bound capture duration and retention; redact identifiers and credentials. Unknown or missing evidence is explicit.

## Failure behavior
Unknown mode, stale or conflicting observations, missing provenance, insufficient modality coverage, source-health failure, bridge rejection, or policy uncertainty results in UNKNOWN/ABSTAIN or fail-closed rejection. Never silently retarget or fabricate completion.

## Validation boundary
Synthetic and offline tests only until the joint confirmation gate is met. Simulation does not establish live compatibility, policy permission, or physical device outcome. This foundation is immutable; amendments require explicit user approval and a successor version.
