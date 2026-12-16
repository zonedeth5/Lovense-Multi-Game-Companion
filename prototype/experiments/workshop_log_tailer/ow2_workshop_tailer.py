"""Hypothesis H2: Overwatch 2 Workshop Inspector Log Tailer.

Reads user-owned Overwatch.log files (using shared-read/write access on Windows
so it works even while Overwatch.exe holds the log open) and parses strictly
whitelisted Workshop inspector markers:

    [HH:MM:SS] LMGC:EVENT:<event_type>:<confidence>

All unrelated lines and player names are ignored and never persisted. Events
are forwarded to the Companion's loopback API (POST /event with X-LMGC-Token).

Honest limitation: Standard Quick Play & Competitive do not run custom Workshop
scripts; this branch targets Custom Games, Workshop modes, and Aim Trainers.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

EVENT_RE = re.compile(r"^(?:\[\d{2}:\d{2}:\d{2}\]\s+)?LMGC:EVENT:([a-z][a-z0-9_]{0,31}):([0-9]*\.?[0-9]+)\s*$")
DEFAULT_API = "http://127.0.0.1:47821"


@dataclass(frozen=True)
class WorkshopEvent:
    event_type: str
    confidence: float


def default_log_candidates() -> list[Path]:
    home = Path.home()
    return [
        home / "OneDrive" / "Documents" / "Overwatch" / "Logs" / "Overwatch.log",
        home / "Documents" / "Overwatch" / "Logs" / "Overwatch.log",
    ]


def resolve_log_path(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if not p.is_file():
            raise FileNotFoundError(f"Log file not found: {p}")
        return p
    for cand in default_log_candidates():
        if cand.is_file():
            return cand
    raise FileNotFoundError("Overwatch.log not found in default Documents/OneDrive folders; pass --log <path>")


def parse_inspector_line(line: str) -> WorkshopEvent | None:
    """Strictly parse LMGC:EVENT:<type>:<conf>. Returns None for any other line (privacy-safe)."""
    m = EVENT_RE.match(line.strip())
    if not m:
        return None
    event_type = m.group(1)
    try:
        conf = float(m.group(2))
    except ValueError:
        return None
    if not (0.0 <= conf <= 1.0):
        return None
    return WorkshopEvent(event_type=event_type, confidence=conf)


class LogTailer:
    """Incremental file tailer handling truncation/rotation and shared Windows writes."""

    def __init__(self, path: Path, from_end: bool = True):
        self.path = Path(path)
        self.offset = self.path.stat().st_size if (from_end and self.path.exists()) else 0

    def poll_events(self) -> list[WorkshopEvent]:
        if not self.path.is_file():
            return []
        size = self.path.stat().st_size
        if size < self.offset:
            # File truncated or rotated by game launch.
            self.offset = 0
        if size == self.offset:
            return []
        events: list[WorkshopEvent] = []
        try:
            with self.path.open("r", encoding="utf-8", errors="replace") as fh:
                fh.seek(self.offset)
                chunk = fh.read()
                self.offset = fh.tell()
        except PermissionError:
            # Overwatch.exe may hold an exclusive file lock while running on Windows.
            return []
        for line in chunk.splitlines():
            ev = parse_inspector_line(line)
            if ev is not None:
                events.append(ev)
        return events


def post_event(api_url: str, token: str, ev: WorkshopEvent) -> str:
    payload = json.dumps(
        {"type": ev.event_type, "confidence": round(ev.confidence, 4), "source": "ow2-workshop-log"}
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{api_url.rstrip('/')}/event",
        data=payload,
        method="POST",
        headers={"X-LMGC-Token": token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=1.0) as resp:
        body = json.loads(resp.read().decode("utf-8") or "{}")
        return str(body.get("decision", "?"))


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Tail Overwatch 2 Workshop inspector log for LMGC events")
    p.add_argument("--log", help="Path to Overwatch.log")
    p.add_argument("--api", default=os.environ.get("LMGC_API", DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--once", action="store_true", help="Poll once from beginning (for read/smoke checks) and exit")
    p.add_argument("--dry-run", action="store_true", help="Print parsed LMGC markers without POSTing")
    p.add_argument("--interval", type=float, default=0.1, help="Poll interval seconds")
    args = p.parse_args(argv)

    log_path = resolve_log_path(args.log)
    if args.once:
        tailer = LogTailer(log_path, from_end=False)
        events = tailer.poll_events()
        print(f"Readable: {log_path} (bytes={tailer.offset}, lmgc_events={len(events)})")
        for ev in events:
            print(f"  {ev.event_type} ({ev.confidence:.2f})")
        return 0

    if not args.dry_run and not args.token:
        print("Error: set LMGC_TOKEN or pass --token (or use --dry-run)", file=sys.stderr)
        return 2

    tailer = LogTailer(log_path, from_end=True)
    print(f"Tailing {log_path} at offset {tailer.offset} (dry_run={args.dry_run})")
    while True:
        for ev in tailer.poll_events():
            if args.dry_run:
                print(f"[dry-run] {ev.event_type} ({ev.confidence:.2f})")
            else:
                try:
                    print(f"{ev.event_type} -> {post_event(args.api, args.token, ev)}")
                except Exception as exc:
                    print(f"API error: {exc}", file=sys.stderr)
        time.sleep(max(0.02, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
