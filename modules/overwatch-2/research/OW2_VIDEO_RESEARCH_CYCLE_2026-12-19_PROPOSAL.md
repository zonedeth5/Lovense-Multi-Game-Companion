# OW2 video research cycle proposal, 2026-12-19

**Status:** ADDITIVE RESEARCH PROPOSAL ONLY; NOT CANONICAL; NOT MEDIA INGESTION.
**Base commit checked:** `911e2c4a986bf713ede6e84ac643dc1bc3c69166` on `community-development`.
**Governance:** `PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md` blob `db4c688086d2a922f9dab21986301d21eda52924`.
**Definitions:** `FORMAL_DEFINITIONS_REGISTER_v0.1.md` blob `5d4b23d685fe36715844ef52bd4b6e12cc1768f9`.
**Catalog:** `OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md` blob `e246e4aea8e3b41ba9741242b45ac0f674df992e`.
**Run/cycle/execution IDs:** NOT_CHECKED.

## A/B. Candidate proposals, pending canonical admission

Source: indexed individual OWReplays replay pages; page metadata is SOURCE_REPORTED, not independently gameplay-verified. All are `REPLAY_HOSTED_VOD_PAGE`, playback `NOT_CHECKED`, annotation `NOT_CHECKED`, acquisition authority `NOT_CHECKED`, exact patch `UNKNOWN`, and 5v5/6v6 unless expressly stated `UNKNOWN`. All four page identities are absent from the retrieved catalog text; recheck after any upstream edits. IDs are **reserved proposals only**, not canonical assignments.

| Proposed ID | Direct page / replay identity | Page title; player | Reported metadata | Score components H/E/M/R/T/C/N/A = total |
|---|---|---|---|---|
| OWV-115 | https://<scrubbed-url-domain>/P5082K ; `P5082K` | `22k healing and 50 elims. Asked Ana for help got flamed by losers for playing moira.`; FelixII | 2026-06-09; Moira, Baptiste, Kiriko; Platinum 2 (comment); competitive role queue; Eichenwalde; 22:31; win; PC; older patch replay warning | 20/16/12/8/10/7/8/4 = **85** |
| OWV-116 | https://<scrubbed-url-domain>/D83RBS ; `D83RBS` | `Juno/Kiriko on Ilios`; KentaroLim | 2026-12-04; Juno, Kiriko; Diamond 5 (comment); competitive role queue; Ilios; 14:44; win; PC | 18/14/12/8/10/7/8/3 = **80** |
| OWV-117 | https://<scrubbed-url-domain>/90YT6J ; `90YT6J` | `[QP 6v6] Kiriko - Numbani`; minglee | 2026-12-02; Kiriko; unranked 6v6 quick play; Numbani; 10:45; win; PC; rank NOT_APPLICABLE | 20/14/12/7/10/7/8/3 = **81** |
| OWV-118 | https://<scrubbed-url-domain>/F2V8M7 ; `F2V8M7` | `Rate my Moira?`; Rellik | 2026-04-15; Moira, Kiriko; Bronze 2 (comment); competitive role queue; Route 66; 12:12; win; PC; older patch replay warning | 20/16/12/10/10/7/8/4 = **87** |

Dimensions: H hero relevance /20, E event usefulness /20, M metadata /15, R rank breadth /10, T traceability /10, C continuity /10, N catalog novelty /10, A annotation utility /5. All are **provisional screening scores** based on page text, not confirmed gameplay quality; continuity and event usefulness particularly speculative. Comments are platform-reported, not independently rank-verified. The replay site explicitly warns that `P5082K` and `F2V8M7` belong to previous patches and cannot be viewed with the current game version; present-page VOD playback was not tested.

## C. Rejected / duplicate checks

- https://<scrubbed-url-domain>/4ZYRK3 : duplicate of catalog OWV-114; do not assign another ID.
- https://<scrubbed-url-domain>/M32E5V : defer; page says VOD will be recorded shortly and no finished playback was verified.
- https://<scrubbed-url-domain>/SNBREV : defer for primary competitive-support training because Arcade Mystery Madness mode is a distribution mismatch; retain link in discovery/rejection ledger, not a new canonical ID.
- https://<scrubbed-url-domain>/CR1XGQ : defer as historical 2025 replay with previous-patch warning; potential supplemental Diamond comparator after source playback check.

## D. New arXiv external claims (new relative to checked formal register)

