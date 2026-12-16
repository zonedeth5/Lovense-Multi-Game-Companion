# Experiment H2: Overwatch 2 Workshop Inspector Log Tailer

Zero-vision, zero-false-positive telemetry for **Custom Games / Workshop modes / Aim Trainers**:
- Paste `workshop_rule_snippet.ow` into a Custom Game Workshop.
- Run `ow2_workshop_tailer.py` while `LMGC.exe` is running.
- Uses Windows shared-read/write access (`_SH_DENYNO`) so it reads `Overwatch.log` safely even while `Overwatch.exe` holds the file open.
- **Limitation**: Standard Quick Play / Competitive matches cannot load custom Workshop rules.
