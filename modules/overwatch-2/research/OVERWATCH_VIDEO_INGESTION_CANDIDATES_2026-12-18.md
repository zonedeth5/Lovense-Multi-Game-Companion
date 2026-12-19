# Overwatch 2 High-Signal Video Ingestion Candidates
Date: 2026-12-18
Status: WORKING SEED — NOT YET 100 VERIFIED VIDEOS
Branch: community-development
Purpose: Curate high-signal Overwatch instructional and competitive videos for metadata-first ingestion.

## Curation policy
Prioritize long-form coaching, role/hero guides, positioning, timing, cooldown/ultimate tracking, map control, VOD review, and professional match VODs. Prefer original creator uploads and official esports sources. Avoid duplicate compilations, Shorts, generic highlights, and low-context clips.
A link is marked VERIFIED when an individual video URL/title/creator was returned by the current research pass or was independently enumerated in a cited source. Older carried-forward candidates are marked NEEDS_RECHECK. Metadata discovery does not grant download rights; acquire only content the user owns or is otherwise authorized to archive. Store metadata and source URLs otherwise.

## A. Verified individual video candidates

| ID | Video | Creator/source | Signal | URL | Verification |
|---|---|---|---|---|---|
| OWV-001 | Overwatch 2 Beginner Guide | mL7 Two | Broad fundamentals; maps, regrouping, roles, hero introductions | https://www.youtube.com/watch?v=hiGCWJX89uY | VERIFIED |
| OWV-002 | I Coached the BEST Educator in OW2 (Pro Support Coaching!) | Spilo feat. KarQ | Pro-level support macro/micro, positioning, timing | https://www.youtube.com/watch?v=PWdACSRG9GQ | VERIFIED |
| OWV-003 | Educational Unranked To GM — Tracer | A10 | High-level mechanics, decision-making, rank progression | https://www.youtube.com/watch?v=mXi6fbNbHmA | VERIFIED |
| OWV-004 | Educational Unranked To GM — Zarya | A10 | Tank fundamentals and applied gameplay | https://www.youtube.com/watch?v=sEdQXCgs1JM | VERIFIED |
| OWV-005 | Overwatch 2 Best Settings — Complete Guide | KarQ | Settings, controls, hero-specific settings, audio/HUD | https://www.youtube.com/watch?v=0gBculFJSJQ | VERIFIED |
| OWV-006 | The COMPLETE OW2 TANK GUIDE (2024) | Spilo | Tank fundamentals, matchups, cooldowns, ultimates, space | https://www.youtube.com/watch?v=1CrDa2pkKjA | VERIFIED |
| OWV-007 | Falcons vs New Era — OWCS Korea | CommanderX VOD collection | Full competitive match; teamfight and coordination examples | https://youtu.be/3q8TRmC7HpA | VERIFIED |
| OWV-008 | Crazy Raccoon vs ZETA Division — OWCS Korea | CommanderX VOD collection | Full competitive match | https://youtu.be/W0H-E_Dgw3Y | VERIFIED |
| OWV-009 | Poker Face vs Way — OWCS Korea | CommanderX VOD collection | Full competitive match | https://youtu.be/janYO4VGXoM | VERIFIED |
| OWV-010 | T1 vs Vesta Crew — OWCS Korea | CommanderX VOD collection | Full competitive match | https://youtu.be/-44flwmzUNI | VERIFIED |
| OWV-011 | Poker Face vs Falcons — OWCS Korea | CommanderX VOD collection | Full competitive match | https://youtu.be/M6OMo5hyv0w | VERIFIED |
| OWV-012 | Crazy Raccoon vs From The Gamer — OWCS Korea | CommanderX VOD collection | Full competitive match | https://youtu.be/zeVj-5r57Gk | VERIFIED |
| OWV-013 | The COMPLETE Guide to OW2 (Strategy/Macro for Beginners, Pros, and Coaches) | Spilo | Space, map control, fight plans, timing, positioning, mechanics, ult tracking, team composition, communication | https://www.youtube.com/watch?v=_xGt0YF1pZ8 | VERIFIED |
| OWV-014 | THE COMPLETE OVERWATCH 2 HERO GUIDE | Kajor | Long-form hero-by-hero guide spanning tank, damage, and support roles; older game-era material, patch context required | https://www.youtube.com/watch?v=DH8VOYAUjEQ | VERIFIED |
| OWV-015 | The ULTIMATE Dva Guide for Tank Matchups in Overwatch 2 | Emongg | Tank matchup analysis and D.Va-specific decision-making | https://www.youtube.com/watch?v=Y14TrcdEsZU | VERIFIED |
| OWV-016 | DPS Positioning: The Fundamentals of OW2 (Guide for Beginners AND Pros) | Spilo | Angles, effective range, high ground, role-specific positioning fundamentals | https://www.youtube.com/watch?v=jdGKdgPQZmw | VERIFIED |
| OWV-017 | The KEY to OW2 Positioning (Bronze to Grandmaster) | Spilo | Off-angle definition, hero suitability, cover, and tank/DPS/support examples | https://www.youtube.com/watch?v=E3qWnzSGecQ | VERIFIED |

## B. High-value source collections for expansion
These are discovery sources, not counted as individual videos:
- Spilo coaching library: https://coachspilo.com/
- Spilo/Upwatch strategy guide: https://upwatch.gg/guides/macro-fundamentals
- KarQ gameplay tips guide: https://upwatch.gg/guides/practical-overwatch-tips
- Upwatch guide index: https://upwatch.gg/
- Official Overwatch Esports channel: https://www.youtube.com/@ow_esports
- GameLeap Overwatch channel catalog: https://www.youtube.com/@GameLeapOverwatch

## C. Additional carried-forward candidates — recheck before ingestion
These were mentioned in the prior working conversation but their individual video metadata has not been revalidated in this pass. Do not count them toward the verified total until checked:
- https://www.youtube.com/watch?v=p1OocKT2d60
- https://youtu.be/HdfkA-4fJ78
- https://www.youtube.com/watch?v=kftgChgubtc
- https://www.youtube.com/watch?v=v_QVBHABA4A
- https://youtu.be/yvuTgVhLx-Q
- https://youtu.be/MhxKfCtn8k8
- https://youtu.be/GhecOC7GkAM
- https://www.youtube.com/watch?v=1ktIX9h3Ezs

## D. Ingestion record schema
Each accepted record should capture: stable video ID; canonical URL; title; channel/creator; publication date; duration; view/like counts when available; description; language; game/version/patch; role; hero; map; mode; category; timestamp chapters; source discovery query; observed-vs-inferred labels; rights/acquisition status; duplicate key; last checked timestamp; ingestion state; and error/retry history.

## E. Current completion accounting
- Existing catalog at checkpoint: 100 unique individual video URLs, represented by OWV-001 through OWV-102 with numbering gaps at OWV-085 and OWV-089.
- Additional carried-forward URLs awaiting recheck: 8; these are excluded from the verified count until revalidated.
- New candidates appended in section AP: 3 individual video URLs (OWV-103 through OWV-105).
- Current unique individual video URL count: 103.
- Target: at least 100 verified individual videos.
- Target status: MET (103 unique individual video URLs recorded; metadata/playback review remains partial).
- Metadata completeness: PARTIAL.
- Rights clearance: NOT ESTABLISHED.
- Media downloads: NOT STARTED.

## F. Next curation batch
Expand by role and skill domain (41 verified; 59 remaining to reach target):
1. Tank: space creation, engage/disengage, matchup and cooldown guides.
2. Damage: off-angles, timing, target priority, tracking/flick mechanics.
3. Support: positioning, sightlines, cooldown trading, ult economy.
4. Game sense: fight planning, regrouping, tempo, map control, ult tracking.
5. Competitive: official OWCS match VODs and high-level team analysis.
6. VOD reviews: annotated decision-making across ranks.

Deduplicate by YouTube video ID. Do not substitute search-result pages for individual video URLs. Do not fabricate IDs. Do not bulk-download third-party media absent authorization.

## G. Newly verified candidate — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-018 | 5 Things Every DPS Does WRONG in Overwatch 2 | Cooruja | 2026-01-20 | https://www.youtube.com/watch?v=iC2J29SZt4A | DPS; positioning; engage timing; teamfight decisions; ultimate usage; Season 20 context | Search metadata and description observed; full video review NOT_CHECKED |

Source metadata: YouTube search result returned title, creator, publication date, views, likes, and a description explicitly discussing positioning and engage timing. URL is an individual video URL. Patch/season relevance must be retained as historical context rather than assumed current.

## H. Newly verified tank/support candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-019 | The COMPLETE OW2 Sigma Guide: Tips and Tricks for Bronze to T500 | Spilo | 2023-05-07 | https://www.youtube.com/watch?v=r05i7EEfFqc | Tank; Sigma; cooldowns; positioning; target priority; pressure; peeling | Search metadata, creator, publication date, and chapter description observed; full video review NOT_CHECKED |
| OWV-020 | How to play support like a pro in Overwatch 2 | Spilo | 2025-03-20 | https://www.youtube.com/watch?v=MnbbDEQ7dK8 | Support; safe angles; pressure; utility timing; tank-engagement synchronization | Glasp video page and transcript summary observed; canonical YouTube video ID resolved; full video review NOT_CHECKED |

Note: OWV-006 (the full Spilo tank seminar) was checked as a duplicate and not recounted. The Sigma guide is older patch-era material; retain its publication date and validate ability details before using it as current instruction. The support guide metadata is supported by a Glasp page that resolves to the YouTube video ID; direct full-video review remains outstanding.

## I. Newly verified support candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-021 | The COMPLETE OW2 SUPPORT GUIDE 2024: Tips and Tricks for EVERY Hero | Spilo | 2023-04-04 | https://www.youtube.com/watch?v=hX-eiEjf8mw | Support; positioning; cover; pressure; map control; cooldowns; ultimates; hero-specific VOD review segments | YouTube metadata and chapter list observed; full video review NOT_CHECKED |
| OWV-022 | Positioning Guide: The BEST Basic Positioning Guide to SUPPORT in Overwatch 2 | Creator not confirmed in retrieved result | 2023-era listing | https://www.youtube.com/watch?v=Cw2roZk8gvE | Support; team-relative positioning; high ground; composition-dependent spacing; dive/brawl/spam matchup | Glasp highlight page resolves to canonical YouTube ID and contains timestamped notes; creator/date require direct verification; full video review NOT_CHECKED |

The support seminar includes timestamped hero sections and VOD-review segments, including pressure, target priority, off-angle positioning, and supporting the aggressor. The positioning guide's creator and exact publication date remain unconfirmed in this pass, so its metadata completeness is PARTIAL. Older-patch material must be labeled historical and ability-specific advice revalidated.

## J. Research notes retained for envelope / engagement-timing mathematics — 2026-12-18

These notes preserve the source material as inputs to future timing-math decisions. They are not validated coefficients, thresholds, or causal findings. Keep the user's phrase “envelope timing math” as the working label until the intended mathematical construct is explicitly defined.

