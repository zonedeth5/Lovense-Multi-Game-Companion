# Experiment H2: Overwatch 2 Workshop Inspector Log Tailer

Zero-vision, zero-false-positive telemetry for **Custom Games / Workshop modes / Aim Trainers**:
- Paste `workshop_rule_snippet.ow` into a Custom Game Workshop.
- Run `ow2_workshop_tailer.py` while `LMGC.exe` is running.
- Uses non-blocking incremental tailing and catches Windows `PermissionError` gracefully.
- **Empirical Windows finding (`2026-12-16`)**: On this host, running `Overwatch.exe` held `Overwatch.log` with an exclusive sharing lock (`PermissionError: [Errno 13]`), blocking live reads during active gameplay. Thus H2 is suitable only for post-match/unlocked logs or future Workshop exports, making screen/audio hypotheses (**H1, H3, H4, H5**) the viable live telemetry paths.
- **Limitation**: Standard Quick Play / Competitive matches cannot load custom Workshop rules.
