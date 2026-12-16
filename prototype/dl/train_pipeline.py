"""Train, evaluate out-of-sample, and export both ONNX models for Overwatch 2 HUD telemetry.

Models trained & exported to %USERPROFILE%\\Downloads\\ow2-public-gameplay\\models\\:
  1. ow2_row_semantics.onnx  (CoordConv spatial classifier, 3x48x224 -> 5 classes + self logit)
  2. ow2_fast_detector.onnx  (Depthwise-separable FPN CenterNet, 3x192x320 -> 5x24x40)

Benchmarks the held-out `test` split (45 images, 61 visually verified boxes) head-to-head
against the 45.4 MB YOLOv8s `killfeed.onnx` baseline and writes `BENCHMARK_RESULTS.json`.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import onnx
import onnxruntime as ort
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageEnhance
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from label_semantics import CLASS_NAMES, CROP_H, CROP_W, extract_padded_crop  # noqa: E402
from models import (  # noqa: E402
    DET_GRID_H,
    DET_GRID_W,
    DET_IN_H,
    DET_IN_W,
    NUM_SEMANTIC_CLASSES,
    Ow2FastKillfeedDetector,
    Ow2RowSemanticsNet,
    SEM_IN_H,
    SEM_IN_W,
)

DEFAULT_DATASET_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "dataset"
DEFAULT_MODELS_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "models"
DEFAULT_YOLOV8_PATH = Path.home() / "Downloads" / "ow2-killfeed-baseline" / "assets" / "model" / "killfeed.onnx"


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


# ------------------------------------------------------------------ Row Semantics Dataset & Training

class RowSemanticsDataset(Dataset):
    def __init__(self, dataset_dir: Path, records: list[dict[str, Any]], augment: bool) -> None:
        self.samples: list[tuple[Image.Image, int, int]] = []
        self.augment = augment
        cache: dict[str, Image.Image] = {}
        try:
            for r in records:
                key = f"{r['split']}/{r['file_name']}"
                if key not in cache:
                    cache[key] = Image.open(dataset_dir / r["split"] / r["file_name"]).convert("RGB")
                crop = extract_padded_crop(cache[key], r["bbox_xywh"]).resize(
                    (SEM_IN_W, SEM_IN_H), Image.Resampling.BILINEAR
                )
                self.samples.append((crop, int(r["class_id"]), int(r["self_highlight"])))
        finally:
            for im in cache.values():
                im.close()

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, int, float]:
        img, cls_id, self_hi = self.samples[idx]
        if self.augment:
            # Photometric + tiny crop jitter ONLY (never horizontal flip: left/right encodes killer/victim).
            if random.random() < 0.7:
                img = ImageEnhance.Brightness(img).enhance(random.uniform(0.82, 1.18))
            if random.random() < 0.7:
                img = ImageEnhance.Contrast(img).enhance(random.uniform(0.85, 1.20))
            if random.random() < 0.4:
                dx = random.randint(-4, 4)
                dy = random.randint(-2, 2)
                img = img.transform(img.size, Image.Transform.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.Resampling.BILINEAR)
        arr = np.asarray(img, dtype=np.float32) / 255.0
        t = torch.from_numpy(np.transpose(arr, (2, 0, 1)))
        return t, cls_id, float(self_hi)


def train_semantics_model(
    dataset_dir: Path,
    labels_data: dict[str, Any],
    models_dir: Path,
    epochs: int = 24,
) -> dict[str, Any]:
    train_recs = labels_data["splits"]["train"]
    val_recs = labels_data["splits"]["validation"]
    test_recs = labels_data["splits"]["test"]

    train_ds = RowSemanticsDataset(dataset_dir, train_recs, augment=True)
    val_ds = RowSemanticsDataset(dataset_dir, val_recs, augment=False)
    test_ds = RowSemanticsDataset(dataset_dir, test_recs, augment=False)

    # Inverse-sqrt class balancing so rare environmental/ultimate classes are learned without collapsing precision.
    counts = np.bincount([r["class_id"] for r in train_recs], minlength=NUM_SEMANTIC_CLASSES).astype(np.float64)
    counts = np.maximum(counts, 1.0)
    sample_weights = [1.0 / np.sqrt(counts[r["class_id"]]) for r in train_recs]
    sampler = WeightedRandomSampler(sample_weights, num_samples=len(train_recs), replacement=True)

    train_loader = DataLoader(train_ds, batch_size=32, sampler=sampler)
    val_loader = DataLoader(val_ds, batch_size=64, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=64, shuffle=False)

    model = Ow2RowSemanticsNet(NUM_SEMANTIC_CLASSES)
    opt = torch.optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    ce = nn.CrossEntropyLoss(label_smoothing=0.04)
    bce = nn.BCEWithLogitsLoss()

    best_state = {k: v.clone() for k, v in model.state_dict().items()}
    best_val_acc = -1.0

    for ep in range(1, epochs + 1):
        model.train()
        for xb, yb, sb in train_loader:
            opt.zero_grad()
            logits, s_logit = model(xb)
            loss = ce(logits, yb) + 0.25 * bce(s_logit.squeeze(1), sb.float())
            loss.backward()
            opt.step()
        sched.step()

        val_metrics = eval_semantics(model, val_loader)
        if val_metrics["accuracy"] >= best_val_acc:
            best_val_acc = val_metrics["accuracy"]
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        if ep in (1, 8, 16, epochs):
            print(f"[Semantics ep {ep:02d}/{epochs}] val_acc={val_metrics['accuracy']:.3f} val_macro_f1={val_metrics['macro_f1']:.3f}", flush=True)

    model.load_state_dict(best_state)
    model.eval()
    test_metrics = eval_semantics(model, test_loader)

    onnx_path = models_dir / "ow2_row_semantics.onnx"
    dummy = torch.randn(1, 3, SEM_IN_H, SEM_IN_W)
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["row_rgb"],
        output_names=["semantic_logits", "self_highlight_logit"],
        dynamic_axes={
            "row_rgb": {0: "batch"},
            "semantic_logits": {0: "batch"},
            "self_highlight_logit": {0: "batch"},
        },
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(onnx.load(str(onnx_path)))

    # Parity & latency check on ONNX Runtime
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    test_in = np.random.rand(1, 3, SEM_IN_H, SEM_IN_W).astype(np.float32)
    with torch.no_grad():
        pt_sem, pt_self = model(torch.from_numpy(test_in))
    ort_sem, ort_self = sess.run(None, {"row_rgb": test_in})
    max_diff = float(max(np.max(np.abs(pt_sem.numpy() - ort_sem)), np.max(np.abs(pt_self.numpy() - ort_self))))

    lats: list[float] = []
    for _ in range(40):
        t0 = time.perf_counter()
        sess.run(None, {"row_rgb": test_in})
        lats.append((time.perf_counter() - t0) * 1000.0)

    print(
        f"Exported {onnx_path} ({onnx_path.stat().st_size // 1024} KB) | "
        f"test_acc={test_metrics['accuracy']:.3f} macro_f1={test_metrics['macro_f1']:.3f} "
        f"p50={statistics.median(lats):.2f}ms parity_diff={max_diff:.2e}",
        flush=True,
    )
    return {
        "onnx_path": str(onnx_path),
        "onnx_bytes": onnx_path.stat().st_size,
        "params": sum(p.numel() for p in model.parameters()),
        "val_best_acc": round(best_val_acc, 4),
        "test": test_metrics,
        "ort_p50_ms": round(statistics.median(lats), 2),
        "onnx_max_abs_diff": max_diff,
    }


def eval_semantics(model: nn.Module, loader: DataLoader) -> dict[str, Any]:
    model.eval()
    preds_all: list[int] = []
    true_all: list[int] = []
    with torch.no_grad():
        for xb, yb, _ in loader:
            logits, _ = model(xb)
            preds_all.extend(torch.argmax(logits, dim=1).tolist())
            true_all.extend(yb.tolist())

    total = len(true_all)
    acc = sum(1 for p, y in zip(preds_all, true_all) if p == y) / max(1, total)
    per_class: dict[str, dict[str, float]] = {}
    f1s: list[float] = []
    for c, name in enumerate(CLASS_NAMES):
        tp = sum(1 for p, y in zip(preds_all, true_all) if p == c and y == c)
        fp = sum(1 for p, y in zip(preds_all, true_all) if p == c and y != c)
        fn = sum(1 for p, y in zip(preds_all, true_all) if p != c and y == c)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        if (tp + fn) > 0:
            f1s.append(f1)
        per_class[name] = {"support": tp + fn, "tp": tp, "fp": fp, "fn": fn, "f1": round(f1, 4)}
    return {
        "total": total,
        "accuracy": round(acc, 4),
        "macro_f1": round(sum(f1s) / max(1, len(f1s)), 4),
        "per_class": per_class,
    }


# ------------------------------------------------------------------ Stage 1 Fast Detector Training

def load_detection_split(dataset_dir: Path, split: str) -> list[dict[str, Any]]:
    split_dir = dataset_dir / split
    rows: list[dict[str, Any]] = []
    for line in (split_dir / "metadata.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        img = Image.open(split_dir / r["file_name"]).convert("RGB")
        w, h = img.size
        boxes_xyxy = [[float(x), float(y), float(x + bw), float(y + bh)] for x, y, bw, bh in r.get("objects", {}).get("bbox", [])]
        rows.append({"file_name": r["file_name"], "image": img, "w": w, "h": h, "boxes_xyxy": boxes_xyxy})
    return rows


def build_centernet_targets(boxes_xyxy: list[list[float]], orig_w: int, orig_h: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    heatmap = np.zeros((DET_GRID_H, DET_GRID_W), dtype=np.float32)
    reg = np.zeros((4, DET_GRID_H, DET_GRID_W), dtype=np.float32)
    mask = np.zeros((DET_GRID_H, DET_GRID_W), dtype=np.float32)

    sx = DET_GRID_W / orig_w
    sy = DET_GRID_H / orig_h
    yy, xx = np.mgrid[0:DET_GRID_H, 0:DET_GRID_W]

    for x1, y1, x2, y2 in boxes_xyxy:
        cx = 0.5 * (x1 + x2) * sx
        cy = 0.5 * (y1 + y2) * sy
        bw_norm = max(0.01, min(0.99, (x2 - x1) / orig_w))
        bh_norm = max(0.01, min(0.99, (y2 - y1) / orig_h))
        gx = int(max(0, min(DET_GRID_W - 1, np.floor(cx))))
        gy = int(max(0, min(DET_GRID_H - 1, np.floor(cy))))

        sig_x = max(1.0, (x2 - x1) * sx * 0.22)
        sig_y = max(0.85, (y2 - y1) * sy * 0.35)
        gauss = np.exp(-0.5 * (((xx - gx) / sig_x) ** 2 + ((yy - gy) / sig_y) ** 2))
        heatmap = np.maximum(heatmap, gauss.astype(np.float32))

        reg[0, gy, gx] = float(cx - gx)
        reg[1, gy, gx] = float(cy - gy)
        reg[2, gy, gx] = bw_norm
        reg[3, gy, gx] = bh_norm
        mask[gy, gx] = 1.0

    return heatmap, reg, mask


class FastDetDataset(Dataset):
    def __init__(self, rows: list[dict[str, Any]], augment: bool) -> None:
        self.rows = rows
        self.augment = augment

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        r = self.rows[idx]
        img = r["image"]
        boxes = [list(b) for b in r["boxes_xyxy"]]
        w, h = r["w"], r["h"]

        if self.augment:
            if random.random() < 0.7:
                img = ImageEnhance.Brightness(img).enhance(random.uniform(0.82, 1.18))
            if random.random() < 0.7:
                img = ImageEnhance.Contrast(img).enhance(random.uniform(0.85, 1.20))
            if random.random() < 0.5 and boxes:
                dx = random.uniform(-0.04 * w, 0.04 * w)
                dy = random.uniform(-0.04 * h, 0.04 * h)
                img = img.transform((w, h), Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BILINEAR)
                shifted: list[list[float]] = []
                for x1, y1, x2, y2 in boxes:
                    nx1 = max(0.0, min(float(w - 2), x1 + dx))
                    ny1 = max(0.0, min(float(h - 2), y1 + dy))
                    nx2 = max(nx1 + 4.0, min(float(w), x2 + dx))
                    ny2 = max(ny1 + 4.0, min(float(h), y2 + dy))
                    shifted.append([nx1, ny1, nx2, ny2])
                boxes = shifted

        resized = img.resize((DET_IN_W, DET_IN_H), Image.Resampling.BILINEAR)
        arr = np.asarray(resized, dtype=np.float32) / 255.0
        hm, reg, msk = build_centernet_targets(boxes, w, h)
        return (
            torch.from_numpy(np.transpose(arr, (2, 0, 1))),
            torch.from_numpy(hm),
            torch.from_numpy(reg),
            torch.from_numpy(msk),
        )


def centernet_focal_loss(pred_logits: torch.Tensor, gt_hm: torch.Tensor) -> torch.Tensor:
    p = torch.sigmoid(pred_logits).clamp(1e-5, 1.0 - 1e-5)
    pos_mask = (gt_hm >= 0.99).float()
    neg_mask = 1.0 - pos_mask
    pos_loss = -torch.log(p) * ((1.0 - p) ** 2) * pos_mask
    neg_weights = (1.0 - gt_hm) ** 4
    neg_loss = -torch.log(1.0 - p) * (p ** 2) * neg_weights * neg_mask
    num_pos = pos_mask.sum().clamp(min=1.0)
    return (pos_loss.sum() + neg_loss.sum()) / num_pos


def decode_fast_detector_numpy(
    raw: np.ndarray,
    orig_w: int,
    orig_h: int,
    score_thresh: float = 0.35,
    iou_thresh: float = 0.45,
) -> list[dict[str, Any]]:
    """Decode (1, 5, 24, 40) CenterNet output in original image coordinates."""
    arr = raw[0] if raw.ndim == 4 else raw
    sig = lambda z: 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))
    hm = sig(arr[0])

    # Local 3x3 peak NMS on heatmap
    padded = np.pad(hm, 1, mode="constant", constant_values=0.0)
    is_peak = np.ones_like(hm, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            is_peak &= hm >= padded[1 + dy : 1 + dy + DET_GRID_H, 1 + dx : 1 + dx + DET_GRID_W]

    ys, xs = np.where((hm >= score_thresh) & is_peak)
    if len(xs) == 0:
        return []

    boxes: list[list[float]] = []
    scores: list[float] = []
    for gy, gx in zip(ys, xs):
        sc = float(hm[gy, gx])
        off_x = float(sig(arr[1, gy, gx]))
        off_y = float(sig(arr[2, gy, gx]))
        wn = float(sig(arr[3, gy, gx]))
        hn = float(sig(arr[4, gy, gx]))
        cx = ((gx + off_x) / DET_GRID_W) * orig_w
        cy = ((gy + off_y) / DET_GRID_H) * orig_h
        bw = wn * orig_w
        bh = hn * orig_h
        boxes.append([max(0.0, cx - bw / 2.0), max(0.0, cy - bh / 2.0), min(float(orig_w), cx + bw / 2.0), min(float(orig_h), cy + bh / 2.0)])
        scores.append(sc)

    b_arr = np.asarray(boxes, dtype=np.float32)
    s_arr = np.asarray(scores, dtype=np.float32)
    order = np.argsort(-s_arr)
    keep: list[int] = []
    areas = np.maximum(0.0, b_arr[:, 2] - b_arr[:, 0]) * np.maximum(0.0, b_arr[:, 3] - b_arr[:, 1])
    while len(order) > 0:
        i = int(order[0])
        keep.append(i)
        if len(order) == 1:
            break
        rest = order[1:]
        xx1 = np.maximum(b_arr[i, 0], b_arr[rest, 0])
        yy1 = np.maximum(b_arr[i, 1], b_arr[rest, 1])
        xx2 = np.minimum(b_arr[i, 2], b_arr[rest, 2])
        yy2 = np.minimum(b_arr[i, 3], b_arr[rest, 3])
        inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
        union = areas[i] + areas[rest] - inter
        iou = np.where(union > 0.0, inter / union, 0.0)
        order = rest[iou <= iou_thresh]

    return [{"xyxy": boxes[i], "confidence": scores[i]} for i in keep]


def box_iou_xyxy(a: Sequence[float], b: Sequence[float]) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = max(0.0, (a[2] - a[0]) * (a[3] - a[1])) + max(0.0, (b[2] - b[0]) * (b[3] - b[1])) - inter
    return inter / union if union > 0 else 0.0


def eval_detector_split(
    infer_fn,
    rows: list[dict[str, Any]],
    iou_thresh: float = 0.50,
) -> dict[str, Any]:
    tp_total = fp_total = fn_total = 0
    lats: list[float] = []
    for r in rows:
        t0 = time.perf_counter()
        preds = infer_fn(r["image"], r["w"], r["h"])
        lats.append((time.perf_counter() - t0) * 1000.0)
        gt = r["boxes_xyxy"]
        matched_gt: set[int] = set()
        for p in sorted(preds, key=lambda d: -d["confidence"]):
            best_iou, best_j = 0.0, -1
            for j, g in enumerate(gt):
                if j in matched_gt:
                    continue
                ov = box_iou_xyxy(p["xyxy"], g)
                if ov > best_iou:
                    best_iou, best_j = ov, j
            if best_iou >= iou_thresh and best_j >= 0:
                matched_gt.add(best_j)
                tp_total += 1
            else:
                fp_total += 1
        fn_total += len(gt) - len(matched_gt)

    prec = tp_total / (tp_total + fp_total) if (tp_total + fp_total) else 0.0
    rec = tp_total / (tp_total + fn_total) if (tp_total + fn_total) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return {
        "images": len(rows),
        "tp": tp_total,
        "fp": fp_total,
        "fn": fn_total,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "p50_ms": round(statistics.median(lats), 2) if lats else 0.0,
        "p95_ms": round(sorted(lats)[int(0.95 * (len(lats) - 1))], 2) if lats else 0.0,
    }


def train_fast_detector(
    dataset_dir: Path,
    models_dir: Path,
    epochs: int = 36,
) -> dict[str, Any]:
    train_rows = load_detection_split(dataset_dir, "train")
    val_rows = load_detection_split(dataset_dir, "validation")
    test_rows = load_detection_split(dataset_dir, "test")

    train_loader = DataLoader(FastDetDataset(train_rows, augment=True), batch_size=24, shuffle=True)
    model = Ow2FastKillfeedDetector()
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)

    def pt_infer(im: Image.Image, w: int, h: int, thresh: float = 0.35):
        arr = np.asarray(im.resize((DET_IN_W, DET_IN_H), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        t = torch.from_numpy(np.transpose(arr, (2, 0, 1))[None])
        with torch.no_grad():
            out = model(t).numpy()
        return decode_fast_detector_numpy(out, w, h, score_thresh=thresh)

    best_f1 = -1.0
    best_state = {k: v.clone() for k, v in model.state_dict().items()}

    for ep in range(1, epochs + 1):
        model.train()
        tot_loss = 0.0
        for xb, hm, reg, msk in train_loader:
            opt.zero_grad()
            out = model(xb)
            hm_loss = centernet_focal_loss(out[:, 0], hm)
            m = msk.unsqueeze(1)
            pos_cnt = m.sum().clamp(min=1.0)
            pred_box = torch.sigmoid(out[:, 1:5])
            box_loss = (torch.abs(pred_box - reg) * m).sum() / pos_cnt
            loss = hm_loss + 6.0 * box_loss
            loss.backward()
            opt.step()
            tot_loss += float(loss.item())
        sched.step()

        if ep in (1, 12, 24, epochs) or ep >= epochs - 6:
            model.eval()
            vm = eval_detector_split(pt_infer, val_rows)
            if vm["f1"] >= best_f1:
                best_f1 = vm["f1"]
                best_state = {k: v.clone() for k, v in model.state_dict().items()}
            if ep in (1, 12, 24, epochs):
                print(f"[FastDet ep {ep:02d}/{epochs}] loss={tot_loss/len(train_loader):.3f} val_f1={vm['f1']:.3f} (P={vm['precision']:.3f} R={vm['recall']:.3f})", flush=True)

    model.load_state_dict(best_state)
    model.eval()

    # Tune confidence threshold on validation split only
    best_thresh = 0.35
    best_th_f1 = -1.0
    for th in (0.28, 0.32, 0.36, 0.40, 0.45):
        m = eval_detector_split(lambda im, w, h, _t=th: pt_infer(im, w, h, _t), val_rows)
        if m["f1"] > best_th_f1:
            best_th_f1 = m["f1"]
            best_thresh = th

    onnx_path = models_dir / "ow2_fast_detector.onnx"
    dummy = torch.randn(1, 3, DET_IN_H, DET_IN_W)
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["image_rgb"],
        output_names=["heatmap_boxes"],
        dynamic_axes={"image_rgb": {0: "batch"}, "heatmap_boxes": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(onnx.load(str(onnx_path)))

    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    test_in = np.random.rand(1, 3, DET_IN_H, DET_IN_W).astype(np.float32)
    with torch.no_grad():
        pt_out = model(torch.from_numpy(test_in)).numpy()
    ort_out = sess.run(None, {"image_rgb": test_in})[0]
    max_diff = float(np.max(np.abs(pt_out - ort_out)))

    def ort_infer(im: Image.Image, w: int, h: int):
        arr = np.asarray(im.resize((DET_IN_W, DET_IN_H), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        raw = sess.run(None, {"image_rgb": np.transpose(arr, (2, 0, 1))[None]})[0]
        return decode_fast_detector_numpy(raw, w, h, score_thresh=best_thresh)

    fast_test = eval_detector_split(ort_infer, test_rows)
    fast_test["tuned_threshold"] = best_thresh

    # Benchmark baseline YOLOv8s killfeed.onnx if present on disk
    yolo_test: dict[str, Any] | None = None
    if DEFAULT_YOLOV8_PATH.is_file():
        integrations_dir = Path(__file__).resolve().parents[1] / "integrations"
        sys.path.insert(0, str(integrations_dir))
        import ow2_onnx_screen_watcher as watcher  # noqa: E402

        ysess = ort.InferenceSession(str(DEFAULT_YOLOV8_PATH), providers=["CPUExecutionProvider"])
        yin = ysess.get_inputs()[0].name
        yout = ysess.get_outputs()[0].name

        def yolo_infer(im: Image.Image, w: int, h: int):
            tensor, scale, (pad_x, pad_y) = watcher.letterbox_rgb(im, 640)
            raw = ysess.run([yout], {yin: tensor})[0]
            dets = watcher.decode_yolov8_output(raw, conf_threshold=0.25, iou_threshold=0.45)
            return [
                {
                    "xyxy": [
                        max(0.0, (d.x1 - pad_x) / scale),
                        max(0.0, (d.y1 - pad_y) / scale),
                        min(float(w), (d.x2 - pad_x) / scale),
                        min(float(h), (d.y2 - pad_y) / scale),
                    ],
                    "confidence": d.confidence,
                }
                for d in dets
            ]

        yolo_test = eval_detector_split(yolo_infer, test_rows)
        yolo_test["onnx_bytes"] = DEFAULT_YOLOV8_PATH.stat().st_size

    for r in train_rows + val_rows + test_rows:
        r["image"].close()

    print(
        f"Exported {onnx_path} ({onnx_path.stat().st_size // 1024} KB) | "
        f"test F1={fast_test['f1']:.3f} (P={fast_test['precision']:.3f} R={fast_test['recall']:.3f}) "
        f"p50={fast_test['p50_ms']:.2f}ms parity={max_diff:.2e}",
        flush=True,
    )
    if yolo_test:
        print(f"Baseline YOLOv8s ({yolo_test['onnx_bytes'] // 1024} KB): test F1={yolo_test['f1']:.3f} p50={yolo_test['p50_ms']:.2f}ms", flush=True)

    return {
        "onnx_path": str(onnx_path),
        "onnx_bytes": onnx_path.stat().st_size,
        "params": sum(p.numel() for p in model.parameters()),
        "val_best_f1": round(best_f1, 4),
        "fast_detector_test": fast_test,
        "yolov8s_baseline_test": yolo_test,
        "onnx_max_abs_diff": max_diff,
    }


def main(argv: Sequence[str] | None = None) -> int:
    torch.set_num_threads(min(8, os.cpu_count() or 4))
    set_seed(42)

    p = argparse.ArgumentParser(description="Train & export 2-stage OW2 deep learning ONNX models")
    p.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_DIR)
    p.add_argument("--models", type=Path, default=DEFAULT_MODELS_DIR)
    p.add_argument("--sem-epochs", type=int, default=24)
    p.add_argument("--det-epochs", type=int, default=36)
    args = p.parse_args(argv)

    args.models.mkdir(parents=True, exist_ok=True)
    labels_path = args.dataset / "row_semantics_labels.json"
    labels_data = json.loads(labels_path.read_text(encoding="utf-8"))

    sem_res = train_semantics_model(args.dataset, labels_data, args.models, epochs=args.sem_epochs)
    det_res = train_fast_detector(args.dataset, args.models, epochs=args.det_epochs)

    report = {"row_semantics": sem_res, "fast_detector": det_res}
    out_json = Path(__file__).resolve().parent / "BENCHMARK_RESULTS.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved benchmark report -> {out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