### Candidate evidence to retain
- OWV-013 and OWV-018: DPS positioning, off-angle decisions, and engagement timing.
- OWV-019: Sigma positioning, cooldown expenditure, pressure, and space creation.
- OWV-020 through OWV-022: support positioning, utility timing, and response to tank engagements.
- OWV-006: existing full tank seminar; retain as a reference, do not duplicate.

### Timing variables to preserve jointly
| Variable | Operational meaning | Evidence requirement |
|---|---|---|
| t_position_ready | Earliest time a role has a usable position/angle with cover and an exit route | Timestamped visual/game-state observation; otherwise UNKNOWN |
| t_tank_commit | First observable tank commitment to engage or contest space | Timestamped action; distinguish intent inference from visible action |
| t_support_response | First observable support utility/healing/damage response relevant to that commitment | Timestamped action and ability identity where observable |
| t_enemy_response | First observable opposing resource or pressure response | Timestamped action; unknown if not visible |
| t_space_change | First observable gain/loss/abandonment of relevant space | Explicit spatial/positional annotation; avoid inferring from kill alone |
| t_conversion | First observable conversion into advantage, disengage, or lost fight state | Outcome label with confidence and temporal window |

### Derived intervals for later testing
- Position-to-commit lead: Δt_position_commit = t_tank_commit - t_position_ready.
- Commit-to-support response: Δt_support = t_support_response - t_tank_commit.
- Commit-to-enemy response: Δt_enemy = t_enemy_response - t_tank_commit.
- Commit-to-space-change: Δt_space = t_space_change - t_tank_commit.
- Commit-to-conversion: Δt_conversion = t_conversion - t_tank_commit.

Do not calculate an interval when either endpoint is missing, ambiguous, or drawn from incompatible clocks. Preserve raw timestamps, source timebase, frame/sample index, and uncertainty. Negative intervals may be valid when support or enemy actions precede the tank commitment; do not clamp them to zero.

### Guardrails
1. Separate observed timestamps from inferred intent and inferred causal relationships.
2. Preserve missingness; do not impute unknown event times as zero.
3. Align all event times to a validated common timeline before subtracting.
4. Record uncertainty bounds for frame-level or chapter-level timestamps.
5. Stratify by role, hero, map, mode, composition, patch, and fight context before comparing intervals.
6. Treat coaching videos as explanatory sources, not ground-truth labels for what happened in every match.
7. No timing threshold or “optimal window” is admitted until tested against independently labeled VOD segments and confounders.
8. Keep source rights and acquisition authorization separate from research-note retention.

### Status
- Notes persisted: YES
- New video records: 0
- Verified video count: 22
- Timing formula validation: NOT_CHECKED
- Empirical validation: NOT_CHECKED

## K. Temporal envelope definition — provisional mathematical specification — 2026-12-18

Purpose: define a measurable interval envelope for engagement events while keeping source observations, timestamp uncertainty, and missing data explicit. This is a provisional specification, not an empirically validated model.

### Event-time representation
Represent each event time as E_i = (t_i, [l_i,u_i], q_i, s_i, b_i), where t_i is the nominal timestamp, [l_i,u_i] is its uncertainty interval, q_i is the event confidence/annotation quality, s_i identifies the source, and b_i identifies the clock/timebase. Store raw source timestamp and conversion provenance as well.

### Interval representation
For events A and B on a validated common clock, define Δt_(A→B) = t_B - t_A. With bounded timestamp uncertainty, its interval is [l_B-u_A, u_B-l_A]. If the interval straddles zero, temporal ordering is unresolved at the available precision. Do not force an ordering or clamp the interval.

### Temporal envelope
For a specified engagement anchor t_0 and a declared event set S, define the observed envelope as the minimum and maximum valid relative event times: Env(S|t_0) = [min_i(l_i-u_0), max_i(u_i-l_0)]. This envelope describes observed temporal spread only. It is not an optimal response window, causal window, or performance score.

### Conditions for an undefined interval
An interval is UNDEFINED when either event endpoint is absent; event identity is ambiguous; source clocks cannot be mapped to a common timebase; timestamp uncertainty is unbounded; or the two annotations refer to incompatible event definitions. If both endpoints exist but ordering uncertainty spans zero, retain the interval and mark ORDER_UNRESOLVED rather than UNDEFINED.

### Data quality and comparison rules
- Preserve separate states: OBSERVED, INFERRED, AMBIGUOUS, MISSING, UNDEFINED, ORDER_UNRESOLVED.
- Keep event confidence separate from timestamp uncertainty; they are not interchangeable.
- Use frame index and source PTS/timebase when available; wall-clock conversion must retain its mapping uncertainty.
- Compare envelopes only after matching event definitions and stratifying by patch, role, hero, map, mode, composition, and context.
- Never combine intervals from separate fights as though they share one engagement anchor.
- Treat censored clips (engagement begins before clip or outcome occurs after clip) as censored, not as complete observations.
- Report sample size, missingness, and annotation agreement with any later aggregate.

### Validation status
- Mathematical definition: DERIVED / PROVISIONAL.
- Code implementation: NOT_CHECKED.
- Synthetic boundary tests: NOT_CHECKED.
- Inter-annotator agreement: NOT_CHECKED.
- Empirical predictive validity: NOT_CHECKED.
- No recommended timing thresholds established.

## L. Cross-role and specialist VOD-review candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-023 | Fixing Overwatch With Durpee | Spilo | 2026-01-19 | https://www.youtube.com/watch?v=YUb5vM4hCzI | Cross-role coaching; tank; damage; support; role-specific decision-making; patch context | YouTube title, creator, publication date, description, and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-024 | Masters Sombra Coaching (The Support Sombra) | Spilo Coaching | 2026-10-11 | https://www.youtube.com/watch?v=uVtU1dGdnMI | Sombra; support/DPS role overlap; positioning; pressure; VOD review; target selection | Video metadata and chapter description observed on indexed video page; canonical YouTube ID resolved; full video review NOT_CHECKED |

Curation note: OWV-023 is a single cross-role coaching session with separate tank, damage, and support sections, making it useful for comparing role decisions within one source. OWV-024 is a specialist Sombra coaching/VOD-review candidate with support-role framing. Metadata relevance is not equivalent to full content review or correctness. Preserve patch context and independently verify all tactical claims before treating them as current guidance.

## M. Tank seminar and official competitive VOD candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-025 | Hadi Seminar w/ ELMT (All Things Tank) | ELMT | 2025-10-11 | https://www.youtube.com/watch?v=E3T-atJozSA | Tank fundamentals; dive/brawl; tempo; cooldown timing; fight planning; tank-support synchronization; team communication | YouTube metadata, creator, date, description and extensive chapter list observed; full video review NOT_CHECKED |
| OWV-026 | OWCS 2025 Champions Clash Grand Finals | Team Falcons vs Crazy Raccoon | Overwatch Esports | 2025-04-22 | https://www.youtube.com/watch?v=LPhoYCvZXwQ | Professional match; full competitive VOD; teamfight tempo; coordinated engagements; ultimate economy; map-level strategy | Official Overwatch Esports channel metadata, date and description observed; full match content NOT_CHECKED |

Curation note: The Hadi seminar has unusually detailed chapter coverage of tempo, tank/support synchronization, cooldown timing, fight planning, and staging. The OWCS Grand Finals source is an official full-match broadcast and provides competitive team-level context. These are source candidates; neither has undergone full content review or frame-level annotation. Preserve the historical patch/season context.

## N. Support ultimate, dive, D.Va, and counterplay candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-027 | The Complete Guide to OW2 Support Ultimates | Spilo | 2025-05-16 | https://www.youtube.com/watch?v=qTffeoLbVKc | Support; ultimate economy; reaction-versus-action; Ana; Baptiste; Brigitte; Illari; Juno; Kiriko; Lifeweaver; Lucio; Mercy; Moira; Zenyatta | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-028 | Narrated Gameplay and In-Depth Thought Process — Winston Dive on Dorado | gjojo | 2021-06-16 | https://www.youtube.com/watch?v=rtOeW-yQ3Yo | Historical Overwatch dive; Winston; target selection; team synchronization; narrated decision-making; Dorado | Individual video URL surfaced in OverwatchUniversity discussion; creator/context/date corroborated by discussion; full video review NOT_CHECKED; likely OW1-era and historical |
| OWV-029 | PRO In-Depth DVA Guide for Bronze to Grandmaster | Spilo | 2023-03-19 | https://www.youtube.com/watch?v=PKqujbNUVQA | D.Va; tank fundamentals; Defense Matrix; Boosters; missiles; positioning; matchup decisions | Video title, creator, date, duration and description observed on indexed video page; full video review NOT_CHECKED; older patch |
| OWV-030 | Overwatch 2 Counterplay Guide — Every Hero | Spilo | Date not confirmed | https://www.youtube.com/watch?v=IG2b52Vofew | Cross-role counterplay; hero matchups; adaptation; tank, damage and support matchup coverage | Canonical YouTube ID extracted from indexed video description; title and chapter coverage observed via video-summary page; publication date NOT_CHECKED; full video review NOT_CHECKED |

Curation notes:
- The support-ultimate guide has detailed hero-by-hero chapters and is a high-priority source for ultimate decision-making. It is distinct from the previously catalogued all-support fundamentals seminar.
- The narrated Winston dive video is OW1-era historical material. Keep it only as a historical strategy reference; do not mix its ability/game-state assumptions with OW2 examples.
- The D.Va guide is OW2-era but old-patch material; ability values and balance assumptions require revalidation.
- The counterplay guide has a resolved individual YouTube ID but incomplete publication metadata. Confirm creator/date and review the actual video before treating it as fully validated.
- All four are metadata-level candidates; no full content review or frame-level annotation was performed in this cycle.

## O. Tracer VOD review and high-rank guide candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-031 | Masters Tracer Coaching (Solving it Efficiently) | Spilo Coaching | 2025-06-28 | https://www.youtube.com/watch?v=lDPAbmO3PVA | Tracer; Masters VOD review; decision-making; positioning; engagement timing; target priority | YouTube metadata, creator, publication date, duration and VOD-review chapter observed; full video review NOT_CHECKED |
| OWV-032 | Top 10 Player Tracer Guide (Champion 1 Player) | TimeOW | 2024-12-06 | https://www.youtube.com/watch?v=Uzi4ra4phRc | Tracer; blink mechanics; dueling; Recall; engagement timing; setup; team compositions; positioning; cover; Pulse Bomb; matchups | YouTube metadata, creator, publication date and detailed chapter timestamps observed; full video review NOT_CHECKED |

Curation notes: OWV-31 is a narrated Masters-level VOD review, useful for studying decision-making in a real match context. OWV-32 has unusually detailed chapter timestamps spanning blink mechanics, duels, Recall, engagement timing, setup, team compositions, positioning, cover, Pulse Bomb and matchups. Both are Tracer-focused and complement rather than duplicate the existing Sombra coaching entry. Metadata has been checked; full video content, current-patch applicability and frame-level annotations remain NOT_CHECKED.

