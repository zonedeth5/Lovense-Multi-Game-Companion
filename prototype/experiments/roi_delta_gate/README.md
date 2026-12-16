# Experiment H5: ROI Structural Delta & dHash Pre-Filter Gate

Places a <0.5 ms mean-centered L1 + 64-bit dHash change detector in front of `OnnxKillfeedDetector`:
- Skips 640×640 ONNX inference when the top-right HUD band has not structurally changed (>80% compute reduction in idle match intervals).
- Uses zero-mean L1 so uniform translucent background brightness shifts do not waste inference calls.
- Forces a periodic heartbeat frame (`max_skip_frames=20`) so gradual animations cannot be missed.
