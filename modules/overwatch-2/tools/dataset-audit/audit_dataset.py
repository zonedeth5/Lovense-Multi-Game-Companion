#!/usr/bin/env python3
"""Read-only audit for local YOLO detection exports and COCO instances JSON."""
from __future__ import annotations
import argparse, csv, hashlib, hmac, json, math, re, secrets, sys, uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
try:
    from PIL import Image
except Exception:
    Image = None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path: Path | None) -> dict:
    if path is None:
        return {}
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict) or not isinstance(obj.get("images", {}), dict):
        raise ValueError("Manifest must contain an images mapping")
    return obj.get("images", {})


def split_from_path(path: Path, root: Path) -> str:
    parts = [p.lower() for p in path.relative_to(root).parts]
    for token in ("train", "valid", "val", "validation", "test"):
        if token in parts:
            return "val" if token in ("valid", "validation") else token
    return "unknown"


def parse_names(root: Path) -> dict[int, str]:
    for candidate in (root / "classes.txt", root / "obj.names"):
        if candidate.is_file():
            return {i: line.strip() for i, line in enumerate(
                candidate.read_text(encoding="utf-8-sig").splitlines()) if line.strip()}
    names = {}
    yaml = root / "data.yaml"
    if yaml.is_file():
        text = yaml.read_text(encoding="utf-8-sig")
        m = re.search(r"(?ms)^names\s*:\s*\[(.*?)\]\s*$", text)
        if m:
            vals = re.findall(r"['\"]([^'\"]+)['\"]|([^,\s]+)", m.group(1))
            return {i: a or b for i, (a, b) in enumerate(vals)}
        m = re.search(r"(?ms)^names\s*:\s*\n((?:\s+\d+\s*:\s*.*\n?)+)", text)
        if m:
            for idx, name in re.findall(r"^\s*(\d+)\s*:\s*['\"]?(.*?)['\"]?\s*$", m.group(1), re.M):
                names[int(idx)] = name
    return names


def image_info(path: Path):
    digest = sha256_file(path)
    if Image is None:
        return digest, None, None, "PILLOW_UNAVAILABLE"
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            return digest, int(im.width), int(im.height), None
    except Exception as exc:
        return digest, None, None, f"{type(exc).__name__}: {exc}"


