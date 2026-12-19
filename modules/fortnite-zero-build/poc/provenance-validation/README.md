# Offline provenance validator

Run from this directory with Python 3:

```sh
python run_tests.py
```

- Runtime dependencies: Python standard library only.
- Suite: deterministic synthetic unittest cases P01–P15.
- Scope: metadata schema checks, explicit unknown/fail-closed states, lifecycle generation match, timestamp and monotonic clock-domain separation, correction lineage, duplicate IDs, and sensitive-field rejection.
- The suite does not connect to a provider, game, account, network service, Lovense bridge, or device.
- A passing suite is SYNTHETICALLY_CHECKED evidence only. It is not empirical/live verification or policy clearance.
- Raw stdout/stderr from the final execution is retained in `TEST_RESULTS_P01-P15.txt`.
