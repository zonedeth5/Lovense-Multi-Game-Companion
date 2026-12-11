# Synthetic Signal Fusion → Pixel-Color Mapping

Status: **RESEARCH_ONLY / SYNTHETIC / NOT FOR LIVE ACTUATION**

This branch isolates a testable mathematical model for combining permitted offline observations into a normalized event hypothesis and proposed RGB color value. It is not connected to the Lovense bridge, game processes, graphics drivers, screen capture, microphones, or lighting hardware.

## Scope
- Game profiles: Overwatch 2 and Fortnite Battle Royale Zero Build only.
- Inputs represented by fixtures: screen-derived features, external-audio features, offline-video features, and explicitly documented/read-only telemetry features.
- A driver feature means documented, user-accessible read-only telemetry only. No hooking, injection, interception, or modification of a graphics driver.
- Output is a data record containing an event hypothesis, confidence, and RGB tuple. The simulator does not write display pixels or device pixels.

## Mathematical model
For candidate event e, modality m, evidence score x[e,m] in [0,1], and modality weight w[m] >= 0:

    s[e] = sum(w[m] * x[e,m] for present m) / sum(w[m] for present m)

Missing modalities are excluded from numerator and denominator; they are not negative evidence. Configured weights: screen 0.45, audio 0.25, offline-video 0.20, documented telemetry 0.10.

Coverage c is the sum of configured weights for present modalities. The model abstains unless coverage >= 0.40, best score >= 0.70, and margin over runner-up >= 0.15. These are initial synthetic policy parameters, not empirically calibrated thresholds. Invalid, non-finite, or out-of-range values cause abstention. A tie abstains.

If accepted, the event maps to a fixed RGB palette. Intensity is scaled by confidence and bounded to [0,255]. This is only a proposed color record; no physical output occurs.

## Evidence and limitations
- Model definition: DEFINITION.
- Equations and normalization: DERIVATION.
- Fixture outcomes: SIMULATION, once executed.
- Real-world accuracy, latency, calibration, robustness, and publisher permission: NOT_ESTABLISHED.
- No training data, real gameplay recordings, user captures, account data, or proprietary game assets are included.
- The model assumes per-event modality evidence scores already exist. Feature extraction and ground-truth annotation are separate future tasks.
- A confidence score is not a probability until calibrated against representative held-out data.
- Screen/audio/video correlation can duplicate evidence; weighted averaging does not solve correlated-modality overconfidence.
- Driver telemetry may be unavailable or prohibited for a given source. Its presence in this schema does not imply availability or permission.
- Game-specific event vocabularies must be independently defined and policy-reviewed. Shared mathematics does not prove the two games expose equivalent events.

## Run
    python3 simulator.py
    python3 -m unittest -v

No third-party packages are required. Tests are deterministic and offline.

## Promotion gate
1. Exact reproducibility of simulator and tests.
2. Fixed, versioned synthetic fixtures with raw case outputs.
3. Baseline comparison and adversarial cases: missing modalities, correlated signals, noise, ties, stale inputs, and domain shift.
4. Report raw confusion counts, precision, recall, F1, false-positive rate, abstention rate, and uncertainty.
5. Retain SIMULATION status; no simulation-only claim may be called empirically verified.
6. Separate Overwatch 2 and Fortnite Zero Build policy assessments before live-use consideration.
7. A distinct user-approved joint confirmation gate before any live integration or device output.

## Branch isolation
This branch is based on community-development. Nothing here changes the production branch, scheduler, permissions, bridge, or device behavior.