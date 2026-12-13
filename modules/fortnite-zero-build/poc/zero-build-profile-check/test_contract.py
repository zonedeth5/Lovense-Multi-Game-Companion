"""Offline contract tests for the Fortnite Zero Build profile classifier.

Run from this directory:
    python -m unittest -v test_contract.py

These tests use synthetic records only; they do not access Fortnite, Overwolf,
accounts, network services, the Lovense bridge, or devices.
"""
import unittest

from run_poc import classify


class ZeroBuildProfileContractTests(unittest.TestCase):
    def test_explicit_zero_build_mode(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Zero"}]), "ZERO_BUILD")

    def test_explicit_build_mode(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Build"}]), "BUILD")

    def test_documented_no_build_playlist(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "match", "key": "mode", "value": "playlist_nobuildbr_squad"}]), "ZERO_BUILD")

    def test_generic_playlist_is_not_mode_proof(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "match", "key": "mode", "value": "solo"}]), "UNKNOWN")

    def test_conflicting_explicit_signals_abstain(self):
        self.assertEqual(classify([
            {"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Build"},
            {"gameId": 21216, "feature": "match", "key": "mode", "value": "playlist_nobuildbr_squad"},
        ]), "UNKNOWN")

    def test_unknown_feature_and_key_abstain(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "future_feature", "key": "build_mode", "value": "Zero"}]), "UNKNOWN")
        self.assertEqual(classify([{"gameId": 21216, "feature": "game_info", "key": "future_field", "value": "Zero"}]), "UNKNOWN")

    def test_unknown_build_mode_value_abstains(self):
        self.assertEqual(classify([{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "MAYBE"}]), "UNKNOWN")

    def test_wrong_or_uncoerced_game_identity_abstains(self):
        self.assertEqual(classify([{"gameId": 99999, "feature": "game_info", "key": "build_mode", "value": "Zero"}]), "UNKNOWN")
        self.assertEqual(classify([{"gameId": "21216", "feature": "game_info", "key": "build_mode", "value": "Zero"}]), "UNKNOWN")

    def test_missing_and_malformed_inputs_abstain(self):
        self.assertEqual(classify([]), "UNKNOWN")
        self.assertEqual(classify(None), "UNKNOWN")
        self.assertEqual(classify([{"gameId": 21216, "feature": "game_info", "key": "build_mode"}, None]), "UNKNOWN")

    def test_object_wrapper_accepts_explicit_zero(self):
        self.assertEqual(classify({"observations": [{"gameId": 21216, "feature": "game_info", "key": "build_mode", "value": "Zero"}]}), "ZERO_BUILD")


if __name__ == "__main__":
    unittest.main()
