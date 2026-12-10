import unittest
from highscores import qualifies

FULL_TABLE = [(50, "AAA"), (40, "BBB"), (30, "CCC"), (20, "DDD"), (10, "EEE")]

class TestQualifies(unittest.TestCase):
    def test_empty_table_accepts_any_score(self):
        self.assertTrue(qualifies(1, []))

    def test_partial_table_accepts_low_score(self):
        self.assertTrue(qualifies(1, FULL_TABLE[:3]))

    def test_full_table_accepts_score_above_lowest(self):
        self.assertTrue(qualifies(11, FULL_TABLE))

    def test_full_table_rejects_score_below_lowest(self):
        self.assertFalse(qualifies(5, FULL_TABLE))

    def test_full_table_rejects_tie_with_lowest(self):
        self.assertFalse(qualifies(10, FULL_TABLE))

if __name__ == "__main__":
    unittest.main()