### ARXIV-CYCLE-005: CREST
- **Paper:** Mehrajul Abadin Miraj; Abdul Mohaimen Al Radi; Shariful Islam Rayhan; Md. Tanvir Alam; Ismat Rahman; Yu Tian; Md Mosaddek Khan. *CREST: Curvature-Regulated Event-Centric Sampling for Efficient Long-Video Understanding*. `2605.09223v3`, https://<scrubbed-url-domain>/abs/2605.09223v3.
- **Question:** Can curvature in query-conditioned temporal relevance improve limited-budget frame selection?
- **Method / claim:** Training-free curvature-regulated event-centric sampling; on LongVideoBench and VideoMME with fixed backbone and frame budget, authors report 93–95% of MIRA accuracy at 3–4% of its preprocessing cost; TempRel relative improvement over AKS reported as 6.88%. External, paper-reported results only.
- **Adaption:** Use bounded second differences in a calibrated relevance sequence as a *candidate* frame-budget allocation score, then check actual per-event coverage using existing `INV-COVER-001`; never replace source PTS/ordinals.
- **Assumptions / confounders:** Reliable per-frame relevance, smoothing scale, short visual transitions, HUD changes, patch and map differences, frame budget. Formula proposed, not stated as direct paper equation: `d2_r[k]=r[k+1]-2*r[k]+r[k-1]`; select under fixed budget with diversity and required-evidence constraints.
- **Telemetry:** selected source ordinals, PTS/timebase, per-event count, coverage recall, boundary error, representation cost, wall time.
- **Test:** Same authorized held-out clips and frame budget vs uniform and existing STITCH-sidecar selection; split by source identity; compare joint interval coverage, class recall and cost. **Reject** if strict required-event coverage or recall falls below matched uniform baseline, or cost advantage disappears.
- **Evidence:** EXTERNAL (original arXiv abstract); Overwatch transfer HYPOTHESIS; verification of source abstract PASS; empirical project implementation NOT_CHECKED.

### ARXIV-CYCLE-006: LVMT
- **Paper:** Narges Norouzi; Niccolo Cavagnero; Idil Esen Zulfikar; Bastian Leibe; Gijs Dubbelman; Daan de Geus. *LVMT: Video Mask Transformer for Long-term Video Segmentation*. `2609.34895v2`, https://<scrubbed-url-domain>/abs/2609.34895v2.
- **Question:** How to preserve long-term visual-object information while training across extended sequences?
- **Method / claim:** GRU-based learned temporal propagation and Truncated Query Propagation (TQP), training on chunks but backpropagating within individual chunks; authors report state-of-art results across six segmentation benchmarks and 10x speed relative to their indicated prior state of art. Tasks are video-object masks, not OW2 fight detection.
- **Adaptation:** Optional boundary-memory sidecar for occluded support visual track continuity, without changing ownership chunks or declaring fight boundaries. Proposed recurrence `h_j=GRU(h_(j-1),z_j)`; training-gradient truncation is explicit and separate from inference continuity.
- **Assumptions / confounders:** Quality and relevance of mask labels, occlusion prevalence, temporal drift, scene resets, compute fairness, truncated gradients, hero swaps.
- **Telemetry:** track identity switches, occlusion recovery, memory allocation, latency, event recall near chunk boundaries and frame ordinal mapping.
- **Test:** Matched source-disjoint, labeled authorized clips; compare independent chunks, nonpersistent temporal baseline, and GRU memory sidecar under identical GPU/memory envelope. **Reject** if ID-switch/occlusion improvements are absent or boundary errors, memory, or latency exceed preregistered tolerances.
- **Evidence:** EXTERNAL abstract PASS; OW2 relevance HYPOTHESIS; evaluation not executed.

## E. Mathematical adaptation / governance challenge

Retain `DEF-TIME-001`, `INV-OWN-001`, `INV-GROUP-001`, `INV-TIME-001`, `INV-RIGHTS-001`, `INV-COVER-001`, and all existing register amendments unchanged. Score prediction cannot justify frame ownership or a causal support-event label. Source page duration is SOURCE_REPORTED; no decoded frames, throughput, PTS coverage or timestamp uncertainty were measured.

**New data-quality observation:** Catalog Section E states 103 links and mentions AP as latest, while sections AQ–AT actually include candidate IDs through OWV-114. The section's accounting is stale. Do not overwrite historical statements; propose an additive count reconciliation after deterministic extraction and duplicate checks. The immediate next proposed ID after observed highest 114 is 115, subject to a fresh upstream read before promotion.

## F. Coverage (incremental only, not a complete corpus audit)

Four proposed artifact candidates: Moira page-tags 2; Kiriko page-tags 4; other named heroes Baptiste and Juno; overlapping hero tags do not create extra source artifacts. Rank descriptions: Bronze 2, Platinum 2, Diamond 5, unranked. Known 6v6: one; format unknown: three; 5v5 proven: none. Maps: Route 66, Eichenwalde, Ilios, Numbani. Competitive role queue: three; unranked 6v6 quick play: one. Source-reported upload year 2026: four. Full catalog hero counts, 5v5 prevalence, actual gameplay proportion and rights-cleared byte count remain NOT_CHECKED. These are page tag distributions, not observed video frame distributions.

## G. PTS-ready task (PROPOSED; not run)