## P. Genji coaching and VOD-review candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-033 | Masters Genji Coaching (Making Opportunities) | Spilo Coaching | 2025-06-14 | https://www.youtube.com/watch?v=gfAKHSHr0YI | Genji; Masters coaching; VOD review; creating opportunities; engagement timing; target selection | YouTube metadata, creator, publication date, duration and VOD-review chapter observed; full video review NOT_CHECKED |
| OWV-034 | Diamond Genji Coaching (Brief Mechanics) | Spilo Coaching | 2025-06-13 | https://www.youtube.com/watch?v=56AoA_r2MfQ | Genji; mechanics; Diamond coaching; VOD review; decision-making | YouTube metadata, creator, publication date, duration and VOD-review chapter observed; full video review NOT_CHECKED |

Curation note: Both sources are individual Genji coaching videos with an explicitly indexed VOD-review segment. OWV-33 emphasizes creating opportunities at Masters level; OWV-34 provides a lower-rank mechanics/coaching comparison. Their paired value is contrast across player level and coaching focus, not proof that one technique transfers unchanged across ranks. Full content review and current-patch validation remain NOT_CHECKED.

## Q. Sombra rework analysis and VOD coaching candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-035 | They Actually (Kinda) Fixed Sombra | Spilo | 2026-10-20 | https://www.youtube.com/watch?v=crRCuQ4pee8 | Sombra rework; Hack; Translocator; EMP; perks; ability evaluation; current-season mechanics | YouTube title, creator, publication date, views, description and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-036 | Diamond Sombra Coaching (Yet MORE Respect) | Spilo Coaching | 2025-05-30 | https://www.youtube.com/watch?v=LE2EOLFVztY | Sombra; Diamond VOD review; positioning; decision-making; matchup adaptation; pre-rework historical context | YouTube title, creator, publication date and VOD-review chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-35 is a post-rework Sombra analysis with timestamped sections for Hack, Translocator, EMP and perks. It is useful for current-era ability behavior and should be version-tagged to its publication patch; subsequent balance changes may supersede details.
- OWV-36 is a Diamond Sombra VOD coaching session with an explicit review section. It predates the October 2026 Sombra rework and must be treated as historical gameplay/decision material, not as a guide to the current kit.
- Comparing the two may help separate durable positioning/decision concepts from kit-specific tactics. This is a research hypothesis, not a validated conclusion.
- Metadata observed; full content review, current-patch verification and frame-level annotation remain NOT_CHECKED.

## R. Coordinated dive and Grandmaster Winston coaching candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-037 | Champion Doomfist/Winston Coaching (Dive Carry-Over) | Spilo Coaching | 2026-06-08 | https://www.youtube.com/watch?v=D_-tQnieG88 | Doomfist; Winston; dive; tank role transfer; VOD review; engagement timing; teamfight decisions | YouTube title, creator, publication date, views, likes, description and VOD-review chapter observed; full video review NOT_CHECKED |
| OWV-038 | Grandmaster Winston Coaching (The Line) | Spilo Coaching | 2025-12-20 | https://www.youtube.com/watch?v=ZgMTice9r-0 | Winston; Grandmaster coaching; dive; positioning; engagement timing; VOD review; tank decision-making | YouTube title, creator, publication date, views, likes, description and VOD-review chapter observed; full video review NOT_CHECKED |

Curation notes: OWV-37 is a Champion-level Doomfist/Winston coaching session explicitly framed around dive carry-over, making it useful for comparing shared tank engagement principles across heroes. OWV-38 is a Grandmaster Winston VOD coaching session, useful for high-rank dive positioning and decision review. Both descriptions expose a VOD-review section. Full playback review, timestamps beyond the listed chapter, frame-level annotation, and current-patch validation remain NOT_CHECKED.

## S. Ana/Kiriko coaching and Kiriko dive-support candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-039 | Masters Ana/Kiriko Coaching (Dynamic Cover) | Spilo Coaching | 2026-03-06 | https://www.youtube.com/watch?v=-nDlHsXKuZA | Ana; Kiriko; Masters VOD review; dynamic cover; support positioning; game-to-game decision review | YouTube title, creator, publication date, duration and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-040 | Platinum Kiriko/Ana Coaching (Right Spots) | Spilo Coaching | 2026-03-08 | https://www.youtube.com/watch?v=OfNNJKXZ4fk | Kiriko; Ana; Platinum VOD review; positioning; support rotations; duo-support decisions | YouTube title, creator, publication date, duration and VOD-review chapter observed; full video review NOT_CHECKED |
| OWV-041 | Kiriko is the BEST DIVE Support! | Spilo | 2022-11-08 | https://www.youtube.com/watch?v=snW_t4ZgXTI | Kiriko; dive support; Swift Step; escape planning; playing with and against dive; historical OW2 context | Individual YouTube ID linked directly in Spilo's Reddit post; post date and explanatory context observed; YouTube metadata and full video review NOT_CHECKED |

Curation notes:
- OWV-39 and OWV-40 are paired Masters/Platinum Ana-Kiriko coaching sessions. Their indexed chapter descriptions identify separate VOD-review portions; compare positioning/cover decisions across ranks without assuming rank alone explains differences.
- OWV-41 is a historical 2022 Kiriko dive-support explainer. Retain it for the explicit Swift Step escape-planning and playing-with/against-dive discussion, but label it historical because the game and hero balance have changed.
- Metadata confidence differs by source: the first two have YouTube metadata observed; the third has a canonical video ID linked by the creator in a Reddit post but its YouTube metadata remains NOT_CHECKED.
- Full video review, gameplay timestamp extraction and current-patch validation remain NOT_CHECKED for all three.


## T. Ana utility and Genji ability / Dragonblade candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-042 | Ana Guide — The BEST Ana Guide in Overwatch 2 | Kajor | 2023-02-04 | https://www.youtube.com/watch?v=6sT8k4-XNII | Ana; Biotic Rifle; Biotic Grenade; Sleep Dart; Nano Boost; positioning; rotations; support synergy | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-043 | Tips for Each Genji Ability Overwatch 2 | Hcpeful | 2022-10-14 | https://www.youtube.com/watch?v=ZIVAmgfvwoI | Genji; ability mechanics; Deflect; Dragonblade techniques; historical OW2 launch-era context | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-42 provides timestamped sections for Nano Boost usage (06:10), positioning/playstyle/rotations (08:08), and support synergy (12:16). It is a useful Ana-side companion to the existing Genji coaching material, but its 2023 patch context is historical and ability/balance details require revalidation.
- OWV-43 explicitly includes a Dragonblade techniques section (04:49), alongside firing animation cancels and Deflect usage. It is an individual OW2-era video, but was published near the game's launch; preserve it as historical mechanics material rather than current-patch authority.
- Both entries have individual YouTube IDs and observed metadata. Neither has undergone full playback review, gameplay timestamp extraction, frame-level annotation, or current-patch validation.
- Existing OWV-027 already covers support ultimate decisions; it was not duplicated in this cycle.


## U. Lucio push, peel, and pressure coaching candidate — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-044 | ADVANCED Lucio Coaching: Tips for Push, Peel, and Pressure in OW2 | Spilo | 2023-05-26 | https://www.youtube.com/watch?v=QkEGyQvyuYY | Lucio; Overwatch 2; speed; push; peel; pressure; aura management; support enabling and disengagement | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- Indexed chapters identify 0:00 Push/Peel, 2:30 Lucio Theory, 5:05 Execution, 5:55 Lucio Theory 2.0, 6:40 Execution 2.0, and 9:08 Execution 2.1.
- This is a direct OW2-era support-coaching source and complements the existing Ana/Kiriko material with a mobility-based support perspective.
- The chapter labels support classification for push/peel and speed decisions, but they do not establish exact in-match event times.
- Full playback review, gameplay timestamp extraction, frame-level annotation, and current-patch validation remain NOT_CHECKED.


## V. Nano Blade coordination and execution candidate — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-045 | How to NANO-BLADE like an OWL PRO... | Danteh Overwatch | 2021-08-14 | https://www.youtube.com/watch?v=O1kTN6InrHc | Genji; Ana; Nano Boost; Dragonblade; professional-level coordination; ultimate planning; historical Overwatch 1 context | YouTube title, creator, publication date, channel identity and description observed; full video review NOT_CHECKED |

Curation notes:
- This is a directly identified individual video by Danteh, published in 2021 and framed around executing Nano Blade at OWL-pro level.
- Retain it as historical Overwatch 1 material. It may support study of communication, setup, initiation coordination, and ultimate sequencing, but its hero balance, ability behavior, and competitive environment must not be treated as current OW2 guidance.
- No chapter timestamps were returned in the inspected metadata. Do not invent gameplay timestamps or infer exact activation order from the title.
- Full playback review, frame-level annotation, gameplay timestamp extraction, and current-patch validation remain NOT_CHECKED.


## W. OW2 Ana coaching and OWCS Genji player-POV candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-046 | Ana Coaching from a PRO Coach | Sooshi | 2024-05-10 | https://www.youtube.com/watch?v=aFp1at5G7PQ | Ana; Overwatch 2; Spilo coaching; VOD review; live coaching; positioning; ability usage; support decision-making | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-047 | [WhoRU] One of the Most INSANE Genji Performances — WAY vs T1 — Playoffs — OWCS Korea Stage 1 | ObsSojourn | 2025-03-02 | https://www.youtube.com/watch?v=VlQnVbpdGt0 | Genji; OWCS Korea Stage 1; WAY vs T1; professional player POV; playoff match; map-by-map analysis; historical 2025 patch context | YouTube title, creator, publication date, match context, hero list and chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-046 description identifies a coaching session with Spilo and indexed segments for discussion/goals (0:52–11:48), VOD review (11:49–35:00), live coaching (35:01–48:16), and review of a prior map (48:17–56:41). These are video chapter ranges, not gameplay event timestamps.
- OWV-047 description identifies the OWCS Korea Stage 1 playoff match WAY vs T1, played February 28, 2025, and lists Genji among the heroes played. Indexed map starts are 0:00, 14:49, 30:01, 46:01, and 53:39; these are map chapter boundaries, not verified Genji engagement timestamps.
- OWV-047 is professional match POV material, not a coaching tutorial. Use it to locate candidate teamfight sequences only after playback review.
- Both are OW2-era sources but remain patch-specific historical evidence. Full playback review, frame-level annotation, event timestamp extraction, and current-patch validation remain NOT_CHECKED.


