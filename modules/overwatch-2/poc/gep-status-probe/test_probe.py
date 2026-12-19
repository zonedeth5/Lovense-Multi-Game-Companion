import unittest

from probe import GAME_ID, parse_status_payload


class StatusPayloadTests(unittest.TestCase):
    def test_accepts_valid_payload_and_preserves_raw_response(self):
        payload = {
            "game_id": GAME_ID,
            "state": 2,
            "features": [
                {"name": "game_info", "state": 1, "keys": [{"name": "game_state", "state": 1}]},
                {"name": "death", "state": 2, "keys": []},
            ],
        }
        result = parse_status_payload(payload)
        self.assertEqual(result["game_id"], GAME_ID)
        self.assertEqual(result["state"], 2)
        self.assertEqual(result["features"][1]["name"], "death")
        self.assertEqual(result["raw_payload"], payload)

    def test_rejects_wrong_game_id(self):
        with self.assertRaises(ValueError):
            parse_status_payload({"game_id": 21438, "state": 1, "features": []})

    def test_rejects_non_object_payload(self):
        with self.assertRaises(ValueError):
            parse_status_payload([])

    def test_rejects_invalid_overall_state(self):
        with self.assertRaises(ValueError):
            parse_status_payload({"game_id": GAME_ID, "state": 9, "features": []})

    def test_rejects_invalid_feature_key_state(self):
        payload = {
            "game_id": GAME_ID,
            "state": 1,
            "features": [{"name": "death", "state": 1, "keys": [{"name": "death", "state": "green"}]}],
        }
        with self.assertRaises(ValueError):
            parse_status_payload(payload)


if __name__ == "__main__":
    unittest.main()
