import hashlib
import unittest
from timestamp_alignment_benchmark import GAMES, METHODS, SCENARIOS, align, make_fixture, run

PREDECLARED_SALT = "d48436a4a339c6d1f2e7dae4304f6717c68a0120d939f133703f2ca36902dcc8"
PREDECLARED_COMMITMENT = "794ca88ff7f5a6560f84bb93383e7e4e0384f75679dbda641b72875527456400"

class TimestampAlignmentBenchmarkTests(unittest.TestCase):
 def test_paired_strata_and_raw_cardinality(self):
  result=run("11"*32,cases_per_stratum=2)
  self.assertEqual(len(GAMES)*len(SCENARIOS)*2,result["fixture_count"])
  self.assertEqual(result["fixture_count"],len(result["raw_case_results"]))
  self.assertEqual(set(METHODS),set(result["methods"]))
  for game in GAMES:
   for scenario in SCENARIOS:
    self.assertEqual(2,result["strata_summary"][f"{game}:{scenario}"][METHODS[0]]["cases"])
 def test_all_methods_share_identical_fixtures(self):
  fixture=make_fixture(bytes.fromhex("22"*32),GAMES[0],SCENARIOS[0],0)
  pairs={method:align(fixture["streams"]["A"],fixture["streams"]["B"],method) for method in METHODS}
  self.assertEqual(set(METHODS),set(pairs))
  self.assertTrue(all(isinstance(value,list) for value in pairs.values()))
 def test_bounded_method_rejects_excessive_uncertainty(self):
  a={"observation_id":"a","local_event_time":1.0,"estimated_offset":0.0,"offset_uncertainty":1.0,"arrival_time":1.0,"event_id":"e"}
  b={"observation_id":"b","local_event_time":1.0,"estimated_offset":0.0,"offset_uncertainty":0.01,"arrival_time":1.0,"event_id":"e"}
  self.assertEqual([],align([a],[b],"bounded_uncertainty_window"))
 def test_raw_results_retain_adverse_false_pairs(self):
  result=run("33"*32,cases_per_stratum=3)
  for row in result["raw_case_results"]:
   for method in METHODS:
    metrics=row["methods"][method]
    self.assertEqual(metrics["false_pairs"],sum(not p["true_pair"] for p in metrics["pairs"]))
    self.assertEqual(metrics["true_pairs"],sum(p["true_pair"] for p in metrics["pairs"]))
 def test_games_remain_separate(self):
  result=run("44"*32,cases_per_stratum=1)
  self.assertEqual({f"{g}:{s}" for g in GAMES for s in SCENARIOS},set(result["strata_summary"]))
 def test_predeclared_280_fixture_run_and_salt_commitment(self):
  self.assertEqual(PREDECLARED_COMMITMENT,hashlib.sha256(bytes.fromhex(PREDECLARED_SALT)).hexdigest())
  result=run(PREDECLARED_SALT,cases_per_stratum=20)
  self.assertEqual(280,result["fixture_count"])
  self.assertEqual(PREDECLARED_COMMITMENT,result["salt_commitment_sha256"])
  for game in GAMES:
   for scenario in SCENARIOS:
    self.assertEqual(20,result["strata_summary"][f"{game}:{scenario}"][METHODS[0]]["cases"])
if __name__=="__main__": unittest.main()
