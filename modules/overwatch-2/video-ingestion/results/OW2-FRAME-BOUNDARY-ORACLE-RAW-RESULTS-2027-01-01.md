# OW2 Frame-Boundary Oracle — Raw Synthetic Test Results

- Task: TASK-OW2-VIDEO-INGEST-001
- Milestone: M-OW2-VI-003
- Atomic Read Map stage: 4 — Technical verification
- Command: `python -m unittest discover -s /mnt/data -p test_ow2_frame_boundary_oracle.py -v`
- Runtime: Python 3.13.5; isolated ChatGPT Python runtime; platform details were captured in the local execution summary.
- Exit code: 0
- Tests: 19 run; 0 failures; 0 errors.
- Result: PASS for the declared synthetic fixture domain only.
- Oracle local SHA-256: `b15f274faaae7e6429bd9bc64a8b3c97385481af8bc434d8efd637732ecd95fe`
- Test local SHA-256: `9183f1b2c140f9c4c8debc326c9b6769405295355de2113423325c9ff457a190`
- Results summary local SHA-256: `7879cf10eda097afba8c9d4c8581c15eee46d9d74033d97474057d40e6fc79da`

## Scope limitations

- In-memory synthetic ordinal-marker fixtures only; no FFmpeg/FFprobe decoding or physical media chunk inspection.
- The Windows PowerShell 5.1 ingestion candidate was not executed.
- No user/catalog media, Drive, live game, provider, bridge, device, training, production, or rights operation.
- Marker-based correspondence validates the oracle's ownership accounting under the fixture contract; it does not establish a correspondence method for arbitrary encoded/transcoded video.
- Python runtime startup emitted an unrelated spreadsheet-runtime warmup warning before the unittest output. The unittest process returned exit code 0 and all 19 test cases passed.

## Test coverage

Valid half-open partition; exact rational arithmetic; negative PTS; VFR; missing PTS quarantine; invalid time-base quarantine; equal-PTS group preservation and split rejection; partition gap; partition overlap; duplicate primary; missing primary; context-only overlap; primary outside interval; cross-segment observation; first/last boundary; source-enumeration hole; equality across rational time bases; unresolved correspondence abstention.
