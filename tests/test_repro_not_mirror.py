import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from repro_not_mirror import parse_test_log, verify


class TestReproNotMirror(unittest.TestCase):
    def test_parse_unittest_and_pytest_logs(self):
        ut = "Ran 12 tests in 0.01s\n\nFAILED (failures=1, skipped=1)\nFAIL: test_bug (t.T)"
        parsed_ut = parse_test_log(ut, repro_name="test_bug")
        self.assertEqual(parsed_ut["collected"], 12)
        self.assertEqual(parsed_ut["failed"], 1)
        self.assertEqual(parsed_ut["skipped"], 1)
        self.assertEqual(parsed_ut["repro_status"], "fail")

        pt = "collected 10 items\n=== 9 passed, 1 skipped in 0.12s ==="
        parsed_pt = parse_test_log(pt)
        self.assertEqual(parsed_pt["collected"], 10)
        self.assertEqual(parsed_pt["passed"], 9)
        self.assertEqual(parsed_pt["skipped"], 1)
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
