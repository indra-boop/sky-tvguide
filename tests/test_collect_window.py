"""A shortened publication must still contain complete contiguous WITA days."""
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import collect_window as window
import scrape_sky_sports_guide as sky


class CompletePrefixTests(unittest.TestCase):
    def setUp(self):
        self.start = date(2026, 12, 18)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.out = Path(self.folder.name)
        self.gap = sky.IncompleteProgrammeError(
            "Missing programme", date(2026, 12, 24), "0093",
            {"id": "IBMS_synthetic", "startMs": 1798084800000,
             "endMs": 1798088400000, "programme": None, "live": False})

    def run_collection(self, side_effect, *, validation_error=None):
        with patch.object(sky, "_find_sports_group_id", return_value="sports"), \
             patch.object(sky, "_scrape_day", side_effect=side_effect) as fetch, \
             patch.object(sky, "_write_csv", side_effect=lambda p, rows: Path(p).write_text(str(len(rows)))) as write, \
             patch.object(window, "plan_batches", side_effect=validation_error) as guard:
            result = window.collect_window(self.start, self.out)
            return result, fetch.call_count, write.call_args, guard.call_args

    def test_late_gap_only_publishes_complete_prefix(self):
        (path, days, warning), calls, written, validated = self.run_collection(
            [[{"date": str(n)}] for n in range(6)] + [self.gap])
        self.assertEqual(days, 5)
        self.assertEqual(calls, 7)
        self.assertEqual(path.name, "sports_2026-12-18_to_2026-12-23.csv")
        self.assertEqual(path.read_text(), "6")
        self.assertEqual(len(written.args[1]), 6)
        self.assertEqual(validated.args[2], 5)
        self.assertIn("IBMS_synthetic", warning)

    def test_full_window_stays_eight_days(self):
        (path, days, warning), calls, _, _ = self.run_collection([[{}]] * 9)
        self.assertEqual((days, calls, warning), (8, 9, ""))
        self.assertEqual(path.name, "sports_2026-12-18_to_2026-12-26.csv")

    def test_early_gap_aborts_and_preserves_previous_file(self):
        previous = self.out / "sports_2026-12-18_to_2026-12-20.csv"
        previous.write_text("previous")
        with self.assertRaises(sky.IncompleteProgrammeError):
            self.run_collection([[{}]] * 3 + [self.gap])
        self.assertEqual(list(self.out.iterdir()), [previous])
        self.assertEqual(previous.read_text(), "previous")

    def test_other_source_failure_aborts_even_after_complete_days(self):
        with self.assertRaises(sky.SkyGuideError):
            self.run_collection([[{}]] * 6 + [sky.SkyGuideError("schema drift")])
        self.assertEqual(list(self.out.iterdir()), [])

    def test_validation_failure_never_replaces_previous(self):
        previous = self.out / "sports_2026-12-18_to_2026-12-23.csv"
        previous.write_text("previous")
        with self.assertRaises(ValueError):
            self.run_collection([[{}]] * 6 + [self.gap], validation_error=ValueError("invalid batch"))
        self.assertEqual(previous.read_text(), "previous")


if __name__ == "__main__":
    unittest.main()
