import hashlib, json, random, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_dataset as a


class DatasetAuditTests(unittest.TestCase):
    def test_sha256_known_vector(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x"; p.write_bytes(b"abc")
            self.assertEqual(a.sha256_file(p), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_hamming_metric_properties(self):
        rng=random.Random(20261212)
        for _ in range(2000):
            x,y,z=(rng.getrandbits(64) for _ in range(3))
            dxy=a.hamming(x,y)
            self.assertTrue(0 <= dxy <= 64)
            self.assertEqual(a.hamming(x,x), 0)
            self.assertEqual(dxy, a.hamming(y,x))
            self.assertLessEqual(dxy, a.hamming(x,z)+a.hamming(z,y))

    def test_dhash_known_monotonic_pattern(self):
        try: from PIL import Image
        except ImportError: self.skipTest("Pillow not installed")
        with tempfile.TemporaryDirectory() as d:
            inc,dec=Image.new("L",(9,8)),Image.new("L",(9,8))
            inc.putdata([x*20 for _ in range(8) for x in range(9)])
            dec.putdata([(8-x)*20 for _ in range(8) for x in range(9)])
            p1,p2=Path(d)/"inc.png",Path(d)/"dec.png"
            inc.save(p1); dec.save(p2)
            self.assertEqual(a.dhash(p1),0)
            self.assertEqual(a.dhash(p2),(1<<64)-1)
            self.assertEqual(a.hamming(a.dhash(p1),a.dhash(p2)),64)

    def test_yolo_cli_and_count_reconciliation(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"
            (root/"images/train").mkdir(parents=True); (root/"labels/train").mkdir(parents=True)
            (root/"classes.txt").write_text("Ability\n")
            (root/"images/train/a.jpg").write_bytes(b"not-an-image")
            (root/"labels/train/a.txt").write_text("0 0.5 0.5 0.2 0.2\n0 0.2 0.2 0.1 0.1\n")
            out=Path(d)/"out"
            p=subprocess.run([sys.executable,str(Path(a.__file__)),"--input",str(root),"--output-dir",str(out)],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            report=json.loads((out/"audit.json").read_text())
            self.assertEqual(report["image_count"],1); self.assertEqual(report["object_count"],2)
            self.assertEqual(report["classes"][0]["images"],1); self.assertEqual(report["classes"][0]["objects"],2)
            self.assertEqual(sum(report["split_image_counts"].values()),report["image_count"])
            self.assertEqual(sum(c["objects"] for c in report["classes"]),report["object_count"])

    def test_coco_pixel_bbox_normalizes_without_pillow(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"frame.bin").write_bytes(b"fixture")
            src=root/"instances.json"
            src.write_text(json.dumps({"images":[{"id":1,"file_name":"frame.bin","width":100,"height":200}],
                "categories":[{"id":7,"name":"Ability"}],
                "annotations":[{"id":1,"image_id":1,"category_id":7,"bbox":[10,20,30,40]}]}))
            out=root/"out"
            with patch.object(a,"Image",None): a.run_audit(src,out)
            report=json.loads((out/"audit.json").read_text())
            row=report["objects"][0]
            self.assertAlmostEqual(row["x_center_norm"],0.25)
            self.assertAlmostEqual(row["y_center_norm"],0.20)
            self.assertAlmostEqual(row["width_norm"],0.30)
            self.assertAlmostEqual(row["height_norm"],0.20)
            self.assertEqual(report["issues"],[])

    def test_coco_missing_dimensions_does_not_false_flag_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"frame.bin").write_bytes(b"fixture")
            src=root/"instances.json"
            src.write_text(json.dumps({"images":[{"id":1,"file_name":"frame.bin"}],
                "categories":[{"id":1,"name":"Ability"}],
                "annotations":[{"id":1,"image_id":1,"category_id":1,"bbox":[10,20,30,40]}]}))
            out=root/"out"
            with patch.object(a,"Image",None): a.run_audit(src,out)
            kinds=[x["kind"] for x in json.loads((out/"audit.json").read_text())["issues"]]
            self.assertIn("COCO_DIMENSIONS_UNAVAILABLE",kinds)
            self.assertNotIn("BOX_OUT_OF_BOUNDS",kinds)

    def test_coco_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; root.mkdir()
            (Path(d)/"outside.bin").write_bytes(b"outside")
            src=root/"instances.json"
            src.write_text(json.dumps({"images":[{"id":1,"file_name":"../outside.bin","width":10,"height":10}],
                "categories":[],"annotations":[]}))
            out=Path(d)/"out"; a.run_audit(src,out)
            report=json.loads((out/"audit.json").read_text())
            self.assertEqual(report["image_count"],0)
            self.assertIn("PATH_OUTSIDE_INPUT_ROOT",[x["kind"] for x in report["issues"]])

    def test_exact_duplicates_across_splits(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"
            for split in ("train","test"):
                (root/f"images/{split}").mkdir(parents=True)
                (root/f"labels/{split}").mkdir(parents=True)
                (root/f"images/{split}/same.jpg").write_bytes(b"same")
                (root/f"labels/{split}/same.txt").write_text("")
            out=Path(d)/"out"; a.run_audit(root,out)
            report=json.loads((out/"audit.json").read_text())
            self.assertEqual(report["exact_duplicate_groups"],[["images/test/same.jpg","images/train/same.jpg"]])

    def test_dhash_near_duplicate_candidate(self):
        try: from PIL import Image, PngImagePlugin
        except ImportError: self.skipTest("Pillow not installed")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; (root/"images/train").mkdir(parents=True); (root/"labels/train").mkdir(parents=True)
            im=Image.new("RGB",(16,16),"black")
            p1=root/"images/train/a.png"; p2=root/"images/train/b.png"
            im.save(p1); info=PngImagePlugin.PngInfo(); info.add_text("variant","different metadata"); im.save(p2,pnginfo=info)
            out=Path(d)/"out"; a.run_audit(root,out,dhash_max_distance=0)
            report=json.loads((out/"audit.json").read_text())
            self.assertEqual(report["exact_duplicate_groups"],[])
            self.assertEqual(len(report["perceptual_duplicate_candidates"]),1)
            self.assertEqual(report["perceptual_duplicate_candidates"][0]["dhash_distance"],0)

    def test_invalid_yolo_class_and_geometry(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; (root/"images/train").mkdir(parents=True); (root/"labels/train").mkdir(parents=True)
            (root/"classes.txt").write_text("Ability\n")
            (root/"images/train/x.jpg").write_bytes(b"fixture")
            (root/"labels/train/x.txt").write_text("-1 0.5 0.5 0.2 0.2\n0 0.9 0.5 0.4 0.2\n0 0.5 0.5 0 0.2\n")
            out=Path(d)/"out"; a.run_audit(root,out)
            kinds=[x["kind"] for x in json.loads((out/"audit.json").read_text())["issues"]]
            self.assertEqual(kinds.count("UNKNOWN_CLASS_ID"),1)
            self.assertEqual(kinds.count("BOX_OUT_OF_BOUNDS"),1)
            self.assertEqual(kinds.count("INVALID_OR_DEGENERATE_BOX"),1)

    def test_output_inside_input_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; root.mkdir()
            with self.assertRaises(ValueError): a.run_audit(root,root/"out")

    def test_source_is_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; (root/"images/train").mkdir(parents=True); (root/"labels/train").mkdir(parents=True)
            (root/"images/train/a.jpg").write_bytes(b"image")
            (root/"labels/train/a.txt").write_text("0 0.5 0.5 0.2 0.2\n")
            before={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
            a.run_audit(root,Path(d)/"out")
            after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(before,after)


    def test_yolo_missing_label_directory_is_explicit(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"; (root/"images/train").mkdir(parents=True)
            (root/"images/train/a.jpg").write_bytes(b"image")
            out=Path(d)/"out"; a.run_audit(root,out)
            report=json.loads((out/"audit.json").read_text())
            self.assertIn("LABEL_DIRECTORY_MISSING",[x["kind"] for x in report["issues"]])

    def test_coco_orphan_and_malformed_annotations_are_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"frame.bin").write_bytes(b"fixture")
            src=root/"instances.json"
            src.write_text(json.dumps({"images":[{"id":1,"file_name":"frame.bin","width":10,"height":10}],
                "categories":[{"id":1,"name":"Ability"}],
                "annotations":[
                    {"id":1,"image_id":99,"category_id":1,"bbox":[1,1,2,2]},
                    {"id":2,"category_id":1,"bbox":[1,1,2,2]}
                ]}))
            out=root/"out"; a.run_audit(src,out)
            kinds=[x["kind"] for x in json.loads((out/"audit.json").read_text())["issues"]]
            self.assertIn("ORPHAN_COCO_ANNOTATION",kinds)
            self.assertIn("MALFORMED_COCO_ANNOTATION",kinds)


    def test_yolo_orphan_label_file_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"data"
            (root/"images/train").mkdir(parents=True)
            (root/"labels/train").mkdir(parents=True)
            (root/"images/train/present.jpg").write_bytes(b"image")
            (root/"labels/train/present.txt").write_text("")
            (root/"labels/train/orphan.txt").write_text("0 0.5 0.5 0.2 0.2\\n")
            out=Path(d)/"out"; a.run_audit(root,out)
            report=json.loads((out/"audit.json").read_text())
            orphan=[x for x in report["issues"] if x["kind"]=="ORPHAN_LABEL_FILE"]
            self.assertEqual(len(orphan),1)
            self.assertEqual(orphan[0]["path"],"labels/train/orphan.txt")


    def test_non_json_input_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"not-a-coco.csv"
            src.write_text("not a dataset")
            with self.assertRaisesRegex(ValueError,"COCO instances JSON"):
                a.run_audit(src,Path(d)/"out")

    def test_manifest_shape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"manifest.json"; p.write_text(json.dumps({"images":{"a.jpg":{"source_group":"g1"}}}))
            self.assertEqual(a.load_manifest(p)["a.jpg"]["source_group"],"g1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
