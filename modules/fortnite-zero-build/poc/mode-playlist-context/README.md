# Mode / playlist context projection POC

A small standard-library Python implementation of the minimal Zero Build context contract and its lifecycle-epoch binding boundary.

## Run

```sh
python -m unittest -v test_context_projection.py
python -m unittest -v test_epoch_binding.py
python -m unittest -v test_epoch_binding_integration.py
```

## Projection contract

- Exact `game_info.build_mode` values `Zero` and `Build` are primary.
- Exact allowlisted playlist values are fallback only when build mode is absent.
- `Build` plus an exact no-build playlist returns `UNKNOWN` with `CONFLICTING_SIGNALS`.
- Unknown, malformed, stale, prior-generation, or non-Fortnite evidence abstains.
- Phase and ranked are context-only; ranked unknown is `null`.
- The projection contains no raw provider strings, identifiers, timestamps, roster, map, or tactical data.
- The projection consumes lifecycle/freshness admission facts; it does not invent thresholds or validate provider runtime state.

## Lifecycle binding

`epoch_binding.py` returns the context only when the lifecycle eligibility predicate is true and both provider generation and local match epoch match exactly. It does not create epochs, infer identity, mutate context, or grant command/bridge/device authority. See `FTNZB-PAIR-001-A-RESULTS-2026-12-14.md` and `../../FOCUS_PAIR_CHECKLIST.md` for current synthetic evidence and open pair work.

All tests are synthetic. No game, account, provider, network, bridge, UI, or device access occurs. This POC does not establish policy clearance or live compatibility.
