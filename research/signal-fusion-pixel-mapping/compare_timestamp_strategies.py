#!/usr/bin/env python3
"""Paired synthetic comparison of asynchronous timestamp alignment strategies.

Offline only. Offsets, drift and transport delays are generated fixtures, not
measurements of either game's clocks or any real capture/provider.
"""
from __future__ import annotations
import argparse, hashlib, json, math, random, statistics
from collections import defaultdict

GAMES = ("overwatch_2", "fortnite_zero_build")
SCENARIOS = ("nominal", "jitter", "offset_drift", "bursty_transport", "ambiguous_nearby")
METHODS = ("arrival_time_only", "fixed_offset", "uncertainty_bounded_window")
TOLERANCE = 0.035
CALIBRATION_N = 24


def seed_for(salt: bytes, case_id: str) -> int:
    return int.from_bytes(hashlib.sha256(salt + b"|" + case_id.encode()).digest()[:8], "big")


def median_abs(values):
    return statistics.median(abs(x) for x in values) if values else 0.0


def generate_case(rng, game, scenario, index):
    # Distinct game profiles are intentionally not pooled at generation time.
    profile = {
        "overwatch_2": {"offset_a": 0.115, "offset_b": -0.072, "drift": 0.004},
        "fortnite_zero_build": {"offset_a": -0.083, "offset_b": 0.164, "drift": 0.009},
    }[game]
    offset_a, offset_b = profile["offset_a"], profile["offset_b"]
    if scenario == "offset_drift":
        offset_a += rng.uniform(-0.055, 0.055)
        offset_b += rng.uniform(-0.055, 0.055)
    drift = profile["drift"] if scenario in ("offset_drift", "bursty_transport") else 0.001
    base = 10.0 + index * 0.7
    events = []
    for j in range(4):
        event_id = f"e{j}"
        true_t = base + j * 0.19
        if scenario == "ambiguous_nearby" and j == 2:
            true_t = base + 0.19 + 0.012
        jitter_scale = 0.008 if scenario == "jitter" else 0.002
        ta = true_t + offset_a + rng.gauss(0, jitter_scale) + rng.uniform(-drift, drift)
        tb = true_t + offset_b + rng.gauss(0, jitter_scale) + rng.uniform(-drift, drift)
        da = rng.uniform(0.005, 0.045)
        db = rng.uniform(0.005, 0.045)
        if scenario == "bursty_transport":
            da += rng.choice([0.0, 0.0, 0.09, 0.18])
            db += rng.choice([0.0, 0.0, 0.09, 0.18])
        events.append({"id": event_id, "true": true_t, "a": ta, "b": tb,
                       "arrival_a": ta + da, "arrival_b": tb + db})
    # Separate calibration pairs: known same-event pairs, never evaluation cases.
    calibration = []
    for _ in range(CALIBRATION_N):
        calibration.append((offset_a + rng.gauss(0, 0.006), offset_b + rng.gauss(0, 0.006)))
    return {"game": game, "scenario": scenario, "case_id": f"{game}:{scenario}:{index:04d}",
            "events": events, "calibration": calibration,
            "true_offsets": [offset_a, offset_b]}


def estimate(calibration):
    a = statistics.median(x for x, _ in calibration)
    b = statistics.median(y for _, y in calibration)
    ua = max(0.006, 2.5 * median_abs([x-a for x, _ in calibration]))
    ub = max(0.006, 2.5 * median_abs([y-b for _, y in calibration]))
    return (a, b), (ua, ub)


