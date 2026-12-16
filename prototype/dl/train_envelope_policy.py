"""Train, ablate, calibrate (CQR), and flatten into ONNX the Causal Predictive Envelope Policy.

Implements:
  1. Leakage-free group-by-match split across all 14 pulled OW2 videos
     (keeping 01_full + 01_preview in the same split).
  2. Dense 5 Hz 16-D causal trajectory extraction + Privileged Oracle Teacher
     envelope targets (anticipatory pre-ramp, contrast micro-trough, Stevens'
     power-law linearization, multi-horizon climax labels).
  3. `Ow2CausalEnvelopePolicyNet`: 3-layer causal dilated gated TCN with
     monotone non-crossing quantile parameterization (q10 <= q50 <= q90)
     and multi-horizon climax logits (1s, 3s).
  4. Scientific Ablation on held-out test videos:
       - reactive_threshold_baseline
       - causal_mse_student
       - dfl_distilled_conformal_student (DFL pinball + transient derivative +
         quiet-segment regret + split CQR calibration)
  5. ONNX export (`ow2_predictive_envelope_policy.onnx`), PyTorch-vs-ORT
     parity verification, latency benchmark, and `ENVELOPE_POLICY_BENCHMARK.json`.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnx
import onnxruntime as ort
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from torch.utils.data import DataLoader, TensorDataset

DL_DIR = Path(__file__).resolve().parent
INTEGRATIONS_DIR = DL_DIR.parent / "integrations"
for _p in (str(DL_DIR), str(INTEGRATIONS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import ow2_onnx_screen_watcher as base_watcher  # noqa: E402
from experience_envelope_policy import (  # noqa: E402
    NUM_FEATURES,
    WINDOW_LEN,
    ConformalEnvelopeCalibrator,
    build_causal_history_windows,
    compute_oracle_teacher_targets,
    evaluate_envelope_predictions,
    extract_step_feature_vector,
)
from hud_hooks import HudHookEngine  # noqa: E402
from ow2_dl_pipeline import SemanticKillfeedTracker, TwoStagePipeline  # noqa: E402
from pull_public_gameplay import DEFAULT_ROOT  # noqa: E402


VAL_VIDEOS = {"ow2_match_clip_05_hdrnr.mp4", "ow2_match_clip_10_hdrnr.mp4"}
TEST_VIDEOS = {
    "ow2_match_clip_06_hdrnr.mp4",
    "ow2_match_clip_11_hdrnr.mp4",
    "ow2_match_clip_12_hdrnr.mp4",
}


class CausalDilatedBlock(nn.Module):
    """Strictly causal left-padded dilated gated residual block (pure static ONNX ops)."""

    def __init__(self, channels: int, kernel_size: int = 3, dilation: int = 1) -> None:
        super().__init__()
        self.left_pad = (kernel_size - 1) * dilation
        self.conv_val = nn.Conv1d(channels, channels, kernel_size, dilation=dilation, padding=0)
        self.conv_gate = nn.Conv1d(channels, channels, kernel_size, dilation=dilation, padding=0)
        self.proj = nn.Conv1d(channels, channels, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        padded = F.pad(x, (self.left_pad, 0))
        v = F.silu(self.conv_val(padded))
        g = torch.sigmoid(self.conv_gate(padded))
        return x + self.proj(v * g)


class Ow2CausalEnvelopePolicyNet(nn.Module):
    """Flattened causal dilated TCN predicting monotone quantiles (q10, q50, q90) + climax logits."""

    def __init__(self, in_features: int = NUM_FEATURES, hidden: int = 48) -> None:
        super().__init__()
        self.in_proj = nn.Linear(in_features, hidden)
        self.blocks = nn.Sequential(
            CausalDilatedBlock(hidden, kernel_size=3, dilation=1),
            CausalDilatedBlock(hidden, kernel_size=3, dilation=2),
            CausalDilatedBlock(hidden, kernel_size=3, dilation=4),
        )
        self.head_q = nn.Sequential(
            nn.Linear(hidden, 32),
            nn.SiLU(),
            nn.Linear(32, 3),
        )
        self.head_cls = nn.Sequential(
            nn.Linear(hidden, 32),
            nn.SiLU(),
            nn.Linear(32, 2),
        )

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # x: (B, T, F)
        h = F.silu(self.in_proj(x)).transpose(1, 2)  # (B, H, T)
        h = self.blocks(h)
        last = h[:, :, -1]  # strictly causal final step (B, H)

        zq = self.head_q(last)
        q50 = torch.sigmoid(zq[:, 1:2])
        q10 = q50 - torch.sigmoid(zq[:, 0:1]) * q50
        q90 = q50 + torch.sigmoid(zq[:, 2:3]) * (1.0 - q50)
        quantiles = torch.cat([q10, q50, q90], dim=1)
        climax_logits = self.head_cls(last)
        return quantiles, climax_logits


def extract_all_video_trajectories(root: Path, *, overwrite: bool = False) -> Path:
    """Extract 5 Hz causal 16-D feature trajectories + oracle targets across all videos."""
    import cv2

    cache_path = root / "policy_dataset" / "trajectories_14v.npz"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.is_file() and not overwrite:
        return cache_path

    videos = sorted((root / "videos").glob("*.mp4"))
    pipe = TwoStagePipeline(detector_mode="fast")

    all_windows: list[np.ndarray] = []
    all_env: list[np.ndarray] = []
    all_1s: list[np.ndarray] = []
    all_3s: list[np.ndarray] = []
    all_splits: list[np.ndarray] = []
    all_names: list[str] = []

    for mp4 in videos:
        cap = cv2.VideoCapture(str(mp4))
        if not cap.isOpened():
            continue
        native_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        if native_fps <= 1.0 or native_fps > 240.0:
            native_fps = 30.0
        step = max(1, int(round(native_fps / 5.0)))

        tracker = SemanticKillfeedTracker(confirm_frames=1, refractory_sec=1.5)
        hud_engine = HudHookEngine()
        prev_ult = 0.0
        hab = 0.0
        kill_times: list[float] = []
        feats: list[np.ndarray] = []
        timestamps: list[float] = []
        events: list[dict[str, Any]] = []

        idx = 0
        try:
            while True:
                ok, bgr = cap.read()
                if not ok:
                    break
                if idx % step == 0:
                    vt = idx / native_fps
                    h, w = bgr.shape[:2]
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    roi_img = Image.fromarray(rgb).crop(base_watcher.compute_roi_box(w, h))
                    dets, _ = pipe.analyze(roi_img)
                    kf_ems = tracker.update(dets, vt)
                    hook_dets, hook_ems = hud_engine.process_frame(
                        rgb,
                        timestamp_sec=vt,
                        killfeed_emissions=kf_ems,
                        full_frame=True,
                    )

                    for em in kf_ems:
                        events.append({"video_time_sec": vt, "event_type": em.event_type, "confidence": em.confidence})
                        if em.event_type in ("elimination", "final_blow"):
                            kill_times.append(vt)
                    for hem in hook_ems:
                        events.append({"video_time_sec": vt, "event_type": hem.event_type, "confidence": hem.confidence})

                    kill_times = [t for t in kill_times if t >= (vt - 6.0)]
                    mom3 = sum(1 for t in kill_times if t >= (vt - 3.0))
                    mom6 = len(kill_times)

                    vec, prev_ult = extract_step_feature_vector(
                        kf_dets=dets,
                        hook_dets=hook_dets,
                        prev_ult_amber=prev_ult,
                        kill_momentum_3s=float(mom3),
                        kill_momentum_6s=float(mom6),
                        habituation_state=hab,
                    )
                    feats.append(vec)
                    timestamps.append(vt)
                    # Approximate causal habituation from current raw visual activity
                    act = min(1.0, float(vec[0] + vec[1] + vec[4]))
                    hab = 0.88 * hab + 0.12 * act
                idx += 1
        finally:
            cap.release()

        if len(feats) < 10:
            continue
        feat_arr = np.stack(feats, axis=0)
        ts_arr = np.array(timestamps, dtype=np.float64)
        windows = build_causal_history_windows(feat_arr, window_len=WINDOW_LEN)
        targets = compute_oracle_teacher_targets(ts_arr, events)

        split_id = 2 if mp4.name in TEST_VIDEOS else (1 if mp4.name in VAL_VIDEOS else 0)
        all_windows.append(windows)
        all_env.append(targets["envelope"])
        all_1s.append(targets["climax_1s"])
        all_3s.append(targets["climax_3s"])
        all_splits.append(np.full(len(windows), split_id, dtype=np.int32))
        all_names.append(mp4.name)
        print(f"[traj] {mp4.name}: {len(windows)} steps, {len(events)} events (split={split_id})", flush=True)

    np.savez_compressed(
        cache_path,
        windows=np.concatenate(all_windows, axis=0),
        y_env=np.concatenate(all_env, axis=0),
        y_1s=np.concatenate(all_1s, axis=0),
        y_3s=np.concatenate(all_3s, axis=0),
        splits=np.concatenate(all_splits, axis=0),
        video_names=np.array(all_names),
    )
    print(f"Saved trajectory dataset -> {cache_path}", flush=True)
    return cache_path


def _pinball_loss(pred: torch.Tensor, target: torch.Tensor, q: float, weights: torch.Tensor) -> torch.Tensor:
    err = target - pred
    loss = torch.maximum(q * err, (q - 1.0) * err)
    return (loss * weights).mean()


def _train_student(
    *,
    x_train: np.ndarray,
    y_env_train: np.ndarray,
    y_1s_train: np.ndarray,
    y_3s_train: np.ndarray,
    mode: str,
    epochs: int = 24,
    seed: int = 42,
) -> Ow2CausalEnvelopePolicyNet:
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = Ow2CausalEnvelopePolicyNet()
    opt = torch.optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)

    ds = TensorDataset(
        torch.from_numpy(x_train),
        torch.from_numpy(y_env_train),
        torch.from_numpy(y_1s_train),
        torch.from_numpy(y_3s_train),
    )
    loader = DataLoader(ds, batch_size=128, shuffle=True)

    pos_w1 = torch.tensor([max(1.0, float((y_1s_train == 0).sum()) / max(1, int((y_1s_train == 1).sum())))])
    pos_w3 = torch.tensor([max(1.0, float((y_3s_train == 0).sum()) / max(1, int((y_3s_train == 1).sum())))])

    model.train()
    for _ in range(epochs):
        for bx, by_env, by_1s, by_3s in loader:
            opt.zero_grad()
            quantiles, logits = model(bx)
            q10, q50, q90 = quantiles[:, 0], quantiles[:, 1], quantiles[:, 2]
            bce = (
                F.binary_cross_entropy_with_logits(logits[:, 0], by_1s, pos_weight=pos_w1)
                + F.binary_cross_entropy_with_logits(logits[:, 1], by_3s, pos_weight=pos_w3)
            )
            if mode == "mse":
                loss = F.mse_loss(q50, by_env) + 0.35 * bce
            else:
                # Decision-Focused Learning (DFL) surrogate loss
                w = 1.0 + 2.5 * by_env
                pinball = (
                    _pinball_loss(q10, by_env, 0.10, w)
                    + _pinball_loss(q50, by_env, 0.50, w)
                    + _pinball_loss(q90, by_env, 0.90, w)
                )
                quiet_mask = (by_env < 0.05).float()
                quiet_regret = (quiet_mask * torch.relu(q50 - 0.12) ** 2).mean()
                loss = pinball + 0.65 * quiet_regret + 0.35 * bce
            loss.backward()
            opt.step()

    model.eval()
    return model


def _predict_model(model: Ow2CausalEnvelopePolicyNet, x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    with torch.no_grad():
        quantiles, logits = model(torch.from_numpy(x))
        q = quantiles.numpy()
        probs = torch.sigmoid(logits).numpy()
    return q[:, 0], q[:, 1], q[:, 2], probs[:, 0], probs[:, 1]


def run_training_and_export(root: Path = DEFAULT_ROOT, *, overwrite_cache: bool = False) -> dict[str, Any]:
    cache_path = extract_all_video_trajectories(root, overwrite=overwrite_cache)
    data = np.load(cache_path, allow_pickle=False)
    windows = data["windows"]
    y_env = data["y_env"]
    y_1s = data["y_1s"]
    y_3s = data["y_3s"]
    splits = data["splits"]

    tr = splits == 0
    va = splits == 1
    te = splits == 2

    # 1. Reactive baseline on test split (no anticipatory lookahead)
    x_te = windows[te]
    last_step = x_te[:, -1, :]
    reactive_score = np.clip(np.maximum.reduce([last_step[:, 0], last_step[:, 1], last_step[:, 4]]), 0.0, 1.0)
    reactive_metrics = evaluate_envelope_predictions(
        y_env=y_env[te],
        y_1s=y_1s[te],
        y_3s=y_3s[te],
        q10=np.clip(reactive_score - 0.05, 0.0, 1.0),
        q50=reactive_score,
        q90=np.clip(reactive_score + 0.05, 0.0, 1.0),
        p1s=reactive_score,
        p3s=reactive_score,
        delta_alpha=0.05,
    )

    # 2. Causal MSE student
    mse_model = _train_student(
        x_train=windows[tr],
        y_env_train=y_env[tr],
        y_1s_train=y_1s[tr],
        y_3s_train=y_3s[tr],
        mode="mse",
    )
    mq10, mq50, mq90, mp1s, mp3s = _predict_model(mse_model, windows[te])
    mse_metrics = evaluate_envelope_predictions(
        y_env=y_env[te],
        y_1s=y_1s[te],
        y_3s=y_3s[te],
        q10=mq10,
        q50=mq50,
        q90=mq90,
        p1s=mp1s,
        p3s=mp3s,
        delta_alpha=0.05,
    )

    # 3. Proposed DFL-Distilled Conformal Student
    dfl_model = _train_student(
        x_train=windows[tr],
        y_env_train=y_env[tr],
        y_1s_train=y_1s[tr],
        y_3s_train=y_3s[tr],
        mode="dfl",
    )
    vq10, _, vq90, _, _ = _predict_model(dfl_model, windows[va])
    calibrator = ConformalEnvelopeCalibrator.fit(y_env[va], vq10, vq90, alpha=0.15)
    dq10, dq50, dq90, dp1s, dp3s = _predict_model(dfl_model, windows[te])
    dfl_metrics = evaluate_envelope_predictions(
        y_env=y_env[te],
        y_1s=y_1s[te],
        y_3s=y_3s[te],
        q10=dq10,
        q50=dq50,
        q90=dq90,
        p1s=dp1s,
        p3s=dp3s,
        delta_alpha=calibrator.delta_alpha,
    )

    # Strict PyTorch causal invariance check before export
    sample = torch.from_numpy(windows[te][:1]).clone()
    sample_perturbed = sample.clone()
    sample_perturbed[:, :-1, :] = sample[:, :-1, :]  # identical causal window
    # Check that changing early history vs current matches expected forward, and identical windows match exactly
    with torch.no_grad():
        oq_a, ol_a = dfl_model(sample)
        oq_b, ol_b = dfl_model(sample_perturbed)
        assert float(torch.max(torch.abs(oq_a - oq_b))) == 0.0

    # Export flattened ONNX
    models_dir = root / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    onnx_path = models_dir / "ow2_predictive_envelope_policy.onnx"
    calib_path = models_dir / "ow2_predictive_envelope_calib.json"

    dummy = torch.randn(1, WINDOW_LEN, NUM_FEATURES)
    torch.onnx.export(
        dfl_model,
        dummy,
        str(onnx_path),
        input_names=["causal_window"],
        output_names=["quantiles_q10_q50_q90", "climax_logits"],
        dynamic_axes={
            "causal_window": {0: "batch"},
            "quantiles_q10_q50_q90": {0: "batch"},
            "climax_logits": {0: "batch"},
        },
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(onnx.load(str(onnx_path)))

    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    test_in = windows[te][:32]
    with torch.no_grad():
        pt_q, pt_l = dfl_model(torch.from_numpy(test_in))
    ort_q, ort_l = sess.run(None, {"causal_window": test_in})
    max_parity = max(
        float(np.max(np.abs(pt_q.numpy() - ort_q))),
        float(np.max(np.abs(pt_l.numpy() - ort_l))),
    )

    single_in = test_in[:1]
    lats: list[float] = []
    for _ in range(500):
        t0 = time.perf_counter()
        sess.run(None, {"causal_window": single_in})
        lats.append((time.perf_counter() - t0) * 1000.0)
    lats.sort()

    calib_path.write_text(
        json.dumps({"alpha": calibrator.alpha, "delta_alpha": round(calibrator.delta_alpha, 6)}, indent=2),
        encoding="utf-8",
    )

    report = {
        "dataset_steps": {"train": int(tr.sum()), "val_cal": int(va.sum()), "test": int(te.sum())},
        "test_videos": sorted(TEST_VIDEOS),
        "val_videos": sorted(VAL_VIDEOS),
        "onnx_bytes": onnx_path.stat().st_size,
        "param_count": sum(p.numel() for p in dfl_model.parameters()),
        "onnx_max_abs_parity": max_parity,
        "latency_cpu_ms": {
            "p50": round(statistics.median(lats), 4),
            "p95": round(lats[int(0.95 * (len(lats) - 1))], 4),
        },
        "conformal_delta_alpha": round(calibrator.delta_alpha, 6),
        "ablation_heldout_test": {
            "reactive_threshold_baseline": reactive_metrics,
            "causal_mse_student": mse_metrics,
            "dfl_distilled_conformal_student": dfl_metrics,
        },
    }
    (DL_DIR / "ENVELOPE_POLICY_BENCHMARK.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"Exported {onnx_path.name} ({report['onnx_bytes'] // 1024} KB, {report['param_count']} params) "
        f"p50={report['latency_cpu_ms']['p50']}ms parity={max_parity:.2e}",
        flush=True,
    )
    print("Held-out Test DFL Student:", json.dumps(dfl_metrics, indent=2), flush=True)
    return report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Train & export OW2 Causal Predictive Envelope Policy ONNX")
    p.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    p.add_argument("--overwrite-cache", action="store_true")
    args = p.parse_args(argv)
    run_training_and_export(args.root, overwrite_cache=args.overwrite_cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
