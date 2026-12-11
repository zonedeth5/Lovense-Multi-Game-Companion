#!/usr/bin/env python3
"""Deterministic offline signal-fusion simulator; never performs pixel/device I/O."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Mapping


WEIGHTS = {
    "screen": 0.45,
    "audio": 0.25,
    "video": 0.20,
    "telemetry": 0.10,
}
PALETTE = {
    "combat_alert": (255, 48, 32),
    "objective_event": (32, 160, 255),
    "success_event": (48, 220, 96),
    "unknown": (96, 96, 96),
}
MIN_COVERAGE = 0.40
MIN_SCORE = 0.70
MIN_MARGIN = 0.15


@dataclass(frozen=True)
class Decision:
    accepted: bool
    event: str
    confidence: float
    coverage: float
    margin: float
    rgb: tuple[int, int, int]
    reason: str


def _valid_score(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and 0.0 <= value <= 1.0


def infer(evidence: Mapping[str, Mapping[str, float | None]]) -> Decision:
    """Fuse per-event modality scores; missing/invalid inputs fail closed."""
    if not isinstance(evidence, Mapping) or not evidence:
        return Decision(False, "unknown", 0.0, 0.0, 0.0, PALETTE["unknown"], "no_event_candidates")

    present: set[str] = set()
    for scores in evidence.values():
        if not isinstance(scores, Mapping):
            return Decision(False, "unknown", 0.0, 0.0, 0.0, PALETTE["unknown"], "invalid_modality_map")
        for modality, value in scores.items():
            if modality not in WEIGHTS:
                return Decision(False, "unknown", 0.0, 0.0, 0.0, PALETTE["unknown"], "unknown_modality")
            if value is not None:
                if not _valid_score(value):
                    return Decision(False, "unknown", 0.0, 0.0, 0.0, PALETTE["unknown"], "invalid_score")
                present.add(modality)
    coverage = sum(WEIGHTS[m] for m in present)
    if coverage < MIN_COVERAGE:
        return Decision(False, "unknown", 0.0, coverage, 0.0, PALETTE["unknown"], "insufficient_coverage")

    scores_by_event: dict[str, float] = {}
    for event, scores in evidence.items():
        if not isinstance(event, str) or not event:
            return Decision(False, "unknown", 0.0, coverage, 0.0, PALETTE["unknown"], "invalid_event_id")
        weighted = [(WEIGHTS[m] * value, WEIGHTS[m]) for m, value in scores.items() if value is not None]
        denominator = sum(weight for _, weight in weighted)
        if denominator > 0:
            scores_by_event[event] = sum(value for value, _ in weighted) / denominator
    if not scores_by_event:
        return Decision(False, "unknown", 0.0, coverage, 0.0, PALETTE["unknown"], "no_scored_candidates")

    ranked = sorted(scores_by_event.items(), key=lambda item: (-item[1], item[0]))
    event, confidence = ranked[0]
    runner_up = ranked[1][1] if len(ranked) > 1 else 0.0
    margin = confidence - runner_up
    if confidence < MIN_SCORE:
        return Decision(False, "unknown", confidence, coverage, margin, PALETTE["unknown"], "score_below_threshold")
    if margin < MIN_MARGIN:
        return Decision(False, "unknown", confidence, coverage, margin, PALETTE["unknown"], "ambiguous_margin")
    if event not in PALETTE or event == 'unknown':
        return Decision(False, "unknown", confidence, coverage, margin, PALETTE["unknown"], "unmapped_event")
    rgb = tuple(max(0, min(255, round(channel * confidence))) for channel in PALETTE[event])
    return Decision(True, event, confidence, coverage, margin, rgb, "accepted_synthetic_hypothesis")


FIXTURES = [
    {
        "profile": "overwatch_2",
        "truth": "combat_alert",
        "evidence": {"combat_alert": {"screen": 0.92, "audio": 0.86, "video": 0.90}, "objective_event": {"screen": 0.12, "audio": 0.10, "video": 0.08}},
    },
    {
        "profile": "overwatch_2",
        "truth": "objective_event",
        "evidence": {"combat_alert": {"screen": 0.10, "audio": 0.20}, "objective_event": {"screen": 0.91, "audio": 0.84}},
    },
    {
        "profile": "overwatch_2",
        "truth": "success_event",
        "evidence": {"success_event": {"screen": 0.88, "video": 0.92}, "combat_alert": {"screen": 0.12, "video": 0.08}},
    },
    {
        "profile": "fortnite_zero_build",
        "truth": "combat_alert",
        "evidence": {"combat_alert": {"screen": 0.72, "audio": 0.30}, "objective_event": {"screen": 0.68, "audio": 0.32}},
    },
    {
        "profile": "fortnite_zero_build",
        "truth": "objective_event",
        "evidence": {"objective_event": {"screen": 0.93}, "combat_alert": {"screen": 0.08}},
    },
    {
        "profile": "fortnite_zero_build",
        "truth": "combat_alert",
        "evidence": {"combat_alert": {"screen": 0.95, "audio": 0.92}, "success_event": {"screen": 0.05, "audio": 0.08}},
    },
]


def run_simulation() -> dict[str, int]:
    counts = {'cases': 0, 'accepted': 0, 'abstained': 0, 'correct_accepted': 0, 'wrong_accepted': 0}
    for case in FIXTURES:
        decision = infer(case['evidence'])
        counts['cases'] += 1
        if not decision.accepted:
            counts['abstained'] += 1
        else:
            counts['accepted'] += 1
            if decision.event == case['truth']:
                counts['correct_accepted'] += 1
            else:
                counts['wrong_accepted'] += 1
        print(f"profile={case['profile']} truth={case['truth']} predicted={decision.event} accepted={decision.accepted} confidence={decision.confidence:.3f} coverage={decision.coverage:.2f} rgb={decision.rgb} reason={decision.reason}")
    return counts


if __name__ == '__main__':
    result = run_simulation()
    print('SYNTHETIC_COUNTS', result)
    print('Evidence class: SIMULATION; fixture set is illustrative and not representative gameplay data.')