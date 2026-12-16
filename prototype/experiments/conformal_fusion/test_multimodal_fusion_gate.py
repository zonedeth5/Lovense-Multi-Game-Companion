"""Unit and adversarial tests for conformal multimodal fusion and conditional information emergence."""
from __future__ import annotations

import math
import unittest

from prototype.experiments.conformal_fusion import multimodal_fusion_gate as mfg


class MultimodalFusionTests(unittest.TestCase):
    def _build_calibrator(self) -> dict[str, object]:
        rows: list[tuple[str, dict[str, float], str]] = []
        for _ in range(12):
            rows.append(("vis+aud", {"self_elimination": 0.92, "teammate_or_none": 0.08}, "self_elimination"))
            rows.append(("vis+aud", {"self_elimination": 0.10, "teammate_or_none": 0.90}, "teammate_or_none"))
            rows.append(("vis_only", {"self_elimination": 0.45, "teammate_or_none": 0.55}, "teammate_or_none"))
            rows.append(("vis_only", {"self_elimination": 0.45, "teammate_or_none": 0.55}, "self_elimination"))
        return mfg.fit_mask_conditional_calibrator(rows, alpha=0.10)

    def test_conditional_emergence_identity_holds_and_audio_adds_information(self) -> None:
        # Vision sees a killfeed row for both self kills (Y=1) and teammate kills (Y=0).
        # Joint (vision + audio chime) distinguishes self kills from teammate kills -> E_l > 0.
        y = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        h_vis = [1, 1, 1, 1, 1, 1, 1, 1, 0, 0]
        h_joint = [(1, 1), (1, 1), (1, 1), (1, 1), (1, 0), (1, 0), (1, 0), (1, 0), (0, 0), (0, 0)]

        rep = mfg.compute_conditional_emergence(y, h_vis, h_joint)
        self.assertAlmostEqual(rep.mi_h2 - rep.mi_h1, rep.e_l - rep.r_l, places=9)
        self.assertGreater(rep.e_l, 0.3)
        self.assertAlmostEqual(rep.r_l, 0.0, places=9)
        self.assertGreater(rep.net_gain, 0.3)

    def test_aligned_vis_and_aud_fires_while_vis_only_abstains(self) -> None:
        gate = mfg.MultimodalFusionGate(self._build_calibrator(), alignment_tolerance_sec=0.65)
        now = 100.0
        vis = mfg.TimedEvidence("onnx", 99.8, 99.85, "monotonic", 0.0, 0.01)
        aud = mfg.TimedEvidence("wasapi", 99.9, 99.92, "monotonic", 0.0, 0.01)

        both = gate.decide(now_sec=now, vis_evidence=vis, vis_prob_elim=0.95, aud_evidence=aud, aud_prob_self=0.95)
        self.assertTrue(both.emit_event)
        self.assertEqual(both.label, "self_elimination")
        self.assertEqual(both.availability_mask, "vis+aud")

        # Visual killfeed row WITHOUT audio confirmation -> wide prediction set -> abstains!
        vis_only = gate.decide(now_sec=now, vis_evidence=vis, vis_prob_elim=0.95, aud_evidence=None, aud_prob_self=None)
        self.assertFalse(vis_only.emit_event)
        self.assertEqual(vis_only.label, "UNKNOWN")
        self.assertEqual(vis_only.reason, "prediction_set_too_wide")

    def test_misaligned_stale_or_uncalibrated_modalities_abstain(self) -> None:
        gate = mfg.MultimodalFusionGate(self._build_calibrator(), alignment_tolerance_sec=0.5)
        now = 100.0
        vis = mfg.TimedEvidence("onnx", 99.8, 99.85, "monotonic", 0.0, 0.01)
        late_aud = mfg.TimedEvidence("wasapi", 98.7, 98.75, "monotonic", 0.0, 0.01)
        misaligned = gate.decide(now_sec=now, vis_evidence=vis, vis_prob_elim=0.95, aud_evidence=late_aud, aud_prob_self=0.95)
        self.assertFalse(misaligned.emit_event)
        self.assertEqual(misaligned.reason, "temporal_misalignment")

        uncalibrated = mfg.TimedEvidence("wasapi", 99.8, 99.85, "monotonic", None, None)
        no_offset = gate.decide(now_sec=now, vis_evidence=None, vis_prob_elim=None, aud_evidence=uncalibrated, aud_prob_self=0.95)
        self.assertFalse(no_offset.emit_event)
        self.assertEqual(no_offset.reason, "no_eligible_evidence")


if __name__ == "__main__":
    unittest.main(verbosity=2)