## X. OWCS professional Genji player-POV match candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-048 | [Proper] Genji GOD — Team Falcons vs Twisted Minds — Upper Quarterfinals — OWCS World Finals | ObsSojourn | 2024-12-07 | https://www.youtube.com/watch?v=weBEyEo6gLM | Genji; Proper; Team Falcons; Twisted Minds; OWCS World Finals; professional player POV; Oasis; New Junk City; King's Row | YouTube title, creator, publication date, match, hero list and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-049 | [Proper POV] One of the GREATEST Genji Performances of All TIME — Team Falcons vs Crazy Raccoon | ObsSojourn | 2024-10-07 | https://www.youtube.com/watch?v=3zgYNsawGfU | Genji; Proper; Team Falcons; Crazy Raccoon; OWCS Asia LAN Stage 2 Grand Finals; professional player POV; multi-map match | YouTube title, creator, publication date, match, hero list and chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-048 description lists Genji as the hero played and identifies the OWCS World Finals upper-quarterfinal match. Indexed map starts: Oasis 0:00; New Junk City 10:49; King's Row 22:13.
- OWV-049 description identifies the OWCS Asia LAN Stage 2 Grand Finals between Team Falcons and Crazy Raccoon. Listed heroes include Genji, Echo, and Widow. Indexed map starts: Lijiang Tower 0:00; Gibraltar 11:19; Runasapi 27:36; Suravasa 38:12; King's Row 46:53; New Junk City 1:04:02; Ilios 1:17:39.
- The chapter timestamps are map boundaries, not verified Genji blade activations or teamfight event timestamps.
- These are professional player-POV match recordings, not coaching tutorials. Treat them as candidate source footage for later manual review.
- Both are OW2-era 2024 sources; exact patch applicability to any present-day build remains NOT_CHECKED. Full playback review, frame-level annotation, and event timestamp extraction remain NOT_CHECKED.


## Y. Kiriko coaching and Kitsune Rush fundamentals candidates — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-050 | Masters Kiriko Coaching (S12 Strategy) | Spilo Coaching | 2024-10-06 | https://www.youtube.com/watch?v=ektu3H7svlc | Kiriko; Overwatch 2; Masters coaching; replay review; live coaching; season 12 strategy; support decision-making | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |
| OWV-051 | Kiriko Guide — The Best Comprehensive Guide To KIRIKO in Overwatch 2 | Paz | 2023-03-09 | https://www.youtube.com/watch?v=X4dPTLjBCpE | Kiriko; Overwatch 2; Kitsune Rush; Protection Suzu; Swift Step; positioning; synergies; win conditions; historical OW2 guide | YouTube title, creator, publication date, description and chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-050 indexed sections: Discussion 0:00; Replay Review 19:50; Live Coaching 42:00. The metadata identifies Masters Kiriko coaching and Season 12 strategy. These are chapter labels, not in-game event timestamps.
- OWV-051 has explicit chapter markers for Kitsune Rush (10:56), win conditions (13:08), positioning (16:44), and synergies (17:36), as well as Swift Step and Protection Suzu sections. The description explicitly identifies the video as an Overwatch 2 Kiriko guide.
- OWV-051 is a 2023 guide and therefore historical. Its conceptual coverage can guide later review, but ability values, cooldowns, and balance assumptions must not be carried forward without patch validation.
- Neither source has undergone full playback review, frame-level annotation, gameplay event timestamp extraction, or current-patch validation.


## Z. OWCS support player-POV and multi-match support footage — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-052 | SUPPORT POV: TEAM SCHMUNGUS FULL GAMES FOR OWCS STAGE 2 QUALIFIERS | mL7 | 2024-04-10 | https://www.youtube.com/watch?v=8sBwjOJLEJk | Support; OWCS Stage 2 qualifiers; Team Schmungus; Ana; Illari; Lifeweaver; Brigitte; Kiriko; Moira; Baptiste; multi-match POV; historical 2024 OW2 context | YouTube title, creator, publication date, description, and match/hero chapter labels observed; full video review NOT_CHECKED |
| OWV-053 | [CH0R0NG POV] Crazy Raccoon vs Team Falcons - Grand Finals - DH Dallas OWCS | ObsSojourn | 2024-06-05 | https://www.youtube.com/watch?v=N8jQVEKJEKk | Lucio; CH0R0NG; Crazy Raccoon; Team Falcons; DreamHack Dallas; OWCS Grand Finals; professional player POV; boop; displacement; historical 2024 OW2 context | YouTube title, creator, publication date, description, match context, and map chapter timestamps observed; full video review NOT_CHECKED |

Curation notes:
- OWV-052 is a multi-match support POV compilation. Its description indexes 11 opponent/match segments and identifies hero pools per segment, including Ana/Illari/Lifeweaver/Brigitte, Kiriko/Moira, and Baptiste. Segment boundaries are match/chapter boundaries, not verified in-game event timestamps.
- OWV-053 is a CH0R0NG Lucio POV for the DreamHack Dallas OWCS Grand Finals. The description specifically calls out boop plays and a King's Row bash interaction; these are creator-described highlights, not independently verified frame annotations.
- OWV-053 indexed map starts: Oasis 0:00; New Junk City 15:57; Gibraltar 30:01; New Queen Street 45:25; King's Row 56:12; Ilios 1:12:42. These are map boundaries, not Lucio event timestamps.
- Both are 2024-era OW2 sources. Exact patch applicability to current builds remains NOT_CHECKED. Full playback review, event-level timestamp extraction, and frame annotation remain NOT_CHECKED.


## AA. Lower-ranked Overwatch 2 coaching and VOD-review examples — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-054 | How to improve in Overwatch 2? VOD REVIEW - Coaching a Silver Tracer | VinnyG | 2023-02-22 | https://www.youtube.com/watch?v=9Nfg_g4BuoI | Silver 2; Tracer; DPS; VOD review; coaching; target selection; positioning; engagement timing; historical OW2 launch-era context | YouTube title, creator, publication date, view/like metadata, and description observed; full video review NOT_CHECKED |
| OWV-055 | How to ESCAPE Elo hell (Bronze, Silver, Gold, Plat) — Overwatch 2 | Coach_Mills | 2023-09-01 | https://www.youtube.com/watch?v=4myZoyikV7U | Bronze; Silver; Gold; Platinum; ranked improvement; fundamentals; cross-rank coaching; historical OW2 context | YouTube title, creator, publication date, view/like metadata, and description observed; full video review NOT_CHECKED |

Curation notes:
- OWV-054 is explicitly described by the creator as coaching a Silver 2 Tracer player. This is a direct lower-rank VOD-review example, suitable for comparing engagement timing, target selection, recall/blink resource use, and positioning against higher-ranked coaching sources after playback review.
- OWV-055 explicitly targets Bronze, Silver, Gold, and Platinum players. Its metadata supports broad lower-rank relevance but does not establish a specific player's rank or a particular role/hero. Do not classify it as a Silver or Bronze VOD review.
- Both sources are 2023-era Overwatch 2 material. Ability values and balance assumptions require patch stratification.
- Full playback review, exact in-match event timestamps, frame-level annotation, and current-patch validation remain NOT_CHECKED.


## AB. Lower-ranked tank VOD review — Silver Doomfist — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-056 | Silver 4 Doomfist on Eichenwalde (Michael) — Hold Corners On Defense! — Overwatch 2 VOD Review | Gogoplata | 2023-09-06 | https://www.youtube.com/watch?v=pNErXyMBkAA | Silver 4; Doomfist; tank; Eichenwalde; defensive corner control; commitment discipline; team line-of-sight; VOD review; historical OW2 context | YouTube title, creator, publication date, views/likes and description observed; full video review NOT_CHECKED |

Curation notes:
- The creator's description explicitly identifies the reviewed player as Silver 4 Doomfist on Eichenwalde.
- The description's coaching notes emphasize avoiding over-commitment into disabling threats, maintaining line-of-sight to teammates, and using defensive corners to receive the enemy engagement.
- These are creator-described coaching points, not independently verified gameplay observations.
- This adds a lower-ranked tank example to complement the Silver 2 Tracer DPS review (OWV-054). Cross-role comparisons should distinguish role-specific duties and map context.
- Full playback review, exact gameplay event timestamps, frame-level annotation, and current-patch validation remain NOT_CHECKED.


## AC. Lower-ranked Overwatch 2 role-specific VOD reviews — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-057 | Gold 4 Ana on King's Row (hatebeat) — Playing w/ an Overextending Tank — Overwatch 2 VOD Review | Gogoplata | 2024-07-01 | https://www.youtube.com/watch?v=BhqifOmHrTo | Gold 4; Ana; support; King's Row; supporting overextended tank; positioning; VOD review | Individual video ID and title/creator/date indexed by Let's Play Index; rank and map explicit in title; full playback review NOT_CHECKED |
| OWV-058 | Overwatch 2 Vod Review Brigitte - Kiriko - Gold 3 - Season 11 | TheOWcoach | 2024-06-26 | https://www.youtube.com/watch?v=hFzRWvy_P40 | Gold 3; Brigitte; Kiriko; support; Season 11; hero swapping; support positioning; VOD review | Individual video ID and title/creator/date indexed by Let's Play Index; rank and heroes explicit in title; full playback review NOT_CHECKED |
| OWV-059 | The CRAZIEST Silver Moira Vod Review [Overwatch 2] | Emiliath | 2024-07-04 | https://www.youtube.com/watch?v=whhyMBttlOQ | Silver; Moira; support; VOD review; lower-rank gameplay; historical Season 11-era context | Individual video ID and title/creator/date indexed by Let's Play Index; rank and hero explicit in title; full playback review NOT_CHECKED |
| OWV-060 | telling a silver DPS player how to stop 'being an idiot' (silver DPS vod review) | Szyl | 2024-06-26 | https://www.youtube.com/watch?v=Mb9p1hBmUZ8 | Silver; DPS; VOD review; decision-making; positioning; target priority; historical OW2 context | Individual video ID and title/creator/date indexed by Let's Play Index; rank and role explicit in title; full playback review NOT_CHECKED |
| OWV-061 | Platinum Reinhardt/DVA Coaching (Corner, Corner) | Spilo Coaching | 2025-11-26 | https://www.youtube.com/watch?v=04olkZdrdJE | Platinum; Reinhardt; D.Va; tank; corner control; space management; VOD review; recent historical OW2 context | YouTube title, creator, publication date, views/likes and chapter labels observed; full playback review NOT_CHECKED |
| OWV-062 | Secrets of a Rank 1 Mercy: Climbing out of Gold — Overwatch 2 VOD Review | RightClick | 2025-06-10 | https://www.youtube.com/watch?v=DdWC2gLnV-s | Gold player VOD; Mercy; support; natural cover; risky Resurrect decisions; role understanding; positioning; climb analysis | Canonical YouTube URL linked by creator in Reddit post; title, date, creator identity and review themes observed; YouTube metadata and full playback review NOT_CHECKED |

Curation notes:
- OWV-057 and OWV-058 add specific Gold-rank support examples across Ana, Brigitte, and Kiriko.
- OWV-059 adds a Silver Moira example, expanding support coverage below Gold.
- OWV-060 adds a Silver DPS review. The title does not name a hero; do not infer one.
- OWV-061 is a Platinum tank coaching session, with a chapter marker for the VOD review at 19:40. This is a chapter boundary, not an in-match event timestamp.
- OWV-062 is a Gold Mercy VOD reviewed by a creator who describes their own rank as Rank 1. The creator's description highlights risky Resurrects, natural cover, role understanding, and positioning. Treat these as creator-described review themes, not independently verified gameplay observations.
- Publication dates for OWV-057 through OWV-060 are from the indexed review-channel/video catalog; direct YouTube metadata was not independently retrieved for those four records.
- OWV-062's canonical video URL is confirmed by the creator's Reddit post, but YouTube metadata itself remains NOT_CHECKED.
- All six require full playback review, gameplay event timestamp extraction, frame annotation, and patch applicability review.


