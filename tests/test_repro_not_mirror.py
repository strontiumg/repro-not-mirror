import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from repro_not_mirror import verify


class TestReproNotMirror(unittest.TestCase):
    def test_valid_repro_passes(self):
        r = verify(
            {"collected": 10, "skipped": 0, "repro_status": "fail"},
            {"collected": 11, "skipped": 0, "failed": 0, "repro_status": "pass"},
        )
        self.assertTrue(r["ok"])

    def test_mirror_test_rejected(self):
        r = verify(
            {"collected": 10, "skipped": 0, "repro_status": "pass"},
            {"collected": 11, "skipped": 0, "failed": 0, "repro_status": "pass"},
        )
        self.assertFalse(r["ok"])
        self.assertTrue(any("mirror" in e for e in r["errors"]))

    def test_added_skip_and_dropped_test_rejected(self):
        r = verify(
            {"collected": 10, "skipped": 0, "repro_status": "fail"},
            {"collected": 9, "skipped": 1, "failed": 0, "repro_status": "pass"},
        )
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["errors"]), 2)


if __name__ == "__main__":
    unittest.main()
