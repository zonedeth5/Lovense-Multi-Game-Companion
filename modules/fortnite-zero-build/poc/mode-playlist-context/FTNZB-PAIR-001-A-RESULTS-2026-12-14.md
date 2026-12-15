# FTNZB-PAIR-001.a — Lifecycle/context epoch binding results

**Date:** 2026-12-14  
**Scope:** Pure offline binding gate between the existing session/match lifecycle model and the existing read-only mode/context projection.  
**Evidence class:** DERIVATION + SIMULATION (synthetic tests).

## Implementation

Added `epoch_binding.py` with a pure gate that releases a context projection only when:
- lifecycle eligibility is exactly `True`;
- observation and lifecycle provider generations are valid integers and equal;
- observation epoch and active lifecycle epoch are non-empty opaque strings and equal.

The gate does not create epochs, infer identity, mutate context, collect provider data, or grant command/bridge/device authority. Rejection returns no context.

## Tests executed

- `test_epoch_binding.py`: 9 deterministic unit tests.
- `test_epoch_binding_integration.py`: 3 deterministic tests against the existing lifecycle reference model.
- Total: **12/12 passed**, 0 failures, 0 errors.
- `python -m py_compile *.py`: passed.
- Runtime: Python 3.13; standard library only.

Cases include current valid binding, stale/mismatched epoch, missing observation epoch, absent active epoch, provider-generation mismatch, malformed/coerced generation types, lifecycle ineligibility, reconnect invalidation, and a new match epoch rejecting prior-epoch context.

## Limitations

Synthetic/offline only. No provider, game, account, network, bridge, UI, or device operation occurred. No latency/resource benchmark was performed. Rights remain UNKNOWN / DEFERRED. The caller must pass the lifecycle model's authoritative eligibility predicate; this POC does not independently reconstruct or verify that predicate.

## Disposition

Implementation slice is DONE_LOCALLY and SYNTHETICALLY_CHECKED. Pair-level integration is PARTIAL: this is a tested boundary function, not yet wired into the production/runtime context projection path. Checklist parent remains open.

## Dependency integrity recheck

The lifecycle reference model used for the integration run was copied from the repository source and its computed Git blob SHA-1 matched the fetched repository blob exactly: `fe1069478b8b6390baaecafbb26a4a37e5a63e4e`. The 12/12 test suite was rerun after this exact-source check; all tests passed.
