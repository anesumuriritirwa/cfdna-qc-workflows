import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from cfdna_qc import DEFAULT_THRESHOLDS, flag_sample, summarise

GOOD = {"sample_id": "S1", "batch": "B1", "total_reads": 3e6, "on_target_rate": 0.85,
        "duplicate_rate": 0.2, "median_insert_size": 165, "mean_coverage": 1200,
        "variants_called": 40}

class TestFlagging(unittest.TestCase):
    def test_good_sample_passes(self):
        self.assertEqual(flag_sample(GOOD, DEFAULT_THRESHOLDS), ("PASS", []))
    def test_one_miss_warns(self):
        row = {**GOOD, "duplicate_rate": 0.6}
        status, reasons = flag_sample(row, DEFAULT_THRESHOLDS)
        self.assertEqual(status, "WARN"); self.assertEqual(reasons, ["high_duplicates"])
    def test_two_misses_fail(self):
        row = {**GOOD, "total_reads": 5e5, "mean_coverage": 100}
        status, reasons = flag_sample(row, DEFAULT_THRESHOLDS)
        self.assertEqual(status, "FAIL"); self.assertEqual(len(reasons), 2)
    def test_batch_summary_counts(self):
        flagged = [{**GOOD, "status": "PASS"}, {**GOOD, "sample_id": "S2", "status": "FAIL"}]
        s = summarise(flagged)["B1"]
        self.assertEqual((s["samples"], s["PASS"], s["FAIL"], s["pass_rate"]), (2, 1, 1, 0.5))

if __name__ == "__main__":
    unittest.main()
