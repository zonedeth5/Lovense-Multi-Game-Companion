# Project State Constitution
Version: 1.0
Status: Proposed durable project governance baseline
Effective branch: `community-development`
Authority: User-approved project direction; amendments to core require explicit user approval.

## 1. Mission
The product's primary purpose is to bridge supported activities to the Lovense product line through a reliable, safe, user-controlled application. Novel integrations are secondary to this core purpose.

## 2. Immutable-by-default core
The following are core standards and are immutable by default:
- Lovense app bridge and device communication boundary.
- Device safety controls, explicit user authorization, and conservative defaults.
- Versioned module/event contracts and compatibility guarantees.
- Reliability, fault isolation, privacy, and data-minimization requirements.
- Core lifecycle, permission, and error-handling semantics.

Extensions must adapt to these standards. The core must not be weakened or reshaped merely to accommodate an extension.

No agent, automation, module, or contributor may change core standards, bypass core safety checks, or grant itself additional privileges. Core amendments require explicit user approval before implementation, a written rationale, impact analysis, migration/compatibility plan, and safety/regression tests. A proposal or branch is not an approved core change.

## 3. Waterfall permissions and least privilege
Permission flow is one-way: core defines capabilities and contracts; extensions receive only the narrow capabilities needed to implement their declared feature.
- Default extension permissions: no device control, no arbitrary network access, no filesystem access beyond declared local capture/output, and no background execution.
- Device-control capability is separate from discovery/read-only status and requires an explicit user-approved action path.
- Extensions cannot write core configuration, alter safety limits, load arbitrary commands into the bridge, or communicate directly with devices around the bridge.
- Denied or unavailable capabilities must fail closed and produce auditable errors.
- Permission expansion requires explicit user approval and a scoped justification.

## 4. Mandatory Lovense bridge integration
Every game, music, challenge, or experimental integration must connect through a versioned adapter contract to the Lovense app bridge. Integrations may observe or normalize supported activity events, but they do not own device transport or safety decisions. The bridge remains the single device communication boundary.

## 5. Extension classes and priority
### Core
Lovense bridge, device discovery/status, safety, permission enforcement, event contracts, reliability, diagnostics.

### Game modules — implementation priority
1. Overwatch 2
2. Deadlock
3. Fortnite
4. League of Legends (explicitly lowest current game-module priority)

Each game module is isolated, independently tested, and based on supported, user-consented sources. No process-memory inspection, code injection, traffic interception, anti-cheat interference, or unsupported bypasses.

### Experimental integrations
Music, challenge modes, and future integrations live in a separate experimental catalog/workspace. Experiments may be numerous, overlapping, or competing. They must not destabilize core or block game-module work. Promotion requires an explicit compatibility, reliability, safety, and user-value review.

## 6. Parallel work and overlap
Modules may develop in separate branches/workspaces in parallel. Overlap is acceptable; do not deduplicate, discard, or merge competing work solely because it overlaps. Preserve independent provenance, tests, and status. Integrate through contracts only when justified by evidence.

## 7. Evidence and scientific claims
Every claim must be labelled as one of: definition, derivation, observation, simulation, empirical, or external literature. Record provenance, methods, sample/limitations, supporting evidence, counterevidence, uncertainty, and falsification tests. Never promote a hypothesis to fact because it is plausible, repeated by an agent, or supported by simulation alone. Automated literature entries are provisional until human review.

## 8. Data capture and privacy
Capture locally by default, with explicit consent and declared purpose. Keep immutable raw observations separate from normalized/derived data. Record timestamps, source/module/version, schema version, capture method, and provenance. Redact identifiers, credentials, tokens, and unrelated personal data. Bound capture duration, volume, and retention.

## 9. Automation boundary
Unattended research may search literature, evaluate one paper per run, construct counterarguments, and append clearly provisional scientific-ledger entries with citations. It may not control devices, send stimulation commands, change core standards, expand permissions, access unrelated personal data, or silently publish product/runtime changes. Any repository write must be additive, auditable, and evidence-labelled. If research or evidence is insufficient, record the gap rather than inventing a conclusion.

## 10. Change control
All changes are additive by default. Existing evidence and history are preserved. Any proposed destructive change or core amendment requires explicit user approval. Branch creation does not configure branch protection; protection settings must be separately verified.

## 11. Current state
- User-supplied successful Lovense LAN GetToys diagnostic is recorded in `docs/diagnostics/2026-12-10-lovense-gettoys-success.md`.
- The diagnostic does not prove game integration, event streaming, or control functionality.
- Game modules other than the LAN diagnostic remain unverified.
- This constitution is a project governance document, not evidence that GitHub branch protections or local filesystem permissions have been configured.