## AC. Bronze support and Gold DPS VOD-review examples — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-063 | Coaching a Viewer's Ana Gameplay — Overwatch 2 VOD Review (Bronze) | TheLatino | 2025-09-09 | https://www.youtube.com/watch?v=UxQqHVv3KK4 | Bronze; Ana; support; full viewer VOD review; decision-making; positioning; ability usage; recent OW2 context | YouTube title, creator, publication date, view/like metadata and description observed; full playback review NOT_CHECKED |
| OWV-064 | Gold 2 DPS VOD Review — Soldier/Tracer (Ilios) | Reviewer identity not confirmed from retrieved source | 2023-09-24 | https://www.youtube.com/watch?v=pRkLAS_HUG8 | Gold 2; DPS; Soldier: 76; Tracer; Ilios; VOD review; tilt/decision-making; historical OW2 context | Canonical YouTube URL linked in a Reddit VOD-review thread; original post identifies player rank, role, map and heroes; linked review video metadata NOT_CHECKED |

Curation notes:
- OWV-063 is an explicit Bronze Ana viewer VOD review. The creator says the video breaks down a viewer's match and discusses decisions that could have been better. This is a useful low-rank support source; the specific coaching corrections require playback review.
- OWV-064's source thread identifies the submitted player as Gold 2 DPS on Ilios, playing Soldier: 76 and Tracer, and links the review video. The reviewer identity and YouTube metadata could not be independently confirmed from the retrieved source, so the catalog records the evidence limitation rather than guessing.
- The original Reddit thread is a VOD-review request and the linked video is the reviewer response. The rank attribution refers to the reviewed player, not the reviewer.
- Both sources require full playback review, gameplay event timestamp extraction, frame annotation, and patch applicability review. OWV-064's source thread is from 2023; exact game build/patch remains NOT_CHECKED.


## AD. Bronze tank spectating examples — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-065 | The BRONZE who NEVER played tank before... \| Spectating Ranked | emongg | 2022-12-11 | https://www.youtube.com/watch?v=vUyQzCTjli8 | Bronze; tank; ranked spectating; inexperienced tank player; team awareness; early Overwatch 2 era | YouTube title, creator, publication date, views/likes and description observed; description invites replay submissions for VOD reviews; full playback review NOT_CHECKED |
| OWV-066 | This BRONZE Tank Thinks They Let Their Supports Down... - Overwatch Spectating | emongg | 2026-02-15 | https://www.youtube.com/watch?v=g4bSa4Cdt7s | Bronze; tank; ranked spectating; support relationship; team responsibility; current-era OW2 context | YouTube title, creator, publication date, views/likes and description observed; full playback review NOT_CHECKED |

Curation notes:
- OWV-065 and OWV-066 add two individual Bronze tank gameplay/spectating videos from the same creator, enabling a within-creator comparison across different publication eras and presentation themes.
- These are spectating videos, not confirmed formal coaching VOD reviews. Do not label them as such or infer the exact tank hero, match outcome, or coaching corrections from metadata alone.
- OWV-065 dates to the early Overwatch 2 period; OWV-066 is a 2026 publication. Patch/build applicability must be independently established before combining gameplay observations.
- Both require full playback review, hero identification, gameplay event timestamp extraction, frame annotation, and patch applicability review.


## AE. 2026 support VOD reviews — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-067 | Better Distance, Better Cooldowns \| Plat Ana & Kiriko VOD Review - Overwatch 2 | TheLatino | 2026-01-10 | https://www.youtube.com/watch?v=Cr3xn-3KfwM | 2026 upload; support; Ana; Kiriko; Platinum; VOD review; cooldown discipline; positioning; decision-making | YouTube title, creator, publication date, views/likes and description observed; full playback review NOT_CHECKED |
| OWV-068 | The Most Comprehensive Mercy Season 2 Guide: Flash Heal, Vanity Stats & What Actually Wins Games | RightClick | 2026-05-13 | https://www.youtube.com/watch?v=_41HRquije8 | 2026 upload; support; Mercy; Gold 3 VOD review; Rank 1 reviewer; Flash Heal; proactive value; Resurrect judgment; camera awareness; positioning | YouTube title, creator, publication date, views/likes and description observed; creator description identifies a 2-hour live VOD review of a Gold 3 Mercy player; full playback review NOT_CHECKED |

Curation notes:
- This cycle applies the user's new year filter: both newly admitted videos have explicit 2026 publication dates. Earlier catalog records remain preserved for provenance, but future additions must be uploaded in calendar year 2026 unless the user changes this filter.
- Healer/support sources are deliberately over-represented: both additions are support-focused, covering Ana/Kiriko and Mercy.
- OWV-067 is a Platinum support VOD review explicitly centered on cooldown timing and decision-making.
- OWV-068 is a long-form Mercy guide built around a Gold 3 player's live VOD review. The creator describes the reviewer as a peak Rank 1 Mercy / Top 500 support player; this is creator-provided context, not independently verified rank evidence.
- Both require full playback review, gameplay event timestamp extraction, frame annotation, and patch applicability review. Chapter or description text must not be treated as in-match event timestamps.


## AF. 2026 Grandmaster support coaching — Juno and Brigitte — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-069 | Grandmaster Juno/Brigitte Coaching (Understanding Support) | Spilo Coaching | 2026-06-27 | https://www.youtube.com/watch?v=Oxu7_QZ7yPs | 2026 upload; support; Juno; Brigitte; Grandmaster-level coaching; VOD review; support fundamentals; positioning; utility and decision-making | YouTube title, creator, publication date, views/likes and description observed; description identifies a VOD Review chapter beginning at 17:30; full playback review NOT_CHECKED |

Curation notes:
- This is an individual YouTube video uploaded in 2026 and qualifies under the current year filter.
- The description identifies a VOD Review chapter at 17:30. That is a video chapter boundary, not an in-match event timestamp.
- Both Juno and Brigitte are named in the title; exact gameplay hero sequence and coaching corrections require full playback.
- This is the third consecutive cycle with support-focused additions; the catalog remains deliberately healer-weighted.
- Full playback review, gameplay event timestamp extraction, frame annotation, and patch applicability review remain NOT_CHECKED.


## AG. 2026 support VOD review and all-support gameplay — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-070 | HELP THE TEAM! \| Juno VOD Review \| Overwatch | CalamityPandaVT_OW | 2026-08-20 | https://www.youtube.com/watch?v=5vVgO6vz20c | 2026 upload; support; Juno; VOD review; torpedo targeting; vertical positioning; healbotting; damage contribution; survivability; coaching corrections | YouTube title, creator, publication date and description observed; description includes creator-authored critique summary; full playback review NOT_CHECKED |
| OWV-071 | Overwatch But I Cant Stop Until I WIN With Every Support | Kyrsynn | 2026-10-17 | https://www.youtube.com/watch?v=6-T4kE35f9o | 2026 upload; support; all-support hero coverage; Ana; Baptiste; Brigitte; Illari; Juno; Kiriko; Lifeweaver; Lucio; Mercy; Moira; Zenyatta; Wuyang; Mizuki; multi-hero gameplay | Individual video URL, title, creator, publication date and chapter/hero list indexed by Zolotube; direct YouTube metadata not independently retrieved; full playback review NOT_CHECKED |

Curation notes:
- Both additions have 2026 publication dates in the retrieved source evidence and satisfy the current calendar-year filter.
- OWV-070 is a dedicated Juno VOD review. Its creator-provided critique summary identifies torpedo usage, positioning/verticality, unnecessary healbotting, aggression, and survivability as review themes. These are source-described coaching points, not independently verified gameplay observations.
- OWV-071 is a single individual video covering a win challenge across the support roster. It expands hero breadth but is not classified as a formal VOD review or coaching session. The indexed chapter list names Ana, Baptiste, Brigitte, Illari, Juno, Kiriko, Lifeweaver, Lucio, Mercy, Moira, Zenyatta, Wuyang, and Mizuki.
- OWV-071 publication metadata is from a third-party video index; direct YouTube metadata remains NOT_CHECKED. Retain that provenance distinction.
- Neither video has been fully reviewed. Chapter timestamps and creator-written critique summaries are not in-match event timestamps.
- Both require full playback review, gameplay event timestamp extraction, frame annotation, and patch applicability review.


## AH. 2026 mL7 support-wide educational and hero-change videos — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-072 | How to play EVERY SUPPORT in Overwatch Season 5 | mL7 | 2026-10-09 | https://www.youtube.com/watch?v=YCsBedVmdBY | 2026 upload; support; all-support guide; Ana; Baptiste; Brigitte; Illari; Juno; Kiriko; Lifeweaver; Lucio; Mercy; Mizuki; Moira; Wuyang; Zenyatta; hero-specific instruction; chapter-indexed | YouTube title, creator, publication date, views/likes, description and chapter list observed; full playback review NOT_CHECKED |
| OWV-073 | I CHANGED EVERY SUPPORT IN OVERWATCH | mL7 | 2026-06-30 | https://www.youtube.com/watch?v=S5Gt3WnPJXs | 2026 upload; support; all-support hero coverage; subrole passives; Ana; Baptiste; Brigitte; Illari; Juno; Kiriko; Lifeweaver; Lucio; Mercy; Mizuki; Moira; Wuyang; Zenyatta; role mechanics; hero changes | YouTube title, creator, publication date, views/likes, description and chapter list observed; full playback review NOT_CHECKED |

Curation notes:
- Both are individual YouTube videos uploaded in calendar year 2026 and satisfy the active admission filter.
- OWV-072 is a broad instructional guide with chaptered segments for the support roster. It may support hero-specific sampling, but each chapter must be inspected before extracting gameplay or coaching claims.
- OWV-073 covers support subrole passives and hero-specific changes, with chapter markers for the support roster. It is educational/overview content rather than a formal player VOD review.
- Both sources are from mL7. Treat creator identity and metadata as observed; do not infer that the material reflects current live balance beyond its stated Season 5 context.
- Chapter timestamps are video-navigation markers, not in-match event timestamps. Full playback review, event extraction, frame annotation, and patch applicability remain NOT_CHECKED.


## AI. 2026 multi-hero support gameplay POV — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-074 | 22 minutes of peak aura support gameplay | mL7 | 2026-07-31 | https://www.youtube.com/watch?v=DPtGIJdYOEw | 2026 upload; support; Ana; Kiriko; Juno; Baptiste; multi-hero support gameplay; high-ranked creator POV; hero transitions; positioning and utility observation candidate | YouTube title, creator, publication date, views/likes, description and chapter list observed; full playback review NOT_CHECKED |

Curation notes:
- This is an individual YouTube video uploaded in 2026 and satisfies the current admission filter.
- The description/chapter list identifies four support segments: Ana, Kiriko, Juno, and Baptiste. It is gameplay content, not a formal VOD review.
- Creator metadata identifies mL7 as a verified channel; the description does not establish the rank of every segment or a single match context. Do not assume all segments are from one match.
- Chapter markers are video-navigation boundaries, not in-match event timestamps. Full playback review, match/rank identification, event extraction, frame annotation, and patch applicability remain NOT_CHECKED.


