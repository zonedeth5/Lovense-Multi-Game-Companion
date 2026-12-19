# TASK-OW2-SRC-005 — Stage 2 rights, provenance, privacy, and retention research

**Run:** 2  
**Global cycle:** 109  
**Overwatch module cycle:** 108  
**Turn:** 2  
**Stage:** 2 of 9 — Orthogonal concept/source research  
**Date:** 2026-12-16  
**Task:** TASK-OW2-SRC-005 / checklist OW2-SRC-005  
**Scope:** Public source pages and repository metadata for the already-inventoried OW2 POC assets only. No binaries, media, model weights, private data, annotations, or datasets were downloaded or inspected.

## 1. Turn-open compliance receipt

- Foundation: STATE_CONSTITUTION.md v1.3; branch community-development; unchanged.
- Module governance: MOD-OW2 primary governance template v1.0; unchanged. Only its execution checklist mutable region is editable.
- Task and acceptance: TASK-OW2-SRC-005; source-by-source terms/version/owner/attribution/use restrictions/privacy/retention matrix; resolved.
- Claim/dependency: existing Checklist Worker 03 claim from Global Cycle 109 / Turn 1; OW2-SRC-004 and OW2-EXP-001.f1 dependencies recorded; no duplicate claim created.
- Safety/policy: pointer OW2-PTR-TASK-OW2-SRC-005; BLK-001/002/003/004/005 not relevant to this public-terms research; BLK-006 continues to block real-data use, annotation-truth, training, empirical transfer, redistribution, production, and permission claims. Decision PROCEED_WITH_LIMITS.
- Applicable skill: NOT_APPLICABLE; this stage is primary-source research and evidence classification, not code or design implementation.
- One bounded action: research terms and rights layers for the exact assets in the existing inventory; complete this stage without acquisition.

## 2. Orthogonal concept: conjunctive authorization / zero-trust policy evaluation

A useful analogy comes from zero-trust access control and capability-based security: access to a resource is not authorized merely because one identity or one credential is present. A policy decision evaluates the requested action, resource identity, purpose, applicable constraints, and evidence independently.

**Structural mapping**

| Rights-inventory element | Authorization-system analogue | Required evidence |
|---|---|---|
| Exact asset and revision | Resource identity | Owner, immutable revision/version, source URL, retrieval date |
| Annotation/model/code license | Action capability | Exact license and scope for the specific component |
| Underlying game art, VOD, or third-party content | Delegated authority boundary | Evidence that the uploader/licensor controls the rights being granted |
| Platform terms and access rules | Policy enforcement point | Current platform terms, authorized access method, rate/access restrictions |
| Player handles or other personal data | Subject/privacy policy | Exposure, minimization, consent/legal basis where applicable, publicity/personality constraints |
| Retention/deletion | Lifecycle policy | Source-owner retention statement, platform policy, backup/copy behavior |
| Intended research or deployment purpose | Requested action | Research-only, internal processing, training, redistribution, commercial use, production/live use |

A conservative eligibility predicate is:

`Eligible(asset, purpose) = IdentityKnown AND LicenseCoversComponentsAndPurpose AND SourceRightsEstablished AND PlatformAccessAllowed AND PrivacyConstraintsAddressed AND RetentionDispositionAcceptable`

Each term is evaluated independently. `UNKNOWN` is not `TRUE`; it remains an explicit hold or limits the activity to metadata-only review. A platform license does not establish ownership of third-party game imagery, and a copyright license does not itself resolve privacy, publicity, personality, or platform-access restrictions.

**Limits of the analogy**

- Rights are not cryptographic tokens; legal scope may depend on facts, jurisdiction, exceptions, and overlapping rights holders.
- A single comprehensive authorization may cover multiple dimensions, so separate rows are an audit method, not a claim that every dimension always requires a separate document.
- A public listing or uploader assertion is evidence of what is displayed, not independent proof that the uploader owns or controls all included material.
- This is a research-control model, not legal advice or a legal determination.

**Falsifiers / boundary cases**

- The model is over-fragmented if one verified instrument demonstrably covers the complete asset bundle, intended purpose, platform access, and relevant personal-data rights without separate restrictions.
- The model is incomplete if an additional right or policy layer (for example, trademark, publicity, contractual access, or database rights) materially constrains use but is absent from the matrix.
- Any workflow that marks an asset eligible while a critical component, rights holder, access method, or personal-data constraint remains UNKNOWN falsifies the fail-closed rule.

## 3. Cross-platform terms findings

### Roboflow Universe

