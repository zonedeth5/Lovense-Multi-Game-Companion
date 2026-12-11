#!/usr/bin/env python3
"""Reproduce the public Overwatch 2 killfeed detector on its pinned test split.

Downloads are kept under this script's local assets/ directory. Results and
SHA-256 manifests are written under results/. No game process or live service
is accessed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path
from typing import Any

from huggingface_hub import hf_hub_download, snapshot_download
from PIL import Image
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
RESULTS = ROOT / "results"
DATASET_ID = "tnguyen2002/overwatch2-killfeed-rows"
DATASET_REVISION = "c00fbe7"
MODEL_ID = "tnguyen2002/overwatch2-killfeed-detector"
MODEL_REVISION = "192d5a7"
MODEL_FILENAME = "killfeed.onnx"
CONFIDENCE = 0.25
IMAGE_SIZE = 640
IOU_THRESHOLDS = (0.50, 0.75)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def box_iou(a: list[float], b: list[float]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    intersection = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - intersection
    return intersection / union if union > 0 else 0.0


def load_ground_truth(metadata_path: Path, image_dir: Path) -> dict[str, list[list[float]]]:
    ground_truth: dict[str, list[list[float]]] = {}
    with metadata_path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            filename = row["file_name"]
            if Path(filename).name != filename:
                raise ValueError(f"Unexpected non-basename file_name at line {line_number}")
            objects = row.get("objects", {})
            boxes = objects.get("bbox", [])
            # Dataset metadata uses COCO [x, y, width, height] pixel boxes.
            ground_truth[filename] = [
                [float(x), float(y), float(x) + float(w), float(y) + float(h)]
                for x, y, w, h in boxes
            ]
            if not (image_dir / filename).is_file():
                raise FileNotFoundError(f"Metadata image is missing: {filename}")
    return ground_truth


def match_counts(
    truth: list[list[float]], predictions: list[dict[str, Any]], threshold: float
) -> tuple[int, int, int]:
    candidates: list[tuple[float, int, int]] = []
    for truth_index, gt in enumerate(truth):
        for prediction_index, prediction in enumerate(predictions):
            overlap = box_iou(gt, prediction["xyxy"])
            if overlap >= threshold:
                candidates.append((overlap, truth_index, prediction_index))
    candidates.sort(reverse=True)
    used_truth: set[int] = set()
    used_predictions: set[int] = set()
    for _, truth_index, prediction_index in candidates:
        if truth_index not in used_truth and prediction_index not in used_predictions:
            used_truth.add(truth_index)
            used_predictions.add(prediction_index)
    tp = len(used_truth)
    fp = len(predictions) - tp
    fn = len(truth) - tp
    return tp, fp, fn


def download_assets() -> tuple[Path, Path]:
    ASSETS.mkdir(parents=True, exist_ok=True)
    dataset_dir = Path(snapshot_download(
        repo_id=DATASET_ID,
        repo_type="dataset",
        revision=DATASET_REVISION,
        local_dir=str(ASSETS / "dataset"),
        allow_patterns=["test/*"],
        max_workers=4,
    ))
    model_path = Path(hf_hub_download(
        repo_id=MODEL_ID,
        filename=MODEL_FILENAME,
        revision=MODEL_REVISION,
        local_dir=str(ASSETS / "model"),
    ))
    return dataset_dir, model_path


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    dataset_dir, model_path = download_assets()
    test_dir = dataset_dir / "test"
    metadata_path = test_dir / "metadata.jsonl"
    if not metadata_path.is_file():
        raise FileNotFoundError(f"Expected metadata file: {metadata_path}")

    truth_by_file = load_ground_truth(metadata_path, test_dir)
    image_paths = sorted(test_dir / name for name in truth_by_file)
    if not image_paths:
        raise RuntimeError("No test images were found in metadata.jsonl")
    if len(image_paths) != 45:
        raise RuntimeError(f"Expected 45 pinned test images; found {len(image_paths)}")

    # Hash every staged test file and the model before inference.
    staged_files = sorted(
        path for path in test_dir.rglob("*") if path.is_file()
    ) + [model_path, ROOT / "run_killfeed_baseline.py", ROOT / "requirements.txt"]
    hash_manifest = {
        str(path.relative_to(ROOT)): {
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in staged_files
    }
    (RESULTS / "sha256_manifest.json").write_text(
        json.dumps(hash_manifest, indent=2) + "\n", encoding="utf-8"
    )

    model = YOLO(str(model_path), task="detect")
    per_image: list[dict[str, Any]] = []
    raw_predictions: dict[str, Any] = {}
    measured_latencies: list[float] = []

    for index, image_path in enumerate(image_paths):
        with Image.open(image_path) as image:
            image.verify()
        started = time.perf_counter()
        result = model.predict(
            source=str(image_path),
            imgsz=IMAGE_SIZE,
            conf=CONFIDENCE,
            verbose=False,
            device="cpu",
        )[0]
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if index > 0:  # Exclude first-call warm-up from latency summary.
            measured_latencies.append(elapsed_ms)

        predictions: list[dict[str, Any]] = []
        if result.boxes is not None:
            xyxy = result.boxes.xyxy.cpu().tolist()
            confidences = result.boxes.conf.cpu().tolist()
            classes = result.boxes.cls.cpu().tolist()
            for box, confidence, class_id in zip(xyxy, confidences, classes):
                predictions.append({
                    "xyxy": [float(v) for v in box],
                    "confidence": float(confidence),
                    "class_id": int(class_id),
                })

        truth = truth_by_file[image_path.name]
        counts = {
            f"iou_{int(threshold * 100)}": match_counts(truth, predictions, threshold)
            for threshold in IOU_THRESHOLDS
        }
        row: dict[str, Any] = {
            "image": image_path.name,
            "ground_truth": len(truth),
            "predictions": len(predictions),
            "latency_ms": round(elapsed_ms, 4),
        }
        for key, (tp, fp, fn) in counts.items():
            row[f"{key}_tp"] = tp
            row[f"{key}_fp"] = fp
            row[f"{key}_fn"] = fn
        per_image.append(row)
        raw_predictions[image_path.name] = {
            "ground_truth_xyxy": truth,
            "predictions": predictions,
            "latency_ms": elapsed_ms,
        }

    csv_path = RESULTS / "per_image_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(per_image[0]))
        writer.writeheader()
        writer.writerows(per_image)

    (RESULTS / "raw_predictions.json").write_text(
        json.dumps(raw_predictions, indent=2) + "\n", encoding="utf-8"
    )

    metrics: dict[str, Any] = {}
    for threshold in IOU_THRESHOLDS:
        key = f"iou_{int(threshold * 100)}"
        tp = sum(row[f"{key}_tp"] for row in per_image)
        fp = sum(row[f"{key}_fp"] for row in per_image)
        fn = sum(row[f"{key}_fn"] for row in per_image)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        metrics[key] = {
            "tp": tp, "fp": fp, "fn": fn,
            "precision": precision, "recall": recall, "f1": f1,
        }

    summary = {
        "status": "LOCAL_INFERENCE_COMPLETED",
        "dataset": {"repo": DATASET_ID, "revision": DATASET_REVISION},
        "model": {"repo": MODEL_ID, "revision": MODEL_REVISION, "file": MODEL_FILENAME},
        "input": {"images": len(image_paths), "confidence": CONFIDENCE, "image_size": IMAGE_SIZE,
                  "device": "cpu", "first_call_excluded_from_latency": True},
        "metrics": metrics,
        "latency_scope": "Per-image model.predict wall time; includes image loading/decoding, preprocessing, inference, and postprocessing; excludes model initialization and downloads.",
        "latency_ms": {
            "measured_images": len(measured_latencies),
            "p50": percentile(measured_latencies, 0.50),
            "p95": percentile(measured_latencies, 0.95),
            "mean": statistics.fmean(measured_latencies) if measured_latencies else None,
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "ultralytics": __import__("ultralytics").__version__,
            "pillow": __import__("PIL").__version__,
            "huggingface_hub": __import__("huggingface_hub").__version__,
            "onnxruntime": __import__("onnxruntime").__version__,
            "numpy": __import__("numpy").__version__,
        },
        "hash_manifest": "sha256_manifest.json",
        "raw_predictions": "raw_predictions.json",
        "per_image_results": "per_image_results.csv",
        "notes": [
            "Greedy one-to-one IoU matching; detections are a single class.",
            "Dataset images are already cropped to the killfeed band.",
            "This is a local CPU reproduction, not a live-game or end-to-end integration test.",
            "Source recording group independence is not established by this runner.",
        ],
    }
    (RESULTS / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