## AJ. 2026 mL7 support-role and hero-specific uploads — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-075 | SUPPORT POV: 6V6 PLACEMENTS | mL7 | 2026-12-11 | https://www.youtube.com/watch?v=Lo3Vy4gshMc | 2026 upload; support/healer; support role POV; 6v6 placements; long-form gameplay; composition and role adaptation | Channel upload index lists a 01:00:42 video and its upload date; individual video ID recovered from its linked detail URL; exact YouTube metadata and hero sequence NOT_CHECKED |
| OWV-076 | THEY GIGANERFED ANA | mL7 | 2026-12-10 | https://www.youtube.com/watch?v=1b8WVCRgjpQ | 2026 upload; support/healer; Ana; support balance discussion; gameplay context candidate | Channel upload index lists a 00:15:21 video and its upload date; individual video ID recovered from its linked detail URL; detailed content and gameplay share NOT_CHECKED |
| OWV-077 | Kiriko is still THE BEST SUPPORT w/ reactions | mL7 | 2026-11-30 | https://www.youtube.com/watch?v=LFzCQj6SRKw | 2026 upload; support/healer; Kiriko; support gameplay; reactions; hero evaluation | Channel upload index lists a 00:15:15 video and its upload date; individual video ID recovered from its linked detail URL; detailed content and gameplay share NOT_CHECKED |
| OWV-078 | The HARDEST FOUGHT Support WINSTREAK | mL7 | 2026-11-27 | https://www.youtube.com/watch?v=24VQOx08kVQ | 2026 upload; support/healer; support; multi-match win streak; long-form gameplay; decision-making candidate | Channel upload index lists a 01:12:46 video and its upload date; individual video ID recovered from its linked detail URL; exact hero sequence and match ranks NOT_CHECKED |
| OWV-079 | DOMINATING with the LOWEST WINRATE Support in Overwatch | mL7 | 2026-11-24 | https://www.youtube.com/watch?v=42qD4l07pfI | 2026 upload; support/healer; support; low-pick/low-win-rate hero context; 00:28:51 gameplay; hero performance | Channel upload index lists a 00:28:51 video and its upload date; individual video ID recovered from its linked detail URL; exact hero identity and balance context NOT_CHECKED |
| OWV-080 | Did they BUFF ILLARI out of Trash Tier? | mL7 | 2026-11-05 | https://www.youtube.com/watch?v=wZ_GFtIRzLI | 2026 upload; support/healer; Illari; support balance; hero evaluation; gameplay context candidate | Channel upload index lists a 00:14:56 video and its upload date; individual video ID recovered from its linked detail URL; detailed content and gameplay share NOT_CHECKED |

Curation notes:
- All six are individual YouTube video URLs linked from the creator's latest-video index, which lists upload dates and durations. The source index was last updated December 13, 2026.
- The selection intentionally over-represents support content: dedicated Ana, Kiriko, and Illari coverage; a support POV/placements video; a support win-streak video; and a support hero performance video.
- The titles and index metadata support classification as support-focused candidates, but do not establish the exact gameplay share, hero identity in the lowest-win-rate video, player rank, match context, or current-patch applicability.
- No full playback review, event annotation, or gameplay timestamp extraction was performed. These remain research candidates, not verified behavioral examples.
- Upload dates and durations are channel-index metadata; individual video IDs were obtained from the index's linked video-detail URLs. Direct YouTube metadata was not independently re-fetched in this cycle.


## AK. 2026 high-signal support VOD reviews and Juno POVs — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-081 | Secrets of a Rank 1 Mercy: This Mercy Should NOT Be Diamond | Overwatch VOD Review | RightClick | 2026-03-13 | https://www.youtube.com/watch?v=XZBEFj34ELU | 2026 upload; support/healer; Mercy; Diamond VOD review; Top 500/Rank 1 reviewer; cover discipline; resurrection decisions; beam management; ultimate economy | YouTube metadata and description observed; reviewer self-identifies as peak Rank 1/Top 500 support; target gameplay described as Diamond Mercy; full playback NOT_CHECKED |
| OWV-082 | Secrets of a Rank 1 Mercy: Why This New Player Won’t Stay Gold Long | Overwatch VOD Review | RightClick | 2026-05-04 | https://www.youtube.com/watch?v=WAfzrT6zlrY | 2026 upload; support/healer; Mercy; Gold VOD review; Top 500/Rank 1 reviewer; positioning; movement; Valkyrie timing; fight prediction | YouTube metadata and description observed; reviewer self-identifies as peak Rank 1/Top 500 support; target gameplay described as Gold Mercy; full playback NOT_CHECKED |
| OWV-083 | 🏆 Aspen’s 33-3 Juno Gameplay — Full Support POV Overwatch Season 4 | Overwatch Archive (Aspen gameplay) | 2026-09-28 | https://www.youtube.com/watch?v=ItM6TRhTxgI | 2026 upload; support/healer; Juno; full support POV; 33 eliminations/3 deaths claim; aggressive positioning; high-impact gameplay | YouTube metadata and description observed; archive states footage used with permission and Creative Commons Attribution 4.0; performance figures are publisher description claims, not independently verified |
| OWV-084 | [New Meta] Buffed Juno goes red-hot support with lightning-fast lock-on【Overwatch】 | TQQ999 | 2026-08-19 | https://www.youtube.com/watch?v=C0u2zetIqGo | 2026 upload; support/healer; Juno; support gameplay; post-buff hero evaluation; high-engagement creator upload | YouTube metadata observed: 142K-channel followers, 91,587 views, 602 likes at indexed capture; description identifies Juno; full playback and exact patch applicability NOT_CHECKED |

Curation notes:
- OWV-081 and OWV-082 are explicit Mercy VOD reviews, with target ranks stated as Diamond and Gold respectively. The reviewer describes a peak Rank 1/Top 500 support background. This pairing is particularly useful for comparing coaching feedback across two lower competitive tiers, but actual gameplay has not been independently reviewed.
- OWV-083 is a full Juno support POV from Aspen gameplay, published by an archive channel. The publisher description claims 33 eliminations and 3 deaths and states footage was used with permission under CC BY 4.0. Those statements are publisher claims, not independent verification of the original source rights or match statistics.
- OWV-084 is a Juno-focused upload by TQQ999. Indexed YouTube metadata shows substantial channel reach and engagement; view and like counts are time-sensitive snapshots, not a quality guarantee.
- All four are individual 2026 YouTube videos. Full playback review, exact match context, frame annotation, gameplay event timestamps, and patch applicability remain NOT_CHECKED.
- The 2026 filter and healer-only admission rule remain in force. Chapter markers, if later found, must not be treated as in-game event timestamps.


## AL. 2026 ranked Mercy and Ana support VOD reviews — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-086 | Secrets of a Rank 1 Mercy: How Gold Mercys Actually Reach Platinum | LIVE Overwatch Gameplay Review | RightClick | 2026-02-10 | https://www.youtube.com/watch?v=aQ1ULKMcPWk | 2026 upload; support/healer; Mercy; Gold live VOD review; reviewer self-described Rank 1/Top 500 support; nearly two-hour coaching; positioning; rotations; ultimate timing; awareness | Reddit creator post links the full YouTube VOD and describes live review with player, extensive pauses, and reviewer credentials; direct YouTube metadata not independently fetched; full playback NOT_CHECKED |
| OWV-087 | Awareness & Decision-Making | Diamond Mercy VOD Review - Overwatch 2 | TheLatino | 2026-01-20 | https://www.youtube.com/watch?v=pa3HPwNmv4E | 2026 upload; support/healer; Mercy; Diamond VOD review; awareness; positioning; beam usage; decision-making; small optimizations | YouTube metadata and description observed; 885 views and 33 likes at indexed capture; full playback NOT_CHECKED |
| OWV-088 | VOD REVIEWING A GOLD PC ANA THAT HAS MOIRA POSITIONING IN OVERWATCH! | aNotSoSpecialNaz - OW | 2026-07-27 | https://www.youtube.com/watch?v=TUZx_EFF-2A | 2026 upload; support/healer; Ana; Gold PC VOD review; Moira positioning comparison; cooldown management; healing priorities; Nano usage; decision-making | YouTube metadata and description observed; 112 views and 4 likes at indexed capture; creator channel indexed at approximately 1,000 followers; full playback NOT_CHECKED |

Curation notes:
- OWV-086 is a long-form live Mercy review of a Gold player. The creator's Reddit post says the review is conducted live with the player, pauses frequently, and covers positioning, rotations, ultimate timing, and awareness. The reviewer describes a peak Rank 1 / Top 500 support background. These credentials are self-reported; independent rank verification was not performed.
- OWV-087 is an explicit Diamond Mercy VOD review with awareness, positioning, beam usage, and decision-making named in the description. This adds a distinct creator/source to the Mercy review collection.
- OWV-088 is an explicit Gold PC Ana VOD review. Its description identifies cooldown management, healing priorities, Nano usage, and decision-making as review topics. The title references Moira positioning but the reviewed hero is Ana; do not classify it as a Moira gameplay review.
- All three are individual 2026 YouTube videos. Full playback, match context, frame annotation, gameplay event timestamps, and patch applicability remain NOT_CHECKED. Engagement metrics are indexed snapshots, not quality guarantees.


## AM. 2026 Moira coaching and lower-rank VOD reviews — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-090 | Gold Moira Coaching (Dark Corridors) | Spilo Coaching | 2026-03-29 | https://www.youtube.com/watch?v=EWSxj0P9Dy0 | 2026 upload; support/healer; Moira; Gold coaching; explicit VOD review chapter; specialist coaching channel; lower-rank positioning and decision-making candidate | YouTube metadata observed: published 2026-03-29; 25,900 channel followers; 1,657 views and 48 likes at indexed capture; description lists VOD review at 5:00; full playback NOT_CHECKED |
| OWV-091 | Moira VOD review — Circuit Royal | Reviewer: GM Moira one-trick (Reddit-linked) | 2026-06-22 | https://www.youtube.com/watch?v=gTTcsdiZ8so | 2026 upload; support/healer; Moira; Gold Support player; GM Moira one-trick review; Fade discipline; survivability; target selection; positioning | Reddit thread dated 2026-06-22 identifies the reviewed player as Gold Support and links the completed YouTube review; reviewer self-identifies as mid-GM Moira one-trick; exact YouTube title/date metadata not independently fetched |
| OWV-092 | Bronze 2 Moira VOD review — Dorado | Community reviewer: Gold Support | 2026-04-11 | https://www.youtube.com/watch?v=ZNHidt45Suk | 2026 upload; support/healer; Moira; Bronze 2 gameplay; short community VOD review; healing-versus-damage orb choice; Fade usage; target priority; positioning | Reddit thread dated 2026-04-11 identifies Bronze 2 Moira, Dorado, and links the completed short YouTube review; detailed timestamped coaching comments from a Gold Support reviewer; exact YouTube title/date metadata not independently fetched |

