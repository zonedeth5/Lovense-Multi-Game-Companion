# Mode / playlist context projection POC

A small standard-library Python implementation of the minimal Zero Build context contract.

## Run

```sh
python -m unittest -v test_context_projection.py
```

## Contract

- Exact `game_info.build_mode` values `Zero` and `Build` are primary.
- Exact allowlisted playlist values are fallback only when build mode is absent.
- `Build` plus an exact no-build playlist returns `UNKNOWN` with `CONFLICTING_SIGNALS`.
- Unknown, malformed, stale, prior-generation, or non-Fortnite evidence abstains.
- Phase and ranked are context-only; ranked unknown is `null`.
- The projection contains no raw provider strings, identifiers, timestamps, roster, map, or tactical data.
- This function consumes lifecycle/freshness admission facts; it does not invent thresholds or validate provider runtime state.

All tests are synthetic. No game, account, provider, network, bridge, or device access occurs. This POC does not establish policy clearance or live compatibility.