Primary terms reviewed: https://roboflow.com/terms (current version dated 2026-12-11); privacy policy https://roboflow.com/privacy (last updated 2025-06-01); Platform Dataset License v1.0 https://roboflow.com/platform-dataset-license-1-0 (last updated 2026-12-11); Acceptable Use Policy https://roboflow.com/acceptable-use-policy (last updated 2026-12-11).

- Terms §5.3 say users of Public Content receive rights under the license displayed on that project; the Platform Dataset License is the fallback only where no project license is shown.
- Terms §5.2/§6 state that public content is always within the platform's data-use setting for operating, developing, and improving services, including AI model training/evaluation. This is a platform-to-uploader grant; it does not establish that the uploader had every third-party right.
- Terms §7 place responsibility on uploaders to possess rights and consents, including notices/consents for people identifiable in content.
- Terms §8 require bulk access to Public Content through authorized means such as documented APIs, and prohibit scraping/crawling/automated collection except as expressly permitted. This review used public page metadata and did not bulk-fetch content. Do not use a crawler or scripted bulk download for any Roboflow asset.
- Terms §8 also prohibit use, republication, or redistribution outside the applicable content license. The platform's access rules remain distinct from the project's displayed CC license.
- The Platform Dataset License is a fallback, not a replacement for the CC licenses displayed on OW2-SRC-050..053. Its scope is limited to rights the licensor has authority to license; it expressly does not license privacy, publicity, or similar personality rights. Where it applies, it requires attribution and restricts sharing adapted material to the designated platform, subject to stated exceptions.
- Roboflow's privacy policy describes account/usage information, retention for legitimate business or legal purposes and at least during defined active use; some deletion may be delayed while active/backup copies are cleared. This is platform personal-information policy, not a source-owner retention schedule for the listed datasets.
- No dataset-owner-specific retention/deletion schedule was found for OW2-SRC-050..053. Treat source retention as UNKNOWN.

### Hugging Face Hub

Primary terms: https://huggingface.co/terms-of-service (effective 2022-09-15); privacy policy: https://huggingface.co/privacy (effective 2023-03-28).

- The Hub terms make the repository owner responsible for rights in posted content. Public repositories are visible to others and the terms describe a broad user license through Hub services; the accompanying asset license remains material and must not be discarded.
- On account cancellation, Hugging Face says it will use commercially reasonable efforts to delete the user's own repository content within 90 days, but not content contributed to other users' repositories or copies made by Hugging Face or other users; legal, archive, recovery, and backup retention may remain.
- The privacy policy states retention for as long as necessary to provide services, meet legal requirements, maintain security, and pursue legitimate interests; profile/content controls and privacy requests are available. No asset-specific retention or source-author deletion schedule was found for OW2-SRC-048/049.
- These platform terms do not expand the CC BY 4.0 annotation license or the AGPL-3.0 model-card declaration, and they do not grant rights in Blizzard imagery.

### GitHub

Official licensing guidance: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository.

- GitHub states that without a license, default copyright applies: the author retains rights and others may not reproduce, distribute, or create derivative works. Public visibility permits viewing and forking through GitHub functionality; that is not a general-purpose license to reuse code or data outside those permissions.
- A repository's code license must not be assumed to cover a separately hosted dataset, SQL dump, video, annotation file, or other linked material unless the license expressly covers it.
- No asset-owner-specific retention/deletion terms were found for the externally linked Parsertime data or the generic gameplay prototype's annotations.

## 4. Source-by-source inventory

