"""Synthetic tests for strict Zero Build context projection."""
import unittest

from context_projection import project_context


class ContextProjectionTests(unittest.TestCase):
    def call_(self, **kwargs):
        kwargs.setdefault("evidence_current", True)
        kwargs.setdefault("evidence_fresh", True)
        return project_context(game_id=21216, **kwargs)

    def test_build_mode_zero_confirms(self):
        r = self.call_(build_mode="Zero")
        self.assertEqual(
            (r.mode_status, r.mode_evidence_kind),
            ("CONFIRMED_ZERO_BUILD", "BUILD_MODE"),
        )

    def test_build_mode_build_rejects(self):
        self.assertEqual(self.call_(build_mode="Build").mode_status, "REJECTED_BUILD_MODE")

    def test_exact_playlist_fallback_solo(self):
        r = self.call_(playlist_mode="playlist_nobuildbr_solo")
        self.assertEqual((r.mode_status, r.playlist_class), ("CONFIRMED_ZERO_BUILD", "ZERO_BUILD_SOLO"))

    def test_exact_playlist_fallback_squad(self):
        r = self.call_(playlist_mode="playlist_nobuildbr_squad")
        self.assertEqual((r.mode_status, r.playlist_class), ("CONFIRMED_ZERO_BUILD", "ZERO_BUILD_SQUAD"))

    def test_build_conflicts_with_no_build_playlist(self):
        r = self.call_(build_mode="Build", playlist_mode="playlist_nobuildbr_squad")
        self.assertEqual(r.mode_status, "UNKNOWN")
        self.assertEqual(r.diagnostic, "CONFLICTING_SIGNALS")
        self.assertEqual(r.mode_evidence_kind, "NONE")

    def test_zero_build_mode_dominates_generic_playlist(self):
        r = self.call_(build_mode="Zero", playlist_mode="squad")
        self.assertEqual(r.mode_status, "CONFIRMED_ZERO_BUILD")
        self.assertEqual(r.playlist_class, "UNKNOWN")

    def test_generic_team_sizes_never_confirm(self):
        for value in ("solo", "duo", "squad"):
            with self.subTest(value=value):
                self.assertEqual(self.call_(playlist_mode=value).mode_status, "UNKNOWN")

    def test_unreviewed_playlist_never_confirms(self):
        self.assertEqual(self.call_(playlist_mode="playlist_nobuildbr_trios").mode_status, "UNKNOWN")
        self.assertEqual(self.call_(playlist_mode=["not", "hashable"]).mode_status, "UNKNOWN")

    def test_values_are_exact_not_casefolded_or_trimmed(self):
        for value in ("zero", " ZERO", "Zero ", "BUILD"):
            with self.subTest(value=value):
                self.assertEqual(self.call_(build_mode=value).mode_status, "UNKNOWN")

    def test_unknown_build_mode_does_not_fall_back_to_playlist(self):
        r = self.call_(build_mode="future_value", playlist_mode="playlist_nobuildbr_solo")
        self.assertEqual(r.mode_status, "UNKNOWN")
        self.assertEqual(r.diagnostic, "UNRECOGNIZED_BUILD_MODE")

    def test_wrong_or_coerced_game_id_abstains(self):
        for game_id in (99999, "21216", True, None):
            with self.subTest(game_id=game_id):
                r = project_context(
                    game_id=game_id, build_mode="Zero",
                    evidence_current=True, evidence_fresh=True,
                )
                self.assertEqual(r.mode_status, "UNKNOWN")
                self.assertEqual(r.diagnostic, "INVALID_GAME_ID")

    def test_missing_admission_facts_are_not_implicitly_accepted(self):
        with self.assertRaises(TypeError):
            project_context(game_id=21216, build_mode="Zero")

    def test_stale_or_prior_generation_admission_abstains(self):
        self.assertEqual(self.call_(build_mode="Zero", evidence_current=False).mode_status, "UNKNOWN")
        self.assertEqual(self.call_(build_mode="Zero", evidence_fresh=False).mode_status, "UNKNOWN")

    def test_phase_is_allowlisted_context_only(self):
        self.assertEqual(self.call_(build_mode="Zero", phase="aircraft").phase, "AIRCRAFT")
        self.assertEqual(self.call_(build_mode="Zero", phase="storm").phase, "UNKNOWN")
        self.assertEqual(self.call_(phase="aircraft").mode_status, "UNKNOWN")

    def test_ranked_boolean_and_unknown(self):
        self.assertIs(self.call_(build_mode="Zero", ranked=True).ranked, True)
        self.assertIs(self.call_(build_mode="Zero", ranked=False).ranked, False)
        for value in (None, "true", 1, 0):
            with self.subTest(value=value):
                self.assertIsNone(self.call_(build_mode="Zero", ranked=value).ranked)

    def test_context_has_no_raw_source_fields(self):
        r = self.call_(build_mode="Zero", playlist_mode="playlist_nobuildbr_solo")
        self.assertEqual(set(r.to_dict()), {
            "mode_status", "mode_evidence_kind", "playlist_class",
            "phase", "ranked", "diagnostic",
        })
        self.assertNotIn("playlist_nobuildbr_solo", str(r.to_dict()))

    def test_phase_and_ranked_never_change_mode(self):
        baseline = self.call_(build_mode="Zero").mode_status
        for phase in ("lobby", "aircraft", "replay", "unknown"):
            for ranked in (True, False, None, "yes"):
                with self.subTest(phase=phase, ranked=ranked):
                    self.assertEqual(
                        self.call_(build_mode="Zero", phase=phase, ranked=ranked).mode_status,
                        baseline,
                    )

    def test_empty_or_malformed_identity_evidence_abstains(self):
        for kwargs in ({}, {"build_mode": ""}, {"build_mode": None, "playlist_mode": None}):
            with self.subTest(kwargs=kwargs):
                self.assertEqual(self.call_(**kwargs).mode_status, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
