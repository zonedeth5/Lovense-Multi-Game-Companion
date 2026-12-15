# OW2 Read-only Dataset Audit

This folder contains the runnable source files. Download both `audit_dataset.py` and `run_windows.ps1` into the same local folder. The Python script is not hidden inside an archive.

## Requirements

- Python 3.10+
- Optional Pillow: `py -3 -m pip install Pillow`
- Windows PowerShell 5.1 or PowerShell 7

Without Pillow, SHA-256, annotation validation, and class/split counts still run. Image decoding, dimensions (except COCO dimensions present in JSON), and dHash are marked unavailable.

## Windows quick start

Open PowerShell in the folder containing both files:

```powershell
py -3 -m pip install Pillow
Set-ExecutionPolicy -Scope Process Bypass
.\run_windows.ps1 -InputPath 'D:\datasets\ow2-v4' -OutputPath 'D:\audit-output\ow2-v4'
```

COCO example:

```powershell
.\run_windows.ps1 -InputPath 'D:\datasets\ow2\annotations\instances_test.json' -OutputPath 'D:\audit-output\ow2-coco'
```

If the Python launcher `py` is unavailable, pass an explicit interpreter path:

```powershell
.\run_windows.ps1 -InputPath 'D:\datasets\ow2-v4' -OutputPath 'D:\audit-output\ow2-v4' -Python 'C:\Python312\python.exe'
```

## Output files

- `audit.json`: consolidated results and limitations.
- `report.md`: readable summary.
- `images.csv`: per-image split, dimensions, class presence/counts, SHA-256 and source group.
- `objects.csv`: normalized object geometry.
- `issues.csv`: missing labels/images, malformed annotations, unknown class IDs, invalid/out-of-bounds boxes and unreadable images.
- `perceptual_candidates.csv`: dHash near-match candidates. Human review required.
- `telemetry.json`: optional privacy-minimized summary, created only with `--telemetry`.

The output directory must be outside the input directory. The tool does not modify input files, delete candidates, train models, or upload media. Telemetry is opt-in and local-only; it contains aggregate counts plus per-run HMAC-SHA256 asset IDs. A fresh random 256-bit key is generated for each run and is not written to disk, so IDs cannot be joined across runs. The telemetry file excludes raw paths, content hashes, annotation details, and class names. This is pseudonymization/data minimization, not a guarantee that all surrounding audit outputs are anonymous; keep the full audit outputs local and review them before sharing. Each export/version is audited separately. Source groups are only read from an explicit manifest; they are never inferred.

## Optional privacy-minimized telemetry

```powershell
.\run_windows.ps1 -InputPath 'D:\datasets\ow2-v4' -OutputPath 'D:\audit-output\ow2-v4' -Telemetry
```

The equivalent Python flag is `--telemetry`. No network transfer occurs. Do not publish `audit.json`, CSV files, or full reports without reviewing them; those retain dataset paths and/or exact content hashes for local audit use.

## Optional manifest

```json
{
  "images": {
    "images/train/frame001.jpg": {"split": "train", "source_group": "recording_001"},
    "images/val/frame002.jpg": {"split": "val", "source_group": "recording_002"}
  }
}
```

Paths are relative to the YOLO input directory or the COCO JSON's parent directory.

## Draft provenance/label contract prototype

An isolated synthetic-only prototype is available at `validate_provenance_contract.py`. It validates the draft v0.1.0 nested envelope and emits a machine-readable report; it does not replace the dataset audit or perform temporal grouping. Run from this directory:

```powershell
py -3 validate_provenance_contract.py --offline --synthetic-only --report-json artifacts/provenance-report.json
```

The prototype is not a production schema. Its CI run does not verify Windows execution, real data, game/provider access, bridge behavior, or device operation.

## Draft semantic-state and lineage integrity prototype

An offline synthetic-only composition of the draft .a record validator and .b source-group audit is available at `validate_semantic_status.py`. Unknown, ambiguous, unreviewed, and rejected semantic states are retained but never promoted to positive event ground truth. Positive eligibility additionally requires a confirmed review, normalized label, evidence reference, valid .a envelope, and passing .b source-group audit. Parent references are document-local in this prototype; dangling, self, cyclic, duplicate, or provenance-conflicting lineage fails closed.

Run from this directory:

```powershell
py -3 validate_semantic_status.py --offline --synthetic-only --report-json artifacts/semantic-report.json
```

This is a draft structural/synthetic gate, not evidence that labels are factually correct. It does not infer semantic meaning or establish external evidence-reference truth.

## Source-group audit CLI

The .b source-group validator now implements the shared offline launcher contract. It loads only the committed synthetic smoke fixture by default, so it can be run from any working directory without relying on the caller's current path.

