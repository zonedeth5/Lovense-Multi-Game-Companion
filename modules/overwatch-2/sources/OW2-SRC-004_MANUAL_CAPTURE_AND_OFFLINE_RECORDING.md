# OW2-SRC-004 — Official/manual fallback and offline recording permissions

**Task:** OW2-SRC-004  
**Module:** MOD-OW2 / Overwatch 2  
**Run:** 1 / Global Cycle 66 / Overwatch Module Cycle 54 / Turn 1  
**Status:** COMPLETE_FOR_SOURCE_AND_DISPOSITION_REVIEW; LIVE_USE_NOT_AUTHORIZED  
**Retrieval date:** 2026-12-11

## Finding

A user-directed, manual capture/import path is technically available on Windows, but the inspected official sources do not grant blanket permission for this companion to capture, process, train on, or redistribute Overwatch footage. Keep the fallback as a manual, offline-only media-import workflow. Do not add automatic capture, background recording, live visual detection, game-process access, or haptic output.

## Official sources inspected

1. **Blizzard Video Policy** — https://www.blizzard.com/en-gb/legal/2068564f-f427-4c1c-8664-c107c90b34d5/blizzard-video-policy (OW2-SRC-043). Blizzard supports community video productions using Blizzard content subject to stated conditions, including a general non-commercial limitation and restrictions on paid access/licensing. This policy addresses community video productions; it does not expressly grant permission for a third-party companion to perform automated visual analysis, create a training dataset, or use the footage as a live gameplay signal.
2. **Microsoft Xbox Game Bar recording instructions** — https://support.microsoft.com/en-us/accessibility/windows/use-a-screen-reader-to-record-your-screen-with-xbox-game-bar (OW2-SRC-044). Microsoft documents user-triggered game/app recording with Win+Alt+R, stopping with the same shortcut, optional microphone toggle, and saving MP4 clips under Videos/Captures. A screenshot can be requested with Win+Alt+PrintScreen and saved in the same capture location. The article applies to Windows 10 and Windows 11. It establishes an OS capture capability, not rights to the captured game's content or Blizzard approval of the resulting downstream use.
3. **Blizzard Overwatch Replays announcement** — https://overwatch.blizzard.com/en-us/news/23000187/ (OW2-SRC-045). The historical announcement describes a Replay tab and up to ten recent matches, with replays reset on a new patch. It describes replay viewing and camera controls, not a stable export/API contract. Treat the described availability and retention as historical and re-check current in-game behavior; do not assume it remains unchanged.
4. **Blizzard Overwatch Highlight feature notes** — https://overwatch.blizzard.com/en-us/news/patch-notes/ptr/2017/06/ (OW2-SRC-046). Historical 2017 notes describe user-requested 12-second highlights and export to a platform media library or PC directory. This is a dated feature announcement, not proof of current availability or current export behavior.
5. **Blizzard End User License Agreement** — https://www.blizzard.com/en-us/legal/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement (existing OW2-SRC-004). The agreement contains broad restrictions on unauthorized software that influences/facilitates gameplay, accesses/modifies platform software, mines platform data, or creates unauthorized connections. This review does not conclude that a user manually recording a video is itself prohibited or permitted; it means the proposed companion's exact capture/processing/output use cannot be cleared from the generic recording capability alone.
6. **Full-text provenance research** — Longpre et al., “Bridging the Data Provenance Gap Across Text, Speech, and Video,” arXiv:2412.17847v2 / ICLR 2025 (OW2-SRC-047; full note OW2-LIT-005_MULTIMODAL_DATA_PROVENANCE.md). The audit shows why dataset licenses and underlying source terms must be traced separately; it does not decide the rights status of Overwatch media.

## Proposed manual fallback boundary

Permitted for further offline design:
- The user independently decides whether to create a recording or screenshot using a normal, user-operated operating-system or in-game facility.
- The user manually stops the capture and chooses the exact file to provide/import.
- Import is a separate, explicit action. The companion does not start, stop, monitor, or automate capture.
- Media remains local/private by default. Public Git receives only non-sensitive manifests, hashes, annotations, and source references; no proprietary video or screenshot binaries.
- Prefer still screenshots or short silent clips when sufficient. Do not collect voice chat, unrelated desktop content, account identifiers, BattleTags, or other players' personal data unless strictly necessary and separately authorized.
- Preserve the original asset unchanged; record source, owner/submitter, capture method, timestamp, hash, patch/build context if known, rights basis, intended use, and retention class before annotation.

Not authorized by this source review:
- automatic/background capture or recording;
- screen scraping, process attachment, memory inspection, hooks, overlays designed to extract game state, traffic interception, or anti-cheat interaction;
- live visual inference used to drive gameplay-related haptics;
- using a recording permission as a proxy for permission to train a model, publish a dataset, redistribute clips, or enable live features.

## Rights and retention gate

The current experiment data dictionary already contains source_url, source_owner, rights_basis, capture_method, captured_at_utc, policy_class, live_disposition, and retention_class. No schema change is justified by this review.

For each future asset, rights_basis must record a purpose-specific chain rather than a bare “user-provided” label:
1. underlying content rights or express permission;
2. source/capture-platform terms;
3. permission for private local inspection and annotation;
4. separate permission for model training, publication, or redistribution if proposed;
5. any duration, attribution, or revocation limits.

A local copy, a user-operated recording, or the ability to export a clip does not by itself establish these permissions. Retention duration and deletion procedure are not yet defined in the current module policy; keep new media ingestion blocked until a bounded retention rule is recorded. No asset was obtained or ingested in this task.

## Disposition

- **Technical method:** USER_DIRECTED_MANUAL_CAPTURE_AND_IMPORT is technically documented by Microsoft and historical Blizzard in-game feature notes.
- **Policy/rights:** REVIEW_REQUIRED / UNKNOWN for automated analysis and any downstream use; the Blizzard Video Policy is not a blanket software/data-processing license.
- **Implementation:** OFFLINE_IMPORT_DESIGN_ONLY; no capture implementation or live integration.
- **Experiment:** EXP-OW2-001.f remains BLOCKED pending an asset with documented, purpose-specific rights and a retention rule.
- **Tests/runtime:** NOT_RUN.
- **No game, account, provider, bridge, or device access; no actuation.**

## Falsifiers and next checks

- If Blizzard's current written guidance expressly covers the exact local/offline analysis use, update only the policy dossier with the full response and scope; do not infer live use or haptic permission.
- If current Replay/Highlight behavior differs from the historical announcements, record the observed user-supplied evidence separately; do not silently revise the historical source records.
- If a candidate asset lacks a documented rights chain or retention rule, reject/defer that asset rather than treating user possession as authorization.

## Linked records

- Source records: OW2-SRC-043..047.
- Literature note: OW2-LIT-005.
- Adaptation: ADAPT-OW2-005 (PROPOSED / NOT_PROMOTED).
- Existing data dictionary: experiments/visual-effect-backtest/DATA_DICTIONARY_AND_PROTOCOL.md.