| ID | Exact source/revision observed | Displayed license / scope | Attribution and restrictions | Privacy exposure | Retention/deletion | Disposition |
|---|---|---|---|---|---|---|
| OW2-SRC-048 | Tom Nguyen, Hugging Face dataset `tnguyen2002/overwatch2-killfeed-rows`; README revision `79efedb`; test folder revision `c00fbe7`; 453 images / 626 boxes / 103 negatives | CC BY 4.0 applies to annotations only. Dataset card explicitly says the underlying Overwatch 2 UI and hero art are © Blizzard Entertainment and are not covered by CC BY. | Attribute Tom Nguyen and retain CC BY 4.0 notice for annotations if shared. No right to republish Blizzard imagery is established by the annotation license. | Dataset card states killfeed gamertags are visible and unredacted; they are pseudonymous handles but remain personal/player-identifying data. Names are not required for the `kill_row` label. Do not OCR, extract, index, or republish them. | HF platform policy only; no source-owner asset-retention schedule found. Copies by others may persist after repository deletion. | Annotation license recorded; underlying imagery rights UNKNOWN/DEFERRED; privacy-sensitive; NO_DOWNLOAD. |
| OW2-SRC-049 | Tom Nguyen, Hugging Face model `tnguyen2002/overwatch2-killfeed-detector`; model revision `192d5a7` | Model card declares AGPL-3.0 and says it is inherited from Ultralytics YOLOv8; model card calls out the network-source obligation. Treat the declaration as the published license pending specialist review; do not infer that it licenses training images. | Attribute model author and comply with the published AGPL-3.0 terms if using the model; any distribution/service use needs a separate license review. | Trained on OW2-SRC-048, so underlying Blizzard imagery and incidental visible gamertags remain relevant. No model memorization/privacy audit performed. | HF platform policy only; no model-author retention schedule found. | Model license declared; training-image rights and privacy remain unresolved; NO_DOWNLOAD/NO_INFERENCE. |
| OW2-SRC-050 | Roboflow Universe `overwatch2duplicate-merged`; current page shows 14,376 images, 47 classes, four versions; inventory records v4 `NO AUG_640` (2026-03-31) | Project page displays CC BY 4.0. Project has no published description. | Attribute displayed project creator alias `Overwatch2` and project URI if permitted use is later established. Creator identity/authority and rights in embedded third-party content are UNKNOWN. Roboflow current terms/API access restrictions also apply. | Images not inspected. Player handles, UI, or other personal data exposure UNKNOWN. | Roboflow privacy/terms govern platform-held content/account data; source-owner deletion/retention UNKNOWN. Prior licenses may survive deletion/private changes. | Displayed license recorded only; no rights/annotation/provenance certification; NO_DOWNLOAD. |
| OW2-SRC-051 | Roboflow Universe `overwatch2duplicate-2euec`; current page shows 14,479 images, 48 classes, four versions; inventory records v4 `Abilities_UPDATED` (2025-11-18) | Project page displays CC BY 4.0. No published description. Related to OW2-SRC-050 by creator/name/class inventory; not independent until provenance/duplicates are resolved. | Same attribution/authority caveat as OW2-SRC-050. Do not assume the page license clears game assets or third-party rights. | Images not inspected; personal-data exposure UNKNOWN. | Roboflow platform policy only; source-owner schedule UNKNOWN. | Displayed license recorded only; related-version status retained; NO_DOWNLOAD. |
| OW2-SRC-052 | Roboflow dataset `diyworld/overwatch-2-ec4af`, 31,351 images, classes Hero/Mega/Pack; separate model listing by `euthanasia` | Dataset/model pages display CC BY-NC-SA 4.0. Model page identifies YOLOv11n and reports author/platform metrics; these metrics are not reproduced. | NonCommercial and ShareAlike conditions apply to the displayed CC BY-NC-SA 4.0 material. Preserve attribution and license notice for any permitted sharing. The uploader's authority over Blizzard/game imagery is not established. | Project has no published description; images not inspected; handles/UI/personal data UNKNOWN. | Roboflow platform policy only; owner-specific retention/deletion UNKNOWN. | Noncommercial/share-alike restriction recorded; no assumption of rights in underlying game imagery; NO_DOWNLOAD. |
| OW2-SRC-053 | Roboflow Universe `ninjatall12/overwatch-2-gm0nb`; 1,454 images, one `enemy` class, one version | Project page displays CC BY 4.0; no description. | Attribute uploader `ninjatall12` and source URI if permitted use is later established; authority over source media UNKNOWN. | Images not inspected; possible player/UI content UNKNOWN. | Roboflow platform policy only; owner-specific retention/deletion UNKNOWN. | Displayed license recorded only; provenance/privacy UNKNOWN; NO_DOWNLOAD. |
| OW2-SRC-054 | appcell/OverwatchDataAnalysis; README blob `e510c2d3ce2878d74f1db7dde817850ba2f08269`; LICENSE blob `94a9ed024d3859793618152ea559a168bbcbb5e2`; ORA v0.1.1 | GPL-3.0 applies to released source/binaries as declared by README and root LICENSE. This is code, not a license for user-supplied replay videos or game footage. | Preserve GPL-3.0 notice and source obligations for any permitted code reuse/distribution. | README says input video/timeline may include player names, team names, hero/health/ultimate, eliminations, and assists. These are user-supplied media/output data; no anonymization guarantee. | No project-specific retention/deletion rule for user video/output found; treat as user-controlled local data and define retention before any ingestion. | Code license clear at repository level; media rights and retention remain source/user-specific; reference-only. |
| OW2-SRC-055 | luxdotdev/dataset; README blob `5de64fcdd27b1fb1bd0542e8aafa2f3e26ff65bb`; LICENSE blob `d9d0fc961ae0ebd0f3ed0625e7e46a12d906f0cd`; linked Google Drive dataset dated 2025-12-01 | MIT text explicitly licenses the “Software” and associated documentation. It does not expressly identify or license the separately linked SQL/CSV dataset. Dataset license/rights UNKNOWN. | MIT notice applies to software/docs in repository. Do not apply it to the Google Drive SQL/CSV dump without a separate data license or rights statement. | README claims player/team names are replaced with hashed IDs and original timestamps/sensitive metadata removed. Treat as pseudonymous, not verified anonymous: no key/salt, re-identification analysis, or schema inspection. `match_time` appears in example queries; its semantics remain UNKNOWN. | Google Drive data-owner retention/deletion and copy policy UNKNOWN; no dataset terms located. No dump/CSV downloaded. | Code/docs MIT; dataset rights and retention UNKNOWN; privacy claim owner-reported only; NO_DOWNLOAD. |
| OW2-SRC-056 | Yufy1114/Gameplay_Event_Detection; README blob `ee15e517f39a6c6ba7ae6a0779e299608060ddec`; root LICENSE fetch returned 404; README contains no license statement | No root LICENSE file or README license grant was found in the inspected repository. Under GitHub's published guidance, absent a license, default copyright applies. Public visibility permits viewing/forking on GitHub only. | Do not copy, modify, redistribute, or incorporate code/annotations absent a license or explicit permission. README references a separate PUBG Mobile video on Wikimedia Commons under CC BY 3.0; that license is for that video, not this repository's code and not Overwatch media. | Repository annotations and event ground truth were not inspected for personal data; video/player exposure UNKNOWN. | No author-specific retention/deletion terms found. | Architecture reference only; no code or annotation reuse; referenced PUBG video is not an OW2 asset. |

