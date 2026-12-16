"""
Reference client for the project's own deep-learning screen model.

Your model process does inference however it likes (PyTorch / ONNX Runtime / DirectML) and just
POSTs events to the companion's loopback API. The companion owns ALL safety logic (arming,
caps, cooldown, dedupe, E-stop), so the model never talks to the toy directly.

Usage:
    set LMGC_TOKEN=<token from the Integrations tab>
    python lmgc_client.py elimination 0.93          # one-off test
Or import and call send_event() from your inference loop.
"""
import json
import os
import sys
import urllib.request

API = os.environ.get("LMGC_API", "http://127.0.0.1:47821")
TOKEN = os.environ.get("LMGC_TOKEN", "")


def _post(path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload is not None else b""
    req = urllib.request.Request(API + path, data=data, method="POST",
                                 headers={"X-LMGC-Token": TOKEN, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1.0) as r:
        return json.loads(r.read() or b"{}")


def send_event(event_type: str, confidence: float, source: str = "dl-model") -> str:
    """Returns the Governor decision, e.g. ACCEPTED, DISARMED, COOLDOWN, LOW_CONFIDENCE."""
    return _post("/event", {"type": event_type, "confidence": float(confidence), "source": source}).get("decision", "?")


def emergency_stop() -> None:
    _post("/estop")


class RisingEdge:
    """Turn per-frame class probabilities into single events (fire once per appearance)."""

    def __init__(self, on: float = 0.85, off: float = 0.5):
        self.on, self.off, self.latched = on, off, False

    def update(self, p: float) -> bool:
        if self.latched:
            if p < self.off:
                self.latched = False
            return False
        if p >= self.on:
            self.latched = True
            return True
        return False


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("set LMGC_TOKEN first (Integrations tab -> Copy token)")
    print(send_event(sys.argv[1] if len(sys.argv) > 1 else "test", float(sys.argv[2]) if len(sys.argv) > 2 else 1.0))
