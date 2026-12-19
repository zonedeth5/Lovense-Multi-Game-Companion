#!/usr/bin/env python3
"""Offline, fail-closed classifier for documented Fortnite Zero Build GEP signals.

One-click check:
    python poc/zero-build-profile-check/run_poc.py --self-test

No third-party packages, network, game, account, bridge, or device access.
"""
import argparse
import json
import sys
from pathlib import Path

FORTNITE_GEP_GAME_ID = 21216
NO_BUILD_PLAYLISTS = {
    "playlist_nobuildbr_solo",
    "playlist_nobuildbr_squad",
}


def classify(observations):
    """Return ZERO_BUILD, BUILD, or UNKNOWN from flat documented GEP records."""
    if isinstance(observations, dict):
        observations = observations.get("observations", [observations])
    if not isinstance(observations, list) or not observations:
        return "UNKNOWN"
    if any(
        not isinstance(item, dict)
        or item.get("gameId") != FORTNITE_GEP_GAME_ID
        for item in observations
    ):
        return "UNKNOWN"

    signals = set()
    for item in observations:
        feature = str(item.get("feature", "")).lower()
        key = str(item.get("key", "")).lower()
        value = item.get("value")

        if feature == "game_info" and key == "build_mode":
            if isinstance(value, str) and value.strip().lower() == "zero":
                signals.add("ZERO_BUILD")
            elif isinstance(value, str) and value.strip().lower() == "build":
                signals.add("BUILD")
            else:
                signals.add("UNKNOWN_SIGNAL")

        if feature == "match" and key == "mode":
            if (
                isinstance(value, str)
                and value.strip().lower() in NO_BUILD_PLAYLISTS
            ):
                signals.add("ZERO_BUILD")

    if "UNKNOWN_SIGNAL" in signals:
        return "UNKNOWN"
    if "ZERO_BUILD" in signals and "BUILD" in signals:
        return "UNKNOWN"
    if "ZERO_BUILD" in signals:
        return "ZERO_BUILD"
    if "BUILD" in signals:
        return "BUILD"
    return "UNKNOWN"


FIXTURES = [
    (
        "explicit Zero build_mode",
        [{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Zero"}],
        "ZERO_BUILD",
    ),
    (
        "explicit Build build_mode",
        [{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Build"}],
        "BUILD",
    ),
    (
        "documented no-build playlist",
        [{"gameId": 21216, "feature": "match", "key": "mode", "value": "playlist_nobuildbr_squad"}],
        "ZERO_BUILD",
    ),
    (
        "generic solo mode abstains",
        [{"gameId": 21216, "feature": "match", "key": "mode", "value": "solo"}],
        "UNKNOWN",
    ),
    (
        "creative playlist abstains",
        [{"gameId": 21216, "feature": "match", "key": "mode", "value": "Playlist_Creative_LTM_PRO100"}],
        "UNKNOWN",
    ),
    (
        "conflicting explicit signals abstain",
        [
            {"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Build"},
            {"gameId": 21216, "feature": "match", "key": "mode", "value": "playlist_nobuildbr_squad"},
        ],
        "UNKNOWN",
    ),
    (
        "wrong game identity abstains",
        [{"gameId": 99999, "feature": "game_info", "key": "build_mode", "value": "Zero"}],
        "UNKNOWN",
    ),
    (
        "selection mnemonic alone abstains",
        [{"gameId": 21216, "feature": "game_info", "key": "title_mnemonic", "value": "set_nobuild_playlists"}],
        "UNKNOWN",
    ),
]


def self_test():
    failures = []
    for name, observations, expected in FIXTURES:
        actual = classify(observations)
        passed = actual == expected
        print(f"{'PASS' if passed else 'FAIL'}: {name}: {actual}")
        if not passed:
            failures.append(name)
    print(f"{len(FIXTURES) - len(failures)}/{len(FIXTURES)} fixtures passed")
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("input", nargs="?", help="JSON file; otherwise read JSON from stdin")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    print(classify(json.loads(raw)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
