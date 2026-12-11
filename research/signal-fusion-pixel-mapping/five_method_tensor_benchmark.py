#!/usr/bin/env python3
"""Five-way offline tensor-fusion proxy benchmark; synthetic only, no I/O."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import secrets
from collections import defaultdict
from typing import Callable

WEIGHTS = {"screen": 0.45, "audio": 0.25, "video": 0.20, "telemetry": 0.10}
EVENTS = ("event_A", "event_B", "event_C")
GAMES = ("overwatch_2", "fortnite_zero_build")
METHODS = (
    "weighted_common",
    "outer_product_interaction",
    "tucker_low_rank_proxy",
    "cp_rank1_consensus",
    "coupled_shared_private",
)


def common_modalities(evidence: dict[str, dict[str, float | None]]) -> list[str]:
    """Intersection of valid present modalities across all candidate events."""
    sets = []
    for values in evidence.values():
        sets.append({m for m, x in values.items() if x is not None})
    return sorted(set.intersection(*sets)) if sets else []


def _bounded(x: float) -> float:
    return max(0.0, min(1.0, x))


def score_candidates(evidence: dict[str, dict[str, float | None]], method: str) -> dict[str, float]:
    modalities = common_modalities(evidence)
    if not modalities:
        return {}
    wsum = sum(WEIGHTS[m] for m in modalities)
    if wsum <= 0:
        return {}
    output = {}
    for event, values in evidence.items():
        xs = [float(values[m]) for m in modalities]
        ws = [WEIGHTS[m] for m in modalities]
        weighted = sum(w * x for w, x in zip(ws, xs)) / wsum
        if method == "weighted_common":
            score = weighted
        elif method == "outer_product_interaction":
            # Explicit low-order contraction of the augmented outer product:
            # main effects plus pairwise products. Fixed coefficients are a
            # transparent proxy, not learned Tensor Fusion Network weights.
            pair_terms = [(ws[i] * ws[j], xs[i] * xs[j])
                          for i in range(len(xs)) for j in range(i + 1, len(xs))]
            pair_den = sum(w for w, _ in pair_terms)
            pair = sum(w * x for w, x in pair_terms) / pair_den if pair_den else weighted
            score = 0.65 * weighted + 0.35 * pair
        elif method == "tucker_low_rank_proxy":
            # Three-coordinate modality feature [x, x^2, 1-x] is compressed
            # to two latent coordinates and reconstructed by a fixed core.
            # This is a deterministic rank-2 bottleneck proxy, not trained TD.
            latent_1 = sum(w * x for w, x in zip(ws, xs)) / wsum
            latent_2 = sum(w * (x * x) for w, x in zip(ws, xs)) / wsum
            reconstructed = 0.75 * latent_1 + 0.25 * math.sqrt(max(0.0, latent_2))
            score = reconstructed
        elif method == "cp_rank1_consensus":
            # Rank-one multiplicative consensus (weighted geometric mean).
            # It penalizes a weak modality more than additive fusion.
            eps = 1e-9
            score = math.exp(sum((w / wsum) * math.log(max(eps, x)) for w, x in zip(ws, xs)))
        elif method == "coupled_shared_private":
            # Shared latent component plus modality-private residual. The
            # shared component is the weighted mean; private component is
            # weighted dispersion from it. The fixed coefficient is a proxy.
            dispersion = sum(w * abs(x - weighted) for w, x in zip(ws, xs)) / wsum
            score = _bounded(weighted + 0.20 * (1.0 - dispersion) * (weighted - 0.5))
        else:
            raise ValueError(f"unknown method: {method}")
        output[event] = _bounded(score)
    return output


def decide(scores: dict[str, float], minimum_score: float = 0.60,
           minimum_margin: float = 0.08) -> str | None:
    if not scores:
        return None
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    top_event, top = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0.0
    if top < minimum_score or top - second < minimum_margin:
        return None
    return top_event


def _derive_seed(salt: bytes, case_id: str) -> int:
    digest = hashlib.sha256(salt + b"|" + case_id.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def generate_case(salt: bytes, game: str, scenario: str, index: int) -> dict:
    case_id = f"{game}:{scenario}:{index:05d}"
    rng = random.Random(_derive_seed(salt, case_id))
    truth = EVENTS[index % len(EVENTS)]
    evidence = {event: {} for event in EVENTS}
    signal = rng.uniform(0.76, 0.96)
    distractor = rng.uniform(0.04, 0.34)
    shared_visual_noise = rng.uniform(-0.12, 0.12)

    for event in EVENTS:
        is_truth = event == truth
        base = signal if is_truth else distractor
        # Screen and video share a latent visual component to model source
        # dependence; agreement is not independent confirmation.
        visual = _bounded(base + shared_visual_noise + rng.uniform(-0.04, 0.04))
        audio = _bounded(base + rng.uniform(-0.16, 0.16))
        telemetry = _bounded(base + rng.uniform(-0.10, 0.10))
        evidence[event] = {
            "screen": visual,
            "audio": audio,
            "video": _bounded(visual + rng.uniform(-0.025, 0.025)),
            "telemetry": telemetry,
        }

    if scenario == "missing":
        for event in EVENTS:
            for modality in ("audio", "video", "telemetry"):
                if rng.random() < 0.65:
                    evidence[event][modality] = None
    elif scenario == "noise":
        for event in EVENTS:
            for modality in WEIGHTS:
                if rng.random() < 0.35:
                    evidence[event][modality] = _bounded(rng.random())
    elif scenario == "contradiction":
        for event in EVENTS:
            evidence[event]["audio"] = _bounded(1.0 - evidence[event]["audio"])
    elif scenario == "stale":
        # Stale input is represented as unavailable rather than silently
        # accepted. Timestamp-age semantics require a later explicit schema.
        for event in EVENTS:
            evidence[event]["telemetry"] = None
            evidence[event]["video"] = None
    elif scenario == "domain_shift":
        for event in EVENTS:
            for modality in WEIGHTS:
                if evidence[event][modality] is not None:
                    evidence[event][modality] = _bounded(
                        0.5 + 0.65 * (evidence[event][modality] - 0.5) +
                        rng.uniform(-0.08, 0.08)
                    )
    elif scenario != "nominal":
        raise ValueError(f"unknown scenario: {scenario}")

    return {"case_id": case_id, "game": game, "scenario": scenario,
            "truth": truth, "evidence": evidence}


def evaluate(salt_hex: str, cases_per_scenario: int = 100) -> dict:
    salt = bytes.fromhex(salt_hex)
    if len(salt) < 16:
        raise ValueError("salt must contain at least 16 bytes (32 hex characters)")
    commitment = hashlib.sha256(salt).hexdigest()
    scenarios = ("nominal", "missing", "noise", "contradiction", "stale", "domain_shift")
    totals = {method: defaultdict(int) for method in METHODS}
    raw = []
    for game in GAMES:
        for scenario in scenarios:
            for i in range(cases_per_scenario):
                case = generate_case(salt, game, scenario, i)
                for method in METHODS:
                    scores = score_candidates(case["evidence"], method)
                    predicted = decide(scores)
                    correct = predicted == case["truth"]
                    record = {
                        "case_id": case["case_id"], "game": game,
                        "scenario": scenario, "method": method,
                        "truth": case["truth"], "predicted": predicted,
                        "accepted": predicted is not None, "correct_accepted": bool(correct),
                        "common_modalities": common_modalities(case["evidence"]),
                    }
                    raw.append(record)
                    t = totals[method]
                    t["cases"] += 1
                    t["accepted"] += int(predicted is not None)
                    t["abstained"] += int(predicted is None)
                    t["correct_accepted"] += int(correct)
                    t["wrong_accepted"] += int(predicted is not None and not correct)
                    t[f"{game}:{scenario}:cases"] += 1
                    t[f"{game}:{scenario}:accepted"] += int(predicted is not None)
                    t[f"{game}:{scenario}:correct"] += int(correct)
                    t[f"{game}:{scenario}:wrong"] += int(predicted is not None and not correct)
    return {
        "evidence_class": "SIMULATION",
        "salt_commitment_sha256": commitment,
        "salt_revealed_hex": salt_hex,
        "generator": "five_method_tensor_benchmark.py:v1",
        "cases_per_game_scenario": cases_per_scenario,
        "methods": {m: dict(totals[m]) for m in METHODS},
        "raw_case_results": raw,
        "limitations": [
            "Synthetic generated scores are not real game observations.",
            "The tensor approaches are structural proxies, not reproductions of trained paper architectures.",
            "Shared screen/video generation is a simple dependence stressor, not an estimated real correlation model.",
            "No latency, calibration, permission, or gameplay performance claim is established.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--salt", help="hex salt; publish its SHA-256 commitment before running")
    parser.add_argument("--commit-only", action="store_true",
                        help="print only the commitment for a supplied salt")
    parser.add_argument("--cases-per-scenario", type=int, default=100)
    parser.add_argument("--output", default="-", help="JSON output path, or - for stdout")
    args = parser.parse_args()
    salt_hex = args.salt or secrets.token_hex(32)
    salt = bytes.fromhex(salt_hex)
    if len(salt) < 16:
        parser.error("--salt must encode at least 16 bytes")
    commitment = hashlib.sha256(salt).hexdigest()
    if args.commit_only:
        print(json.dumps({"salt_commitment_sha256": commitment}, indent=2))
        return
    result = evaluate(salt_hex, args.cases_per_scenario)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output == "-":
        print(rendered)
    else:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")


if __name__ == "__main__":
    main()
