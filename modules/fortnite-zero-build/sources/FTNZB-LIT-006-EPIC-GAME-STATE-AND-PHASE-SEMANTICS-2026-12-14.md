# FTNZB-LIT-006 — Epic game-state and game-phase semantics

**Retrieved:** 2026-12-14  
**Primary sources:** Epic Games, Fortnite Documentation:
- Game states: https://dev.epicgames.com/documentation/fortnite/game-states
- Game phase: https://dev.epicgames.com/documentation/en-us/fortnite/game-phase

## Bounded source finding
Epic's Fortnite documentation distinguishes a broad game-state concept from game phases. The documented phase page names pre-game, warm-up, and gameplay, and explicitly describes phases as a subset of game states. The game-states page describes a wider state vocabulary, including Create mode, Play mode, Lobby (pre-game), Warm-Up, Game Start, In Progress, Round End, and Game End.

## Evidence classification and method
- **Class:** EXTERNAL; official first-party documentation.
- **Method:** Retrieved Epic documentation search results and opened the phase page. The game-states page search excerpt was available, but its opened page returned no readable body lines; the exact state vocabulary above is taken from the indexed official page excerpt, not an independently parsed full page.
- **Version/date limitation:** The pages are dynamic and no immutable documentation revision was exposed in this retrieval.
- **Scope:** Fortnite/UEFN documentation semantics. This is not evidence that an external Fortnite Battle Royale telemetry provider exposes these same fields, names, transitions, or event guarantees.
- **Uncertainty:** Exact mapping between Epic's documented island game-state concepts and this module's provider lifecycle is unverified. No inference about Battle Royale internal implementation, undocumented telemetry, or runtime event ordering is permitted.

## Transfer boundary
Keep lifecycle state and phase as distinct semantic dimensions if the supported source contract exposes both. Do not collapse phase into lifecycle state or infer missing values. Before applying this taxonomy to the companion, require a provider/API contract or pinned official source demonstrating field equivalence, then add fixtures for each documented value and unknown/future values.

## Counterevidence and falsifiers
- The documentation may describe UEFN-authored island experiences rather than the Battle Royale client/provider feed used by this companion.
- A supported provider contract may define a different phase/state vocabulary or combine these fields.
- This proposed separation is falsified for a given integration if its authoritative source contract explicitly defines one atomic enum with no separate phase dimension.

## Disposition
Source intake only. No code change, project adaptation, or claim promotion is authorized by this source alone.
