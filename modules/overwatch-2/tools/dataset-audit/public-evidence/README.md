# Public Overwatch 2 event-identity evidence

**Purpose:** establish auditable source candidates for event identity, event continuity, and event-level temporal evaluation. This folder stores source metadata and annotation contracts, not third-party footage or copyrighted game imagery.

## Collection state

- Source discovery: complete for this bounded pass.
- Source documentation inspected: Parsertime anonymized event database, Overwatch 2 killfeed-row image dataset, ORA replay analyzer, legacy killfeed detector, official Overwatch Esports channel, and public OWCS VOD index.
- Raw videos, screenshots, database rows, and model weights: **NOT_DOWNLOADED / NOT_INGESTED**.
- Human-adjudicated event labels: **NONE_CREATED**.
- Event-level ground truth: **NOT_ESTABLISHED**.

## Priority sources

| ID | Source | Useful evidence | Important limitation | Current disposition |
|---|---|---|---|---|
| SRC-OW2-PUB-001 | [Parsertime anonymized match dataset](https://github.com/luxdotdev/dataset) | Structured Kill, DefensiveAssist, OffensiveAssist, HeroSwap, UltimateStart/End, MercyRez, and other event types; anonymized identifiers; match metadata. | README has an unresolved temporal ambiguity: examples order by `match_time`, while privacy notes say original timestamps were removed. No VOD synchronization established. | HIGH priority for schema/sample inspection; no rows imported. |
| SRC-OW2-PUB-002 | [Overwatch 2 Killfeed Rows](https://huggingface.co/datasets/tnguyen2002/overwatch2-killfeed-rows) | 453 VOD-sampled images; 626 hand-marked killfeed-row boxes; 103 deliberate empty negatives; CC BY 4.0 annotations. | One class only; no attacker/victim/event ID/boundaries; 0.5 fps sampling; images contain Blizzard game UI/art not covered by the annotation license; visible gamertags. | HIGH priority for detector/observation design; media not copied. |
| SRC-OW2-PUB-003 | [Overwatch Replay Analyzer (ORA)](https://github.com/appcell/OverwatchDataAnalysis) | GPL-3.0 source; extracts eliminations with killer/victim/ability/assists/critical status, resurrection, ultimate, hero-switch timeline from spectator/replay footage. | Legacy OW/OWL support; documented limitations include non-Asian UI and specific broadcast/replay conditions; not verified against current OW2 patches. | MEDIUM priority as prior-art baseline; no code copied. |
| SRC-OW2-PUB-004 | [killfeedOW](https://github.com/AntonioCheca/killfeedOW) | Emits killer/victim-side hero classes and frame index for killfeed detections; illustrates frame-index event anchors and resurrection as a separate event. | Python 2.7-era prototype; very small self-reported test set; no modern OW2 validation or robust provenance. | LOW priority; historical design reference only. |
| SRC-OW2-PUB-005 | [Official Overwatch Esports YouTube channel](https://www.youtube.com/@ow_esports) | Public OWCS broadcast VODs; official channel provenance; spectator footage for multi-event context. | Broadcast footage may contain overlays, cuts, observer camera transitions, and compressed timing. Public viewing does not imply permission to redistribute footage or screenshots. | Preferred footage locator; each video needs exact ID, map/timebase, and terms record. |
| SRC-OW2-PUB-006 | [OW2 public VOD index](https://dontspoil.tv/esports/ow2) | Indexes OWCS and other tournament match VODs, with match pages and YouTube/Twitch/Kick platform links. | Third-party index; links and availability may change; one series VOD can contain several maps; no event labels. | Discovery index only, not a primary evidence authority. |
| SRC-OW2-PUB-007 | [Weibo Gaming vs Team Falcons — OWCS 2026 Midseason Championship VOD page](https://dontspoil.tv/esports/ow2/watch/1404451817) | Match-level public VOD locator; Group A, best-of-three, map metadata and YouTube chat replay are described. | The page does not expose a stable YouTube video ID in inspected page text; no synchronized event data collected. | Candidate locator only. |
| SRC-OW2-PUB-008 | [Leave POV / Weibo Gaming vs Team Falcons — OWCS Midseason Championship](https://www.youtube.com/watch?v=xN0W05hOtao) | Public video with map chapter timestamps (Nepal 0:00, Neon Junction 9:30, Colosseo 25:30); match date stated as 2026-07-30. Potential single-player POV useful for continuity observations. | Creator-uploaded POV/spotlight content; description lists selected heroes and source acknowledgments. Not a complete independently adjudicated event reference. Terms and reuse permissions must be checked before copying frames. | Candidate footage pointer; inspect only through permitted viewing. |

## Evidence model

Do not collapse these into one source of truth:

1. **Structured event record:** a source system says an event of a particular type occurred, possibly with participants and a relative time.
2. **Visual observation:** a visible cue exists at a particular frame/time (killfeed row, hero animation, HUD state, camera cut).
3. **Event identity:** whether two observations refer to the same underlying event.
4. **Event boundary:** estimated onset/offset, with a stated annotation convention and uncertainty.
5. **Synchronization:** evidence that a structured event and a visual observation share the same match and timebase.

Parsertime may supply structured event identity; VODs may supply visual continuity; the killfeed dataset may supply row-localization examples. None can be treated as synchronized ground truth until match linkage and timebase are verified.

## Privacy and reuse

- Do not persist player display names or attempt to resolve anonymized identifiers to real people.
- Store source URLs, source commit hashes, source file hashes, timestamps and annotation evidence only as needed.
- Do not mirror, commit, or redistribute third-party video, screenshots, game assets, or dataset imagery unless the specific asset's license/permission covers that action.
- The CC BY 4.0 label applies to the killfeed-row annotations according to the dataset card, not to Blizzard game imagery.
- ORA source is GPL-3.0; it is prior art, not copied implementation.
- Parsertime repository states MIT for its distributed files; verify that license and data rights apply to the exact SQL/CSV asset before reuse.
- Publicly viewable does not mean public-domain or freely redistributable.

## Next collection gate

Before producing a labeled event sample:
1. Inspect Parsertime schema and a small authorized sample; resolve whether `match_time` is relative match time, stripped, or otherwise transformed.
2. Select one public VOD with exact stable video ID, full map boundaries, and source/retention terms recorded.
3. Establish an independent crosswalk between match identity and Parsertime match identifier, without player re-identification.
4. Have two annotators independently mark a small set of event anchors and identity links; retain disagreements and adjudication.
5. Keep visual-only labels separate from structured-event references; report time synchronization uncertainty.
6. Only then derive event-level precision/recall, tIoU, onset/offset error, false events/minute, and abstention metrics.

See `event_annotation_schema.json` and `footage_candidates.json`.


## Repository provenance snapshot

The exact public revisions and inspected README/license blob identifiers are recorded in `repository_evidence.json`:

- Parsertime `luxdotdev/dataset`: commit `dfe674df2f1f3a6a5ae993ce6c66452b78c094bb`; README blob `5de64fcdd27b1fb1bd0542e8aafa2f3e26ff65bb`; MIT license blob `d9d0fc961ae0ebd0f3ed0625e7e46a12d906f0cd`.
- ORA `appcell/OverwatchDataAnalysis`: commit `abb68c75daa9933974a045848c8c161845dc79b8`; README blob `e510c2d3ce2878d74f1db7dde817850ba2f08269`; LICENSE blob `94a9ed024d3859793618152ea559a168bbcbb5e2` confirms GNU GPL version 3.
- `AntonioCheca/killfeedOW`: commit `3bdba694c5c1331246a5b7d5ac3f02e2821b3446`; README blob `fe2da2d8cd46eb6364ef0170e7f329f8cf02cc4c`; license not verified in this pass.
- Hugging Face killfeed-row dataset: revision `79efedb`; dataset card declares CC BY 4.0 for annotations only.

These are source-state identifiers, not evidence that the underlying SQL, CSV, image, or video payloads were downloaded.
