import unittest
from score_oracle import score

class TestScoreOracle(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(score([])["action"], "ALLOW")
    def test_review(self):
        d = score(["DEMO_HIGH_AMOUNT", "DEMO_VELOCITY"])
        self.assertEqual((d["risk_score"], d["action"]), (65, "REVIEW"))
    def test_duplicate_signal(self):
        self.assertEqual(score(["DEMO_HIGH_AMOUNT"] * 2)["risk_score"], 35)
    def test_flag(self):
        d = score(["DEMO_HIGH_AMOUNT", "DEMO_VELOCITY", "DEMO_COUNTRY_CHANGE"])
        self.assertEqual((d["risk_score"],d["action"]), (85,"FLAG"))
    def test_unknown(self):
        with self.assertRaises(ValueError):
            score(["UNKNOWN"])

if __name__ == "__main__":
    unittest.main()
