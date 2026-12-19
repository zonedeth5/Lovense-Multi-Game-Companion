# OW2 candidate identity and catalog accounting audit (2026-12-19)

Status: ADDITIVE/AUDIT ONLY. No canonical catalog insertion or game-media acquisition.

## Repository provenance
- Canonical branch: `community-development`; checked HEAD `911e2c4a986bf713ede6e84ac643dc1bc3c69166`.
- Catalog blob: `e246e4aea8e3b41ba9741242b45ac0f674df992e`.
- Formal definitions blob: `5d4b23d685fe36715844ef52bd4b6e12cc1768f9`.
- Pipeline charter blob: `db4c688086d2a922f9dab21986301d21eda52924`.
- Previous proposal blob: `cfba20d7008e0684aa52c7029cf7ce383ee9b7eb`.

## Four source-page identity checks

Source host: `owreplays.tv`. Canonical direct page URL is `<scrubbed-url-domain> + source host + `/` + page identity. The source host and replay code are deliberately separate fields to avoid the tool URL scrubbing in the earlier proposal. Direct page metadata verified by opening all four original page URLs; no media playback occurred.

| Reserved ID, not yet canonical | Replay page ID | Page-reported identity and metadata | Status |
|---|---|---|---|
| OWV-115 | P5082K | FelixII; Moira/Baptiste/Kiriko (comments); Platinum 2 (comments), Competitive Role Queue, Eichenwalde, Jun 9 2026, 22:31, win; previous-patch warning | SOURCE_PAGE_VERIFIED; PLAYBACK_NOT_CHECKED; RIGHTS_NOT_CHECKED |
| OWV-116 | D83RBS | KentaroLim; Juno/Kiriko (comments); Diamond 5 (comments), Competitive Role Queue, Ilios, Dec 4 2026, 14:44, win | SOURCE_PAGE_VERIFIED; PLAYBACK_NOT_CHECKED; RIGHTS_NOT_CHECKED |
| OWV-117 | 90YT6J | minglee; Kiriko (comments); Unranked 6v6 Quick Play, Numbani, Dec 2 2026, 10:45, win | SOURCE_PAGE_VERIFIED; PLAYBACK_NOT_CHECKED; RIGHTS_NOT_CHECKED |
| OWV-118 | F2V8M7 | Rellik; Moira/Kiriko (comments); Bronze 2 (comments), Competitive Role Queue, Route 66, Apr 15 2026, 12:12, win; previous-patch warning | SOURCE_PAGE_VERIFIED; PLAYBACK_NOT_CHECKED; RIGHTS_NOT_CHECKED |

## Catalog accounting reconciliation

The canonical source catalog has entries labeled OWV-001 through OWV-114, excluding the intentionally unused ID slots OWV-085 and OWV-089; hence **114 minus 2 = 112 numbered source-entry rows** (a deterministic arithmetic reconciliation of the rows, NOT yet an automated canonical URL+replay-key uniqueness test). The historical section E statement of **103 unique URLs** is stale after AQ–AT, which add OWV-106 through OWV-114 (nine entries). Do not overwrite historical section E.

The proposed page IDs P5082K, D83RBS, 90YT6J, F2V8M7 are distinct from the four existing canonical replay page IDs HP8HSR (OWV-111), J7FX5Y (OWV-112), FBD3RS (OWV-113), 4ZYRK3 (OWV-114). None of the four proposed replay codes occurs as a canonical catalog entry in the checked text. This is a four-candidate identity check, not a full content-equivalence/deduplication proof.

- Canonical numbered entry rows: **112** (row enumeration; not a verified distinct-content count).
- Known duplicate discovered in previous screening: `4ZYRK3` maps to already-cataloged `OWV-114`; do NOT add it again.
- New proposals: four distinct source *page* IDs, reserved OWV-115 to OWV-118; not inserted into canonical catalog.
- Hypothetical number of numbered records after future admission: 116, **conditional on no duplicate/cross-source alias and all four being approved**; this is NOT the current verified corpus count.
- Eight carried-forward unnumbered URLs remain outside this numbered-record count until source-identities rechecked.
- Cross-platform same-footage aliases, content hashes, full-list automated duplicate counts, verified playback and rights remain NOT_CHECKED.

## Governance and falsifiers

No changes to formal definitions, canonical schema, code, source video catalog or ownership invariants. Under `INV-RIGHTS-001`, never acquire media based solely on public page access. Under `DEF-SOURCE-002`, source page presence does not establish playback. Falsifier for provisional source novelty: a resolved identity alias to an earlier catalog row or a verified same-underlying-media match. Falsifier for reported rank/hero: actual authenticated match metadata or admissible playback evidence contradicting source page comments.

## Next bounded handoff

Run an executable full-table parser against a pinned copy of the canonical catalog: extract only pipe-table records with exactly one OWV-nnn candidate ID and a canonical source URL; normalize YouTube IDs and replay-host page IDs; report (1) unique key count, (2) duplicates with both original IDs, (3) missing and repeated candidate IDs, (4) eight carried-forward URLs kept separate. Verify original catalog blob unchanged. No video bytes or external model downloads.

```yaml
yaml_state_persistence_footer:
  project: "Lovense Multi-Game Companion — Overwatch 2 Video Research"
  run_id: "NOT_CHECKED"
  global_cycle: "NOT_CHECKED"
  module_cycle: "NOT_CHECKED"
  turn: "NOT_CHECKED"
  stage: "COMPILE_STATE"
  objective: "Verify repository state, four replay identities, and catalog count"
  worker: "ChatGPT"
  branch: "research/ow2-video-cycle-2026-12-19"
  head_commit: "NOT_CHECKED"
  governance:
    constitution_read: "NOT_CHECKED"
    formal_definitions_read: "PASS"
    catalog_read: "PASS"
    additive_only: true
    prior_artifacts_preserved: "NOT_CHECKED"
  evidence:
    video_playback: "NOT_CHECKED"
    metadata_verification: "PASS"
    acquisition_authority: "NOT_CHECKED"
    synthetic_tests: "NOT_CHECKED"
    empirical_validation: "NOT_CHECKED"
    repository_readback: "NOT_CHECKED"
  claim_ledger:
    new_claims: []
    arxiv_claims:
      target_per_execution: 2
      verified_new_claims: []
      shortfall_reason: "Focused reconciliation of existing sources; no new arXiv research"
  decision_ledger: ["Defer canonical admission of OWV-115 to OWV-118 pending playback/rights review"]
  verification_ledger: ["Four original replay pages checked", "112 numbered row reconciliation by ID arithmetic"]
  improvement_ledger:
    mathematical_transforms: []
    skills_and_methods: ["replay ID and source-host separated for reproducible identity"]
    domain_knowledge: ["source-reported 6v6 Kiriko review candidate"]
    governance_process: ["append-only isolated audit"]
  blockers: ["full automatic ID and URL normalization not run", "playback and acquisition authority unknown"]
  next_handoff:
    objective: "Automated canonical source-key deduplication and alias review"
    completion_criteria: ["reproducible distinct source-key count", "all duplicate ID pairs identified", "original catalog unchanged"]
```