Curation notes:
- OWV-090 is the strongest metadata-verified entry this cycle: Spilo Coaching's YouTube metadata gives an exact 2026 publication date, and the description explicitly marks a VOD review segment. The reviewed rank is stated as Gold in the title.
- OWV-091 is linked from a June 22, 2026 Reddit discussion. The reviewer identifies as a mid-GM Moira one-trick and gives timestamp-specific feedback on Fade discipline, target priority, survival, and positioning. The video URL is individual, but its exact YouTube title and publication metadata were not independently fetched; the date is the date the completed video was linked in the thread.
- OWV-092 is linked from an April 11, 2026 Bronze 2 Moira VOD-review thread. A Gold Support commenter provides detailed timestamped feedback on healing/damage orb selection, Fade use, target priority, and positioning. The date is the date the completed video was linked, not independently verified YouTube publication metadata.
- The latter two entries are retained as lower-confidence metadata candidates, explicitly labeled as such. Do not treat commenter rank or coaching accuracy as independently verified.
- No full playback review, frame annotation, gameplay event timestamp extraction, or patch validation was performed.


## AN. 2026 Moira and Kiriko gameplay and ranked VOD reviews — healer-weighted ingestion — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-093 | 8 Years of Moira Experience in Overwatch... This is how I rank up to Champion. | Arx_UK | 2026-07-31 | https://www.youtube.com/watch?v=yPAL2JPDplw | 2026 upload; support/healer; Moira; 6v6 gameplay; narrated decision-making; experienced Moira specialist; creator states Top 500/GM1 background; mid/high-level tactics candidate | YouTube metadata observed: 40,100 channel followers, 15,854 views, 928 likes at indexed capture; description says gameplay is not at the highest ranks and is narrated; creator states Top 500/GM1 background; full playback NOT_CHECKED |
| OWV-094 | Gold Kiriko/Tracer Coaching (Trust the Process) | Spilo Coaching | 2026-02-21 | https://www.youtube.com/watch?v=ctBX9g_l83Q | 2026 upload; support/healer; Kiriko; Gold coaching; explicit Kiriko VOD review segment 9:40–43:35; cooldowns; positioning; decision-making | YouTube metadata observed: published 2026-02-21; 29,600 channel followers; 2,304 views, 60 likes at indexed capture; description lists Kiriko VOD review at 9:40; full playback NOT_CHECKED |
| OWV-095 | Gold 1 Kiriko VOD review — Suravasa | Community reviewer (Reddit-linked) | 2026-07-07 | https://www.youtube.com/watch?v=gEy5nI3GYOY | 2026 upload; support/healer; Kiriko; Gold 1; Suravasa; VOD review; Kitsune Rush placement; Suzu discipline; cooldown management; objective pressure | Reddit thread dated 2026-07-06 identifies Gold 1 Kiriko and links a completed YouTube review in a July 7 comment; reviewer feedback describes ultimate placement and unnecessary Suzu use; exact YouTube title/date metadata not independently fetched |
| OWV-096 | Silver 1 Kiriko VOD review — King's Row | Community reviewer (Reddit-linked) | 2026-03-16 | https://www.youtube.com/watch?v=ldzvlBCPwpU | 2026 upload; support/healer; Kiriko; Silver 1; King's Row; VOD review; positioning; Suzu discipline; awareness; teammate sightlines; target prioritization | Reddit thread dated 2026-03-15 identifies Silver 1 Kiriko and links a completed YouTube review in a March 16 comment; review summary highlights positioning, wasted Suzu, awareness, and over-prioritizing tank fight; exact YouTube title/date metadata not independently fetched |
| OWV-097 | Bronze Moira gameplay review — KQWB7V | Community reviewer: GM Moira one-trick (Reddit-linked) | 2026-07-07 | https://www.youtube.com/watch?v=mJdfAkcQq1E | 2026 upload; support/healer; Moira; Bronze gameplay; GM Moira one-trick VOD review; positioning; resource management; decision-making; low-rank coaching | Reddit thread dated 2026-07-05 identifies Bronze Moira gameplay; reviewer offers review and posts YouTube link on July 7; exact YouTube title/date metadata not independently fetched |

Curation notes:
- OWV-093 is a narrated Moira gameplay video from Arx_UK. The description states that the gameplay is not currently at the highest ranks, while the creator identifies a Top 500/GM1 background and links a Moira education series. This makes it a potentially useful bridge between specialist knowledge and accessible gameplay, but its exact match rank is not established.
- OWV-094 is a metadata-verified Gold Kiriko coaching video from Spilo Coaching. The description explicitly marks the Kiriko VOD review from 9:40 to 43:35, followed by a separate Tracer review. Only the Kiriko segment is relevant to this healer catalog.
- OWV-095 is a Gold 1 Kiriko review linked in a July 6, 2026 community thread; a July 7 comment provides the completed YouTube review. The review summary identifies Kitsune Rush placement and unnecessary Suzu use as coaching points.
- OWV-096 is a Silver 1 Kiriko review linked in a March 15, 2026 community thread; a March 16 comment provides the completed YouTube review. The review summary identifies positioning, wasted Suzu, awareness, and sightline management.
- OWV-097 is a Bronze Moira review linked in a July 5, 2026 thread; the reviewer posts the completed YouTube link on July 7 and identifies as a GM Moira one-trick. The reviewer credential is self-reported.
- For OWV-095 through OWV-097, the date is the date the completed video was linked in the thread, not independently verified YouTube publication metadata. They are retained with explicit provenance caveats.
- No full playback review, frame annotation, gameplay event timestamp extraction, or patch validation was performed. Engagement metrics are indexed snapshots and are not treated as quality proof.


## AO. 2026 Moira and Kiriko coaching and ranked VOD reviews — final minimum tranche — 2026-12-18

| ID | Title | Creator | Published / linked | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-098 | I Spectated a Bronze Moira… It Was PAINFUL | BKAir | 2026-04-24 | https://www.youtube.com/watch?v=ndj2Gpult4k | 2026 upload; support/healer; Moira; Bronze VOD spectating; low-rank support mistakes; Fade decisions; damage-versus-healing balance; educational breakdown | YouTube indexed metadata observed: published 2026-04-24; description explicitly says the creator spectated a real Bronze Moira VOD and discusses Fade, DPS-heavy play, and common Bronze mistakes; full playback NOT_CHECKED. |
| OWV-099 | Moira VOD review — close match (player rank not specified in linked review) | Community reviewer: self-described mid-GM Moira one-trick | 2026-06-12 | https://www.youtube.com/watch?v=vlr-hOv3cjI | 2026 upload; support/healer; Moira; full VOD review; mid-GM specialist feedback; positioning and aggression decision-making candidate | MoiraMains thread dated 2026-06-07 records the player reaching Diamond 1 after climbing from Gold 5 and seeking coaching; a self-described mid-GM Moira one-trick offers a review and posts this completed YouTube URL on 2026-06-12. The specific reviewed match rank and exact YouTube publication metadata are not independently verified. |
| OWV-100 | Bronze 2 Kiriko VOD review | Community reviewer (Reddit-linked) | 2026-04-27 | https://www.youtube.com/watch?v=R6-cG7E--7U | 2026 upload; support/healer; Kiriko; Bronze 2; King's Row; VOD review; positioning; teammate awareness; healing-versus-damage balance; ultimate placement | OverwatchUniversity thread dated 2026-04-27 identifies Bronze 2 Kiriko on King's Row; reviewer posts this individual YouTube URL and detailed feedback on positioning, DPS awareness, heal/damage balance, and ultimate timing. Exact YouTube publication metadata not independently fetched. |
| OWV-101 | I coached a Diamond Kiriko to have Pro positioning | Tale Overwatch | 2026-08-17 | https://www.youtube.com/watch?v=Lf2cH2X9Pxk | 2026 upload; support/healer; Kiriko; Diamond coaching; Eichenwalde; positioning; angles; support VOD review; T500/Champion coach | YouTube metadata observed: published 2026-08-17; 13,855 views and 399 likes at indexed capture; description identifies a Diamond Role Queue Kiriko VOD review and states coach has T500/Champion rank and 300+ coaching hours; full playback NOT_CHECKED. |
| OWV-102 | I taught a scared Support player how to carry a bad team — Kiriko Coaching | Tale Overwatch | 2026-08-01 | https://www.youtube.com/watch?v=RC-cZd9DXHg | 2026 upload; support/healer; Kiriko; Master coaching; Neon Junction; support decision-making; confidence and playmaking; VOD review | YouTube metadata observed: published 2026-08-01; 4,774 views and 146 likes at indexed capture; description identifies Master Role Queue Kiriko gameplay and an educational VOD review; full playback NOT_CHECKED. |

Curation notes:
- OWV-098 is a directly indexed 2026 YouTube upload. The description explicitly frames the footage as a real Bronze Moira VOD and identifies Fade decisions and excessive damage-oriented play as review topics. Engagement figures are snapshots, not evidence of coaching quality.
- OWV-099 is a completed individual Moira VOD review linked on June 12, 2026. The originating discussion describes a player who had climbed from Gold 5 to Diamond 1, but does not establish the rank of the specific reviewed match. The reviewer self-identifies as a mid-GM Moira one-trick. Keep the rank field unspecified rather than infer it.
- OWV-100 is a Bronze 2 Kiriko VOD review linked in an April 27, 2026 community thread. The reviewer provides concrete feedback on positioning, teammate awareness, balancing healing and damage, and ultimate timing. Exact YouTube publication metadata was not independently retrieved.
- OWV-101 and OWV-102 are metadata-verified Kiriko coaching videos from Tale Overwatch, covering Diamond and Master gameplay respectively. They provide higher-rank comparison material alongside the Bronze 2 review.
- For OWV-099 and OWV-100, dates are completed-video link dates, not independently verified YouTube publication dates. Both are supported by 2026 dated discussions linking individual video URLs.
- No full playback review, frame annotation, gameplay event timestamp extraction, or patch validation was performed. Creator rank and coaching experience are self-reported descriptions, not independently audited credentials.


## AP. 2026 Kiriko and Moira VOD reviews — healer-weighted continuation beyond 100 — 2026-12-18

| ID | Title | Creator | Published / linked | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-103 | Grandmaster Kiriko Coaching (Second-Guessing) | Spilo Coaching | 2026-06-05 | https://www.youtube.com/watch?v=C5mhkT7VMas | 2026 upload; support/healer; Kiriko; Grandmaster coaching; decision confidence; VOD review; positioning and cooldown decisions | YouTube indexed metadata directly returned title, creator, publication date, views, likes, and description; description marks a VOD review at 13:47; full playback and gameplay annotation NOT_CHECKED. |
| OWV-104 | Kiriko VOD review (47-minute review; exact YouTube title not independently confirmed) | Sandstarmie | 2026-09-02 (community link date) | https://www.youtube.com/watch?v=8thwBgrgIys | 2026 upload/link; support/healer; Kiriko; long-form VOD review; Champion-level reviewer self-report; coaching-method candidate; positioning and decision-making | A dated September 2, 2026 Reddit post by the reviewer links this individual YouTube URL and describes the review as approximately 47 minutes; reviewer states Champion on DPS and support. Exact YouTube title/publication metadata not independently fetched; full playback NOT_CHECKED. |
| OWV-105 | Moira VOD review — B95EO5 (unlisted) | Community reviewer: self-described Champion Brig/Moira player | 2026-06-08 (community link date) | https://www.youtube.com/watch?v=roChfwBHzw8 | 2026 link; support/healer; Moira; Diamond 5 player context; short-game VOD review; aggressive positioning; engage/disengage decisions; lower-rank comparison | A June 7, 2026 MoiraMains thread describes a Moira player who climbed from Gold 1 to Diamond 5 and requested coaching; a commenter self-identifying as a Champion Brig/Moira player posted this unlisted individual YouTube review on June 8. Exact video title/publication metadata and reviewed match rank not independently verified; full playback NOT_CHECKED. |

