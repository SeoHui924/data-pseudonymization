import unittest
from demo import ROWS, PAIRS, transform
from transform import mapping


class MappingTests(unittest.TestCase):
    def test_consistency(self):
        result = list(transform(ROWS, PAIRS))
        self.assertEqual(result[0]["alias"], result[1]["alias"])
        self.assertEqual(result[0]["date"], "2024-02-28")
        self.assertNotIn("SYNTHETIC", str(result))

    def test_missing(self):
        result = list(transform(ROWS, PAIRS))
        self.assertEqual([r["status"] for r in result[3:]], ["unmapped", "invalid"])
        self.assertTrue(all(r["alias"] is None and r["date"] is None for r in result[3:]))

    def test_shift(self):
        self.assertEqual(next(transform(ROWS, PAIRS, 1))["date"], "2024-02-29")

    def test_conflicts(self):
        for pair in [("12", "STUDY-0003"), ("19", "STUDY-0001")]:
            with self.assertRaises(ValueError):
                mapping(PAIRS+[pair])
