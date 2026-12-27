import json
import tempfile
import unittest
from pathlib import Path

from arkanoid.records import load_best_score, save_best_score


class RecordTests(unittest.TestCase):
    def test_saves_and_loads_best_score_and_creates_parent_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "record.json"

            self.assertEqual(load_best_score(path), 0)
            self.assertTrue(save_best_score(12345, path))
            self.assertEqual(load_best_score(path), 12345)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["best_score"], 12345)

    def test_corrupt_record_is_logged_and_treated_as_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.json"
            path.write_text("{", encoding="utf-8")

            with self.assertLogs("arkanoid.records", level="ERROR"):
                self.assertEqual(load_best_score(path), 0)

    def test_rejects_negative_or_non_integer_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.json"
            for score in (-1, True, 1.5):
                with self.subTest(score=score):
                    with self.assertRaises(ValueError):
                        save_best_score(score, path)


if __name__ == "__main__":
    unittest.main()
