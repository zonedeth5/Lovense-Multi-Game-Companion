#!/usr/bin/env python3
"""Read-only Overwolf public GEP health probe for Overwatch ID 10844.

This probe requests one fixed public HTTPS status URL. It does not inspect local
processes, launch a game/client, authenticate, subscribe to GEP, or contact a
Lovense bridge/device. Output is evidence of the public endpoint response only.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

GAME_ID = 10844
ENDPOINT = "https://game-events-status.overwolf.com/10844_prod.json"
MAX_BYTES = 1_000_000
TIMEOUT_SECONDS = 8


def parse_status_payload(payload: object) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    game_id = payload.get("game_id")
    if game_id != GAME_ID:
        raise ValueError(f"Expected game_id {GAME_ID}; received {game_id!r}")
    state = payload.get("state")
    if not isinstance(state, int) or isinstance(state, bool) or state not in (0, 1, 2, 3):
        raise ValueError(f"Unexpected overall state: {state!r}")
    features = payload.get("features", [])
    if not isinstance(features, list):
        raise ValueError("Expected features to be a JSON array")
    normalized = []
    for feature in features:
        if not isinstance(feature, dict):
            raise ValueError("Feature entry is not a JSON object")
        name = feature.get("name")
        feature_state = feature.get("state")
        if not isinstance(name, str) or not isinstance(feature_state, int) or isinstance(feature_state, bool) or feature_state not in (0, 1, 2, 3):
            raise ValueError("Feature entry has invalid name/state")
        keys = feature.get("keys", [])
        if not isinstance(keys, list):
            raise ValueError(f"Feature {name!r} keys must be an array")
        normalized_keys = []
        for key in keys:
            if not isinstance(key, dict):
                raise ValueError(f"Feature {name!r} contains a non-object key")
            key_name = key.get("name")
            key_state = key.get("state")
            if not isinstance(key_name, str) or not isinstance(key_state, int) or isinstance(key_state, bool) or key_state not in (0, 1, 2, 3):
                raise ValueError(f"Feature {name!r} contains an invalid key entry")
            normalized_keys.append({"name": key_name, "state": key_state})
        normalized.append({"name": name, "state": feature_state, "keys": normalized_keys})
    return {
        "game_id": game_id,
        "state": state,
        "maintenance_msg": payload.get("maintenance_msg"),
        "disabled": payload.get("disabled"),
        "features": normalized,
        "raw_payload": payload,
    }


def fetch_status() -> dict:
    requested_at = datetime.now(timezone.utc).isoformat()
    request = Request(ENDPOINT, headers={"Accept": "application/json", "User-Agent": "OW2-GEP-Status-Probe/1.0"})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status_code = response.status
            body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError(f"Response exceeded {MAX_BYTES} byte safety limit")
        if status_code != 200:
            raise RuntimeError(f"HTTP status {status_code}")
        payload = json.loads(body.decode("utf-8"))
        parsed = parse_status_payload(payload)
        return {
            "retrieved_at_utc": requested_at,
            "endpoint": ENDPOINT,
            "http_status": status_code,
            "result": "RESPONSE_RECEIVED",
            **parsed,
            "interpretation": "Public provider status only; does not prove local client mapping, event delivery, policy authorization, or bridge/device compatibility.",
        }
    except HTTPError as exc:
        return {"retrieved_at_utc": requested_at, "endpoint": ENDPOINT, "http_status": exc.code, "result": "HTTP_ERROR", "error": str(exc)}
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
        return {"retrieved_at_utc": requested_at, "endpoint": ENDPOINT, "http_status": None, "result": "NOT_RETRIEVED_OR_INVALID", "error": f"{type(exc).__name__}: {exc}"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional output JSON path; default prints to stdout.")
    args = parser.parse_args()
    result = fetch_status()
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(rendered)
    return 0 if result["result"] == "RESPONSE_RECEIVED" else 2


if __name__ == "__main__":
    sys.exit(main())
