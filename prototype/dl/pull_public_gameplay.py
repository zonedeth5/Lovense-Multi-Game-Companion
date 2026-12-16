"""Download & verify public Overwatch 2 gameplay MP4 videos and labeled killfeed dataset.

Saves assets outside Git under %USERPROFILE%\\Downloads\\ow2-public-gameplay\\:
  - videos/      (public Internet Archive Overwatch 2 gameplay MP4 clips)
  - dataset/     (full 3-split tnguyen2002/overwatch2-killfeed-rows: train/val/test)
  - models/      (trained ONNX models)
  - detections/  (annotated keyframes & contact sheets)
  - manifest.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path
from typing import Any, Sequence

import cv2
from huggingface_hub import snapshot_download

DEFAULT_ROOT = Path.home() / "Downloads" / "ow2-public-gameplay"
DATASET_ID = "tnguyen2002/overwatch2-killfeed-rows"
DATASET_REV = "79efedbdc6ebb88d4b935ea0b39cb1b07a91800a"

PUBLIC_VIDEO_SOURCES: list[dict[str, str]] = [
    {
        "filename": "ow2_match_clip_01_full.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/file_24-07-08_23-26-53.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match gameplay clip 01 (full quality)",
    },
    {
        "filename": "ow2_match_clip_02_full.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/file_24-07-09_11-06-12.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match gameplay clip 02 (full quality)",
    },
    {
        "filename": "ow2_match_clip_01_preview.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/file_24-07-08_23-26-53.ia.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 01 (lightweight stream)",
    },
    {
        "filename": "ow2_match_clip_03_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-08_23-34-35.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 03 (HDRNR cut)",
    },
    {
        "filename": "ow2_venture_gameplay.mp4",
        "url": "https://archive.org/download/youtube-JF6tLqe_FSA/JF6tLqe_FSA.mp4",
        "license": "Public Archive",
        "description": "Overwatch 2 Venture hero gameplay showcase",
    },
    {
        "filename": "ow2_pvp_gameplay.mp4",
        "url": "https://archive.org/download/youtube-_KocS-MlEcg/_KocS-MlEcg.mp4",
        "license": "Public Archive",
        "description": "Overwatch 2 PVP gameplay footage",
    },
    {
        "filename": "ow2_match_clip_04_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-09_20-53-55.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match gameplay clip 04 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_05_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-11_09-15-38.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match gameplay clip 05 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_06_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-08_23-31-56.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match gameplay clip 06 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_07_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-08_23-39-09.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 07 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_08_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-08_23-36-49.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 08 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_09_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-09_07-50-27.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 09 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_10_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-09_07-52-47.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 10 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_11_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-09_11-08-18.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 11 (HDRNR cut)",
    },
    {
        "filename": "ow2_match_clip_12_hdrnr.mp4",
        "url": "https://archive.org/download/2024-10-13_-_rec-overwatch-1/HDR/file_24-07-09_20-49-31.mp4_cut.mkv_HDRNR_.mp4",
        "license": "GPL-3.0",
        "description": "1st-person Overwatch 2 match clip 12 (HDRNR cut)",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video(path: Path) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise IOError(f"OpenCV could not open video: {path}")
    try:
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        dur = round(frames / fps, 2) if fps > 0 else 0.0
        ok, frame = cap.read()
        return {
            "readable": bool(ok and frame is not None),
            "width": w,
            "height": h,
            "fps": round(fps, 3),
            "frame_count": frames,
            "duration_sec": dur,
        }
    finally:
        cap.release()


def download_file(url: str, dest: Path, timeout_sec: float = 180.0) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    if curl_bin:
        subprocess.run(
            [
                curl_bin,
                "-4",
                "-fSL",
                "--retry",
                "2",
                "--connect-timeout",
                "15",
                "--max-time",
                str(int(timeout_sec)),
                "-A",
                "LMGC-Gameplay-Puller/0.1",
                "-o",
                str(tmp),
                url,
            ],
            check=True,
        )
    else:
        req = urllib.request.Request(url, headers={"User-Agent": "LMGC-Gameplay-Puller/0.1"})
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp, tmp.open("wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 1024)
    tmp.replace(dest)


def pull_all(root: Path, skip_large: bool = False) -> dict[str, Any]:
    videos_dir = root / "videos"
    dataset_dir = root / "dataset"
    models_dir = root / "models"
    detections_dir = root / "detections"
    for d in (videos_dir, dataset_dir, models_dir, detections_dir):
        d.mkdir(parents=True, exist_ok=True)

    print(f"Pulling Hugging Face dataset {DATASET_ID} @ {DATASET_REV} -> {dataset_dir}", flush=True)
    snap_path = Path(
        snapshot_download(
            repo_id=DATASET_ID,
            repo_type="dataset",
            revision=DATASET_REV,
            local_dir=str(dataset_dir),
        )
    )
    split_counts: dict[str, int] = {}
    for split in ("train", "validation", "test"):
        meta = snap_path / split / "metadata.jsonl"
        if meta.is_file():
            split_counts[split] = sum(1 for line in meta.read_text(encoding="utf-8").splitlines() if line.strip())
        else:
            split_counts[split] = 0
    print(f"Dataset ready: {split_counts}", flush=True)

    videos_meta: list[dict[str, Any]] = []
    for item in PUBLIC_VIDEO_SOURCES:
        fname = item["filename"]
        dest = videos_dir / fname
        if skip_large and "full" in fname and not (dest.is_file() and dest.stat().st_size > 100_000):
            continue
        status = "CACHED"
        if not (dest.is_file() and dest.stat().st_size > 100_000):
            print(f"Downloading {fname} from {item['url']} ...", flush=True)
            try:
                download_file(item["url"], dest)
                status = "DOWNLOADED"
            except Exception as exc:
                print(f"  FAILED {fname}: {exc}", flush=True)
                videos_meta.append({**item, "status": f"ERROR:{exc}"})
                continue
        probe = probe_video(dest)
        digest = sha256_file(dest)
        rec = {
            **item,
            "path": str(dest),
            "bytes": dest.stat().st_size,
            "sha256": digest,
            "status": status,
            **probe,
        }
        videos_meta.append(rec)
        print(
            f"  {fname}: {probe['width']}x{probe['height']} @ {probe['fps']}fps "
            f"({probe['duration_sec']}s, {rec['bytes'] // 1024} KB) [{status}]",
            flush=True,
        )

    manifest = {
        "root": str(root),
        "dataset": {"repo_id": DATASET_ID, "revision": DATASET_REV, "path": str(snap_path), "splits": split_counts},
        "videos": videos_meta,
    }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Pull public Overwatch 2 gameplay videos and killfeed dataset")
    p.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    p.add_argument("--skip-large", action="store_true", help="Skip ~80MB full clips")
    args = p.parse_args(argv)
    pull_all(args.root, skip_large=args.skip_large)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
