# Claim — OW2 public event-identity evidence collection

- **Claim ID:** CLAIM-OW2-PUBLIC-EVIDENCE-001-R2-C96-T8
- **Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 8 (parallel manual module continuation)
- **Bounded objective:** Identify and register public Overwatch 2 footage, public repositories, and public datasets relevant to independent event identity and event-level temporal evaluation. Define a provenance-preserving annotation schema. Do not copy copyrighted footage or game imagery into the repository.
- **Sources inspected:** `luxdotdev/dataset` (Parsertime anonymized event database); `tnguyen2002/overwatch2-killfeed-rows` (453 VOD-sampled frames and 626 killfeed-row boxes); `appcell/OverwatchDataAnalysis` (GPL-3.0 legacy replay analyzer); `AntonioCheca/killfeedOW` (legacy frame-index killfeed detector); official Overwatch Esports YouTube channel and OWCS public VOD index.
- **Footage candidates:** Official Overwatch Esports channel; public OWCS broadcasts; public Weibo Gaming vs Team Falcons OWCS 2026 Midseason Championship VOD/POV source. Exact footage IDs, stable video timebases, and permission to redistribute/download media are recorded as unresolved until verified per asset.
- **Acceptance criteria:** Source records include URL, source type, source owner, source-reported license/terms, evidence fields, known limitations, access status, and allowed-use boundary. Annotation schema separates observed cues, inferred event identity, reference identity, timestamp/frame coordinates, uncertainty, lineage, and adjudication. No synthetic record is represented as empirical.
- **Key evidence limitation:** Parsertime documentation reports structured event tables and match_time fields but also states original timestamps and sensitive metadata were removed. Whether match_time is a relative in-match coordinate suitable for synchronization is UNKNOWN until schema and sample rows are inspected. Dataset is not yet synchronized to public VODs.
- **Key footage limitation:** Killfeed-row dataset samples at 0.5 fps and labels only row bounding boxes, not attacker/victim identity, event IDs, event onset/offset, or event-level ground truth. It is not sufficient for event-boundary validation.
- **Evidence class:** EXTERNAL (source documentation) + DEFINITION (schema design); no EMPIRICAL event labels created in this turn.
- **Artifacts:** `modules/overwatch-2/tools/dataset-audit/public-evidence/README.md`, `event_annotation_schema.json`, `footage_candidates.json`, and `repository_evidence.json`.
- **Repository revisions:** Parsertime `dfe674df2f1f3a6a5ae993ce6c66452b78c094bb`; ORA `abb68c75daa9933974a045848c8c161845dc79b8`; killfeedOW `3bdba694c5c1331246a5b7d5ac3f02e2821b3446`; Hugging Face dataset `79efedb`.
- **Knowledge ledger:** OW2-KNOW-008 appended; EXTERNAL + DERIVATION; UNPROMOTED.
- **Validation:** JSON files generated with JSON serialization and then fetched back for parse validation; no CI run because no executable code changed.
- **Status:** SOURCE_DISCOVERY_AND_SCHEMA_DESIGN_COMPLETE; raw footage, images, SQL/CSV event rows NOT_DOWNLOADED / NOT_INGESTED; no event labels created.
- **Privacy:** Do not retain or publish player display names; use anonymized IDs or salted local identifiers. Do not infer identities from handles.
- **Next:** Verify Parsertime schema and a small authorized sample; identify exact official VOD video IDs and map boundaries; create a tiny human-adjudicated event sample only where video access and reuse terms are clear.
