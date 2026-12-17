"""Download public Fortnite gameplay clips & distill `fortnite_predictive_envelope_policy.onnx`.

Uses Fortnite pixels-only HUD hooks (`GameProfileRegistry.create_hook_engine("fortnite")`)
with zero game-process contact and zero Overwatch 2 killfeed model overhead.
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

DL_DIR = Path(__file__).resolve().parent
if str(DL_DIR) not in sys.path:
    sys.path.insert(0, str(DL_DIR))

from experience_envelope_policy import (  # noqa: E402
    NUM_FEATURES,
    WINDOW_LEN,
    ConformalEnvelopeCalibrator,
    build_causal_history_windows,
    compute_oracle_teacher_targets,
    evaluate_envelope_predictions,
)
from game_profiles import GameProfileRegistry, extract_fortnite_step_features  # noqa: E402
from pull_public_gameplay import DEFAULT_ROOT, download_file, probe_video  # noqa: E402
from train_envelope_policy import _predict_model, _train_student  # noqa: E402


FORTNITE_VIDEO_SOURCES: list[dict[str, str]] = [
    {
        "filename": "fn_playground_gameplay.mp4",
        "url": "https://archive.org/download/fortnite-playground-gameplay/2018-08-01%2021-08-24.ia.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_ch4s4_gameplay.mp4",
        "url": "https://archive.org/download/fortnite-chapter-4-season-4-last-resort-gameplay-launch-trailer/Fortnite%20Chapter%204%20Season%204%20LAST%20RESORT%20Gameplay%20Launch%20Trailer.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_creative_island.mp4",
        "url": "https://archive.org/download/youtube-f6W5kf_iKpQ/f6W5kf_iKpQ.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_twitch_jetpack.mp4",
        "url": "https://archive.org/download/twitch-clips-247260603/Jetpack_Action_in_Fortnite-247260603.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_twitch_combat_01.mp4",
        "url": "https://archive.org/download/twitch-clips-205322905/FORTNITE_PRO_ZEIGT_SEINE_SKILLS_nicht-205322905.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_twitch_combat_02.mp4",
        "url": "https://archive.org/download/twitch-clips-202873710/Der_absolute_ULTRA_FORTNITE_PRO_nicht-202873710.mp4",
        "license": "Public Archive",
    },
    {
        "filename": "fn_raven_gameplay.mp4",
        "url": "https://archive.org/download/youtube-U3ddmGcax8o/U3ddmGcax8o.mp4",
        "license": "Public Archive",
    },
]

FN_VAL_VIDEOS = {"fn_twitch_combat_01.mp4"}
FN_TEST_VIDEOS = {"fn_ch4s4_gameplay.mp4", "fn_twitch_combat_02.mp4"}


def pull_fortnite_videos(root: Path) -> list[Path]:
    vdir = root / "fortnite" / "videos"
    vdir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for item in FORTNITE_VIDEO_SOURCES:
        dest = vdir / item["filename"]
        if not (dest.is_file() and dest.stat().st_size > 100_000):
            print(f"Downloading {item['filename']} ...", flush=True)
            download_file(item["url"], dest, timeout_sec=180.0)
        probed = probe_video(dest)
        print(f"  {dest.name}: {probed.get('width')}x{probed.get('height')} @ {probed.get('fps')}fps ({probed.get('duration_sec')}s)", flush=True)
        if probed.get("readable"):
            paths.append(dest)
    return paths


def train_and_export_fortnite(root: Path = DEFAULT_ROOT) -> dict[str, Any]:
    import cv2

    videos = pull_fortnite_videos(root)
    if not videos:
        raise RuntimeError("No readable Fortnite videos available")

    all_w: list[np.ndarray] = []
    all_env: list[np.ndarray] = []
    all_1s: list[np.ndarray] = []
    all_3s: list[np.ndarray] = []
    all_splits: list[np.ndarray] = []

    for mp4 in videos:
        cap = cv2.VideoCapture(str(mp4))
        native_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        if native_fps <= 1.0 or native_fps > 240.0:
            native_fps = 30.0
        step = max(1, int(round(native_fps / 5.0)))

        eng = GameProfileRegistry.create_hook_engine("fortnite")
        prev_shield = 0.0
        hab = 0.0
        feats: list[np.ndarray] = []
        ts_list: list[float] = []
        events: list[dict[str, Any]] = []
        idx = 0
        try:
            while True:
                ok, bgr = cap.read()
                if not ok:
                    break
                if idx % step == 0:
                    vt = idx / native_fps
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    hdets, hems = eng.process_frame(rgb, timestamp_sec=vt, full_frame=True)
                    for hem in hems:
                        events.append({"video_time_sec": vt, "event_type": hem.event_type, "confidence": hem.confidence})
                    vec, prev_shield = extract_fortnite_step_features(
                        hook_dets=hdets,
                        prev_shield_ratio=prev_shield,
                        habituation_state=hab,
                    )
                    feats.append(vec)
                    ts_list.append(vt)
                    hab = 0.88 * hab + 0.12 * min(1.0, float(vec[0] + vec[11]))
                idx += 1
        finally:
            cap.release()

        if len(feats) < 10:
            continue
        w_arr = build_causal_history_windows(np.stack(feats, axis=0), window_len=WINDOW_LEN)
        t_dict = compute_oracle_teacher_targets(np.array(ts_list, dtype=np.float64), events)
        split_id = 2 if mp4.name in FN_TEST_VIDEOS else (1 if mp4.name in FN_VAL_VIDEOS else 0)
        all_w.append(w_arr)
        all_env.append(t_dict["envelope"])
        all_1s.append(t_dict["climax_1s"])
        all_3s.append(t_dict["climax_3s"])
        all_splits.append(np.full(len(w_arr), split_id, dtype=np.int32))
        print(f"[fn-traj] {mp4.name}: {len(w_arr)} steps, {len(events)} events (split={split_id})", flush=True)

    windows = np.concatenate(all_w, axis=0)
    y_env = np.concatenate(all_env, axis=0)
    y_1s = np.concatenate(all_1s, axis=0)
    y_3s = np.concatenate(all_3s, axis=0)
    splits = np.concatenate(all_splits, axis=0)

    ds_cache = root / "policy_dataset" / "fortnite_trajectories_7v.npz"
    ds_cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ds_cache, windows=windows, y_env=y_env, y_1s=y_1s, y_3s=y_3s, splits=splits)

    tr_sel = splits == 0
    va_sel = splits == 1
    te = splits == 2

    # 1. Reactive baseline
    last_step = windows[te][:, -1, :]
    reactive_score = np.clip(np.maximum.reduce([last_step[:, 0], last_step[:, 1], last_step[:, 11]]), 0.0, 1.0)
    reactive_metrics = evaluate_envelope_predictions(
        y_env=y_env[te], y_1s=y_1s[te], y_3s=y_3s[te],
        q10=np.clip(reactive_score - 0.05, 0.0, 1.0), q50=reactive_score, q90=np.clip(reactive_score + 0.05, 0.0, 1.0),
        p1s=reactive_score, p3s=reactive_score, delta_alpha=0.05,
    )

    # 2. Causal MSE student
    mse_model = _train_student(
        x_train=windows[tr_sel], y_env_train=y_env[tr_sel], y_1s_train=y_1s[tr_sel], y_3s_train=y_3s[tr_sel],
        mode="mse", epochs=24,
    )
    mq10, mq50, mq90, mp1s, mp3s = _predict_model(mse_model, windows[te])
    mse_metrics = evaluate_envelope_predictions(
        y_env=y_env[te], y_1s=y_1s[te], y_3s=y_3s[te],
        q10=mq10, q50=mq50, q90=mq90, p1s=mp1s, p3s=mp3s, delta_alpha=0.05,
    )

    # 3. DFL-Distilled Conformal Student
    model = _train_student(
        x_train=windows[tr_sel], y_env_train=y_env[tr_sel], y_1s_train=y_1s[tr_sel], y_3s_train=y_3s[tr_sel],
        mode="dfl", epochs=24,
    )
    vq10, _, vq90, _, _ = _predict_model(model, windows[va_sel])
    calibrator = ConformalEnvelopeCalibrator.fit(y_env[va_sel], vq10, vq90, alpha=0.15)
    dq10, dq50, dq90, dp1s, dp3s = _predict_model(model, windows[te])
    metrics = evaluate_envelope_predictions(
        y_env=y_env[te], y_1s=y_1s[te], y_3s=y_3s[te],
        q10=dq10, q50=dq50, q90=dq90, p1s=dp1s, p3s=dp3s, delta_alpha=calibrator.delta_alpha,
    )

    models_dir = root / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    onnx_path = models_dir / "fortnite_predictive_envelope_policy.onnx"
    calib_path = models_dir / "fortnite_predictive_envelope_calib.json"
    dummy = torch.randn(1, WINDOW_LEN, NUM_FEATURES)
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["causal_window"],
        output_names=["quantiles_q10_q50_q90", "climax_logits"],
        dynamic_axes={"causal_window": {0: "batch"}, "quantiles_q10_q50_q90": {0: "batch"}, "climax_logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(onnx.load(str(onnx_path)))
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    test_in = windows[te][:32]
    with torch.no_grad():
        pt_q, pt_l = model(torch.from_numpy(test_in))
    ort_q, ort_l = sess.run(None, {"causal_window": test_in})
    parity = max(float(np.max(np.abs(pt_q.numpy() - ort_q))), float(np.max(np.abs(pt_l.numpy() - ort_l))))

    lats: list[float] = []
    for _ in range(300):
        t0 = time.perf_counter()
        sess.run(None, {"causal_window": test_in[:1]})
        lats.append((time.perf_counter() - t0) * 1000.0)
    lats.sort()
    calib_path.write_text(json.dumps({"alpha": calibrator.alpha, "delta_alpha": round(calibrator.delta_alpha, 6)}, indent=2), encoding="utf-8")

    report = {
        "videos": [v.name for v in videos],
        "dataset_steps": {"train": int(tr_sel.sum()), "val_cal": int(va_sel.sum()), "test": int(te.sum())},
        "onnx_bytes": onnx_path.stat().st_size,
        "onnx_max_abs_parity": parity,
        "latency_cpu_ms": {"p50": round(statistics.median(lats), 4), "p95": round(lats[int(0.95 * (len(lats) - 1))], 4)},
        "conformal_delta_alpha": round(calibrator.delta_alpha, 6),
        "ablation_heldout_test": {
            "reactive_threshold_baseline": reactive_metrics,
            "causal_mse_student": mse_metrics,
            "dfl_distilled_conformal_student": metrics,
        },
    }
    (DL_DIR / "FORTNITE_PROFILE_BENCHMARK.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Exported {onnx_path.name} ({report['onnx_bytes'] // 1024} KB) p50={report['latency_cpu_ms']['p50']}ms", flush=True)
    return report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Pull Fortnite clips & train Fortnite ONNX envelope policy")
    p.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = p.parse_args(argv)
    train_and_export_fortnite(args.root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