def align(case, method):
    events = case["events"]
    (oa, ob), (ua, ub) = estimate(case["calibration"])
    candidates = []
    for a in events:
        for b in events:
            if method == "arrival_time_only":
                xa, xb, radius = a["arrival_a"], b["arrival_b"], TOLERANCE
            elif method == "fixed_offset":
                xa, xb, radius = a["a"] - oa, b["b"] - ob, TOLERANCE
            else:
                xa, xb = a["a"] - oa, b["b"] - ob
                radius = TOLERANCE + ua + ub
            distance = abs(xa - xb)
            if distance <= radius:
                # For window strategy, interval overlap can be non-unique.
                candidates.append((distance, a["id"], b["id"], xa, xb, radius))
    candidates.sort()
    used_a, used_b, selected = set(), set(), []
    ambiguous = False
    for candidate in candidates:
        _, aid, bid, *_ = candidate
        if aid in used_a or bid in used_b:
            continue
        # If two different partners are effectively tied, abstain on this case.
        alternatives = [x for x in candidates if x[1] == aid or x[2] == bid]
        if method == "uncertainty_bounded_window" and len(alternatives) > 1:
            d0 = alternatives[0][0]
            if sum(abs(x[0]-d0) <= 0.004 for x in alternatives) > 1:
                ambiguous = True
                continue
        selected.append(candidate)
        used_a.add(aid); used_b.add(bid)
    correct = sum(1 for x in selected if x[1] == x[2])
    wrong = len(selected) - correct
    truth_n = len(events)
    return {"matched": len(selected), "correct": correct, "wrong": wrong,
            "missed": truth_n-correct, "precision": correct/len(selected) if selected else None,
            "recall": correct/truth_n, "ambiguous_case": ambiguous,
            "pairs": [{"a": x[1], "b": x[2], "distance": x[0], "limit": x[5]} for x in selected]}


def run(salt_hex, cases_per_stratum=80):
    salt = bytes.fromhex(salt_hex)
    if len(salt) < 16: raise ValueError("salt must be at least 16 bytes")
    raw, aggregates = [], {m: defaultdict(int) for m in METHODS}
    for game in GAMES:
        for scenario in SCENARIOS:
            for i in range(cases_per_stratum):
                case_id = f"{game}:{scenario}:{i:04d}"
                case = generate_case(random.Random(seed_for(salt, case_id)), game, scenario, i)
                outputs = {m: align(case, m) for m in METHODS}
                for method, result in outputs.items():
                    record = {"case_id": case_id, "game": game, "scenario": scenario,
                              "method": method, **result}
                    raw.append(record)
                    agg = aggregates[method]
                    for key in ("matched", "correct", "wrong", "missed"):
                        agg[key] += result[key]
                    agg["cases"] += 1
                    agg[f"{game}:{scenario}:wrong"] += result["wrong"]
                    agg[f"{game}:{scenario}:missed"] += result["missed"]
                # Paired per-case outcome deltas are retained, not just pooled totals.
                for method in METHODS[1:]:
                    raw.append({"case_id": case_id, "game": game, "scenario": scenario,
                                "method": method, "paired_vs_arrival": {
                                    "correct_delta": outputs[method]["correct"]-outputs["arrival_time_only"]["correct"],
                                    "wrong_delta": outputs[method]["wrong"]-outputs["arrival_time_only"]["wrong"],
                                    "missed_delta": outputs[method]["missed"]-outputs["arrival_time_only"]["missed"]}})
    summary = {}
    for m, a in aggregates.items():
        summary[m] = dict(a)
        summary[m]["precision"] = a["correct"]/a["matched"] if a["matched"] else None
        summary[m]["recall"] = a["correct"]/(a["correct"]+a["missed"]) if a["correct"]+a["missed"] else None
    return {"evidence_class":"SIMULATION", "salt_commitment_sha256":hashlib.sha256(salt).hexdigest(),
            "salt_revealed_hex":salt_hex, "cases_per_game_scenario":cases_per_stratum,
            "games":list(GAMES), "scenarios":list(SCENARIOS), "methods":summary,
            "raw_case_results":raw,
            "limitations":["Synthetic clocks and transport delays only; no real clock calibration.",
             "Calibration pairs are generated from known synthetic offsets, not real observations.",
             "Game strata are separate synthetic parameter profiles, not game-specific telemetry semantics.",
             "Precision/recall are fixture metrics, not field performance or probability calibration."]}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--salt", required=True, help="hex salt; publish SHA-256 commitment before run")
    p.add_argument("--cases-per-stratum", type=int, default=80)
    p.add_argument("--output", default="-")
    args=p.parse_args()
    if args.cases_per_stratum < 1: p.error("--cases-per-stratum must be positive")
    result=run(args.salt,args.cases_per_stratum)
    text=json.dumps(result,indent=2,sort_keys=True)
    if args.output=="-": print(text)
    else:
        with open(args.output,"w",encoding="utf-8") as f: f.write(text+"\\n")

if __name__=="__main__": main()