**Out-of-scope source IDs:** OW2-SRC-057..060 are evaluation/data-leakage research papers, not datasets, model weights, or source gameplay media in this asset inventory. Retain them as cited literature only; no full-text redistribution or media ingestion is authorized by this review.

## 5. Cross-cutting controls and open questions

1. A displayed dataset license covers only rights its licensor can grant. Separate the annotation, model/code, underlying game imagery/video, database contents, trademarks, and personal-data layers.
2. Do not treat pseudonymous player handles or hashed IDs as automatically anonymous. The OW2-SRC-048 card expressly identifies unredacted handles; OW2-SRC-055's anonymization statement is an owner assertion without an inspected re-identification analysis.
3. No source-specific retention/deletion policy was found for OW2-SRC-048..056. Platform privacy policies are not substitutes for asset-owner retention schedules.
4. Roboflow automated/bulk access is blocked unless it uses an authorized documented method and complies with current terms/rate limits. No crawler, scraping, automated bulk export, or workaround is authorized.
5. Hugging Face public visibility and platform terms do not expand the underlying dataset/model license. Deletion of an uploader's repository does not remove copies already made by other users.
6. GitHub public visibility without a license is not permission to reuse code/data outside GitHub's viewing/forking functionality.
7. Dataset owner, source VOD origin, uploader's rights, consent basis, personal-data removal process, and retention period remain UNKNOWN for OW2-SRC-050..053.
8. Blizzard's publisher authorization and any live/product use are separate from third-party dataset uploader licenses. This task grants no publisher approval, ToS clearance, fair-use conclusion, or production permission.

## 6. Evidence classification and limits

- Evidence class: EXTERNAL (primary platform terms, dataset/model cards, repository README/LICENSE files) plus DERIVATION (conjunctive rights-gate analogy).
- Repository observations: exact GitHub blob identities recorded above for OW2-SRC-054..056.
- Web research date: 2026-12-16. Platform policy versions and effective/last-updated dates are recorded where displayed.
- Not done: no binary downloads, sample-image inspection, private data access, dataset/model inference, training, annotation review, redistribution, CI, tests, or live operations.
- Rights disposition: UNKNOWN / UNREVIEWED_RESEARCH_ONLY except where a specific component license is expressly displayed; no legal conclusion or permission inferred.
- Stage 2 result: COMPLETE for source/terms research within this bounded scope. Full task acceptance remains OPEN pending any further owner/source-specific clarification and later authorized asset-use decision.

## 7. Next stage

Stage 3 of 9 — Mathematical decomposition. Formalize the rights/eligibility gate as a multi-valued predicate over asset identity, component-level license scope, source-rights authority, platform access, privacy/publicity, retention, and intended purpose. Keep UNKNOWN distinct from FALSE and TRUE; no asset-use decision or implementation in that stage.
