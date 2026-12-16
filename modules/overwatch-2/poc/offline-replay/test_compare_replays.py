import importlib
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path


def envelope(event_id, sequence, payload=None, **overrides):
    record = {
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": "session.state_changed",
        "source_adapter": "synthetic_fixture_replay",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "game_mode": None,
        "observed_at": "2026-12-16T00:00:00Z",
        "event_time_estimate": None,
        "sequence": sequence,
        "evidence_reference": f"synthetic://fixture/{event_id}",
        "source_health": "UNKNOWN",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": payload or {"state": "MATCH_STARTED"},
    }
    record.update(overrides)
    return record


class ReplayDiffTests(unittest.TestCase):
    def setUp(self):
        try:
            module = importlib.import_module("compare_replays")
            self.compare_replays = module.compare_replays
            self.main = module.main
        except (ModuleNotFoundError, AttributeError) as exc:
            self.fail(f"compare_replays feature API is missing: {exc}")


    def _run_cli(self, before, after, *options):
        with tempfile.TemporaryDirectory() as directory:
            before_path = Path(directory) / "before.json"
            after_path = Path(directory) / "after.json"
            before_path.write_text(json.dumps(before), encoding="utf-8")
            after_path.write_text(json.dumps(after), encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                exit_code = self.main(
                    [str(before_path), str(after_path), *options]
                )
            return exit_code, json.loads(output.getvalue())

    def test_cli_fail_on_change_exits_one_for_added_removed_and_changed(self):
        before = [
            envelope("changed", 1, {"state": "MATCH_STARTED"}),
            envelope("removed", 2),
        ]
        after = [
            envelope("changed", 1, {"state": "MATCH_ENDED"}),
            envelope("added", 3),
        ]

        exit_code, output = self._run_cli(
            before, after, "--fail-on-change"
        )
        self.assertEqual(exit_code, 1)
        self.assertEqual(output["counts"]["added"], 1)
        self.assertEqual(output["counts"]["removed"], 1)
        self.assertEqual(output["counts"]["changed"], 1)

    def test_cli_fail_on_change_exits_zero_for_identical_replays(self):
        records = [envelope("same", 1)]
        exit_code, output = self._run_cli(
            records, records, "--fail-on-change"
        )
        self.assertEqual(exit_code, 0)
        self.assertEqual(output["counts"]["unchanged"], 1)

    def test_cli_default_exit_code_remains_zero_when_diff_exists(self):
        before = [envelope("same", 1)]
        after = [envelope("same", 2)]
        exit_code, output = self._run_cli(before, after)
        self.assertEqual(exit_code, 0)
        self.assertEqual(output["counts"]["changed"], 1)

    def test_classifies_added_removed_changed_and_unchanged(self):
        before = [
            envelope("same", 1),
            envelope("changed", 2, {"state": "MATCH_STARTED"}),
            envelope("removed", 3),
        ]
        after = [
            envelope("same", 1),
            envelope("changed", 2, {"state": "MATCH_ENDED"}),
            envelope("added", 4),
        ]
        result = self.compare_replays(before, after)
        self.assertEqual(result["counts"], {
            "before": 3, "after": 3, "unchanged": 1,
            "added": 1, "removed": 1, "changed": 1,
        })
        self.assertEqual(result["unchanged_event_ids"], ["same"])
        self.assertEqual([x["event_id"] for x in result["added"]], ["added"])
        self.assertEqual([x["event_id"] for x in result["removed"]], ["removed"])
        self.assertEqual(result["changed"][0]["event_id"], "changed")

    def test_output_is_deterministic_under_input_permutation(self):
        before = [envelope("z", 2), envelope("a", 1)]
        after = [envelope("b", 3), envelope("a", 1)]
        self.assertEqual(
            self.compare_replays(before, after),
            self.compare_replays(list(reversed(before)), list(reversed(after))),
        )


    def test_changed_records_report_sorted_changed_envelope_fields(self):
        before = [envelope("change", 1, {"state": "MATCH_STARTED"})]
        after = [envelope(
            "change", 2, {"state": "MATCH_ENDED"},
            game_mode="COMPETITIVE",
        )]

        result = self.compare_replays(before, after)
        self.assertEqual(
            result["changed"][0]["changed_fields"],
            ["game_mode", "payload", "sequence"],
        )



    def test_payload_diff_reports_nested_added_removed_and_changed_keys(self):
        before = [envelope("nested", 1, {
            "player": {"name": "A", "stats": {"wins": 1, "losses": 2}},
            "tags": ["alpha"],
        })]
        after = [envelope("nested", 1, {
            "player": {"name": "A", "stats": {"wins": 3, "draws": 1}},
            "tags": ["alpha", "beta"],
        })]

        payload_changes = self.compare_replays(before, after)["changed"][0]["payload_changes"]
        self.assertEqual(payload_changes["added"], [
            {"path": "/player/stats/draws", "after": 1},
        ])
        self.assertEqual(payload_changes["removed"], [
            {"path": "/player/stats/losses", "before": 2},
        ])
        self.assertEqual(payload_changes["changed"], [
            {"path": "/player/stats/wins", "before": 1, "after": 3},
            {"path": "/tags", "before": ["alpha"], "after": ["alpha", "beta"]},
        ])

    def test_payload_diff_escapes_json_pointer_path_tokens(self):
        before = [envelope("escaped", 1, {"a/b~c": {"value": 1}})]
        after = [envelope("escaped", 1, {"a/b~c": {"value": 2}})]
        result = self.compare_replays(before, after)
        self.assertEqual(
            result["changed"][0]["payload_changes"]["changed"],
            [{"path": "/a~1b~0c/value", "before": 1, "after": 2}],
        )

    def test_payload_diff_is_empty_for_metadata_only_change(self):
        before = [envelope("metadata", 1, {"state": "MATCH_STARTED"})]
        after = [envelope(
            "metadata", 2, {"state": "MATCH_STARTED"}, game_mode="COMPETITIVE"
        )]
        result = self.compare_replays(before, after)
        self.assertEqual(
            result["changed"][0]["payload_changes"],
            {"added": [], "removed": [], "changed": []},
        )

    def test_payload_diff_order_is_deterministic(self):
        before = [envelope("ordered", 1, {"z": {"b": 1, "a": 2}, "a": 3})]
        after = [envelope("ordered", 1, {"z": {"b": 2, "a": 2}, "a": 4})]
        first = self.compare_replays(before, after)
        second = self.compare_replays(
            [envelope("ordered", 1, {"a": 3, "z": {"a": 2, "b": 1}})],
            [envelope("ordered", 1, {"z": {"a": 2, "b": 2}, "a": 4})],
        )
        self.assertEqual(first, second)
        self.assertEqual(
            [entry["path"] for entry in first["changed"][0]["payload_changes"]["changed"]],
            ["/a", "/z/b"],
        )

    def test_changed_field_counts_aggregate_across_changed_events(self):
        before = [
            envelope("one", 1, {"state": "MATCH_STARTED"}),
            envelope("two", 2, {"state": "MATCH_STARTED"}),
            envelope("three", 3, {"state": "MATCH_STARTED"}),
        ]
        after = [
            envelope("one", 1, {"state": "MATCH_ENDED"}),
            envelope("two", 4, {"state": "MATCH_STARTED"}),
            envelope("three", 3, {"state": "MATCH_STARTED"}, game_mode="COMPETITIVE"),
        ]

        result = self.compare_replays(before, after)
        self.assertEqual(
            result["changed_field_counts"],
            {"game_mode": 1, "payload": 1, "sequence": 1},
        )

    def test_changed_field_counts_are_empty_when_no_events_changed(self):
        result = self.compare_replays([envelope("same", 1)], [envelope("same", 1)])
        self.assertEqual(result["changed_field_counts"], {})

    def test_nested_object_key_order_does_not_create_false_change(self):
        before = [envelope("stable", 1, {"alpha": 1, "beta": 2})]
        after = [envelope("stable", 1, {"beta": 2, "alpha": 1})]

        result = self.compare_replays(before, after)
        self.assertEqual(result["counts"]["unchanged"], 1)
        self.assertEqual(result["changed"], [])

    def test_rejects_duplicate_event_ids_even_when_identical(self):
        item = envelope("dup", 1)
        with self.assertRaisesRegex(ValueError, "duplicate event_id"):
            self.compare_replays([item, dict(item)], [])

    def test_rejects_conflicting_duplicate_event_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate event_id"):
            self.compare_replays([envelope("dup", 1), envelope("dup", 2)], [])

    def test_rejects_non_overwatch_game(self):
        with self.assertRaisesRegex(ValueError, "game_id"):
            self.compare_replays([envelope("x", 1, game_id="other")], [])

    def test_rejects_non_simulation_source(self):
        with self.assertRaisesRegex(ValueError, "source_class"):
            self.compare_replays([envelope("x", 1, source_class="LIVE_PROVIDER")], [])

    def test_rejects_non_offline_disposition(self):
        with self.assertRaisesRegex(ValueError, "live_use_disposition"):
            self.compare_replays([envelope("x", 1, live_use_disposition="LIVE_ALLOWED")], [])

    def test_rejects_missing_required_fields(self):
        item = envelope("x", 1)
        del item["payload"]
        with self.assertRaisesRegex(ValueError, "payload"):
            self.compare_replays([item], [])

    def test_rejects_invalid_sequence(self):
        with self.assertRaisesRegex(ValueError, "sequence"):
            self.compare_replays([envelope("x", True)], [])

    def test_rejects_unsupported_envelope_fields(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            self.compare_replays([envelope("x", 1, secret="unexpected")], [])

    def test_rejects_non_string_event_type(self):
        with self.assertRaisesRegex(ValueError, "event_type"):
            self.compare_replays([envelope("x", 1, event_type=[])], [])

    def test_empty_inputs_are_a_valid_empty_comparison(self):
        result = self.compare_replays([], [])
        self.assertEqual(result["counts"]["unchanged"], 0)
        self.assertEqual(result["counts"]["added"], 0)
        self.assertEqual(result["counts"]["removed"], 0)
        self.assertEqual(result["counts"]["changed"], 0)


if __name__ == "__main__":
    unittest.main()