Curation notes:
- OWV-103 is the strongest metadata-confirmed addition: Spilo Coaching's indexed YouTube metadata supplies the exact title, creator, and June 5, 2026 publication date. The description identifies the review segment but does not by itself establish the quality of the coaching.
- OWV-104 is retained because the dated creator post links a specific long-form Kiriko review. The reviewer’s Champion rank is self-reported; the video’s exact YouTube title and upload date remain unverified.
- OWV-105 adds a Moira review from a dated community thread. The reviewed player’s climb context is Gold 1 to Diamond 5, but that does not establish the rank in the reviewed match. The video is described as unlisted; access may be limited to people with the link.
- All three are 2026 support/healer candidates. No full playback review, frame annotation, gameplay event timestamp extraction, patch validation, or rights clearance was performed.
- These are metadata-discovery records only. No third-party media was downloaded.


## AQ. 2026 Kiriko VOD review, current Kiriko guide, and Moira ranked POV — healer-weighted continuation — 2026-12-18

| ID | Title | Creator/source | Published / linked | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-106 | Gold/Plat Kiriko VOD review (exact YouTube title not independently confirmed) | Community reviewer linked from r/OverwatchUniversity | 2026-03-16 (completed-review link date) | https://www.youtube.com/watch?v=BOfczbL1WLs | 2026 upload/link; support/healer; Kiriko; Gold/Platinum player context; VOD review; positioning; Suzu and Swift Step discipline; Kitsune Rush timing; audio/awareness | A March 16, 2026 community thread titled “Gold/Plat kiriko” links this completed individual YouTube review. The review comment identifies positioning, wasted Suzu/teleports, ultimate timing, and awareness as coaching topics. The exact reviewed rank, YouTube title, creator, and publication date are not independently verified; full playback NOT_CHECKED. |
| OWV-107 | 10 Tips and Tricks For Kiriko in Overwatch | Rakattack | 2026-08-21 | https://www.youtube.com/watch?v=73YbGZJWvEY | 2026 upload; support/healer; Kiriko; specialist guide; kunai; Ofuda; Swift Step; Protection Suzu; Kitsune Rush; perks; backline combinations; passive; ability sequencing | YouTube metadata returned exact title, creator, publication date, views/likes, and description. Description includes topic markers for keybinds, kunai, healing, Swift Step, Suzu, Kitsune Rush, perks, backline combos, and TP/Suzu sequencing; full playback NOT_CHECKED. |
| OWV-108 | How to dominate 6vs6 Overwatch ranked matches with Moira | Arx_UK | 2026-07-24 | https://www.youtube.com/watch?v=eePbjbCnjDA | 2026 upload; support/healer; Moira; 6v6 ranked gameplay; narrated decision-making; gameplay explanation; Moira specialist | YouTube metadata returned exact title, creator, publication date, views/likes, and description. The creator says the video talks through gameplay and offers tips; description links a Moira education series and self-identifies the creator as Top 500/GM1. That credential is self-reported and does not establish the rank of this specific match; full playback NOT_CHECKED. |

Curation notes:
- OWV-106 is a lower-tier comparison candidate, but “Gold/Plat” is the source thread's title/context rather than a verified rank for the exact reviewed match. The March 16 date is the date the completed review was linked, not independently verified YouTube publication metadata.
- OWV-107 is a current-year hero-specific instructional guide. Its indexed description provides a useful chapter/topic map, but chapter markers are video-navigation markers, not in-match event timestamps.
- OWV-108 adds Moira gameplay with creator narration and explicit 6v6 context. Keep it stratified separately from 5v5 matches; do not combine format-specific observations without a declared format variable. The creator's self-reported rank is not a verified match-rank label.
- All three are individual video URLs. Full playback, match/rank verification, frame annotation, gameplay event timestamp extraction, and patch applicability review remain NOT_CHECKED. No media was downloaded and no rights clearance is inferred.


## AR. 2026 Diamond 1 Kiriko VOD review — healer-weighted continuation — 2026-12-18

| ID | Title | Creator/source | Published / linked | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-109 | D1 Kiriko VOD review (exact YouTube title and creator not independently confirmed) | Community reviewer linked from r/OverwatchUniversity | 2026-05-29 (completed-review link date) | https://www.youtube.com/watch?v=GBhymAt791M | 2026 upload/link; support/healer; Kiriko; Diamond 1; VOD review; ultimate timing; ability usage; decision-making; rank-comparison candidate | A May 29, 2026 comment in a D1 Kiriko VOD-review thread links this individual YouTube video. The recipient thanks the reviewer and specifically notes the insight on ultimate timing. The exact YouTube title, channel, publication date, match map, and full review contents are not independently verified; full playback NOT_CHECKED. |

Curation notes:
- OWV-109 adds a Diamond 1 Kiriko review link to the rank-stratified collection. The D1 designation is supported by the community thread title, not independently verified match metadata.
- The thread response identifies ultimate timing as a useful coaching takeaway, but that single response is not a complete review summary and does not establish coaching quality.
- The May 29 date is the community comment/link date, not a verified YouTube publication date.
- Full playback, match context, frame annotation, gameplay event timestamp extraction, and patch applicability remain NOT_CHECKED. No media was downloaded and no rights clearance is inferred.


## AS. 2026 narrated Moira ranked gameplay — healer-weighted continuation — 2026-12-18

| ID | Title | Creator | Published | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-110 | This is how a 12,438 hour Moira main DESTROYS lobbies in Overwatch | Arx_UK | 2026-09-19 | https://www.youtube.com/watch?v=Eu4N0B1ACb4 | 2026 upload; support/healer; Moira; narrated ranked gameplay; King's Row; positioning; decision explanations; attacker's advantage; specialist gameplay comparison | YouTube indexed metadata returned exact title, creator, publication date, views/likes, and description. The creator describes explaining small play details and decision-making during a King's Row match; channel description states Top 500/GM1, which is self-reported and does not establish this match's rank. Full playback and gameplay annotation NOT_CHECKED. |

Curation notes:
- OWV-110 is an individual 2026 YouTube video with exact indexed title, creator, publication date, and URL.
- It is retained as a Moira narrated-gameplay comparison sample, not a lower-rank example. The exact match rank is not established by the available metadata.
- The creator's 12,438-hour figure is part of the title and is not independently audited.
- The description's discussion of small decisions and attacker's advantage makes it a potentially useful source for decision-context annotation, but no specific in-match event has been verified.
- Full playback, match rank verification, frame annotation, gameplay event timestamp extraction, and patch applicability remain NOT_CHECKED. No media was downloaded and no rights clearance is inferred.


## AT. 2026 replay-hosted Moira and Kiriko VOD candidates — lower-tier and format-stratified continuation — 2026-12-18

| ID | Title | Creator / player | Uploaded | URL | Research tags | Evidence |
|---|---|---|---|---|---|---|
| OWV-111 | Moira fun match | OWReplays / player: Radiant Emblem Potions | 2026-10-05 | https://owreplays.tv/HP8HSR | Moira; Emerald 3; Competitive Role Queue; New Queen Street; 07:46; win; PC; replay-hosted VOD page | OWReplays indexed page reports Moira, Emerald 3, Competitive Role Queue, New Queen Street, 07:46, win, PC, and upload time 11:32 on October 5, 2026. Page presents a VOD embed; playback, match patch, and event annotation NOT_CHECKED. |
| OWV-112 | Best game with Kiriko, after nerfs, 0 deaths! | OWReplays / player: Witch MiraJackson | 2026-11-05 | https://owreplays.tv/J7FX5Y | Kiriko; Gold 2; Competitive Role Queue; Paraíso; 11:39; win; PC; replay-hosted VOD page | OWReplays indexed page reports Kiriko, Gold 2, Competitive Role Queue, Paraíso, 11:39, win, PC, and upload time 05:56 on November 5, 2026. Zero-death wording is user-authored title text, not independently verified match statistics. Page presents a VOD embed; playback, patch, and event annotation NOT_CHECKED. |
| OWV-113 | Moira 42 Elims 15.3K Healing in 6v6 Role Queue | OWReplays / player: Overwatch Dark Sombrero | 2026-12-12 | https://owreplays.tv/FBD3RS | Moira; Competitive Role Queue; 6v6; Rialto; 13:20; win; PC; 42 eliminations; 37 assists; 7,633 damage; 15,283 healing; replay-hosted VOD page | OWReplays indexed page reports Moira, Competitive Role Queue, Rialto, 13:20, win, PC, upload time 09:03 on December 12, 2026, and the displayed stat line. The title specifies 6v6; tier is not provided. Statistics are source-reported and not independently recomputed; playback and event annotation NOT_CHECKED. |
| OWV-114 | When Moira doesn't work anymore, Sophomore solve this problem | OWReplays / player: Overwatch Dark Tokki | 2026-12-15 | https://owreplays.tv/4ZYRK3 | Moira; Kiriko; Unranked 6v6 Quick Play; Suravasa; 12:49; win; PC; replay-hosted VOD page | OWReplays indexed page reports Moira and Kiriko, Unranked 6v6 Quick Play, Suravasa, 12:49, win, PC, and upload time 12:05 on December 15, 2026. No competitive tier is available. Page presents a VOD embed; playback and event annotation NOT_CHECKED. |

Curation notes:
- These are replay-hosted VOD pages on OWReplays, not YouTube uploads. The indexed pages report embedded VOD content; this catalog admission does not claim that the media was downloaded or playback reviewed.
- OWV-111 (Emerald 3 Moira) and OWV-112 (Gold 2 Kiriko) are the lower-tier competitive samples in this tranche. Their ranks, mode, map, duration, outcome, and upload dates are page-reported metadata.
- OWV-113 is explicitly 6v6 Competitive Role Queue Moira. Its tier is not provided; keep it UNKNOWN rather than infer rank from the player label or statistics.
- OWV-114 contains both Moira and Kiriko in unranked 6v6 Quick Play. It is useful for hero/format exploration but is not ranked evidence.
- The displayed stat line on OWV-113 and title wording on OWV-112 are source-reported claims, not independently recomputed or playback-verified facts.
- Keep 5v5, 6v6, competitive, and unranked contexts separate. No full playback review, frame annotation, gameplay event timestamp extraction, patch validation, media download, or rights clearance was performed.
