"""Causal Predictive Experience Envelope Policy & Conformal Calibrator.

Pure NumPy / Pillow / Python stdlib at top level (lazy-imports onnxruntime
inside `FlattenedEnvelopePolicyRunner`) so headless CI runs without Torch/ORT.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np


WINDOW_LEN = 25          # 5.0 seconds at 5 Hz (dt = 0.20s)
SAMPLE_HZ = 5.0
DT_SEC = 1.0 / SAMPLE_HZ
STEVENS_EXPONENT = 0.85  # vibrotactile Stevens' power law exponent

FEATURE_NAMES: tuple[str, ...] = (
    "kf_ally_score",
    "kf_crit_ult_score",
    "kf_enemy_score",
    "kf_row_count_norm",
    "self_elim_crimson",
    "self_elim_white",
    "ult_amber_ratio",
    "ult_bright_ratio",
    "ult_amber_delta",
    "on_fire_cyan_ring",
    "low_hp_red_ratio",
    "low_hp_edge_red",
    "overtime_amber_wick",
    "kill_momentum_3s",
    "kill_momentum_6s",
    "habituation_state",
)
NUM_FEATURES = len(FEATURE_NAMES)

EVENT_SALIENCE: dict[str, float] = {
    "multikill": 1.00,
    "ultimate": 0.92,
    "final_blow": 0.82,
    "elimination": 0.65,
    "on_fire": 0.58,
    "ult_ready": 0.48,
}


def extract_step_feature_vector(
    *,
    kf_dets: Sequence[Any] = (),
    hook_dets: Sequence[Any] = (),
    prev_ult_amber: float = 0.0,
    kill_momentum_3s: float = 0.0,
    kill_momentum_6s: float = 0.0,
    habituation_state: float = 0.0,
) -> tuple[np.ndarray, float]:
    """Build a 16-D causal feature vector for one 5 Hz step; returns (vec, cur_ult_amber)."""
    kf_ally = 0.0
    kf_crit = 0.0
    kf_enemy = 0.0
    for d in kf_dets:
        cname = d.get("class_name") if isinstance(d, dict) else getattr(d, "class_name", "")
        conf = float(d.get("sem_conf", 0.0) if isinstance(d, dict) else getattr(d, "sem_conf", 0.0))
        if cname == "ally_elimination":
            kf_ally = max(kf_ally, conf)
        elif cname == "ultimate_or_crit_elim":
            kf_crit = max(kf_crit, conf)
        elif cname == "enemy_kill":
            kf_enemy = max(kf_enemy, conf)
    kf_count_norm = min(1.0, len(kf_dets) / 4.0)

    self_crimson = 0.0
    self_white = 0.0
    ult_amber = 0.0
    ult_bright = 0.0
    on_fire_cyan = 0.0
    low_hp_red = 0.0
    low_hp_edge = 0.0
    overtime_amber = 0.0

    for hd in hook_dets:
        hname = hd.get("hook_name") if isinstance(hd, dict) else getattr(hd, "hook_name", "")
        meta = hd.get("metadata", {}) if isinstance(hd, dict) else getattr(hd, "metadata", {})
        if hname == "self_elim_banner":
            self_crimson = float(meta.get("crimson_ratio", 0.0))
            self_white = float(meta.get("white_ratio", 0.0))
        elif hname == "ultimate_meter":
            ult_amber = float(meta.get("amber_ratio", 0.0))
            ult_bright = float(meta.get("bright_ratio", 0.0))
        elif hname == "on_fire_portrait":
            on_fire_cyan = float(meta.get("cyan_ring_ratio", 0.0))
        elif hname == "low_health_warning":
            low_hp_red = float(meta.get("red_hp_ratio", 0.0))
            low_hp_edge = float(meta.get("edge_red_ratio", 0.0))
        elif hname == "overtime_objective":
            overtime_amber = float(meta.get("amber_wick_ratio", 0.0))

    ult_delta = float(np.clip(ult_amber - prev_ult_amber, -1.0, 1.0))
    vec = np.array(
        [
            kf_ally,
            kf_crit,
            kf_enemy,
            kf_count_norm,
            min(1.0, self_crimson * 4.0),
            min(1.0, self_white * 4.0),
            min(1.0, ult_amber * 3.0),
            min(1.0, ult_bright * 3.0),
            ult_delta,
            min(1.0, on_fire_cyan * 3.5),
            min(1.0, low_hp_red * 2.5),
            min(1.0, low_hp_edge * 3.0),
            min(1.0, overtime_amber * 2.5),
            min(1.0, float(kill_momentum_3s) / 3.0),
            min(1.0, float(kill_momentum_6s) / 5.0),
            float(np.clip(habituation_state, 0.0, 1.0)),
        ],
        dtype=np.float32,
    )
    return vec, ult_amber


def build_causal_history_windows(features_txd: np.ndarray, window_len: int = WINDOW_LEN) -> np.ndarray:
    """Convert (T, D) sequence into strictly causal (T, window_len, D) left-padded windows."""
    arr = np.asarray(features_txd, dtype=np.float32)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D (T, D) array, got {arr.shape}")
    t_steps, feat_dim = arr.shape
    out = np.zeros((t_steps, window_len, feat_dim), dtype=np.float32)
    for t in range(t_steps):
        start = max(0, t - window_len + 1)
        seg = arr[start : t + 1]
        out[t, window_len - len(seg) :] = seg
    return out


def compute_oracle_teacher_targets(
    timestamps_sec: np.ndarray,
    events: Sequence[dict[str, Any]],
    *,
    stevens_exp: float = STEVENS_EXPONENT,
    habituation_decay: float = 0.88,
) -> dict[str, np.ndarray]:
    """Privileged acausal oracle teacher generating ideal experience envelope E*(t) + climax labels."""
    ts = np.asarray(timestamps_sec, dtype=np.float64)
    n = len(ts)
    envelope = np.zeros(n, dtype=np.float32)
    climax_1s = np.zeros(n, dtype=np.float32)
    climax_3s = np.zeros(n, dtype=np.float32)

    pos_events = [
        ev
        for ev in events
        if str(ev.get("event_type", "")) in EVENT_SALIENCE
    ]
    if n == 0 or not pos_events:
        return {"envelope": envelope, "climax_1s": climax_1s, "climax_3s": climax_3s}

    ev_times = np.array([float(ev.get("video_time_sec", ev.get("timestamp_sec", 0.0))) for ev in pos_events], dtype=np.float64)
    ev_sal = np.array([EVENT_SALIENCE[str(ev.get("event_type", ""))] * max(0.6, float(ev.get("confidence", 0.85))) for ev in pos_events], dtype=np.float64)

    hab = 0.0
    for i, t in enumerate(ts):
        # Multi-horizon climax indicators
        dt_future = ev_times - t
        if np.any((dt_future >= 0.0) & (dt_future <= 1.0)):
            climax_1s[i] = 1.0
        if np.any((dt_future >= 0.0) & (dt_future <= 3.0)):
            climax_3s[i] = 1.0

        psi = 0.0
        for et, sal in zip(ev_times, ev_sal):
            delta = t - et
            if -1.2 <= delta < 0.0:
                # Anticipatory quadratic pre-ramp
                prog = (delta + 1.2) / 1.2
                val = 0.38 * sal * (prog * prog)
                # Contrast micro-trough right before climax when habituation is elevated
                if hab > 0.25 and -0.22 <= delta < 0.0 and sal >= 0.82:
                    val *= 0.25
                psi = max(psi, val)
            elif 0.0 <= delta <= 1.8:
                # Attack peak & exponential decay
                decay = math.exp(-delta / 0.65)
                psi = max(psi, sal * decay)

        psi_clipped = float(np.clip(psi, 0.0, 1.0))
        novelty_gain = 1.0 + 0.22 * max(0.0, psi_clipped - hab)
        # Inverse Stevens' power law linearization
        drive = float(np.clip((psi_clipped ** (1.0 / stevens_exp)) * novelty_gain, 0.0, 1.0))
        envelope[i] = drive
        hab = habituation_decay * hab + (1.0 - habituation_decay) * drive

    return {
        "envelope": envelope,
        "climax_1s": climax_1s,
        "climax_3s": climax_3s,
    }


@dataclass(frozen=True)
class EnvelopeDecision:
    q10_low: float
    q50_mid: float
    q90_high: float
    calibrated_low: float
    calibrated_high: float
    uncertainty_width: float
    climax_prob_1s: float
    climax_prob_3s: float
    u_policy: float
    anticipatory_active: bool
    recommended_intensity_0_20: int
    governor_capped_level_1_5: int


class ConformalEnvelopeCalibrator:
    """Split CQR + Online Error-Quantified Conformal Inference (ECI) calibrator."""

    def __init__(self, delta_alpha: float = 0.08, alpha: float = 0.15) -> None:
        self.delta_alpha = float(delta_alpha)
        self.alpha = float(alpha)

    @classmethod
    def fit(
        cls,
        y_true: np.ndarray,
        q10_pred: np.ndarray,
        q90_pred: np.ndarray,
        *,
        alpha: float = 0.15,
    ) -> "ConformalEnvelopeCalibrator":
        y = np.asarray(y_true, dtype=np.float64)
        q10 = np.asarray(q10_pred, dtype=np.float64)
        q90 = np.asarray(q90_pred, dtype=np.float64)
        scores = np.maximum(q10 - y, y - q90)
        n = len(scores)
        if n == 0:
            return cls(delta_alpha=0.10, alpha=alpha)
        q_level = min(1.0, math.ceil((n + 1) * (1.0 - alpha)) / n)
        delta = float(np.quantile(scores, q_level, method="higher" if hasattr(np, "quantile") else "linear"))
        return cls(delta_alpha=max(0.0, delta), alpha=alpha)

    def online_eci_step(
        self,
        y_true_t: float,
        q10_t: float,
        q90_t: float,
        *,
        lr: float = 0.02,
    ) -> float:
        """Update delta_alpha smoothly using Error-Quantified Conformal Inference."""
        low = q10_t - self.delta_alpha
        high = q90_t + self.delta_alpha
        miss = 1.0 if (y_true_t < low or y_true_t > high) else 0.0
        dist_err = max(0.0, low - y_true_t, y_true_t - high)
        self.delta_alpha = float(np.clip(self.delta_alpha + lr * ((miss - self.alpha) + 0.5 * dist_err), 0.0, 0.50))
        return self.delta_alpha

    def tailor_policy_action(
        self,
        q10: float,
        q50: float,
        q90: float,
        climax_prob_1s: float,
        climax_prob_3s: float,
    ) -> EnvelopeDecision:
        cal_low = float(np.clip(q10 - self.delta_alpha, 0.0, 1.0))
        cal_high = float(np.clip(q90 + self.delta_alpha, 0.0, 1.0))
        width = max(0.0, cal_high - cal_low)
        # Uncertainty-penalized prescriptive action
        u_policy = float(np.clip(q50 - 0.25 * max(0.0, width - 0.30), 0.0, 1.0))
        anticipatory = bool(cal_low >= 0.18 and climax_prob_3s >= 0.55)
        rec_int = int(round(u_policy * 20.0))
        gov_lvl = max(1, min(5, int(math.ceil(u_policy * 5.0)))) if u_policy >= 0.10 else 0
        return EnvelopeDecision(
            q10_low=round(float(q10), 4),
            q50_mid=round(float(q50), 4),
            q90_high=round(float(q90), 4),
            calibrated_low=round(cal_low, 4),
            calibrated_high=round(cal_high, 4),
            uncertainty_width=round(width, 4),
            climax_prob_1s=round(float(climax_prob_1s), 4),
            climax_prob_3s=round(float(climax_prob_3s), 4),
            u_policy=round(u_policy, 4),
            anticipatory_active=anticipatory,
            recommended_intensity_0_20=rec_int,
            governor_capped_level_1_5=gov_lvl,
        )


def _binary_auroc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    y = (np.asarray(y_true) > 0.5).astype(np.int32)
    s = np.asarray(y_score, dtype=np.float64)
    n_pos = int(y.sum())
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty_like(order, dtype=np.float64)
    ranks[order] = np.arange(1, len(s) + 1, dtype=np.float64)
    pos_rank_sum = float(ranks[y == 1].sum())
    return float((pos_rank_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _binary_avg_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    y = (np.asarray(y_true) > 0.5).astype(np.int32)
    s = np.asarray(y_score, dtype=np.float64)
    n_pos = int(y.sum())
    if n_pos == 0:
        return 0.0
    order = np.argsort(-s, kind="mergesort")
    y_sorted = y[order]
    tp = np.cumsum(y_sorted)
    prec = tp / np.arange(1, len(y_sorted) + 1, dtype=np.float64)
    return float(prec[y_sorted == 1].sum() / n_pos)


def evaluate_envelope_predictions(
    *,
    y_env: np.ndarray,
    y_1s: np.ndarray,
    y_3s: np.ndarray,
    q10: np.ndarray,
    q50: np.ndarray,
    q90: np.ndarray,
    p1s: np.ndarray,
    p3s: np.ndarray,
    delta_alpha: float,
) -> dict[str, float]:
    """Compute anticipation AUROC/AP, envelope MAE, derivative MAE, conformal coverage & quiet regret."""
    cal_low = np.clip(q10 - delta_alpha, 0.0, 1.0)
    cal_high = np.clip(q90 + delta_alpha, 0.0, 1.0)
    covered = np.mean((y_env >= cal_low) & (y_env <= cal_high))
    width = np.mean(cal_high - cal_low)

    env_mae = float(np.mean(np.abs(q50 - y_env)))
    if len(y_env) > 1:
        deriv_mae = float(np.mean(np.abs(np.diff(q50) - np.diff(y_env))))
    else:
        deriv_mae = 0.0

    quiet_mask = y_env < 0.05
    quiet_false_ramp = float(np.mean(q50[quiet_mask] > 0.15)) if np.any(quiet_mask) else 0.0

    active_mask = y_env >= 0.45
    if np.any(active_mask) and np.any(quiet_mask):
        contrast = float(np.mean(q50[active_mask]) / max(1e-4, float(np.mean(q50[quiet_mask]))))
    else:
        contrast = 1.0

    return {
        "anticipation_3s_auroc": round(_binary_auroc(y_3s, p3s), 4),
        "anticipation_3s_avg_precision": round(_binary_avg_precision(y_3s, p3s), 4),
        "anticipation_1s_auroc": round(_binary_auroc(y_1s, p1s), 4),
        "envelope_mae": round(env_mae, 4),
        "transient_derivative_mae": round(deriv_mae, 4),
        "conformal_empirical_coverage": round(float(covered), 4),
        "mean_envelope_width": round(float(width), 4),
        "novelty_contrast_ratio": round(contrast, 4),
        "quiet_false_ramp_rate": round(quiet_false_ramp, 4),
    }


class FlattenedEnvelopePolicyRunner:
    """Pure-ONNX Runtime causal runner for `ow2_predictive_envelope_policy.onnx`."""

    def __init__(self, onnx_path: Path, calib_path: Path | None = None) -> None:
        import onnxruntime as ort

        self.onnx_path = Path(onnx_path)
        self.sess = ort.InferenceSession(str(self.onnx_path), providers=["CPUExecutionProvider"])
        self.in_name = self.sess.get_inputs()[0].name
        delta = 0.08
        alpha = 0.15
        if calib_path is not None and Path(calib_path).is_file():
            data = json.loads(Path(calib_path).read_text(encoding="utf-8"))
            delta = float(data.get("delta_alpha", delta))
            alpha = float(data.get("alpha", alpha))
        self.calibrator = ConformalEnvelopeCalibrator(delta_alpha=delta, alpha=alpha)
        self.reset()

    def reset(self) -> None:
        self._buffer = np.zeros((WINDOW_LEN, NUM_FEATURES), dtype=np.float32)
        self._prev_ult_amber = 0.0
        self._habituation = 0.0
        self._kill_times: list[float] = []

    def step(
        self,
        *,
        timestamp_sec: float,
        kf_dets: Sequence[Any] = (),
        hook_dets: Sequence[Any] = (),
        kf_emissions: Sequence[Any] = (),
    ) -> EnvelopeDecision:
        for em in kf_emissions:
            et = em.get("event_type") if isinstance(em, dict) else getattr(em, "event_type", "")
            if et in ("elimination", "final_blow"):
                self._kill_times.append(timestamp_sec)
        self._kill_times = [t for t in self._kill_times if t >= (timestamp_sec - 6.0)]
        mom3 = sum(1 for t in self._kill_times if t >= (timestamp_sec - 3.0))
        mom6 = len(self._kill_times)

        vec, cur_ult = extract_step_feature_vector(
            kf_dets=kf_dets,
            hook_dets=hook_dets,
            prev_ult_amber=self._prev_ult_amber,
            kill_momentum_3s=float(mom3),
            kill_momentum_6s=float(mom6),
            habituation_state=self._habituation,
        )
        self._prev_ult_amber = cur_ult
        self._buffer[:-1] = self._buffer[1:]
        self._buffer[-1] = vec

        quantiles, logits = self.sess.run(None, {self.in_name: self._buffer[None, :, :]})
        q10, q50, q90 = float(quantiles[0, 0]), float(quantiles[0, 1]), float(quantiles[0, 2])
        p1s = 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, float(logits[0, 0])))))
        p3s = 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, float(logits[0, 1])))))
        dec = self.calibrator.tailor_policy_action(q10, q50, q90, p1s, p3s)
        self._habituation = 0.88 * self._habituation + 0.12 * dec.u_policy
        return dec