```powershell
py -3 validate_source_groups.py --offline --synthetic-only --report-json artifacts/source-group-report.json
```

The report preserves the validator's group/split conflicts, exact-byte duplicate conflicts, cross-version observations, warnings, and explicit non-claims about semantic duplicates and source independence. Exit code 0 means the synthetic fixture passed; 1 means the audit reported invalid data; 2 means the report could not be written. This CLI does not ingest private datasets or establish real-data validity.

## Tests

```powershell
py -3 -m unittest discover -s tests -v
py -3 -m py_compile audit_dataset.py validate_provenance_contract.py validate_source_groups.py validate_semantic_status.py
```

## Known limits

- dHash is a candidate screen, not DCT pHash and not proof of duplicate source recordings.
- The default dHash threshold is uncalibrated for Overwatch images.
- Pairwise dHash comparison is skipped above 5,000 decodable images; exact SHA-256 groups are still computed.
- Cross-version comparison, source-group inference, and dataset certification are not implemented.
- Training remains blocked until real annotations, class semantics, duplicate groups, and split/source independence are reviewed.

## TEMP-A temporal grouping POC (synthetic only)

`temporal_grouping.py` composes the existing provenance/source-group/semantic-lineage validators and applies fixed-gap connected components to reviewed, provenance-eligible observations. Version 0.1 supports integer `frame_index` only. It partitions by source group, timebase, source clock, and normalized label; joins adjacent observations when frame delta is at most `--max-gap-frames` (default 1); and emits a half-open observed-support interval `[onset_frame, offset_frame_exclusive)`. The interval is not a ground-truth event boundary.

Timestamp-only and mixed frame/timestamp records abstain. No frame-rate inference or conversion to milliseconds is performed. Member uncertainty and evidence/parent lineage are retained. Unknown, ambiguous, unreviewed, rejected, or otherwise ineligible records are not grouped.

Example from this directory:

```powershell
py -3 temporal_grouping.py --offline --synthetic-only --max-gap-frames 1 --report-json .\temporal-report.json
py -3 -m unittest discover -s tests -v
py -3 -m py_compile audit_dataset.py validate_provenance_contract.py validate_source_groups.py validate_semantic_status.py temporal_grouping.py tests/*.py
```

This is a synthetic proof of concept, not a production event grouper. Real clock calibration, frame-rate mapping, real-data accuracy, Windows execution, performance, and live integration are NOT_ESTABLISHED.


### f3/f4 integration tests

`tests/test_f3_f4_integration.py` exercises the composed provenance, source-group/split, semantic/lineage, and TEMP-A path with synthetic fixtures. It includes explicit fixed-gap false-merge and fragmentation counterexamples. These cases demonstrate that fixed-G grouping cannot establish event identity from frame proximity and label alone; they do not measure real-world error rates or event-level accuracy.

Run with the full synthetic suite:

```powershell
py -3 -m unittest discover -s tests -v
```

Latest exact test commit `b009a1186341a441ac6ad4ad798727005befc793`: GitHub Actions run 49467123752 / job 152278192652 passed 95/95 tests and Python compilation on Ubuntu / Python 3.12. Windows and real/private data remain NOT_RUN.

## Synthetic event-level evaluation

`evaluate_temporal_events.py` compares TEMP-A output intervals with explicitly authored synthetic ground-truth events. It reports one-to-one event precision/recall/F1 at a declared temporal-IoU threshold, mean IoU, absolute onset/offset errors in frames, unmatched IDs, and observation coverage/abstention separately.

Matching uses deterministic maximum-cardinality bipartite matching within identical source-group, timebase, source-clock, and normalized-label partitions. Candidate edges are considered in descending IoU order with stable identity tie-breaks. The objective maximizes match count subject to the IoU threshold; it does not claim a globally maximum sum of IoUs.

The evaluator preserves raw predictions and synthetic truth references. It does not infer event truth, frame rate, or milliseconds. False-events-per-minute is explicitly `NOT_COMPUTED_NO_VERIFIED_FRAME_RATE_MAPPING`; observation coverage is not an event-accuracy metric.

Example:

```powershell
py -3 evaluate_temporal_events.py --offline --synthetic-only --input-json .\fixtures\evaluation-case.json --min-iou 0.5 --report-json .\evaluation-report.json
```

The input JSON file is a caller-supplied synthetic fixture containing `grouping_report` and `ground_truth_events`. Each truth event uses `event_id`, `source_group_id`, `timebase`, `source_clock`, `normalized_label`, `start_frame`, and `end_frame_exclusive`. This is a synthetic evaluator contract, not a real-data performance result or production acceptance.