def dhash(path: Path) -> int | None:
    if Image is None:
        return None
    try:
        with Image.open(path) as im:
            px = list(im.convert("L").resize((9, 8)).tobytes())
        bits = 0
        for y in range(8):
            for x in range(8):
                bits = (bits << 1) | int(px[y * 9 + x] > px[y * 9 + x + 1])
        return bits
    except Exception:
        return None


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def build_privacy_telemetry(image_rows: list[dict], issues: list[dict], object_count: int,
                            duplicate_group_count: int, perceptual_candidate_count: int,
                            salt: bytes | None = None) -> dict:
    """Build per-run pseudonymous telemetry; never exports paths, content hashes, or the key."""
    key = secrets.token_bytes(32) if salt is None else salt
    if not isinstance(key, bytes) or len(key) < 16:
        raise ValueError("telemetry salt must contain at least 16 bytes")
    allowed_splits = {"train", "val", "test", "unknown"}
    assets = []
    for row in image_rows:
        relative_path = str(row.get("path", ""))
        asset_id = hmac.new(key, relative_path.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
        split = str(row.get("split", "unknown")).lower()
        if split not in allowed_splits:
            split = "unknown"
        decode_status = row.get("decode_status", "NOT_CHECKED")
        if decode_status not in {"OK", "ERROR", "NOT_CHECKED"}:
            decode_status = "NOT_CHECKED"
        assets.append({
            "asset_id": asset_id,
            "split": split,
            "annotation_count": int(row.get("annotation_count", 0)),
            "decode_status": decode_status,
        })
    issue_counts = dict(sorted(Counter(str(issue.get("kind", "UNKNOWN")) for issue in issues).items()))
    split_counts = dict(sorted(Counter(asset["split"] for asset in assets).items()))
    return {
        "schema_version": "1.0",
        "run_id": uuid.uuid4().hex,
        "privacy": {
            "asset_id_method": "HMAC-SHA256 truncated to 96 bits with a fresh per-run key",
            "salt_persisted": False,
            "raw_paths_included": False,
            "content_hashes_included": False,
            "cross_run_linkability": False,
        },
        "counts": {
            "images": len(assets),
            "objects": int(object_count),
            "issues": sum(issue_counts.values()),
            "issue_counts_by_kind": issue_counts,
            "images_by_split": split_counts,
            "exact_duplicate_groups": int(duplicate_group_count),
            "perceptual_candidate_pairs": int(perceptual_candidate_count),
        },
        "assets": assets,
    }


def run_audit(input_path: Path, output_dir: Path, manifest_path: Path | None = None,
              dhash_max_distance: int = 4, telemetry: bool = False) -> dict:
    if not 0 <= dhash_max_distance <= 64:
        raise ValueError("dhash_max_distance must be 0..64")
    src, out = input_path.resolve(), output_dir.resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input does not exist: {src}")
    if src.is_file() and src.suffix.lower() != ".json":
        raise ValueError("Input file must be a COCO instances JSON; YOLO input must be a directory")
    if out == src or src in out.parents:
        raise ValueError("Output directory must not be inside the input tree")
    out.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(manifest_path)
    image_rows, object_rows, issues, image_records = [], [], [], []
    classes: dict[int, str] = {}

    def register_image(path: Path, rel: str, split: str, anns: list, coco: bool = False,
                       declared_size: tuple[int | None, int | None] = (None, None)):
        meta = manifest.get(rel, {})
        if not isinstance(meta, dict):
            meta = {}
        split = str(meta.get("split", split))
        digest, width, height, decode_error = image_info(path)
        if width is None and declared_size[0] and declared_size[1]:
            width, height = int(declared_size[0]), int(declared_size[1])
        rec = {"path": rel, "split": split, "sha256": digest, "width": width, "height": height,
               "decode_error": decode_error, "source_group": meta.get("source_group"),
               "dhash": dhash(path)}
        per_class = Counter()
        for ann in anns:
            try:
                cid = int(ann["class_id"])
                label = classes.get(cid, f"class_{cid}")
                if cid < 0 or (classes and cid not in classes):
                    issues.append({"path": rel, "kind": "UNKNOWN_CLASS_ID", "detail": str(cid)})
                per_class[cid] += 1
                if coco:
                    x, y, w, h = map(float, ann["bbox"])
                    if not (width and height):
                        issues.append({"path": rel, "kind": "COCO_DIMENSIONS_UNAVAILABLE",
                                       "detail": "Cannot normalize COCO pixel bbox without positive image dimensions"})
                        object_rows.append({"path": rel, "split": split, "class_id": cid,
                                            "class_name": label, "x_center_norm": None,
                                            "y_center_norm": None, "width_norm": None,
                                            "height_norm": None, "valid": False})
                        continue
                    x, y, w, h = x / width, y / height, w / width, h / height
                else:
                    x, y, w, h = map(float, ann["box"])
                valid = all(math.isfinite(v) for v in (x, y, w, h)) and w > 0 and h > 0
                inside = valid and x >= 0 and y >= 0 and x + w <= 1.000001 and y + h <= 1.000001
                if not valid:
                    issues.append({"path": rel, "kind": "INVALID_OR_DEGENERATE_BOX", "detail": str(ann)})
                elif not inside:
                    issues.append({"path": rel, "kind": "BOX_OUT_OF_BOUNDS", "detail": str(ann)})
                object_rows.append({"path": rel, "split": split, "class_id": cid, "class_name": label,
                                    "x_center_norm": x + w / 2, "y_center_norm": y + h / 2,
                                    "width_norm": w, "height_norm": h, "valid": bool(valid and inside)})
            except Exception as exc:
                issues.append({"path": rel, "kind": "MALFORMED_ANNOTATION", "detail": str(exc)})
        if decode_error and decode_error != "PILLOW_UNAVAILABLE":
            issues.append({"path": rel, "kind": "CORRUPT_OR_UNREADABLE_IMAGE", "detail": decode_error})
        image_rows.append({"path": rel, "split": split, "width": width, "height": height,
                           "annotation_count": len(anns), "sha256": digest, "source_group": rec["source_group"],
                           "decode_status": "NOT_CHECKED" if decode_error == "PILLOW_UNAVAILABLE"
                           else ("ERROR" if decode_error else "OK"), "class_counts": dict(per_class)})
        image_records.append(rec)

    if src.is_file() and src.suffix.lower() == ".json":
        data = json.loads(src.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or not all(k in data for k in ("images", "annotations", "categories")):
            raise ValueError("COCO JSON requires images, annotations, categories")
        classes = {int(c["id"]): str(c["name"]) for c in data["categories"]}
        by_image = defaultdict(list)
        image_ids = {im.get("id") for im in data["images"]}
        for ann in data["annotations"]:
            try:
                if ann["image_id"] not in image_ids:
                    issues.append({"path": str(ann.get("image_id")), "kind": "ORPHAN_COCO_ANNOTATION", "detail": str(ann)})
                    continue
                by_image[ann["image_id"]].append({"class_id": ann["category_id"], "bbox": ann["bbox"]})
            except Exception as exc:
                issues.append({"path": str(ann), "kind": "MALFORMED_COCO_ANNOTATION", "detail": str(exc)})
        root = src.parent
        for im in data["images"]:
            path = (root / im["file_name"]).resolve()
            try:
                path.relative_to(root.resolve())
            except ValueError:
                issues.append({"path": str(im["file_name"]), "kind": "PATH_OUTSIDE_INPUT_ROOT", "detail": str(path)})
                continue
            if not path.is_file():
                issues.append({"path": im["file_name"], "kind": "MISSING_IMAGE", "detail": str(path)})
                continue
            split = str(im.get("split") or split_from_path(path, root))
            register_image(path, Path(im["file_name"]).as_posix(), split, by_image[im["id"]],
                           coco=True, declared_size=(im.get("width"), im.get("height")))
    else:
        root = src
        classes = parse_names(root)
        image_root = root / "images" if (root / "images").is_dir() else root
        label_root = root / "labels" if (root / "labels").is_dir() else None
        if label_root is None:
            issues.append({"path": str(root), "kind": "LABEL_DIRECTORY_MISSING",
                           "detail": "No labels/ directory found; annotation completeness cannot be assessed"})
        images = sorted(p for p in image_root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
        expected_labels = set()
        for path in images:
            rel = path.relative_to(root).as_posix()
            split = split_from_path(path, root)
            label = None
            if label_root:
                try:
                    label = label_root / path.relative_to(image_root).with_suffix(".txt")
                    expected_labels.add(label.resolve())
                except ValueError:
                    pass
            anns = []
            if label and label.is_file():
                for n, line in enumerate(label.read_text(encoding="utf-8-sig").splitlines(), 1):
                    if not line.strip():
                        continue
                    cols = line.split()
                    if len(cols) != 5:
                        issues.append({"path": rel, "kind": "MALFORMED_YOLO_LINE",
                                       "detail": f"{label}:{n}: {line}"})
                        continue
                    try:
                        anns.append({"class_id": int(cols[0]), "box": list(map(float, cols[1:]))})
                    except Exception as exc:
                        issues.append({"path": rel, "kind": "MALFORMED_YOLO_LINE",
                                       "detail": f"{label}:{n}: {exc}"})
            elif label_root:
                issues.append({"path": rel, "kind": "MISSING_LABEL_FILE", "detail": str(label)})
            register_image(path, rel, split, anns)
        if label_root:
            for label_file in label_root.rglob("*.txt"):
                if label_file.resolve() not in expected_labels:
                    issues.append({"path": label_file.relative_to(root).as_posix(),
                                   "kind": "ORPHAN_LABEL_FILE",
                                   "detail": "Label file has no matching image file"})

    exact = defaultdict(list)
    for row in image_records:
        exact[row["sha256"]].append(row)
    duplicate_groups = [group for group in exact.values() if len(group) > 1]
    candidates = [r for r in image_records if r["dhash"] is not None]
    pairs = []
    if len(candidates) > 5000:
        issues.append({"path": str(src), "kind": "PERCEPTUAL_SCAN_SKIPPED_SIZE_LIMIT",
                       "detail": f"{len(candidates)} images > 5000; exact hashes still computed"})
    else:
        for i, left in enumerate(candidates):
            for right in candidates[i + 1:]:
                if left["sha256"] != right["sha256"]:
                    distance = hamming(left["dhash"], right["dhash"])
                    if distance <= dhash_max_distance:
                        pairs.append({"path_a": left["path"], "path_b": right["path"],
                                      "split_a": left["split"], "split_b": right["split"],
                                      "dhash_distance": distance, "review_status": "CANDIDATE_NOT_CONFIRMED"})

    class_counts = defaultdict(lambda: {"images": 0, "objects": 0})
    split_counts = Counter()
    split_class_counts = defaultdict(lambda: defaultdict(lambda: {"images": 0, "objects": 0}))
    for row in image_rows:
        split_counts[row["split"]] += 1
        for cid, count in row["class_counts"].items():
            class_counts[str(cid)]["images"] += 1
            class_counts[str(cid)]["objects"] += count
            split_class_counts[row["split"]][str(cid)]["images"] += 1
            split_class_counts[row["split"]][str(cid)]["objects"] += count
    class_summary = []
    for cid in sorted(set(classes) | {int(k) for k in class_counts}):
        counts = class_counts[str(cid)]
        class_summary.append({"class_id": cid, "class_name": classes.get(cid, f"class_{cid}"),
                              "images": counts["images"], "objects": counts["objects"]})
    report = {"schema_version": "1.0", "generated_utc": datetime.now(timezone.utc).isoformat(),
              "input": str(src), "format": "COCO" if src.is_file() else "YOLO", "read_only": True,
              "pillow_available": Image is not None, "image_count": len(image_rows),
              "object_count": len(object_rows), "split_image_counts": dict(split_counts),
              "classes": class_summary,
              "class_counts_by_split": {sp: dict(vals) for sp, vals in split_class_counts.items()},
              "issues": issues, "exact_duplicate_groups": [[r["path"] for r in g] for g in duplicate_groups],
              "perceptual_duplicate_candidates": pairs,
              "source_group_coverage": sum(bool(r["source_group"]) for r in image_records),
              "source_group_status": "NO_IMAGES" if not image_records else
              ("PARTIAL_OR_UNKNOWN" if any(not r["source_group"] for r in image_records) else "PROVIDED_BY_MANIFEST"),
              "objects": object_rows,
              "limitations": ["No input files were modified.",
                              "Perceptual matches are candidates, not confirmed duplicates.",
                              "Source grouping is only as reliable as the supplied manifest.",
                              "Without Pillow, image decode/dimensions/perceptual hashes are not checked."]}
    (out / "audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def write_csv(name, rows):
        if not rows:
            (out / name).write_text("", encoding="utf-8")
            return
        with (out / name).open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    write_csv("images.csv", image_rows)
    write_csv("objects.csv", object_rows)
    write_csv("issues.csv", issues)
    write_csv("perceptual_candidates.csv", pairs)
    md = ["# Dataset audit report", "", f"- Input: `{src}`", f"- Format: {report['format']}",
          f"- Images: {len(image_rows)}", f"- Objects: {len(object_rows)}",
          f"- Exact duplicate groups: {len(duplicate_groups)}", f"- Perceptual candidate pairs: {len(pairs)}",
          f"- Issues: {len(issues)}", f"- Pillow: {'available' if Image else 'not installed'}",
          "", "## Split counts", "", "| Split | Images |", "|---|---:|"]
    md += [f"| {key} | {value} |" for key, value in sorted(split_counts.items())]
    md += ["", "## Class counts", "", "| ID | Class | Images | Objects |", "|---:|---|---:|---:|"]
    md += [f"| {c['class_id']} | {c['class_name']} | {c['images']} | {c['objects']} |" for c in class_summary]
    md += ["", "## Limitations", ""] + [f"- {item}" for item in report["limitations"]]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if telemetry:
        safe_telemetry = build_privacy_telemetry(
            image_rows, issues, len(object_rows), len(duplicate_groups), len(pairs)
        )
        (out / "telemetry.json").write_text(
            json.dumps(safe_telemetry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return {"status": "COMPLETE", "images": len(image_rows), "objects": len(object_rows),
            "issues": len(issues), "exact_duplicate_groups": len(duplicate_groups),
            "perceptual_candidate_pairs": len(pairs), "output_dir": str(out),
            "pillow_available": Image is not None}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="YOLO export directory or COCO instances JSON")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--manifest", type=Path, help="Optional JSON manifest for split and source-group metadata")
    parser.add_argument("--dhash-max-distance", type=int, default=4, help="Candidate threshold 0..64; human review required")
    parser.add_argument("--telemetry", action="store_true", help="Write opt-in aggregate telemetry with per-run salted asset IDs; no upload")
    args = parser.parse_args()
    try:
        result = run_audit(args.input, args.output_dir, args.manifest, args.dhash_max_distance, args.telemetry)
        print(json.dumps(result, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
