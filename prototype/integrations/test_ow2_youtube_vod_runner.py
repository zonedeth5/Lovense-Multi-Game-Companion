"""Unit and adversarial tests for the OW2 YouTube VOD & local video runner."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ow2_youtube_vod_runner as vod  # noqa: E402


class YouTubeVodRunnerTests(unittest.TestCase):
    def test_valid_presets_ids_and_official_urls(self) -> None:
        self.assertEqual(vod.parse_youtube_video_id("leave-pov-owcs"), "xN0W05hOtao")
        self.assertEqual(vod.parse_youtube_video_id("xN0W05hOtao"), "xN0W05hOtao")
        self.assertEqual(vod.parse_youtube_video_id("https://www.youtube.com/watch?v=xN0W05hOtao&t=60s"), "xN0W05hOtao")
        self.assertEqual(vod.parse_youtube_video_id("https://youtu.be/oBcta85_RMA?t=900"), "oBcta85_RMA")
        self.assertEqual(vod.parse_youtube_video_id("https://m.youtube.com/live/vwaqHBBSRsY"), "vwaqHBBSRsY")
        self.assertEqual(
            vod.build_youtube_watch_url("leave-pov-owcs", 60),
            "https://www.youtube.com/watch?v=xN0W05hOtao&t=60s",
        )

    def test_adversarial_non_youtube_and_malformed_inputs_rejected(self) -> None:
        for bad in (
            "",
            "javascript:alert(1)",
            "file:///C:/Windows/System32/cmd.exe",
            "http://www.youtube.com/watch?v=xN0W05hOtao",
            "https://evil.com/watch?v=xN0W05hOtao",
            "https://www.youtube.com/watch?v=short",
            "xN0W05hOtao;calc.exe",
        ):
            with self.assertRaises(ValueError, msg=f"accepted unsafe input: {bad}"):
                vod.parse_youtube_video_id(bad)

    def test_bbox_validation(self) -> None:
        self.assertEqual(vod.parse_bbox("100, 20, 420, 220"), (100, 20, 420, 220))
        for bad in ("1,2,3", "400,20,100,220", "-1,0,100,100", "10,10,15,15"):
            with self.assertRaises(ValueError, msg=f"accepted bad bbox: {bad}"):
                vod.parse_bbox(bad)

    def test_frame_free_jsonl_event_log(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "events.jsonl"
            rec = vod.write_jsonl_event(
                log_path,
                source_id="xN0W05hOtao",
                event_type="elimination",
                rows=2,
                confidence=0.91234,
                infer_ms=42.156,
                decision="ACCEPTED",
                video_time_sec=63.5,
            )
            self.assertEqual(rec["source_id"], "xN0W05hOtao")
            self.assertEqual(rec["decision"], "ACCEPTED")
            lines = log_path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            parsed = json.loads(lines[0])
            self.assertEqual(parsed["rows"], 2)
            self.assertAlmostEqual(parsed["confidence"], 0.9123, places=4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
