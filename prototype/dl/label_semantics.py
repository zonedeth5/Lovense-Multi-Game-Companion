"""Extract killfeed row crops + hard negatives and assign semantic labels.

5 Semantic Classes:
  0: not_kill_row               (hard-negative HUD/background crops)
  1: ally_elimination           (Blue -> Red ordinary kill)
  2: ultimate_or_crit_elim      (Blue -> Red with Ultimate badge or critical icon)
  3: enemy_kill                 (Red -> Blue enemy eliminated ally/player)
  4: environmental_or_self_fall (Single-sided [> fall -> Victim] row)

Also computes weak-supervision `self_highlight` flag and renders a numbered
contact sheet of all held-out `test` split rows for direct visual verification.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CLASS_NAMES = [
    "not_kill_row",
    "ally_elimination",
    "ultimate_or_crit_elim",
    "enemy_kill",
    "environmental_or_self_fall",
]
CROP_W = 224
CROP_H = 48
DEFAULT_DATASET_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "dataset"
DEFAULT_CONTACT_SHEET = Path.home() / "Downloads" / "ow2-public-gameplay" / "detections" / "test_rows_contact_sheet.png"


def extract_padded_crop(img: Image.Image, bbox_xywh: Sequence[float], pad_frac: float = 0.04) -> Image.Image:
    w_img, h_img = img.size
    x, y, w, h = (float(bbox_xywh[0]), float(bbox_xywh[1]), float(bbox_xywh[2]), float(bbox_xywh[3]))
    px = w * pad_frac
    py = h * pad_frac
    x1 = max(0, int(round(x - px)))
    y1 = max(0, int(round(y - py)))
    x2 = min(w_img, int(round(x + w + px)))
    y2 = min(h_img, int(round(y + h + py)))
    if x2 <= x1 + 4:
        x2 = min(w_img, x1 + 8)
    if y2 <= y1 + 4:
        y2 = min(h_img, y1 + 8)
    return img.crop((x1, y1, x2, y2)).convert("RGB")


def heuristic_row_semantics(crop: Image.Image, bbox_w_frac: float) -> tuple[int, int]:
    """Return (semantic_class_id, self_highlight) from Overwatch 2 HUD color/geometry."""
    arr = np.asarray(crop.resize((CROP_W, CROP_H), Image.Resampling.BILINEAR), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    left = arr[8:40, 8:76, :]
    right = arr[8:40, 148:216, :]
    center = arr[6:42, 92:136, :]

    def blue_minus_red(patch: np.ndarray) -> float:
        return float(np.mean(patch[:, :, 2] - patch[:, :, 0]))

    def team_chroma(patch: np.ndarray) -> float:
        mx = np.max(patch, axis=2)
        mn = np.min(patch, axis=2)
        return float(np.mean(mx - mn))

    left_br = blue_minus_red(left)
    right_br = blue_minus_red(right)
    left_chr = team_chroma(left)
    right_chr = team_chroma(right)

    # Single-sided environmental/fall row: narrow box or missing left colored card while right card is colored.
    if bbox_w_frac < 0.34 and left_chr < 28.0 and right_chr > 24.0:
        cls = 4
    elif left_br > 10.0 and right_br < -10.0:
        # Blue -> Red (Ally elimination). Check center region for bright white Ult circle or bright red crit arrow.
        c_min = np.min(center, axis=2)
        c_r_dom = center[:, :, 0] - center[:, :, 2]
        white_frac = float(np.mean(c_min > 195.0))
        red_crit_frac = float(np.mean((center[:, :, 0] > 180.0) & (c_r_dom > 85.0)))
        if white_frac > 0.16 or red_crit_frac > 0.10:
            cls = 2
        else:
            cls = 1
    elif left_br < -10.0 and right_br > 10.0:
        cls = 3
    elif right_br < -15.0 and left_chr >= 20.0:
        cls = 1
    elif right_br > 15.0 and left_chr >= 20.0:
        cls = 3
    else:
        cls = 4 if right_chr > left_chr + 10.0 else 1

    # Self-player cards have a bright white/cyan or bright warm outer rim.
    top_edge = np.mean(arr[0:3, :, :])
    bot_edge = np.mean(arr[-3:, :, :])
    self_hi = 1 if max(top_edge, bot_edge) > 175.0 else 0
    return cls, self_hi


def box_iou_xywh(a: Sequence[float], b: Sequence[float]) -> float:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = max(0.0, aw * ah) + max(0.0, bw * bh) - inter
    return inter / union if union > 0 else 0.0


def sample_hard_negatives(
    img_w: int,
    img_h: int,
    gt_boxes: list[list[float]],
    rng: np.random.Generator,
    count: int = 2,
) -> list[list[float]]:
    out: list[list[float]] = []
    for _ in range(count * 8):
        if len(out) >= count:
            break
        bw = float(rng.uniform(0.32, 0.58) * img_w)
        bh = float(rng.uniform(0.075, 0.13) * img_h)
        bx = float(rng.uniform(0.05, max(0.06, 0.96 - bw / img_w)) * img_w)
        by = float(rng.uniform(0.04, max(0.05, 0.92 - bh / img_h)) * img_h)
        cand = [bx, by, bw, bh]
        if all(box_iou_xywh(cand, gt) < 0.05 for gt in gt_boxes):
            out.append(cand)
    return out


def build_labels(
    dataset_dir: Path,
    contact_sheet_path: Path,
    verified_test_overrides: Path | None = None,
) -> dict[str, Any]:
    rng = np.random.default_rng(42)
    overrides: dict[str, int] = {}
    if verified_test_overrides and verified_test_overrides.is_file():
        overrides = json.loads(verified_test_overrides.read_text(encoding="utf-8"))

    splits_out: dict[str, list[dict[str, Any]]] = {}
    test_tiles: list[tuple[int, Image.Image, int, int]] = []
    test_idx = 0

    for split in ("train", "validation", "test"):
        split_dir = dataset_dir / split
        meta_path = split_dir / "metadata.jsonl"
        records: list[dict[str, Any]] = []
        for line in meta_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            fname = row["file_name"]
            img_path = split_dir / fname
            with Image.open(img_path) as img:
                w_img, h_img = img.size
                gt_boxes = [list(map(float, b)) for b in row.get("objects", {}).get("bbox", [])]
                for box in gt_boxes:
                    crop = extract_padded_crop(img, box)
                    cls, self_hi = heuristic_row_semantics(crop, box[2] / max(1, w_img))
                    item: dict[str, Any] = {
                        "split": split,
                        "file_name": fname,
                        "bbox_xywh": box,
                        "class_id": cls,
                        "class_name": CLASS_NAMES[cls],
                        "self_highlight": self_hi,
                        "is_negative": False,
                    }
                    if split == "test":
                        key = str(test_idx)
                        if key in overrides:
                            cls = int(overrides[key])
                            item["class_id"] = cls
                            item["class_name"] = CLASS_NAMES[cls]
                            item["verified"] = True
                        item["test_box_index"] = test_idx
                        test_tiles.append((test_idx, crop.resize((CROP_W, CROP_H), Image.Resampling.BILINEAR), cls, self_hi))
                        test_idx += 1
                    records.append(item)

                neg_count = 2 if gt_boxes else 3
                for neg_box in sample_hard_negatives(w_img, h_img, gt_boxes, rng, count=neg_count):
                    records.append(
                        {
                            "split": split,
                            "file_name": fname,
                            "bbox_xywh": neg_box,
                            "class_id": 0,
                            "class_name": CLASS_NAMES[0],
                            "self_highlight": 0,
                            "is_negative": True,
                        }
                    )
        splits_out[split] = records

    # Render numbered contact sheet for all positive held-out test boxes.
    if test_tiles:
        cols = 3
        tile_w = CROP_W + 180
        tile_h = CROP_H + 14
        rows_cnt = (len(test_tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tile_w, rows_cnt * tile_h), (24, 24, 30))
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.load_default()
        for idx, tile, cls, self_hi in test_tiles:
            r = idx // cols
            c = idx % cols
            ox = c * tile_w + 6
            oy = r * tile_h + 6
            sheet.paste(tile, (ox, oy))
            label_txt = f"#{idx:02d} {CLASS_NAMES[cls][:13]} s={self_hi}"
            draw.text((ox + CROP_W + 8, oy + 14), label_txt, fill=(235, 235, 235), font=font)
        contact_sheet_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(contact_sheet_path)

    out_path = dataset_dir / "row_semantics_labels.json"
    out_path.write_text(json.dumps({"class_names": CLASS_NAMES, "splits": splits_out}, indent=2), encoding="utf-8")
    summary = {
        split: {CLASS_NAMES[c]: sum(1 for r in rows if r["class_id"] == c) for c in range(len(CLASS_NAMES))}
        for split, rows in splits_out.items()
    }
    print(f"Saved {out_path} and contact sheet {contact_sheet_path} ({len(test_tiles)} test boxes)")
    print(json.dumps(summary, indent=2))
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build semantic row labels & contact sheet")
    p.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_DIR)
    p.add_argument("--contact-sheet", type=Path, default=DEFAULT_CONTACT_SHEET)
    p.add_argument("--overrides", type=Path, default=Path(__file__).resolve().parent / "verified_test_row_labels.json")
    args = p.parse_args(argv)
    build_labels(args.dataset, args.contact_sheet, args.overrides)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