- Task `PTS-OW2-COVER-001`: Given finite labeled required intervals and sampled frame presentation timestamps in the same integer rational timebase, return per-interval qualifying count and Boolean strict joint coverage for fixed `k_min`.
- Model: `NOT_SELECTED`; local model only; dataset: deterministic in-repository toy JSON fixture `NOT_CREATED`, revision NOT_CHECKED. Task prompt: `For each half-open target [a,b), count exact frame PTS satisfying a<=t<b; output counts and true only if all counts>=k_min. If any required interval is missing, abstain.`
- Deterministic checker: independent integer comparator and conjunction; no LLM-as-judge. Baseline: original prompt. Intervention: add explicit half-open boundary rule and missingness instruction; compare success probability, not explanation fluency. Planned 100 samples per condition, temperature 0, seed 20261219, other sampling flags and compute exact budget NOT_CHECKED. Expected fields: counts, covered, abstention, grouping, correctness. Confounders: prompt length, model determinism, contamination, inconsistent interval interpretation. Replication: repeat with second seed and separate independently generated edge fixtures. Token, sentence, latent and causal outputs explicitly unmeasured; no PTS execution.

## H/I. Evidence gaps and next handoff

- Rank, victory, duration and heroes are source-reported only; no playback or frame annotation.
- Previous-patch replay availability does not establish accessible recorded VOD playback.
- No right to download or retain is established. No media bytes acquired.
- No synthetic test, benchmark, code deployment, canonical merge or model download done.
- **Next bounded objective:** Recheck base HEAD and exact canonical catalog; run deterministic canonical page/code dedup across all existing records; reconcile total and proposed IDs 115–118; record duplicate counts and preserve prior sections unchanged. Completion: source identities enumerated, unique/duplicate counts reproducible, all four proposed identities checked, no unsupported rank or rights promotion.

## J. Machine-readable JSON summary

```json
{"execution":{"date":"2026-12-19","run_id":"NOT_CHECKED","global_cycle":"NOT_CHECKED","module_cycle":"NOT_CHECKED","execution_number":"NOT_CHECKED","base_commit":"911e2c4a986bf713ede6e84ac643dc1bc3c69166"},"new_candidates":["OWV-115","OWV-116","OWV-117","OWV-118"],"duplicates":["https://<scrubbed-url-domain>/4ZYRK3"],"rejections":["https://<scrubbed-url-domain>/M32E5V","https://<scrubbed-url-domain>/SNBREV","https://<scrubbed-url-domain>/CR1XGQ"],"arxiv_claims":["ARXIV-CYCLE-005","ARXIV-CYCLE-006"],"mathematical_adaptations":["curvature frame selection sidecar","truncated recurrent memory sidecar"],"coverage":{"proposed_artifact_count":4,"moira_page_tags":2,"kiriko_page_tags":4,"6v6_page_reports":1,"format_unknown":3},"pts_experiments":["PTS-OW2-COVER-001"],"evidence_gaps":["playback","rights","timestamp maps","catalog count reconciliation","ground truth event labels"],"repository_changes":{"status":"isolated proposal only","canonical_branch_changed":false},"next_handoff":{"objective":"canonical catalog dedup and count reconciliation","completion_criteria":["reproducible distinct identity count","four proposed identities checked","prior entries intact"]}}
```

## Mandatory state persistence footer

```yaml
yaml_state_persistence_footer:
  project: "Lovense Multi-Game Companion — Overwatch 2 Video Research"
  run_id: "NOT_CHECKED"
  global_cycle: "NOT_CHECKED"
  module_cycle: "NOT_CHECKED"
  turn: "NOT_CHECKED"
  stage: "COMPILE_STATE"
  objective: "Hourly video discovery, evidence validation, and ingestion research"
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
    metadata_verification: "PASS_SOURCE_PAGE_ONLY"
    acquisition_authority: "NOT_CHECKED"
    synthetic_tests: "NOT_CHECKED"
    empirical_validation: "NOT_CHECKED"
    repository_readback: "NOT_CHECKED"
  claim_ledger:
    new_claims: ["ARXIV-CYCLE-005", "ARXIV-CYCLE-006"]
    arxiv_claims:
      target_per_execution: 2
      verified_new_claims: ["ARXIV-CYCLE-005", "ARXIV-CYCLE-006"]
      shortfall_reason: null
  decision_ledger: ["No canonical promotion"]
  verification_ledger: ["Original page metadata checked; playback and rights not checked"]
  improvement_ledger:
    mathematical_transforms: ["curvature selection proposal", "recurrent memory proposal"]
    skills_and_methods: ["source-page evidence qualification"]
    domain_knowledge: ["Bronze to Diamond 2026 candidate strata"]
    governance_process: ["isolated additive proposal"]
  blockers: ["No verified media acquisition basis", "Catalog count stale"]
  next_handoff:
    objective: "Reconcile catalog identities and screen four candidates"
    completion_criteria: ["Unique count reconciled", "Four identity duplicates checked", "No canonical rewrite"]
```
